"""Student dashboard – profile, courses, grades, attendance, announcements."""
import tkinter as tk
from tkinter import ttk, messagebox
from config import Colors as C, Fonts as F
import database as db


class StudentDashboard(ttk.Frame):
    def __init__(self, parent, app, **kw):
        super().__init__(parent, style="Card.TFrame", padding=5, **kw)
        self.app = app
        self.stu = app.current_student
        self._build()

    def _build(self):
        top = ttk.Frame(self, style="Card.TFrame")
        top.pack(fill="x", pady=(0, 5))
        ttk.Label(top, text=f"👤 {self.stu['name']} ({self.stu['roll_no']})",
                  style="Cyan.TLabel", font=F.HEADING).pack(side="left")
        ttk.Button(top, text="⏻ Logout", style="Danger.TButton",
                   command=self.app.logout).pack(side="right")

        nb = ttk.Notebook(self)
        nb.pack(expand=True, fill="both")

        tabs = [("My Profile", self._tab_profile), ("My Courses", self._tab_courses),
                ("My Grades", self._tab_grades), ("Attendance", self._tab_attendance),
                ("Enroll", self._tab_enroll), ("Announcements", self._tab_announce)]
        for name, builder in tabs:
            f = ttk.Frame(nb, style="Card.TFrame", padding=10)
            nb.add(f, text=name)
            builder(f)

    # ═══ PROFILE ═════════════════════════════════════════════
    def _tab_profile(self, parent):
        ttk.Label(parent, text="Your Profile", style="Heading.TLabel").pack(anchor="w", pady=(0, 15))

        form = ttk.Frame(parent, style="Card.TFrame")
        form.pack(fill="x")
        self.p_entries = {}

        for i, (label, key, val) in enumerate([
            ("Roll No (read-only)", "roll", self.stu["roll_no"]),
            ("Name", "name", self.stu["name"]),
            ("Email", "email", self.stu["email"] or ""),
            ("Phone", "phone", self.stu.get("phone") or ""),
        ]):
            ttk.Label(form, text=label, style="Cyan.TLabel").grid(row=i, column=0, sticky="w", pady=5, padx=(0, 10))
            e = ttk.Entry(form, width=35, style="Card.TEntry")
            e.grid(row=i, column=1, pady=5, sticky="we")
            e.insert(0, val)
            if key == "roll": e.configure(state="readonly")
            self.p_entries[key] = e

        ttk.Button(form, text="Update Profile", style="Accent.TButton",
                   command=self._update_profile).grid(row=4, column=1, sticky="w", pady=15)

        # Change password section
        sep = ttk.Frame(parent, style="Card.TFrame")
        sep.pack(fill="x", pady=(20, 0))
        ttk.Label(sep, text="Change Password", style="Heading.TLabel").pack(anchor="w", pady=(0, 10))

        pw_form = ttk.Frame(parent, style="Card.TFrame")
        pw_form.pack(fill="x")
        self.pw_entries = {}
        for i, label in enumerate(["Current Password", "New Password", "Confirm New"]):
            ttk.Label(pw_form, text=label, style="Cyan.TLabel").grid(row=i, column=0, sticky="w", pady=5, padx=(0,10))
            e = ttk.Entry(pw_form, width=30, style="Card.TEntry", show="●")
            e.grid(row=i, column=1, pady=5)
            self.pw_entries[label] = e

        ttk.Button(pw_form, text="Change Password", style="Purple.TButton",
                   command=self._change_password).grid(row=3, column=1, sticky="w", pady=10)

    def _update_profile(self):
        name = self.p_entries["name"].get().strip()
        email = self.p_entries["email"].get().strip()
        phone = self.p_entries["phone"].get().strip()
        if not name: messagebox.showwarning("Error", "Name is required."); return
        db.update_student_profile(self.stu["id"], name, email, phone)
        self.stu["name"], self.stu["email"], self.stu["phone"] = name, email, phone
        db.log_action(self.stu["name"], "UPDATE_PROFILE", "Profile updated")
        messagebox.showinfo("Updated", "Profile updated!")

    def _change_password(self):
        old = self.pw_entries["Current Password"].get()
        new = self.pw_entries["New Password"].get()
        confirm = self.pw_entries["Confirm New"].get()
        if not old or not new: messagebox.showwarning("Error", "Fill all fields."); return
        if new != confirm: messagebox.showwarning("Error", "New passwords don't match."); return
        if len(new) < 6: messagebox.showwarning("Error", "Min 6 characters."); return
        ok, msg = db.change_student_password(self.stu["id"], old, new)
        if ok:
            db.log_action(self.stu["name"], "CHANGE_PASSWORD", "Password changed")
            messagebox.showinfo("Success", msg)
            for e in self.pw_entries.values(): e.delete(0, tk.END)
        else:
            messagebox.showerror("Error", msg)

    # ═══ MY COURSES ══════════════════════════════════════════
    def _tab_courses(self, parent):
        tf = ttk.Frame(parent, style="Card.TFrame")
        tf.pack(expand=True, fill="both")
        cols = ("code", "name", "description", "credits")
        self.mc_tree = ttk.Treeview(tf, columns=cols, show="headings", style="Card.Treeview")
        for c, h, w in zip(cols, ["Code","Name","Description","Credits"], (100, 200, 300, 70)):
            self.mc_tree.heading(c, text=h); self.mc_tree.column(c, width=w, anchor="w")
        self.mc_tree.pack(side="left", expand=True, fill="both")
        ttk.Scrollbar(tf, orient="vertical", command=self.mc_tree.yview).pack(side="right", fill="y")
        self._load_my_courses()

    def _load_my_courses(self):
        for r in self.mc_tree.get_children(): self.mc_tree.delete(r)
        for r in db.get_student_courses(self.stu["id"]): self.mc_tree.insert("", "end", values=r)

    # ═══ MY GRADES ═══════════════════════════════════════════
    def _tab_grades(self, parent):
        tf = ttk.Frame(parent, style="Card.TFrame")
        tf.pack(expand=True, fill="both")
        cols = ("course_code","course","assignment","score","max","date")
        self.mg_tree = ttk.Treeview(tf, columns=cols, show="headings", style="Card.Treeview")
        for c, h, w in zip(cols, ["Course","Name","Assignment","Score","Max","Date"],
                           (80, 150, 180, 70, 60, 90)):
            self.mg_tree.heading(c, text=h); self.mg_tree.column(c, width=w, anchor="w")
        self.mg_tree.pack(side="left", expand=True, fill="both")
        ttk.Scrollbar(tf, orient="vertical", command=self.mg_tree.yview).pack(side="right", fill="y")
        self._load_grades()

    def _load_grades(self):
        for r in self.mg_tree.get_children(): self.mg_tree.delete(r)
        for r in db.get_student_grades(self.stu["id"]): self.mg_tree.insert("", "end", values=r)

    # ═══ ATTENDANCE ══════════════════════════════════════════
    def _tab_attendance(self, parent):
        tf = ttk.Frame(parent, style="Card.TFrame")
        tf.pack(expand=True, fill="both")
        cols = ("course_code","course","date","status")
        self.ma_tree = ttk.Treeview(tf, columns=cols, show="headings", style="Card.Treeview")
        for c, h, w in zip(cols, ["Course","Name","Date","Status"], (80, 180, 110, 80)):
            self.ma_tree.heading(c, text=h); self.ma_tree.column(c, width=w, anchor="w")
        self.ma_tree.pack(side="left", expand=True, fill="both")
        ttk.Scrollbar(tf, orient="vertical", command=self.ma_tree.yview).pack(side="right", fill="y")
        self._load_attendance()

    def _load_attendance(self):
        for r in self.ma_tree.get_children(): self.ma_tree.delete(r)
        for r in db.get_student_attendance(self.stu["id"]): self.ma_tree.insert("", "end", values=r)

    # ═══ ENROLL IN COURSES ═══════════════════════════════════
    def _tab_enroll(self, parent):
        ttk.Label(parent, text="Select a course and click Enroll.", style="Card.TLabel").pack(
            anchor="w", pady=(0, 8))

        tf = ttk.Frame(parent, style="Card.TFrame")
        tf.pack(expand=True, fill="both")
        cols = ("id","code","name","description")
        self.en_tree = ttk.Treeview(tf, columns=cols, show="headings", style="Card.Treeview")
        for c, h, w in zip(cols, ["ID","Code","Name","Description"], (40, 100, 200, 320)):
            self.en_tree.heading(c, text=h); self.en_tree.column(c, width=w, anchor="w")
        self.en_tree.pack(side="left", expand=True, fill="both")
        ttk.Scrollbar(tf, orient="vertical", command=self.en_tree.yview).pack(side="right", fill="y")

        bf = ttk.Frame(parent, style="Card.TFrame")
        bf.pack(pady=8)
        ttk.Button(bf, text="Enroll", style="Accent.TButton",
                   command=self._do_enroll).pack(side="left", padx=5)
        ttk.Button(bf, text="Refresh", style="Card.TButton",
                   command=self._load_available).pack(side="left", padx=5)
        self._load_available()

    def _load_available(self):
        for r in self.en_tree.get_children(): self.en_tree.delete(r)
        for r in db.get_available_courses(self.stu["id"]): self.en_tree.insert("", "end", values=r)

    def _do_enroll(self):
        sel = self.en_tree.selection()
        if not sel: messagebox.showwarning("Select", "Select a course."); return
        cid = self.en_tree.item(sel[0], "values")[0]
        try:
            db.student_self_enroll(self.stu["id"], cid)
            db.log_action(self.stu["name"], "SELF_ENROLL", f"Enrolled in course {cid}")
            messagebox.showinfo("Success", "Enrolled!")
            self._load_available()
            self._load_my_courses()
        except Exception as ex: messagebox.showerror("Error", str(ex))

    # ═══ ANNOUNCEMENTS ═══════════════════════════════════════
    def _tab_announce(self, parent):
        tf = ttk.Frame(parent, style="Card.TFrame")
        tf.pack(expand=True, fill="both")
        cols = ("id","title","message","by","date","target")
        self.sa_tree = ttk.Treeview(tf, columns=cols, show="headings", style="Card.Treeview")
        for c, h, w in zip(cols, ["ID","Title","Message","By","Date","Target"],
                           (35, 150, 280, 80, 120, 70)):
            self.sa_tree.heading(c, text=h); self.sa_tree.column(c, width=w, anchor="w")
        self.sa_tree.pack(side="left", expand=True, fill="both")
        ttk.Scrollbar(tf, orient="vertical", command=self.sa_tree.yview).pack(side="right", fill="y")

        ttk.Button(parent, text="Refresh", style="Card.TButton",
                   command=self._load_announces).pack(pady=8)
        self._load_announces()

    def _load_announces(self):
        for r in self.sa_tree.get_children(): self.sa_tree.delete(r)
        for r in db.get_student_announcements(self.stu["id"]): self.sa_tree.insert("", "end", values=r)
