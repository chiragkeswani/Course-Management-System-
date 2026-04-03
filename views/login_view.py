"""Login and Admin Registration view."""
import tkinter as tk
from tkinter import ttk, messagebox
from config import Colors as C, Fonts as F
from database import authenticate_admin, authenticate_student, register_admin
from views.components import PasswordStrengthBar


class LoginView(ttk.Frame):
    def __init__(self, parent, app, **kw):
        super().__init__(parent, style="Card.TFrame", padding=25, **kw)
        self.app = app
        self.role_var = tk.StringVar(value="admin")
        self._build()

    def _build(self):
        # Accent bar
        accent = tk.Canvas(self, width=80, height=4, bg=C.BG_CARD, highlightthickness=0)
        accent.create_rectangle(0, 0, 80, 4, fill=C.CYAN, outline="")
        accent.pack(pady=(0, 12))

        ttk.Label(self, text="Course Management", style="Title.TLabel").pack()
        ttk.Label(self, text="System", style="Title.TLabel").pack()
        ttk.Label(self, text="Sign in to your account", style="Subtitle.TLabel").pack(pady=(5, 18))

        # Role toggle
        rf = ttk.Frame(self, style="Card.TFrame")
        rf.pack(fill="x", pady=(0, 12))
        ttk.Label(rf, text="Login as:", style="Card.TLabel").pack(side="left")
        ttk.Radiobutton(rf, text="Admin", variable=self.role_var, value="admin",
                        style="Card.TRadiobutton").pack(side="left", padx=(15, 5))
        ttk.Radiobutton(rf, text="Student", variable=self.role_var, value="student",
                        style="Card.TRadiobutton").pack(side="left", padx=5)

        # Form
        form = ttk.Frame(self, style="Card.TFrame")
        form.pack(fill="x", pady=5)

        self.user_label = ttk.Label(form, text="Username", style="Cyan.TLabel")
        self.user_label.pack(anchor="w", pady=(0, 3))
        self.user_entry = ttk.Entry(form, style="Card.TEntry", font=F.BODY)
        self.user_entry.pack(fill="x", pady=(0, 10), ipady=4)

        ttk.Label(form, text="Password", style="Cyan.TLabel").pack(anchor="w", pady=(0, 3))
        self.pass_entry = ttk.Entry(form, style="Card.TEntry", show="●", font=F.BODY)
        self.pass_entry.pack(fill="x", pady=(0, 5), ipady=4)

        self.strength = PasswordStrengthBar(form)
        self.strength.pack(fill="x", pady=(0, 8))
        self.pass_entry.bind("<KeyRelease>", lambda e: self.strength.update_strength(self.pass_entry.get()))

        # Role change listener
        def on_role(*a):
            self.user_label.config(text="Username" if self.role_var.get() == "admin" else "Roll Number")
        self.role_var.trace_add("write", on_role)

        # Buttons
        bf = ttk.Frame(self, style="Card.TFrame")
        bf.pack(fill="x", pady=(8, 5))
        ttk.Button(bf, text="Sign In", style="Accent.TButton", command=self._login).pack(fill="x", pady=(0, 8), ipady=2)
        ttk.Button(bf, text="Register Admin", style="Card.TButton", command=self._register).pack(fill="x", ipady=2)

        ttk.Label(self, text="Default: admin / admin123", style="Muted.TLabel").pack(pady=(12, 0))

        self.pass_entry.bind("<Return>", lambda e: self._login())
        self.user_entry.focus_set()

    def _login(self):
        role = self.role_var.get()
        u, p = self.user_entry.get().strip(), self.pass_entry.get().strip()
        if not u or not p:
            messagebox.showwarning("Input Error", "Please fill both fields."); return
        if role == "admin":
            if authenticate_admin(u, p):
                messagebox.showinfo("Welcome", f"Welcome back, {u}!")
                self.app.login_success("admin", user=u)
            else:
                messagebox.showerror("Login Failed", "Invalid admin credentials.")
        else:
            ok, student = authenticate_student(u, p)
            if ok:
                messagebox.showinfo("Welcome", f"Welcome, {student['name']}!")
                self.app.login_success("student", student=student)
            else:
                messagebox.showerror("Login Failed", "Invalid roll number or password.")

    def _register(self):
        if self.role_var.get() != "admin":
            messagebox.showinfo("Info", "Only admins can register here.\nStudents are added by admin."); return
        u, p = self.user_entry.get().strip(), self.pass_entry.get().strip()
        if not u or not p:
            messagebox.showwarning("Input Error", "Enter username and password."); return
        if len(p) < 6:
            messagebox.showwarning("Weak Password", "Password must be at least 6 characters."); return
        if register_admin(u, p):
            messagebox.showinfo("Success", "Admin registered! You can now sign in.")
        else:
            messagebox.showerror("Error", "Username already exists.")
