"""Database layer for FastAPI backend."""
import sqlite3
import hashlib
import os
import datetime
from config import DB_PATH, SALT_LENGTH, DEFAULT_ADMIN_USER, DEFAULT_ADMIN_PASS

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row  # Return dict-like objects
    return conn

def generate_salt():
    return os.urandom(SALT_LENGTH).hex()

def hash_password(password, salt):
    return hashlib.sha256((salt + password).encode("utf-8")).hexdigest()

def hash_password_legacy(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

def init_db():
    with get_connection() as conn:
        cur = conn.cursor()
        cur.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL, password_salt TEXT DEFAULT '');
            CREATE TABLE IF NOT EXISTS courses (
                id INTEGER PRIMARY KEY AUTOINCREMENT, code TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL, description TEXT, credits INTEGER DEFAULT 3,
                start_date TEXT, end_date TEXT, max_capacity INTEGER DEFAULT 60);
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT, roll_no TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL, email TEXT, phone TEXT,
                password_hash TEXT, password_salt TEXT DEFAULT '');
            CREATE TABLE IF NOT EXISTS enrollments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL, course_id INTEGER NOT NULL,
                enrolled_at TEXT DEFAULT (datetime('now')),
                UNIQUE(student_id, course_id),
                FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE,
                FOREIGN KEY(course_id) REFERENCES courses(id) ON DELETE CASCADE);
            CREATE TABLE IF NOT EXISTS grades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL, course_id INTEGER NOT NULL,
                assignment TEXT NOT NULL, score REAL NOT NULL,
                max_score REAL NOT NULL DEFAULT 100,
                date TEXT DEFAULT (date('now')),
                FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE,
                FOREIGN KEY(course_id) REFERENCES courses(id) ON DELETE CASCADE);
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL, course_id INTEGER NOT NULL,
                date TEXT NOT NULL,
                status TEXT NOT NULL CHECK(status IN ('present','absent','late')),
                UNIQUE(student_id, course_id, date),
                FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE,
                FOREIGN KEY(course_id) REFERENCES courses(id) ON DELETE CASCADE);
            CREATE TABLE IF NOT EXISTS announcements (
                id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL,
                message TEXT NOT NULL, created_by TEXT NOT NULL,
                created_at TEXT DEFAULT (datetime('now')), target TEXT DEFAULT 'all');
            CREATE TABLE IF NOT EXISTS audit_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT, user TEXT NOT NULL,
                action TEXT NOT NULL, detail TEXT,
                timestamp TEXT DEFAULT (datetime('now')));
        """)
        for tbl, col, ctype in [
            ("users","password_salt","TEXT DEFAULT ''"), ("students","phone","TEXT"),
            ("students","password_salt","TEXT DEFAULT ''"), ("courses","credits","INTEGER DEFAULT 3"),
            ("courses","start_date","TEXT"), ("courses","end_date","TEXT"),
            ("courses","max_capacity","INTEGER DEFAULT 60"),
        ]:
            try: cur.execute(f"ALTER TABLE {tbl} ADD COLUMN {col} {ctype}")
            except sqlite3.OperationalError: pass
        conn.commit()
        
        cur.execute("SELECT id, password_salt FROM users WHERE username=?", (DEFAULT_ADMIN_USER,))
        row = cur.fetchone()
        if not row:
            salt = generate_salt()
            cur.execute("INSERT INTO users(username,password_hash,password_salt) VALUES(?,?,?)",
                        (DEFAULT_ADMIN_USER, hash_password(DEFAULT_ADMIN_PASS, salt), salt))
        elif not row["password_salt"]:
            salt = generate_salt()
            cur.execute("UPDATE users SET password_hash=?,password_salt=? WHERE id=?",
                        (hash_password(DEFAULT_ADMIN_PASS, salt), salt, row["id"]))
        conn.commit()

# Authentication
def authenticate_admin(username, password):
    with get_connection() as conn:
        row = conn.execute("SELECT password_hash,password_salt FROM users WHERE username=?", (username,)).fetchone()
        if not row: return False
        h, s = row["password_hash"], row["password_salt"]
        computed = hash_password(password, s) if s else hash_password_legacy(password)
        print(f"[DEBUG] DB Hash: {h}, DB Salt: {s}, Computed: {computed}, match: {h == computed}")
        return h == computed

def authenticate_student(roll_no, password):
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM students WHERE roll_no=?", (roll_no,)).fetchone()
        if not row or not row["password_hash"]: return False, None
        h, s = row["password_hash"], row["password_salt"]
        ok = h == (hash_password(password, s) if s else hash_password_legacy(password))
        if not ok: return False, None
        return True, dict(row)

def register_admin(username, password):
    salt = generate_salt()
    with get_connection() as conn:
        try:
            conn.execute("INSERT INTO users(username,password_hash,password_salt) VALUES(?,?,?)",
                         (username, hash_password(password, salt), salt))
            conn.commit()
            return True
        except sqlite3.IntegrityError: return False

def log_action(user, action, detail=""):
    with get_connection() as conn:
        conn.execute("INSERT INTO audit_log(user,action,detail) VALUES(?,?,?)", (user, action, detail))
        conn.commit()

# Retrieve operations (returning lists of dicts)
def get_courses():
    with get_connection() as conn:
        return [dict(r) for r in conn.execute("SELECT * FROM courses ORDER BY code").fetchall()]

def get_students():
    with get_connection() as conn:
        # Exclude password hashes
        return [dict(r) for r in conn.execute("SELECT id, roll_no, name, email, phone FROM students ORDER BY roll_no").fetchall()]

def get_dashboard_stats():
    with get_connection() as conn:
        cur = conn.cursor()
        ts = cur.execute("SELECT COUNT(*) FROM students").fetchone()[0]
        tc = cur.execute("SELECT COUNT(*) FROM courses").fetchone()[0]
        te = cur.execute("SELECT COUNT(*) FROM enrollments").fetchone()[0]
        ag = cur.execute("SELECT AVG(score*100.0/max_score) FROM grades").fetchone()[0] or 0
        return {"students": ts, "courses": tc, "enrollments": te, "avg_grade": round(ag, 1)}

def get_enrollment_distribution():
    with get_connection() as conn:
        res = conn.execute("SELECT c.code as name, COUNT(e.id) as value FROM courses c LEFT JOIN enrollments e ON c.id=e.course_id GROUP BY c.id ORDER BY value DESC LIMIT 10").fetchall()
        return [dict(r) for r in res]
# Attendance Operations
def get_enrolled_students(course_id):
    with get_connection() as conn:
        res = conn.execute("""
            SELECT s.id, s.roll_no, s.name, s.email 
            FROM students s
            JOIN enrollments e ON s.id = e.student_id
            WHERE e.course_id = ?
            ORDER BY s.roll_no
        """, (course_id,)).fetchall()
        return [dict(r) for r in res]

def get_attendance(course_id, date):
    with get_connection() as conn:
        res = conn.execute("""
            SELECT student_id, status 
            FROM attendance 
            WHERE course_id = ? AND date = ?
        """, (course_id, date)).fetchall()
        return {r["student_id"]: r["status"] for r in res}

def save_attendance_batch(course_id, date, records):
    with get_connection() as conn:
        for r in records:
            conn.execute("""
                INSERT INTO attendance (student_id, course_id, date, status)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(student_id, course_id, date) DO UPDATE SET status=excluded.status
            """, (r["student_id"], course_id, date, r["status"]))
        conn.commit()
        return True
