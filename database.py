"""Database layer — all SQL operations with context managers and salted hashing."""
import sqlite3, hashlib, os, csv, datetime
from config import DB_PATH, SALT_LENGTH, DEFAULT_ADMIN_USER, DEFAULT_ADMIN_PASS

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def generate_salt():
    return os.urandom(SALT_LENGTH).hex()

def hash_password(password, salt):
    return hashlib.sha256((salt + password).encode("utf-8")).hexdigest()

def hash_password_legacy(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

# ── Initialization & Migration ──────────────────────────────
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
        # Migration for old tables
        for tbl, col, ctype in [
            ("users","password_salt","TEXT DEFAULT ''"), ("students","phone","TEXT"),
            ("students","password_salt","TEXT DEFAULT ''"), ("courses","credits","INTEGER DEFAULT 3"),
            ("courses","start_date","TEXT"), ("courses","end_date","TEXT"),
            ("courses","max_capacity","INTEGER DEFAULT 60"),
        ]:
            try: cur.execute(f"ALTER TABLE {tbl} ADD COLUMN {col} {ctype}")
            except sqlite3.OperationalError: pass
        conn.commit()
        # Default admin
        cur.execute("SELECT id, password_salt FROM users WHERE username=?", (DEFAULT_ADMIN_USER,))
        row = cur.fetchone()
        if not row:
            salt = generate_salt()
            cur.execute("INSERT INTO users(username,password_hash,password_salt) VALUES(?,?,?)",
                        (DEFAULT_ADMIN_USER, hash_password(DEFAULT_ADMIN_PASS, salt), salt))
        elif not row[1]:
            salt = generate_salt()
            cur.execute("UPDATE users SET password_hash=?,password_salt=? WHERE id=?",
                        (hash_password(DEFAULT_ADMIN_PASS, salt), salt, row[0]))
        conn.commit()

# ── Authentication ──────────────────────────────────────────
def authenticate_admin(username, password):
    with get_connection() as conn:
        row = conn.execute("SELECT password_hash,password_salt FROM users WHERE username=?",
                           (username,)).fetchone()
        if not row: return False
        h, s = row
        return h == (hash_password(password, s) if s else hash_password_legacy(password))

def register_admin(username, password):
    try:
        salt = generate_salt()
        with get_connection() as conn:
            conn.execute("INSERT INTO users(username,password_hash,password_salt) VALUES(?,?,?)",
                         (username, hash_password(password, salt), salt))
            conn.commit()
        return True
    except sqlite3.IntegrityError: return False

def authenticate_student(roll_no, password):
    with get_connection() as conn:
        row = conn.execute(
            "SELECT id,roll_no,name,email,phone,password_hash,password_salt FROM students WHERE roll_no=?",
            (roll_no,)).fetchone()
        if not row or not row[5]: return False, None
        sid, rno, name, email, phone, stored, salt = row
        ok = stored == (hash_password(password, salt) if salt else hash_password_legacy(password))
        if not ok: return False, None
        return True, {"id": sid, "roll_no": rno, "name": name, "email": email, "phone": phone}

# ── CRUD: Courses ───────────────────────────────────────────
def add_course(code, name, desc, credits=3, start_date="", end_date="", max_cap=60):
    with get_connection() as conn:
        conn.execute("INSERT INTO courses(code,name,description,credits,start_date,end_date,max_capacity) VALUES(?,?,?,?,?,?,?)",
                     (code, name, desc, credits, start_date, end_date, max_cap)); conn.commit()

def update_course(cid, code, name, desc, credits, start_date, end_date, max_cap):
    with get_connection() as conn:
        conn.execute("UPDATE courses SET code=?,name=?,description=?,credits=?,start_date=?,end_date=?,max_capacity=? WHERE id=?",
                     (code, name, desc, credits, start_date, end_date, max_cap, cid)); conn.commit()

def delete_course(cid):
    with get_connection() as conn:
        conn.execute("DELETE FROM courses WHERE id=?", (cid,)); conn.commit()

def get_courses(search=""):
    with get_connection() as conn:
        if search:
            like = f"%{search}%"
            return conn.execute("SELECT id,code,name,description,credits FROM courses WHERE code LIKE ? OR name LIKE ? ORDER BY code", (like,like)).fetchall()
        return conn.execute("SELECT id,code,name,description,credits FROM courses ORDER BY code").fetchall()

# ── CRUD: Students ──────────────────────────────────────────
def add_student(roll, name, email, phone, password):
    salt = generate_salt()
    with get_connection() as conn:
        conn.execute("INSERT INTO students(roll_no,name,email,phone,password_hash,password_salt) VALUES(?,?,?,?,?,?)",
                     (roll, name, email, phone, hash_password(password, salt), salt)); conn.commit()

def update_student(sid, roll, name, email, phone, password=None):
    with get_connection() as conn:
        if password:
            salt = generate_salt()
            conn.execute("UPDATE students SET roll_no=?,name=?,email=?,phone=?,password_hash=?,password_salt=? WHERE id=?",
                         (roll, name, email, phone, hash_password(password, salt), salt, sid))
        else:
            conn.execute("UPDATE students SET roll_no=?,name=?,email=?,phone=? WHERE id=?",
                         (roll, name, email, phone, sid))
        conn.commit()

def delete_student(sid):
    with get_connection() as conn:
        conn.execute("DELETE FROM students WHERE id=?", (sid,)); conn.commit()

def get_students(search=""):
    with get_connection() as conn:
        if search:
            like = f"%{search}%"
            return conn.execute("SELECT id,roll_no,name,email,phone FROM students WHERE roll_no LIKE ? OR name LIKE ? OR email LIKE ? ORDER BY roll_no", (like,like,like)).fetchall()
        return conn.execute("SELECT id,roll_no,name,email,phone FROM students ORDER BY roll_no").fetchall()

# ── CRUD: Enrollments ───────────────────────────────────────
def enroll_student(student_id, course_id):
    with get_connection() as conn:
        conn.execute("INSERT INTO enrollments(student_id,course_id) VALUES(?,?)", (student_id, course_id)); conn.commit()

def remove_enrollment(eid):
    with get_connection() as conn:
        conn.execute("DELETE FROM enrollments WHERE id=?", (eid,)); conn.commit()

def get_enrollments(search=""):
    with get_connection() as conn:
        q = "SELECT e.id,s.roll_no,s.name,c.code,c.name FROM enrollments e JOIN students s ON e.student_id=s.id JOIN courses c ON e.course_id=c.id"
        if search:
            like = f"%{search}%"
            q += " WHERE s.roll_no LIKE ? OR s.name LIKE ? OR c.code LIKE ? OR c.name LIKE ? ORDER BY s.roll_no,c.code"
            return conn.execute(q, (like,like,like,like)).fetchall()
        return conn.execute(q + " ORDER BY s.roll_no,c.code").fetchall()

def get_all_students_combo():
    with get_connection() as conn:
        return conn.execute("SELECT id,roll_no,name FROM students ORDER BY roll_no").fetchall()

def get_all_courses_combo():
    with get_connection() as conn:
        return conn.execute("SELECT id,code,name FROM courses ORDER BY code").fetchall()

def get_enrolled_students(course_id):
    with get_connection() as conn:
        return conn.execute("SELECT s.id,s.roll_no,s.name FROM enrollments e JOIN students s ON e.student_id=s.id WHERE e.course_id=? ORDER BY s.roll_no", (course_id,)).fetchall()

# ── Student-specific ────────────────────────────────────────
def get_student_courses(sid):
    with get_connection() as conn:
        return conn.execute("SELECT c.code,c.name,c.description,c.credits FROM enrollments e JOIN courses c ON e.course_id=c.id WHERE e.student_id=? ORDER BY c.code", (sid,)).fetchall()

def get_available_courses(sid):
    with get_connection() as conn:
        return conn.execute("SELECT id,code,name,description FROM courses WHERE id NOT IN (SELECT course_id FROM enrollments WHERE student_id=?) ORDER BY code", (sid,)).fetchall()

def student_self_enroll(sid, cid):
    with get_connection() as conn:
        conn.execute("INSERT INTO enrollments(student_id,course_id) VALUES(?,?)", (sid, cid)); conn.commit()

# ── CRUD: Grades ────────────────────────────────────────────
def add_grade(sid, cid, assignment, score, max_score):
    with get_connection() as conn:
        conn.execute("INSERT INTO grades(student_id,course_id,assignment,score,max_score) VALUES(?,?,?,?,?)",
                     (sid, cid, assignment, score, max_score)); conn.commit()

def update_grade(gid, assignment, score, max_score):
    with get_connection() as conn:
        conn.execute("UPDATE grades SET assignment=?,score=?,max_score=? WHERE id=?",
                     (assignment, score, max_score, gid)); conn.commit()

def delete_grade(gid):
    with get_connection() as conn:
        conn.execute("DELETE FROM grades WHERE id=?", (gid,)); conn.commit()

def get_grades(sid=None, cid=None):
    with get_connection() as conn:
        q = "SELECT g.id,s.roll_no,s.name,c.code,g.assignment,g.score,g.max_score,g.date FROM grades g JOIN students s ON g.student_id=s.id JOIN courses c ON g.course_id=c.id WHERE 1=1"
        p = []
        if sid: q += " AND g.student_id=?"; p.append(sid)
        if cid: q += " AND g.course_id=?"; p.append(cid)
        return conn.execute(q + " ORDER BY g.date DESC", p).fetchall()

def get_student_grades(sid):
    with get_connection() as conn:
        return conn.execute("SELECT c.code,c.name,g.assignment,g.score,g.max_score,g.date FROM grades g JOIN courses c ON g.course_id=c.id WHERE g.student_id=? ORDER BY c.code,g.date DESC", (sid,)).fetchall()

# ── CRUD: Attendance ────────────────────────────────────────
def mark_attendance(sid, cid, date, status):
    with get_connection() as conn:
        try:
            conn.execute("INSERT INTO attendance(student_id,course_id,date,status) VALUES(?,?,?,?)", (sid, cid, date, status))
        except sqlite3.IntegrityError:
            conn.execute("UPDATE attendance SET status=? WHERE student_id=? AND course_id=? AND date=?", (status, sid, cid, date))
        conn.commit()

def get_attendance(cid=None, date=None):
    with get_connection() as conn:
        q = "SELECT a.id,s.roll_no,s.name,c.code,a.date,a.status FROM attendance a JOIN students s ON a.student_id=s.id JOIN courses c ON a.course_id=c.id WHERE 1=1"
        p = []
        if cid: q += " AND a.course_id=?"; p.append(cid)
        if date: q += " AND a.date=?"; p.append(date)
        return conn.execute(q + " ORDER BY a.date DESC,s.roll_no", p).fetchall()

def get_student_attendance(sid):
    with get_connection() as conn:
        return conn.execute("SELECT c.code,c.name,a.date,a.status FROM attendance a JOIN courses c ON a.course_id=c.id WHERE a.student_id=? ORDER BY c.code,a.date DESC", (sid,)).fetchall()

# ── CRUD: Announcements ────────────────────────────────────
def add_announcement(title, message, created_by, target="all"):
    with get_connection() as conn:
        conn.execute("INSERT INTO announcements(title,message,created_by,target) VALUES(?,?,?,?)",
                     (title, message, created_by, target)); conn.commit()

def delete_announcement(aid):
    with get_connection() as conn:
        conn.execute("DELETE FROM announcements WHERE id=?", (aid,)); conn.commit()

def get_announcements():
    with get_connection() as conn:
        return conn.execute("SELECT id,title,message,created_by,created_at,target FROM announcements ORDER BY created_at DESC").fetchall()

def get_student_announcements(sid):
    with get_connection() as conn:
        return conn.execute("""
            SELECT DISTINCT a.id,a.title,a.message,a.created_by,a.created_at,a.target
            FROM announcements a WHERE a.target='all' OR a.target IN
            (SELECT CAST(e.course_id AS TEXT) FROM enrollments e WHERE e.student_id=?)
            ORDER BY a.created_at DESC""", (sid,)).fetchall()

# ── Audit Log ───────────────────────────────────────────────
def log_action(user, action, detail=""):
    with get_connection() as conn:
        conn.execute("INSERT INTO audit_log(user,action,detail) VALUES(?,?,?)", (user, action, detail)); conn.commit()

def get_audit_log(limit=200):
    with get_connection() as conn:
        return conn.execute("SELECT id,user,action,detail,timestamp FROM audit_log ORDER BY timestamp DESC LIMIT ?", (limit,)).fetchall()

# ── Dashboard Stats ─────────────────────────────────────────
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
        return conn.execute("SELECT c.code,COUNT(e.id) FROM courses c LEFT JOIN enrollments e ON c.id=e.course_id GROUP BY c.id ORDER BY COUNT(e.id) DESC LIMIT 10").fetchall()

# ── CSV Export ──────────────────────────────────────────────
def export_students_csv(fp):
    with open(fp, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["ID","Roll No","Name","Email","Phone"]); w.writerows(get_students())

def export_courses_csv(fp):
    with open(fp, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["ID","Code","Name","Description","Credits"]); w.writerows(get_courses())

def export_enrollments_csv(fp):
    with open(fp, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["ID","Roll No","Student","Course Code","Course"]); w.writerows(get_enrollments())

def export_grades_csv(fp):
    with open(fp, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["ID","Roll No","Student","Course","Assignment","Score","Max","Date"]); w.writerows(get_grades())

# ── Student Profile ─────────────────────────────────────────
def update_student_profile(sid, name, email, phone):
    with get_connection() as conn:
        conn.execute("UPDATE students SET name=?,email=?,phone=? WHERE id=?", (name, email, phone, sid)); conn.commit()

def change_student_password(sid, old_pw, new_pw):
    with get_connection() as conn:
        row = conn.execute("SELECT password_hash,password_salt FROM students WHERE id=?", (sid,)).fetchone()
        if not row: return False, "Not found"
        h, s = row
        check = hash_password(old_pw, s) if s else hash_password_legacy(old_pw)
        if h != check: return False, "Incorrect current password"
        ns = generate_salt()
        conn.execute("UPDATE students SET password_hash=?,password_salt=? WHERE id=?",
                     (hash_password(new_pw, ns), ns, sid)); conn.commit()
        return True, "Password changed"
