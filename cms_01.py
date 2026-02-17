import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import hashlib
import os
from PIL import Image, ImageTk  # for background image

DB_NAME = "cms.db"


# ---------------------- DATABASE LAYER (BACKEND) ---------------------- #

def get_connection():
    return sqlite3.connect(DB_NAME)


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    # Users table (admins)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)

    # Courses table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            description TEXT
        )
    """)

    # Students table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            roll_no TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            email TEXT
        )
    """)

    # Add password_hash column to students if not exists (for migration safety)
    try:
        cur.execute("ALTER TABLE students ADD COLUMN password_hash TEXT")
    except sqlite3.OperationalError:
        pass

    # Enrollments table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS enrollments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL,
            UNIQUE(student_id, course_id),
            FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE,
            FOREIGN KEY(course_id) REFERENCES courses(id) ON DELETE CASCADE
        )
    """)

    conn.commit()

    # Create default admin if not exists
    cur.execute("SELECT id FROM users WHERE username = ?", ("admin",))
    if not cur.fetchone():
        cur.execute(
            "INSERT INTO users(username, password_hash) VALUES (?, ?)",
            ("admin", hash_password("admin123"))
        )
        conn.commit()

    conn.close()


def register_admin(username: str, password: str) -> bool:
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("INSERT INTO users(username, password_hash) VALUES (?, ?)",
                    (username, hash_password(password)))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False


def authenticate_admin(username: str, password: str) -> bool:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT password_hash FROM users WHERE username = ?", (username,))
    row = cur.fetchone()
    conn.close()
    if not row:
        return False
    return row[0] == hash_password(password)


def authenticate_student(roll_no: str, password: str):
    """Return (True, student_row_dict) if ok, else (False, None)."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT id, roll_no, name, email, password_hash FROM students WHERE roll_no = ?",
        (roll_no,)
    )
    row = cur.fetchone()
    conn.close()
    if not row:
        return False, None
    if row[4] is None:
        return False, None
    if row[4] != hash_password(password):
        return False, None

    student = {
        "id": row[0],
        "roll_no": row[1],
        "name": row[2],
        "email": row[3]
    }
    return True, student


# ---------------------- GLASS THEME SETUP ---------------------- #

def apply_glass_theme(root: tk.Tk):
    root.title("Course Management System")
    root.geometry("1050x620")
    root.minsize(900, 550)

    # very dark background behind the wallpaper
    root.configure(bg="#020617")

    style = ttk.Style()
    style.theme_use("clam")

    style.configure(".", font=("Segoe UI", 10))

    # --- COLORS ---
    PANEL_BG = "#020819"      # main box / panels
    ENTRY_BG = "#02091b"      # input fields
    BUTTON_BG = "#0b1120"     # buttons
    TAB_SELECTED = "#02091b"  # selected tab
    TREE_HEAD_BG = "#020b23"  # table header
    TEXT_LIGHT = "#e2f3ff"    # main text

    # main panels (login box, tabs, etc.)
    style.configure(
        "Glass.TFrame",
        background=PANEL_BG,
        relief="flat",
        borderwidth=1
    )

    # labels
    style.configure(
        "Glass.TLabel",
        background=PANEL_BG,
        foreground=TEXT_LIGHT,
        font=("Segoe UI", 10)
    )

    # entries (dark input boxes)
    style.configure(
        "Glass.TEntry",
        fieldbackground=ENTRY_BG,
        foreground=TEXT_LIGHT,
        borderwidth=0
    )

    # buttons
    style.configure(
        "Glass.TButton",
        background=BUTTON_BG,
        foreground=TEXT_LIGHT,
        padding=6,
        relief="flat"
    )
    style.map(
        "Glass.TButton",
        background=[
            ("active", "#0ea5e9"),   # hover cyan
            ("pressed", "#0369a1")   # pressed darker cyan
        ],
        foreground=[("disabled", "#64748b")]
    )

    # notebook (tabs)
    style.configure("TNotebook", background=PANEL_BG, borderwidth=0)
    style.configure(
        "TNotebook.Tab",
        background=BUTTON_BG,
        foreground=TEXT_LIGHT,
        padding=[10, 5],
        font=("Segoe UI", 10, "bold")
    )
    style.map(
        "TNotebook.Tab",
        background=[("selected", TAB_SELECTED)]
    )

    # treeview (tables)
    style.configure(
        "Glass.Treeview",
        background=ENTRY_BG,
        foreground=TEXT_LIGHT,
        fieldbackground=ENTRY_BG,
        rowheight=24,
        borderwidth=0
    )
    style.configure(
        "Glass.Treeview.Heading",
        background=TREE_HEAD_BG,
        foreground=TEXT_LIGHT,
        font=("Segoe UI", 10, "bold")
    )

    # radiobuttons
    style.configure(
        "TRadiobutton",
        background=PANEL_BG,
        foreground=TEXT_LIGHT
    )


# ---------------------- MAIN APPLICATION CLASS ---------------------- #

class CMSApp(tk.Tk):
    def __init__(self):
        super().__init__()
        apply_glass_theme(self)

        self.current_user = None      # for admin
        self.current_role = None      # "admin" or "student"
        self.current_student = None   # dict with id, roll_no, name, email

        # ---------- BACKGROUND IMAGE (AUTO-RESIZE) ----------
        self.bg_label = None
        self._bg_original = None
        self._bg_image = None
        self.set_background_image("cyber_bg.jpg")   # your teal cyber image

        # Simple inner container on top of wallpaper
        # SMALL for login screen; we resize it later for dashboards
        self.container = ttk.Frame(self, style="Glass.TFrame")
        self.container.place(relx=0.5, rely=0.5, anchor="center",
                             relwidth=0.55, relheight=0.6)

        self.login_frame = None
        self.main_frame = None

        self.login_role_var = tk.StringVar(value="admin")

        self.show_login_screen()

    # ---------- background image helpers ----------

    def set_background_image(self, path: str):
        """Set full-window background image and auto-resize it."""
        if not os.path.exists(path):
            print("Background image not found:", path)
            return

        try:
            # keep original image
            self._bg_original = Image.open(path)

            # label to show the wallpaper
            self.bg_label = tk.Label(self, borderwidth=0)
            self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)

            # initial render
            self._update_bg_image(self.winfo_width() or 1050,
                                  self.winfo_height() or 620)

            # update whenever window size changes
            self.bind("<Configure>", self._on_resize_bg)
        except Exception as e:
            print("Could not set background image:", e)

    def _on_resize_bg(self, event):
        # ignore very small sizes during initial layout
        if event.width < 400 or event.height < 300:
            return
        self._update_bg_image(event.width, event.height)

    def _update_bg_image(self, width, height):
        if self._bg_original is None or self.bg_label is None:
            return
        resized = self._bg_original.resize((width, height), Image.LANCZOS)
        self._bg_image = ImageTk.PhotoImage(resized)
        self.bg_label.configure(image=self._bg_image)
        self.bg_label.lower()  # keep it behind all widgets

    # ---------------------- LOGIN / REGISTER UI ---------------------- #

    def show_login_screen(self):
        if self.main_frame:
            self.main_frame.destroy()

        if self.login_frame:
            self.login_frame.destroy()

        # For login: keep a smaller centered card so background is visible
        self.container.place_configure(relx=0.5, rely=0.5,
                                       relwidth=0.55, relheight=0.6)

        self.login_frame = ttk.Frame(self.container, style="Glass.TFrame", padding=30)
        self.login_frame.pack(expand=True, fill="both")

        title = ttk.Label(
            self.login_frame,
            text="Course Management System",
            style="Glass.TLabel",
            font=("Segoe UI", 20, "bold")
        )
        title.grid(row=0, column=0, columnspan=3, pady=(0, 15))

        subtitle = ttk.Label(
            self.login_frame,
            text="Login as Admin or Student",
            style="Glass.TLabel",
            font=("Segoe UI", 11)
        )
        subtitle.grid(row=1, column=0, columnspan=3, pady=(0, 20))

        # Role selection
        role_frame = ttk.Frame(self.login_frame, style="Glass.TFrame")
        role_frame.grid(row=2, column=0, columnspan=3, pady=(0, 10), sticky="w")

        ttk.Label(role_frame, text="Login Type:", style="Glass.TLabel").grid(row=0, column=0, padx=(0, 10))

        admin_rb = ttk.Radiobutton(
            role_frame,
            text="Admin",
            variable=self.login_role_var,
            value="admin"
        )
        student_rb = ttk.Radiobutton(
            role_frame,
            text="Student",
            variable=self.login_role_var,
            value="student"
        )
        admin_rb.grid(row=0, column=1, padx=5)
        student_rb.grid(row=0, column=2, padx=5)

        # Dynamic label (Username / Roll No)
        self.user_label = ttk.Label(self.login_frame, text="Username", style="Glass.TLabel")
        self.user_label.grid(row=3, column=0, sticky="w", pady=5)

        self.username_entry = ttk.Entry(self.login_frame, width=30)
        self.username_entry.grid(row=3, column=1, columnspan=2, pady=5, sticky="we")

        pw_label = ttk.Label(self.login_frame, text="Password", style="Glass.TLabel")
        pw_label.grid(row=4, column=0, sticky="w", pady=5)

        self.password_entry = ttk.Entry(self.login_frame, width=30, show="*")
        self.password_entry.grid(row=4, column=1, columnspan=2, pady=5, sticky="we")

        # change label when role changes
        def on_role_change(*args):
            if self.login_role_var.get() == "admin":
                self.user_label.config(text="Username")
            else:
                self.user_label.config(text="Roll Number")

        self.login_role_var.trace_add("write", on_role_change)

        btn_frame = ttk.Frame(self.login_frame, style="Glass.TFrame")
        btn_frame.grid(row=5, column=0, columnspan=3, pady=20)

        login_btn = ttk.Button(btn_frame, text="Login", style="Glass.TButton",
                               command=self.handle_login)
        login_btn.grid(row=0, column=0, padx=10)

        register_btn = ttk.Button(btn_frame, text="Register Admin", style="Glass.TButton",
                                  command=self.handle_register_admin)
        register_btn.grid(row=0, column=1, padx=10)

        info_lbl = ttk.Label(
            self.login_frame,
            text="Default Admin: admin / admin123",
            style="Glass.TLabel"
        )
        info_lbl.grid(row=6, column=0, columnspan=3, pady=(10, 0))

        self.username_entry.focus_set()

    def handle_login(self):
        role = self.login_role_var.get()
        user = self.username_entry.get().strip()
        pw = self.password_entry.get().strip()

        if not user or not pw:
            messagebox.showwarning("Input Error", "Please fill both fields.")
            return

        if role == "admin":
            if authenticate_admin(user, pw):
                self.current_user = user
                self.current_role = "admin"
                self.current_student = None
                messagebox.showinfo("Success", f"Welcome, Admin {user}!")
                self.show_main_screen()
            else:
                messagebox.showerror("Login Failed", "Invalid admin username or password.")
        else:  # student
            ok, student = authenticate_student(user, pw)
            if ok:
                self.current_role = "student"
                self.current_user = None
                self.current_student = student
                messagebox.showinfo("Success", f"Welcome, {student['name']}!")
                self.show_main_screen()
            else:
                messagebox.showerror(
                    "Login Failed",
                    "Invalid roll number or password, or account not created."
                )

    def handle_register_admin(self):
        if self.login_role_var.get() != "admin":
            messagebox.showinfo(
                "Info",
                "Only admins can be registered here. Students are added by admin inside the system."
            )
            return

        username = self.username_entry.get().strip()
        pw = self.password_entry.get().strip()

        if not username or not pw:
            messagebox.showwarning("Input Error", "Enter username and password to register admin.")
            return

        if register_admin(username, pw):
            messagebox.showinfo("Registered", "Admin registered successfully! You can now login.")
        else:
            messagebox.showerror("Error", "Username already exists, please choose another.")

    # ---------------------- MAIN SCREEN ROUTER ---------------------- #

    def show_main_screen(self):
        if self.login_frame:
            self.login_frame.destroy()
        if self.main_frame:
            self.main_frame.destroy()

        # For dashboard: expand card so tables have space
        self.container.place_configure(relx=0.5, rely=0.5,
                                       relwidth=0.95, relheight=0.9)

        if self.current_role == "admin":
            self.build_admin_screen()
        else:
            self.build_student_screen()

    def logout(self):
        self.current_user = None
        self.current_role = None
        self.current_student = None
        self.show_login_screen()

    # ---------------------- ADMIN DASHBOARD ---------------------- #

    def build_admin_screen(self):
        self.main_frame = ttk.Frame(self.container, style="Glass.TFrame", padding=10)
        self.main_frame.pack(expand=True, fill="both")

        top_bar = ttk.Frame(self.main_frame, style="Glass.TFrame")
        top_bar.pack(fill="x", pady=(0, 10))

        welcome_lbl = ttk.Label(
            top_bar,
            text=f"Logged in as Admin: {self.current_user}",
            style="Glass.TLabel"
        )
        welcome_lbl.pack(side="left")

        logout_btn = ttk.Button(
            top_bar,
            text="Logout",
            style="Glass.TButton",
            command=self.logout
        )
        logout_btn.pack(side="right")

        notebook = ttk.Notebook(self.main_frame)
        notebook.pack(expand=True, fill="both")

        # Courses tab
        self.courses_frame = ttk.Frame(notebook, style="Glass.TFrame", padding=10)
        notebook.add(self.courses_frame, text="Courses")
        self.build_courses_tab()

        # Students tab
        self.students_frame = ttk.Frame(notebook, style="Glass.TFrame", padding=10)
        notebook.add(self.students_frame, text="Students")
        self.build_students_tab()

        # Enrollments tab
        self.enroll_frame = ttk.Frame(notebook, style="Glass.TFrame", padding=10)
        notebook.add(self.enroll_frame, text="Enrollments")
        self.build_enrollments_tab()

    # ---------------------- STUDENT DASHBOARD ---------------------- #

    def build_student_screen(self):
        self.main_frame = ttk.Frame(self.container, style="Glass.TFrame", padding=10)
        self.main_frame.pack(expand=True, fill="both")

        top_bar = ttk.Frame(self.main_frame, style="Glass.TFrame")
        top_bar.pack(fill="x", pady=(0, 10))

        welcome_lbl = ttk.Label(
            top_bar,
            text=f"Logged in as Student: {self.current_student['name']} ({self.current_student['roll_no']})",
            style="Glass.TLabel"
        )
        welcome_lbl.pack(side="left")

        logout_btn = ttk.Button(
            top_bar,
            text="Logout",
            style="Glass.TButton",
            command=self.logout
        )
        logout_btn.pack(side="right")

        notebook = ttk.Notebook(self.main_frame)
        notebook.pack(expand=True, fill="both")

        # Profile tab
        profile_frame = ttk.Frame(notebook, style="Glass.TFrame", padding=15)
        notebook.add(profile_frame, text="My Profile")

        ttk.Label(profile_frame, text="Roll Number:", style="Glass.TLabel").grid(row=0, column=0, sticky="w", pady=5)
        ttk.Label(profile_frame, text=self.current_student["roll_no"], style="Glass.TLabel").grid(row=0, column=1, sticky="w", pady=5)

        ttk.Label(profile_frame, text="Name:", style="Glass.TLabel").grid(row=1, column=0, sticky="w", pady=5)
        ttk.Label(profile_frame, text=self.current_student["name"], style="Glass.TLabel").grid(row=1, column=1, sticky="w", pady=5)

        ttk.Label(profile_frame, text="Email:", style="Glass.TLabel").grid(row=2, column=0, sticky="w", pady=5)
        ttk.Label(profile_frame, text=self.current_student["email"] or "-", style="Glass.TLabel").grid(row=2, column=1, sticky="w", pady=5)

        # My Courses tab
        courses_frame = ttk.Frame(notebook, style="Glass.TFrame", padding=10)
        notebook.add(courses_frame, text="My Courses")

        columns = ("course_code", "course_name", "description")
        self.student_courses_tree = ttk.Treeview(
            courses_frame,
            columns=columns,
            show="headings",
            style="Glass.Treeview"
        )
        self.student_courses_tree.heading("course_code", text="Course Code")
        self.student_courses_tree.heading("course_name", text="Course Name")
        self.student_courses_tree.heading("description", text="Description")

        self.student_courses_tree.column("course_code", width=120, anchor="w")
        self.student_courses_tree.column("course_name", width=220, anchor="w")
        self.student_courses_tree.column("description", width=350, anchor="w")

        self.student_courses_tree.pack(side="left", expand=True, fill="both")

        scrollbar = ttk.Scrollbar(courses_frame, orient="vertical", command=self.student_courses_tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.student_courses_tree.configure(yscrollcommand=scrollbar.set)

        # Enroll in Courses tab
        enroll_tab = ttk.Frame(notebook, style="Glass.TFrame", padding=10)
        notebook.add(enroll_tab, text="Enroll in Courses")
        self.build_student_enroll_tab(enroll_tab)

        # Load data
        self.load_student_courses()
        self.load_student_available_courses()

    def load_student_courses(self):
        for row in self.student_courses_tree.get_children():
            self.student_courses_tree.delete(row)

        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT c.code, c.name, c.description
            FROM enrollments e
            JOIN courses c ON e.course_id = c.id
            WHERE e.student_id = ?
            ORDER BY c.code
        """, (self.current_student["id"],))
        for row in cur.fetchall():
            self.student_courses_tree.insert("", "end", values=row)
        conn.close()

    # ---------- Student self-enroll UI + logic ----------

    def build_student_enroll_tab(self, parent):
        info_lbl = ttk.Label(
            parent,
            text="Select a course and click 'Enroll' to join.",
            style="Glass.TLabel"
        )
        info_lbl.pack(anchor="w", pady=(0, 10))

        table_frame = ttk.Frame(parent, style="Glass.TFrame")
        table_frame.pack(expand=True, fill="both")

        columns = ("id", "code", "name", "description")
        self.student_enroll_tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            style="Glass.Treeview"
        )
        headings = ["ID", "Course Code", "Course Name", "Description"]
        widths = [40, 120, 220, 350]
        for col, head, width in zip(columns, headings, widths):
            self.student_enroll_tree.heading(col, text=head)
            self.student_enroll_tree.column(col, width=width, anchor="w")

        self.student_enroll_tree.pack(side="left", expand=True, fill="both")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.student_enroll_tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.student_enroll_tree.configure(yscrollcommand=scrollbar.set)

        btn_frame = ttk.Frame(parent, style="Glass.TFrame")
        btn_frame.pack(pady=10)

        ttk.Button(
            btn_frame,
            text="Enroll Selected Course",
            style="Glass.TButton",
            command=self.student_enroll_selected_course
        ).grid(row=0, column=0, padx=5)

        ttk.Button(
            btn_frame,
            text="Refresh",
            style="Glass.TButton",
            command=self.load_student_available_courses
        ).grid(row=0, column=1, padx=5)

    def load_student_available_courses(self):
        """Courses where the student is NOT yet enrolled."""
        if not hasattr(self, "student_enroll_tree"):
            return

        for row in self.student_enroll_tree.get_children():
            self.student_enroll_tree.delete(row)

        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT id, code, name, description
            FROM courses
            WHERE id NOT IN (
                SELECT course_id FROM enrollments WHERE student_id = ?
            )
            ORDER BY code
        """, (self.current_student["id"],))
        for row in cur.fetchall():
            self.student_enroll_tree.insert("", "end", values=row)
        conn.close()

    def student_enroll_selected_course(self):
        selected = self.student_enroll_tree.selection()
        if not selected:
            messagebox.showwarning("Select Course", "Please select a course to enroll.")
            return

        course_id = self.student_enroll_tree.item(selected[0], "values")[0]

        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute(
                "INSERT INTO enrollments(student_id, course_id) VALUES (?, ?)",
                (self.current_student["id"], course_id)
            )
            conn.commit()
            messagebox.showinfo("Success", "You have been enrolled in this course.")
            self.load_student_courses()
            self.load_student_available_courses()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "You are already enrolled in this course.")
        finally:
            conn.close()

    # ---------------------- COURSES TAB (ADMIN) ---------------------- #

    def build_courses_tab(self):
        form_frame = ttk.Frame(self.courses_frame, style="Glass.TFrame")
        form_frame.pack(side="top", fill="x")

        ttk.Label(form_frame, text="Course Code", style="Glass.TLabel").grid(row=0, column=0, sticky="w", pady=5)
        ttk.Label(form_frame, text="Course Name", style="Glass.TLabel").grid(row=0, column=2, sticky="w", pady=5)
        ttk.Label(form_frame, text="Description", style="Glass.TLabel").grid(row=1, column=0, sticky="w", pady=5)

        self.course_code_entry = ttk.Entry(form_frame, width=20)
        self.course_name_entry = ttk.Entry(form_frame, width=30)
        self.course_desc_entry = ttk.Entry(form_frame, width=50)

        self.course_code_entry.grid(row=0, column=1, pady=5, padx=5)
        self.course_name_entry.grid(row=0, column=3, pady=5, padx=5)
        self.course_desc_entry.grid(row=1, column=1, columnspan=3, pady=5, padx=5, sticky="we")

        btn_frame = ttk.Frame(form_frame, style="Glass.TFrame")
        btn_frame.grid(row=2, column=0, columnspan=4, pady=10)

        ttk.Button(btn_frame, text="Add Course", style="Glass.TButton",
                   command=self.add_course).grid(row=0, column=0, padx=5)
        ttk.Button(btn_frame, text="Update Selected", style="Glass.TButton",
                   command=self.update_course).grid(row=0, column=1, padx=5)
        ttk.Button(btn_frame, text="Delete Selected", style="Glass.TButton",
                   command=self.delete_course).grid(row=0, column=2, padx=5)
        ttk.Button(btn_frame, text="Clear Fields", style="Glass.TButton",
                   command=self.clear_course_fields).grid(row=0, column=3, padx=5)

        table_frame = ttk.Frame(self.courses_frame, style="Glass.TFrame")
        table_frame.pack(expand=True, fill="both", pady=10)

        columns = ("id", "code", "name", "description")
        self.courses_tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            style="Glass.Treeview"
        )
        for col, width in zip(columns, (50, 100, 200, 300)):
            self.courses_tree.heading(col, text=col.title())
            self.courses_tree.column(col, width=width, anchor="w")

        self.courses_tree.pack(side="left", expand=True, fill="both")
        self.courses_tree.bind("<<TreeviewSelect>>", self.on_course_select)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.courses_tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.courses_tree.configure(yscrollcommand=scrollbar.set)

        self.load_courses()

    def add_course(self):
        code = self.course_code_entry.get().strip()
        name = self.course_name_entry.get().strip()
        desc = self.course_desc_entry.get().strip()

        if not code or not name:
            messagebox.showwarning("Input Error", "Course code and name are required.")
            return

        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute(
                "INSERT INTO courses(code, name, description) VALUES (?, ?, ?)",
                (code, name, desc)
            )
            conn.commit()
            messagebox.showinfo("Success", "Course added.")
            self.load_courses()
            self.clear_course_fields()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Course code already exists.")
        finally:
            conn.close()

    def load_courses(self):
        for row in self.courses_tree.get_children():
            self.courses_tree.delete(row)

        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT id, code, name, description FROM courses ORDER BY code")
        for row in cur.fetchall():
            self.courses_tree.insert("", "end", values=row)
        conn.close()

    def on_course_select(self, event):
        selected = self.courses_tree.selection()
        if not selected:
            return
        values = self.courses_tree.item(selected[0], "values")
        self.course_code_entry.delete(0, tk.END)
        self.course_code_entry.insert(0, values[1])
        self.course_name_entry.delete(0, tk.END)
        self.course_name_entry.insert(0, values[2])
        self.course_desc_entry.delete(0, tk.END)
        self.course_desc_entry.insert(0, values[3])

    def update_course(self):
        selected = self.courses_tree.selection()
        if not selected:
            messagebox.showwarning("Select Course", "Please select a course to update.")
            return

        course_id = self.courses_tree.item(selected[0], "values")[0]
        code = self.course_code_entry.get().strip()
        name = self.course_name_entry.get().strip()
        desc = self.course_desc_entry.get().strip()

        if not code or not name:
            messagebox.showwarning("Input Error", "Course code and name are required.")
            return

        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute(
                "UPDATE courses SET code=?, name=?, description=? WHERE id=?",
                (code, name, desc, course_id)
            )
            conn.commit()
            messagebox.showinfo("Updated", "Course updated successfully.")
            self.load_courses()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Course code already exists.")
        finally:
            conn.close()

    def delete_course(self):
        selected = self.courses_tree.selection()
        if not selected:
            messagebox.showwarning("Select Course", "Please select a course to delete.")
            return

        if not messagebox.askyesno("Confirm", "Are you sure you want to delete this course?"):
            return

        course_id = self.courses_tree.item(selected[0], "values")[0]
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM courses WHERE id=?", (course_id,))
        conn.commit()
        conn.close()
        messagebox.showinfo("Deleted", "Course deleted.")
        self.load_courses()
        self.clear_course_fields()

    def clear_course_fields(self):
        self.course_code_entry.delete(0, tk.END)
        self.course_name_entry.delete(0, tk.END)
        self.course_desc_entry.delete(0, tk.END)

    # ---------------------- STUDENTS TAB (ADMIN) ---------------------- #

    def build_students_tab(self):
        form_frame = ttk.Frame(self.students_frame, style="Glass.TFrame")
        form_frame.pack(side="top", fill="x")

        ttk.Label(form_frame, text="Roll No", style="Glass.TLabel").grid(row=0, column=0, sticky="w", pady=5)
        ttk.Label(form_frame, text="Name", style="Glass.TLabel").grid(row=0, column=2, sticky="w", pady=5)
        ttk.Label(form_frame, text="Email", style="Glass.TLabel").grid(row=1, column=0, sticky="w", pady=5)
        ttk.Label(form_frame, text="Password", style="Glass.TLabel").grid(row=1, column=2, sticky="w", pady=5)

        self.student_roll_entry = ttk.Entry(form_frame, width=20)
        self.student_name_entry = ttk.Entry(form_frame, width=30)
        self.student_email_entry = ttk.Entry(form_frame, width=30)
        self.student_pass_entry = ttk.Entry(form_frame, width=20, show="*")

        self.student_roll_entry.grid(row=0, column=1, pady=5, padx=5)
        self.student_name_entry.grid(row=0, column=3, pady=5, padx=5)
        self.student_email_entry.grid(row=1, column=1, pady=5, padx=5)
        self.student_pass_entry.grid(row=1, column=3, pady=5, padx=5)

        hint_lbl = ttk.Label(
            form_frame,
            text="Note: Password is required when adding a student.\nLeave blank while updating to keep old password.",
            style="Glass.TLabel"
        )
        hint_lbl.grid(row=2, column=0, columnspan=4, sticky="w", pady=5)

        btn_frame = ttk.Frame(form_frame, style="Glass.TFrame")
        btn_frame.grid(row=3, column=0, columnspan=4, pady=10)

        ttk.Button(btn_frame, text="Add Student", style="Glass.TButton",
                   command=self.add_student).grid(row=0, column=0, padx=5)
        ttk.Button(btn_frame, text="Update Selected", style="Glass.TButton",
                   command=self.update_student).grid(row=0, column=1, padx=5)
        ttk.Button(btn_frame, text="Delete Selected", style="Glass.TButton",
                   command=self.delete_student).grid(row=0, column=2, padx=5)
        ttk.Button(btn_frame, text="Clear Fields", style="Glass.TButton",
                   command=self.clear_student_fields).grid(row=0, column=3, padx=5)

        table_frame = ttk.Frame(self.students_frame, style="Glass.TFrame")
        table_frame.pack(expand=True, fill="both", pady=10)

        columns = ("id", "roll_no", "name", "email")
        self.students_tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            style="Glass.Treeview"
        )
        for col, width in zip(columns, (50, 100, 200, 250)):
            self.students_tree.heading(col, text=col.title())
            self.students_tree.column(col, width=width, anchor="w")

        self.students_tree.pack(side="left", expand=True, fill="both")
        self.students_tree.bind("<<TreeviewSelect>>", self.on_student_select)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.students_tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.students_tree.configure(yscrollcommand=scrollbar.set)

        self.load_students()

    def add_student(self):
        roll = self.student_roll_entry.get().strip()
        name = self.student_name_entry.get().strip()
        email = self.student_email_entry.get().strip()
        pw = self.student_pass_entry.get().strip()

        if not roll or not name:
            messagebox.showwarning("Input Error", "Roll number and name are required.")
            return
        if not pw:
            messagebox.showwarning("Input Error", "Password is required for new student.")
            return

        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute(
                "INSERT INTO students(roll_no, name, email, password_hash) VALUES (?, ?, ?, ?)",
                (roll, name, email, hash_password(pw))
            )
            conn.commit()
            messagebox.showinfo("Success", "Student added.")
            self.load_students()
            self.clear_student_fields()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Roll number already exists.")
        finally:
            conn.close()

    def load_students(self):
        for row in self.students_tree.get_children():
            self.students_tree.delete(row)

        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT id, roll_no, name, email FROM students ORDER BY roll_no")
        for row in cur.fetchall():
            self.students_tree.insert("", "end", values=row)
        conn.close()

    def on_student_select(self, event):
        selected = self.students_tree.selection()
        if not selected:
            return
        values = self.students_tree.item(selected[0], "values")
        self.student_roll_entry.delete(0, tk.END)
        self.student_roll_entry.insert(0, values[1])
        self.student_name_entry.delete(0, tk.END)
        self.student_name_entry.insert(0, values[2])
        self.student_email_entry.delete(0, tk.END)
        self.student_email_entry.insert(0, values[3])
        self.student_pass_entry.delete(0, tk.END)  # never show password

    def update_student(self):
        selected = self.students_tree.selection()
        if not selected:
            messagebox.showwarning("Select Student", "Please select a student to update.")
            return

        student_id = self.students_tree.item(selected[0], "values")[0]
        roll = self.student_roll_entry.get().strip()
        name = self.student_name_entry.get().strip()
        email = self.student_email_entry.get().strip()
        pw = self.student_pass_entry.get().strip()

        if not roll or not name:
            messagebox.showwarning("Input Error", "Roll number and name are required.")
            return

        conn = get_connection()
        cur = conn.cursor()
        try:
            if pw:
                cur.execute(
                    "UPDATE students SET roll_no=?, name=?, email=?, password_hash=? WHERE id=?",
                    (roll, name, email, hash_password(pw), student_id)
                )
            else:
                cur.execute(
                    "UPDATE students SET roll_no=?, name=?, email=? WHERE id=?",
                    (roll, name, email, student_id)
                )
            conn.commit()
            messagebox.showinfo("Updated", "Student updated successfully.")
            self.load_students()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Roll number already exists.")
        finally:
            conn.close()

    def delete_student(self):
        selected = self.students_tree.selection()
        if not selected:
            messagebox.showwarning("Select Student", "Please select a student to delete.")
            return

        if not messagebox.askyesno("Confirm", "Are you sure you want to delete this student?"):
            return

        student_id = self.students_tree.item(selected[0], "values")[0]
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM students WHERE id=?", (student_id,))
        conn.commit()
        conn.close()
        messagebox.showinfo("Deleted", "Student deleted.")
        self.load_students()
        self.clear_student_fields()

    def clear_student_fields(self):
        self.student_roll_entry.delete(0, tk.END)
        self.student_name_entry.delete(0, tk.END)
        self.student_email_entry.delete(0, tk.END)
        self.student_pass_entry.delete(0, tk.END)

    # ---------------------- ENROLLMENTS TAB (ADMIN) ---------------------- #

    def build_enrollments_tab(self):
        top_frame = ttk.Frame(self.enroll_frame, style="Glass.TFrame")
        top_frame.pack(side="top", fill="x")

        ttk.Label(top_frame, text="Student", style="Glass.TLabel").grid(row=0, column=0, pady=5, sticky="w")
        ttk.Label(top_frame, text="Course", style="Glass.TLabel").grid(row=0, column=2, pady=5, sticky="w")

        self.student_combo = ttk.Combobox(top_frame, state="readonly", width=30)
        self.course_combo = ttk.Combobox(top_frame, state="readonly", width=30)

        self.student_combo.grid(row=0, column=1, padx=5, pady=5)
        self.course_combo.grid(row=0, column=3, padx=5, pady=5)

        btn_frame = ttk.Frame(top_frame, style="Glass.TFrame")
        btn_frame.grid(row=1, column=0, columnspan=4, pady=10)

        ttk.Button(btn_frame, text="Enroll", style="Glass.TButton",
                   command=self.enroll_student).grid(row=0, column=0, padx=5)
        ttk.Button(btn_frame, text="Remove Enrollment", style="Glass.TButton",
                   command=self.remove_enrollment).grid(row=0, column=1, padx=5)
        ttk.Button(btn_frame, text="Refresh Lists", style="Glass.TButton",
                   command=self.refresh_enrollment_lists).grid(row=0, column=2, padx=5)

        table_frame = ttk.Frame(self.enroll_frame, style="Glass.TFrame")
        table_frame.pack(expand=True, fill="both", pady=10)

        columns = ("id", "roll_no", "student_name", "course_code", "course_name")
        self.enroll_tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            style="Glass.Treeview"
        )
        headings = ["ID", "Roll No", "Student Name", "Course Code", "Course Name"]
        widths = [50, 100, 180, 100, 220]
        for col, head, width in zip(columns, headings, widths):
            self.enroll_tree.heading(col, text=head)
            self.enroll_tree.column(col, width=width, anchor="w")

        self.enroll_tree.pack(side="left", expand=True, fill="both")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.enroll_tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.enroll_tree.configure(yscrollcommand=scrollbar.set)

        self.refresh_enrollment_lists()
        self.load_enrollments()

    def refresh_enrollment_lists(self):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("SELECT id, roll_no, name FROM students ORDER BY roll_no")
        students = cur.fetchall()
        self.student_combo_ids = {f"{r} - {n}": i for i, r, n in students}
        self.student_combo["values"] = list(self.student_combo_ids.keys())

        cur.execute("SELECT id, code, name FROM courses ORDER BY code")
        courses = cur.fetchall()
        self.course_combo_ids = {f"{c} - {n}": i for i, c, n in courses}
        self.course_combo["values"] = list(self.course_combo_ids.keys())

        conn.close()
        self.load_enrollments()

    def enroll_student(self):
        student_key = self.student_combo.get()
        course_key = self.course_combo.get()

        if not student_key or not course_key:
            messagebox.showwarning("Select Both", "Please select a student and a course.")
            return

        student_id = self.student_combo_ids.get(student_key)
        course_id = self.course_combo_ids.get(course_key)

        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute(
                "INSERT INTO enrollments(student_id, course_id) VALUES (?, ?)",
                (student_id, course_id)
            )
            conn.commit()
            messagebox.showinfo("Success", "Student enrolled in course.")
            self.load_enrollments()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "This student is already enrolled in that course.")
        finally:
            conn.close()

    def load_enrollments(self):
        for row in self.enroll_tree.get_children():
            self.enroll_tree.delete(row)

        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT e.id, s.roll_no, s.name, c.code, c.name
            FROM enrollments e
            JOIN students s ON e.student_id = s.id
            JOIN courses c ON e.course_id = c.id
            ORDER BY s.roll_no, c.code
        """)
        for row in cur.fetchall():
            self.enroll_tree.insert("", "end", values=row)
        conn.close()

    def remove_enrollment(self):
        selected = self.enroll_tree.selection()
        if not selected:
            messagebox.showwarning("Select Enrollment", "Please select an enrollment to remove.")
            return

        if not messagebox.askyesno("Confirm", "Remove selected enrollment?"):
            return

        enrollment_id = self.enroll_tree.item(selected[0], "values")[0]
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM enrollments WHERE id=?", (enrollment_id,))
        conn.commit()
        conn.close()
        messagebox.showinfo("Deleted", "Enrollment removed.")
        self.load_enrollments()


# ---------------------- MAIN ENTRY POINT ---------------------- #

if __name__ == "__main__":
    init_db()
    app = CMSApp()
    app.mainloop()