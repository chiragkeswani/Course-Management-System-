"""Admin dashboard – all management tabs."""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import datetime, os
from config import Colors as C, Fonts as F, EXPORT_DIR
import database as db
from views.components import SearchBar, StatCard


class AdminDashboard(ttk.Frame):
    def __init__(self, parent, app, **kw):
        super().__init__(parent, style="Card.TFrame", padding=5, **kw)
        self.app = app
        self._build()

    def _build(self):
        top = ttk.Frame(self, style="Card.TFrame")
        top.pack(fill="x", pady=(0, 5))
        ttk.Label(top, text=f"⚡ Admin: {self.app.current_user}", style="Cyan.TLabel",
                  font=F.HEADING).pack(side="left")
        ttk.Button(top, text="⏻ Logout", style="Danger.TButton",
                   command=self.app.logout).pack(side="right")

        nb = ttk.Notebook(self)
        nb.pack(expand=True, fill="both")

        tabs = [
            ("Dashboard", self._tab_dashboard), ("Courses", self._tab_courses),
            ("Students", self._tab_students), ("Enrollments", self._tab_enrollments),
            ("Grades", self._tab_grades), ("Attendance", self._tab_attendance),
            ("Announcements", self._tab_announce), ("Audit Log", self._tab_audit),
        ]
        for name, builder in tabs:
            f = ttk.Frame(nb, style="Card.TFrame", padding=10)
            nb.add(f, text=name)
            builder(f)

    # ═══ DASHBOARD ═══════════════════════════════════════════
    def _tab_dashboard(self, parent):
        stats = db.get_dashboard_stats()
        cards_frame = ttk.Frame(parent, style="Card.TFrame")
        cards_frame.pack(fill="x", pady=(0, 15))

        data = [
            ("Total Students", stats["students"], C.CYAN),
            ("Total Courses", stats["courses"], C.PURPLE),
            ("Enrollments", stats["enrollments"], C.TEAL),
            ("Avg Grade %", stats["avg_grade"], C.SUCCESS),
        ]
        for i, (title, val, color) in enumerate(data):
            sc = StatCard(cards_frame, title=title, value=str(val), color=color, width=210, height=100)
            sc.grid(row=0, column=i, padx=8, pady=5)
        cards_frame.columnconfigure(list(range(4)), weight=1)

        # Chart area
        chart_frame = ttk.Frame(parent, style="Card.TFrame")
        chart_frame.pack(expand=True, fill="both", pady=5)
        try:
            import matplotlib
            matplotlib.use("TkAgg")
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
            from matplotlib.figure import Figure

            dist = db.get_enrollment_distribution()
            fig = Figure(figsize=(8, 3.5), dpi=90, facecolor=C.BG_DARK)
            ax = fig.add_subplot(111)
            ax.set_facecolor(C.BG_DARK)

            if dist:
                codes = [d[0] for d in dist]
                counts = [d[1] for d in dist]
                bars = ax.bar(codes, counts, color=C.CYAN, edgecolor=C.CYAN_DARK, width=0.6)
                for bar, c in zip(bars, counts):
                    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.2,
                            str(c), ha="center", va="bottom", color=C.TEXT_PRIMARY, fontsize=9)
            else:
                ax.text(0.5, 0.5, "No enrollment data yet", transform=ax.transAxes,
                        ha="center", va="center", color=C.TEXT_MUTED, fontsize=12)

            ax.set_title("Enrollment Distribution", color=C.CYAN_LIGHT, fontsize=12, pad=10)
            ax.set_ylabel("Students", color=C.TEXT_SECONDARY)
            ax.tick_params(colors=C.TEXT_SECONDARY)
            for spine in ax.spines.values():
                spine.set_color(C.BORDER)
            fig.tight_layout()

            canvas = FigureCanvasTkAgg(fig, chart_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True)
        except ImportError:
            ttk.Label(chart_frame, text="Install matplotlib for charts:\npip install matplotlib",
                      style="Warning.TLabel").pack(expand=True)

    # ═══ COURSES ═════════════════════════════════════════════
    def _tab_courses(self, parent):
        SearchBar(parent, "Search courses...", command=self._search_courses).pack(fill="x", pady=(0, 8))

        form = ttk.Frame(parent, style="Card.TFrame")
        form.pack(fill="x")
        labels = ["Code", "Name", "Description", "Credits"]
        self.c_entries = {}
        for i, lb in enumerate(labels):
            ttk.Label(form, text=lb, style="Cyan.TLabel").grid(row=i//2, column=(i%2)*2, sticky="w", pady=3)
            e = ttk.Entry(form, width=25 if lb != "Description" else 45, style="Card.TEntry")
            e.grid(row=i//2, column=(i%2)*2+1, padx=5, pady=3, sticky="we")
            self.c_entries[lb.lower()] = e

        bf = ttk.Frame(form, style="Card.TFrame")
        bf.grid(row=2, column=0, columnspan=4, pady=8)
        for text, cmd, sty in [("Add", self._add_course, "Accent.TButton"),
                                ("Update", self._update_course, "Purple.TButton"),
                                ("Delete", self._delete_course, "Danger.TButton"),
                                ("Clear", self._clear_course, "Card.TButton"),
                                ("Export CSV", self._export_courses, "Success.TButton")]:
            ttk.Button(bf, text=text, style=sty, command=cmd).pack(side="left", padx=4)

        tf = ttk.Frame(parent, style="Card.TFrame")
        tf.pack(expand=True, fill="both", pady=5)
        cols = ("id", "code", "name", "description", "credits")
        self.c_tree = ttk.Treeview(tf, columns=cols, show="headings", style="Card.Treeview")
        for c, w in zip(cols, (40, 90, 180, 280, 60)):
            self.c_tree.heading(c, text=c.title())
            self.c_tree.column(c, width=w, anchor="w")
        self.c_tree.pack(side="left", expand=True, fill="both")
        ttk.Scrollbar(tf, orient="vertical", command=self.c_tree.yview).pack(side="right", fill="y")
        self.c_tree.bind("<<TreeviewSelect>>", self._on_course_select)
        self._load_courses()

    def _load_courses(self, search=""):
        for r in self.c_tree.get_children(): self.c_tree.delete(r)
        for r in db.get_courses(search): self.c_tree.insert("", "end", values=r)

    def _search_courses(self, t): self._load_courses(t)

    def _on_course_select(self, e):
        sel = self.c_tree.selection()
        if not sel: return
        vals = self.c_tree.item(sel[0], "values")
        for key, idx in [("code",1),("name",2),("description",3),("credits",4)]:
            self.c_entries[key].delete(0, tk.END)
            self.c_entries[key].insert(0, vals[idx])

    def _add_course(self):
        code, name = self.c_entries["code"].get().strip(), self.c_entries["name"].get().strip()
        if not code or not name: messagebox.showwarning("Error", "Code and name required."); return
        try:
            cr = int(self.c_entries["credits"].get().strip() or 3)
        except ValueError: cr = 3
        try:
            db.add_course(code, name, self.c_entries["description"].get().strip(), cr)
            db.log_action(self.app.current_user, "ADD_COURSE", f"Course {code} added")
            messagebox.showinfo("Success", "Course added."); self._load_courses(); self._clear_course()
        except Exception as ex: messagebox.showerror("Error", str(ex))

    def _update_course(self):
        sel = self.c_tree.selection()
        if not sel: messagebox.showwarning("Select", "Select a course."); return
        cid = self.c_tree.item(sel[0], "values")[0]
        code, name = self.c_entries["code"].get().strip(), self.c_entries["name"].get().strip()
        if not code or not name: messagebox.showwarning("Error", "Code and name required."); return
        try: cr = int(self.c_entries["credits"].get().strip() or 3)
        except ValueError: cr = 3
        try:
            db.update_course(cid, code, name, self.c_entries["description"].get().strip(), cr, "", "", 60)
            db.log_action(self.app.current_user, "UPDATE_COURSE", f"Course {code} updated")
            messagebox.showinfo("Updated", "Course updated."); self._load_courses()
        except Exception as ex: messagebox.showerror("Error", str(ex))

    def _delete_course(self):
        sel = self.c_tree.selection()
        if not sel: messagebox.showwarning("Select", "Select a course."); return
        if not messagebox.askyesno("Confirm", "Delete this course?"): return
        cid = self.c_tree.item(sel[0], "values")[0]
        db.delete_course(cid)
        db.log_action(self.app.current_user, "DELETE_COURSE", f"Course ID {cid} deleted")
        messagebox.showinfo("Deleted", "Course deleted."); self._load_courses(); self._clear_course()

    def _clear_course(self):
        for e in self.c_entries.values(): e.delete(0, tk.END)

    def _export_courses(self):
        fp = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV","*.csv")])
        if fp: db.export_courses_csv(fp); messagebox.showinfo("Exported", f"Saved to {fp}")

    # ═══ STUDENTS ════════════════════════════════════════════
    def _tab_students(self, parent):
        SearchBar(parent, "Search students...", command=self._search_students).pack(fill="x", pady=(0, 8))

        form = ttk.Frame(parent, style="Card.TFrame")
        form.pack(fill="x")
        labels = ["Roll No", "Name", "Email", "Phone", "Password"]
        self.s_entries = {}
        for i, lb in enumerate(labels):
            r, c = i // 3, (i % 3) * 2
            ttk.Label(form, text=lb, style="Cyan.TLabel").grid(row=r, column=c, sticky="w", pady=3)
            e = ttk.Entry(form, width=20, style="Card.TEntry", show="●" if lb == "Password" else "")
            e.grid(row=r, column=c+1, padx=5, pady=3, sticky="we")
            self.s_entries[lb.lower().replace(" ", "_")] = e

        ttk.Label(form, text="Leave password blank on update to keep old.", style="Muted.TLabel"
                  ).grid(row=2, column=0, columnspan=6, sticky="w", pady=3)

        bf = ttk.Frame(form, style="Card.TFrame")
        bf.grid(row=3, column=0, columnspan=6, pady=8)
        for text, cmd, sty in [("Add", self._add_student, "Accent.TButton"),
                                ("Update", self._update_student, "Purple.TButton"),
                                ("Delete", self._delete_student, "Danger.TButton"),
                                ("Clear", self._clear_student, "Card.TButton"),
                                ("Export CSV", self._export_students, "Success.TButton")]:
            ttk.Button(bf, text=text, style=sty, command=cmd).pack(side="left", padx=4)

        tf = ttk.Frame(parent, style="Card.TFrame")
        tf.pack(expand=True, fill="both", pady=5)
        cols = ("id", "roll_no", "name", "email", "phone")
        self.s_tree = ttk.Treeview(tf, columns=cols, show="headings", style="Card.Treeview")
        for c, w in zip(cols, (40, 90, 170, 200, 110)):
            self.s_tree.heading(c, text=c.replace("_"," ").title())
            self.s_tree.column(c, width=w, anchor="w")
        self.s_tree.pack(side="left", expand=True, fill="both")
        ttk.Scrollbar(tf, orient="vertical", command=self.s_tree.yview).pack(side="right", fill="y")
        self.s_tree.bind("<<TreeviewSelect>>", self._on_student_select)
        self._load_students()

    def _load_students(self, search=""):
        for r in self.s_tree.get_children(): self.s_tree.delete(r)
        for r in db.get_students(search): self.s_tree.insert("", "end", values=r)

    def _search_students(self, t): self._load_students(t)

    def _on_student_select(self, e):
        sel = self.s_tree.selection()
        if not sel: return
        vals = self.s_tree.item(sel[0], "values")
        for key, idx in [("roll_no",1),("name",2),("email",3),("phone",4)]:
            self.s_entries[key].delete(0, tk.END)
            self.s_entries[key].insert(0, vals[idx] if vals[idx] else "")
        self.s_entries["password"].delete(0, tk.END)

    def _add_student(self):
        roll = self.s_entries["roll_no"].get().strip()
        name = self.s_entries["name"].get().strip()
        pw = self.s_entries["password"].get().strip()
        if not roll or not name: messagebox.showwarning("Error", "Roll and name required."); return
        if not pw: messagebox.showwarning("Error", "Password required for new student."); return
        try:
            db.add_student(roll, name, self.s_entries["email"].get().strip(),
                           self.s_entries["phone"].get().strip(), pw)
            db.log_action(self.app.current_user, "ADD_STUDENT", f"Student {roll} added")
            messagebox.showinfo("Success", "Student added."); self._load_students(); self._clear_student()
        except Exception as ex: messagebox.showerror("Error", str(ex))

    def _update_student(self):
        sel = self.s_tree.selection()
        if not sel: messagebox.showwarning("Select", "Select a student."); return
        sid = self.s_tree.item(sel[0], "values")[0]
        roll, name = self.s_entries["roll_no"].get().strip(), self.s_entries["name"].get().strip()
        if not roll or not name: messagebox.showwarning("Error", "Roll and name required."); return
        pw = self.s_entries["password"].get().strip() or None
        try:
            db.update_student(sid, roll, name, self.s_entries["email"].get().strip(),
                              self.s_entries["phone"].get().strip(), pw)
            db.log_action(self.app.current_user, "UPDATE_STUDENT", f"Student {roll} updated")
            messagebox.showinfo("Updated", "Student updated."); self._load_students()
        except Exception as ex: messagebox.showerror("Error", str(ex))

    def _delete_student(self):
        sel = self.s_tree.selection()
        if not sel: messagebox.showwarning("Select", "Select a student."); return
        if not messagebox.askyesno("Confirm", "Delete this student?"): return
        sid = self.s_tree.item(sel[0], "values")[0]
        db.delete_student(sid)
        db.log_action(self.app.current_user, "DELETE_STUDENT", f"Student ID {sid} deleted")
        messagebox.showinfo("Deleted", "Student deleted."); self._load_students(); self._clear_student()

    def _clear_student(self):
        for e in self.s_entries.values(): e.delete(0, tk.END)

    def _export_students(self):
        fp = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV","*.csv")])
        if fp: db.export_students_csv(fp); messagebox.showinfo("Exported", f"Saved to {fp}")

    # ═══ ENROLLMENTS ═════════════════════════════════════════
    def _tab_enrollments(self, parent):
        SearchBar(parent, "Search enrollments...", command=self._search_enroll).pack(fill="x", pady=(0, 8))

        form = ttk.Frame(parent, style="Card.TFrame")
        form.pack(fill="x")
        ttk.Label(form, text="Student", style="Cyan.TLabel").grid(row=0, column=0, pady=5, sticky="w")
        ttk.Label(form, text="Course", style="Cyan.TLabel").grid(row=0, column=2, pady=5, sticky="w")

        self.e_stu_combo = ttk.Combobox(form, state="readonly", width=28, style="Card.TCombobox")
        self.e_crs_combo = ttk.Combobox(form, state="readonly", width=28, style="Card.TCombobox")
        self.e_stu_combo.grid(row=0, column=1, padx=5, pady=5)
        self.e_crs_combo.grid(row=0, column=3, padx=5, pady=5)

        bf = ttk.Frame(form, style="Card.TFrame")
        bf.grid(row=1, column=0, columnspan=4, pady=8)
        for text, cmd, sty in [("Enroll", self._enroll, "Accent.TButton"),
                                ("Remove", self._remove_enroll, "Danger.TButton"),
                                ("Refresh", self._refresh_enroll, "Card.TButton"),
                                ("Export CSV", self._export_enroll, "Success.TButton")]:
            ttk.Button(bf, text=text, style=sty, command=cmd).pack(side="left", padx=4)

        tf = ttk.Frame(parent, style="Card.TFrame")
        tf.pack(expand=True, fill="both", pady=5)
        cols = ("id", "roll_no", "student", "course_code", "course")
        self.e_tree = ttk.Treeview(tf, columns=cols, show="headings", style="Card.Treeview")
        heads = ["ID", "Roll No", "Student", "Course Code", "Course"]
        for c, h, w in zip(cols, heads, (40, 90, 160, 100, 200)):
            self.e_tree.heading(c, text=h); self.e_tree.column(c, width=w, anchor="w")
        self.e_tree.pack(side="left", expand=True, fill="both")
        ttk.Scrollbar(tf, orient="vertical", command=self.e_tree.yview).pack(side="right", fill="y")
        self._refresh_enroll()

    def _refresh_enroll(self):
        studs = db.get_all_students_combo()
        self._stu_map = {f"{r} - {n}": i for i, r, n in studs}
        self.e_stu_combo["values"] = list(self._stu_map.keys())
        courses = db.get_all_courses_combo()
        self._crs_map = {f"{c} - {n}": i for i, c, n in courses}
        self.e_crs_combo["values"] = list(self._crs_map.keys())
        self._load_enroll()

    def _load_enroll(self, search=""):
        for r in self.e_tree.get_children(): self.e_tree.delete(r)
        for r in db.get_enrollments(search): self.e_tree.insert("", "end", values=r)

    def _search_enroll(self, t): self._load_enroll(t)

    def _enroll(self):
        sk, ck = self.e_stu_combo.get(), self.e_crs_combo.get()
        if not sk or not ck: messagebox.showwarning("Select", "Select student and course."); return
        try:
            db.enroll_student(self._stu_map[sk], self._crs_map[ck])
            db.log_action(self.app.current_user, "ENROLL", f"{sk} → {ck}")
            messagebox.showinfo("Success", "Enrolled."); self._load_enroll()
        except Exception as ex: messagebox.showerror("Error", str(ex))

    def _remove_enroll(self):
        sel = self.e_tree.selection()
        if not sel: messagebox.showwarning("Select", "Select enrollment."); return
        if not messagebox.askyesno("Confirm", "Remove enrollment?"): return
        db.remove_enrollment(self.e_tree.item(sel[0], "values")[0])
        db.log_action(self.app.current_user, "REMOVE_ENROLLMENT", "Enrollment removed")
        messagebox.showinfo("Removed", "Enrollment removed."); self._load_enroll()

    def _export_enroll(self):
        fp = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV","*.csv")])
        if fp: db.export_enrollments_csv(fp); messagebox.showinfo("Exported", f"Saved to {fp}")

    # ═══ GRADES ══════════════════════════════════════════════
    def _tab_grades(self, parent):
        top = ttk.Frame(parent, style="Card.TFrame")
        top.pack(fill="x", pady=(0, 8))

        ttk.Label(top, text="Student", style="Cyan.TLabel").grid(row=0, column=0, sticky="w")
        self.g_stu = ttk.Combobox(top, state="readonly", width=25, style="Card.TCombobox")
        self.g_stu.grid(row=0, column=1, padx=5, pady=3)

        ttk.Label(top, text="Course", style="Cyan.TLabel").grid(row=0, column=2, sticky="w")
        self.g_crs = ttk.Combobox(top, state="readonly", width=25, style="Card.TCombobox")
        self.g_crs.grid(row=0, column=3, padx=5, pady=3)

        ttk.Label(top, text="Assignment", style="Cyan.TLabel").grid(row=1, column=0, sticky="w")
        self.g_assign = ttk.Entry(top, width=25, style="Card.TEntry")
        self.g_assign.grid(row=1, column=1, padx=5, pady=3)

        ttk.Label(top, text="Score", style="Cyan.TLabel").grid(row=1, column=2, sticky="w")
        self.g_score = ttk.Entry(top, width=10, style="Card.TEntry")
        self.g_score.grid(row=1, column=3, padx=5, pady=3, sticky="w")

        ttk.Label(top, text="Max", style="Cyan.TLabel").grid(row=1, column=4, sticky="w")
        self.g_max = ttk.Entry(top, width=10, style="Card.TEntry")
        self.g_max.grid(row=1, column=5, padx=5, pady=3, sticky="w")
        self.g_max.insert(0, "100")

        bf = ttk.Frame(top, style="Card.TFrame")
        bf.grid(row=2, column=0, columnspan=6, pady=8)
        for text, cmd, sty in [("Add Grade", self._add_grade, "Accent.TButton"),
                                ("Update", self._update_grade, "Purple.TButton"),
                                ("Delete", self._delete_grade, "Danger.TButton"),
                                ("Load All", self._load_grades_all, "Card.TButton"),
                                ("Export CSV", self._export_grades, "Success.TButton")]:
            ttk.Button(bf, text=text, style=sty, command=cmd).pack(side="left", padx=4)

        tf = ttk.Frame(parent, style="Card.TFrame")
        tf.pack(expand=True, fill="both", pady=5)
        cols = ("id","roll","student","course","assignment","score","max","date")
        self.g_tree = ttk.Treeview(tf, columns=cols, show="headings", style="Card.Treeview")
        heads = ["ID","Roll No","Student","Course","Assignment","Score","Max","Date"]
        for c, h, w in zip(cols, heads, (35,70,130,80,150,60,50,85)):
            self.g_tree.heading(c, text=h); self.g_tree.column(c, width=w, anchor="w")
        self.g_tree.pack(side="left", expand=True, fill="both")
        ttk.Scrollbar(tf, orient="vertical", command=self.g_tree.yview).pack(side="right", fill="y")
        self.g_tree.bind("<<TreeviewSelect>>", self._on_grade_select)

        # Populate combos
        studs = db.get_all_students_combo()
        self._g_stu_map = {f"{r} - {n}": i for i, r, n in studs}
        self.g_stu["values"] = list(self._g_stu_map.keys())
        courses = db.get_all_courses_combo()
        self._g_crs_map = {f"{c} - {n}": i for i, c, n in courses}
        self.g_crs["values"] = list(self._g_crs_map.keys())
        self._load_grades_all()

    def _load_grades_all(self):
        for r in self.g_tree.get_children(): self.g_tree.delete(r)
        for r in db.get_grades(): self.g_tree.insert("", "end", values=r)

    def _on_grade_select(self, e):
        sel = self.g_tree.selection()
        if not sel: return
        vals = self.g_tree.item(sel[0], "values")
        self.g_assign.delete(0, tk.END); self.g_assign.insert(0, vals[4])
        self.g_score.delete(0, tk.END); self.g_score.insert(0, vals[5])
        self.g_max.delete(0, tk.END); self.g_max.insert(0, vals[6])

    def _add_grade(self):
        sk, ck = self.g_stu.get(), self.g_crs.get()
        if not sk or not ck: messagebox.showwarning("Select", "Select student and course."); return
        assign = self.g_assign.get().strip()
        if not assign: messagebox.showwarning("Error", "Assignment name required."); return
        try:
            sc, mx = float(self.g_score.get()), float(self.g_max.get() or 100)
        except ValueError: messagebox.showwarning("Error", "Score must be a number."); return
        db.add_grade(self._g_stu_map[sk], self._g_crs_map[ck], assign, sc, mx)
        db.log_action(self.app.current_user, "ADD_GRADE", f"{sk}: {assign} = {sc}/{mx}")
        messagebox.showinfo("Success", "Grade added."); self._load_grades_all()

    def _update_grade(self):
        sel = self.g_tree.selection()
        if not sel: messagebox.showwarning("Select", "Select a grade."); return
        gid = self.g_tree.item(sel[0], "values")[0]
        try:
            sc, mx = float(self.g_score.get()), float(self.g_max.get() or 100)
        except ValueError: messagebox.showwarning("Error", "Score must be a number."); return
        db.update_grade(gid, self.g_assign.get().strip(), sc, mx)
        db.log_action(self.app.current_user, "UPDATE_GRADE", f"Grade {gid} updated")
        messagebox.showinfo("Updated", "Grade updated."); self._load_grades_all()

    def _delete_grade(self):
        sel = self.g_tree.selection()
        if not sel: messagebox.showwarning("Select", "Select a grade."); return
        if not messagebox.askyesno("Confirm", "Delete this grade?"): return
        db.delete_grade(self.g_tree.item(sel[0], "values")[0])
        messagebox.showinfo("Deleted", "Grade deleted."); self._load_grades_all()

    def _export_grades(self):
        fp = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV","*.csv")])
        if fp: db.export_grades_csv(fp); messagebox.showinfo("Exported", f"Saved to {fp}")

    # ═══ ATTENDANCE ══════════════════════════════════════════
    def _tab_attendance(self, parent):
        top = ttk.Frame(parent, style="Card.TFrame")
        top.pack(fill="x", pady=(0, 8))

        ttk.Label(top, text="Course", style="Cyan.TLabel").grid(row=0, column=0, sticky="w")
        self.a_crs = ttk.Combobox(top, state="readonly", width=28, style="Card.TCombobox")
        self.a_crs.grid(row=0, column=1, padx=5, pady=3)

        ttk.Label(top, text="Date (YYYY-MM-DD)", style="Cyan.TLabel").grid(row=0, column=2, sticky="w")
        self.a_date = ttk.Entry(top, width=15, style="Card.TEntry")
        self.a_date.grid(row=0, column=3, padx=5, pady=3)
        self.a_date.insert(0, datetime.date.today().isoformat())

        bf = ttk.Frame(top, style="Card.TFrame")
        bf.grid(row=1, column=0, columnspan=4, pady=8)
        ttk.Button(bf, text="Load Students", style="Accent.TButton",
                   command=self._load_att_students).pack(side="left", padx=4)
        ttk.Button(bf, text="Mark All Present", style="Success.TButton",
                   command=lambda: self._mark_all("present")).pack(side="left", padx=4)
        ttk.Button(bf, text="Submit Attendance", style="Purple.TButton",
                   command=self._submit_attendance).pack(side="left", padx=4)
        ttk.Button(bf, text="View Records", style="Card.TButton",
                   command=self._view_att_records).pack(side="left", padx=4)

        # Attendance marking area
        self.a_mark_frame = ttk.Frame(parent, style="Card.TFrame")
        self.a_mark_frame.pack(fill="x", pady=5)
        self.att_vars = {}

        # Records tree
        tf = ttk.Frame(parent, style="Card.TFrame")
        tf.pack(expand=True, fill="both", pady=5)
        cols = ("id","roll","student","course","date","status")
        self.a_tree = ttk.Treeview(tf, columns=cols, show="headings", style="Card.Treeview")
        for c, h, w in zip(cols, ["ID","Roll","Student","Course","Date","Status"], (35,70,130,80,90,70)):
            self.a_tree.heading(c, text=h); self.a_tree.column(c, width=w, anchor="w")
        self.a_tree.pack(side="left", expand=True, fill="both")
        ttk.Scrollbar(tf, orient="vertical", command=self.a_tree.yview).pack(side="right", fill="y")

        courses = db.get_all_courses_combo()
        self._a_crs_map = {f"{c} - {n}": i for i, c, n in courses}
        self.a_crs["values"] = list(self._a_crs_map.keys())

    def _load_att_students(self):
        for w in self.a_mark_frame.winfo_children(): w.destroy()
        self.att_vars.clear()
        ck = self.a_crs.get()
        if not ck: messagebox.showwarning("Select", "Select a course."); return
        cid = self._a_crs_map[ck]
        students = db.get_enrolled_students(cid)
        if not students: messagebox.showinfo("Info", "No students enrolled."); return

        ttk.Label(self.a_mark_frame, text="Mark Attendance:", style="Heading.TLabel").grid(
            row=0, column=0, columnspan=4, sticky="w", pady=5)
        for i, (sid, roll, name) in enumerate(students):
            r = i + 1
            ttk.Label(self.a_mark_frame, text=f"{roll} - {name}", style="Card.TLabel").grid(
                row=r, column=0, sticky="w", padx=5, pady=2)
            var = tk.StringVar(value="present")
            self.att_vars[sid] = var
            for j, val in enumerate(["present", "absent", "late"]):
                ttk.Radiobutton(self.a_mark_frame, text=val.title(), variable=var, value=val,
                                style="Card.TRadiobutton").grid(row=r, column=j+1, padx=5)

    def _mark_all(self, status):
        for var in self.att_vars.values(): var.set(status)

    def _submit_attendance(self):
        if not self.att_vars: messagebox.showwarning("Load", "Load students first."); return
        ck = self.a_crs.get()
        date = self.a_date.get().strip()
        if not date: messagebox.showwarning("Error", "Date required."); return
        cid = self._a_crs_map[ck]
        for sid, var in self.att_vars.items():
            db.mark_attendance(sid, cid, date, var.get())
        db.log_action(self.app.current_user, "MARK_ATTENDANCE", f"{ck} on {date}")
        messagebox.showinfo("Success", "Attendance submitted.")

    def _view_att_records(self):
        for r in self.a_tree.get_children(): self.a_tree.delete(r)
        ck = self.a_crs.get()
        cid = self._a_crs_map.get(ck) if ck else None
        for r in db.get_attendance(cid): self.a_tree.insert("", "end", values=r)

    # ═══ ANNOUNCEMENTS ═══════════════════════════════════════
    def _tab_announce(self, parent):
        form = ttk.Frame(parent, style="Card.TFrame")
        form.pack(fill="x", pady=(0, 8))

        ttk.Label(form, text="Title", style="Cyan.TLabel").grid(row=0, column=0, sticky="w", pady=3)
        self.ann_title = ttk.Entry(form, width=40, style="Card.TEntry")
        self.ann_title.grid(row=0, column=1, padx=5, pady=3, sticky="we")

        ttk.Label(form, text="Target", style="Cyan.TLabel").grid(row=0, column=2, sticky="w")
        self.ann_target = ttk.Combobox(form, state="readonly", width=25, style="Card.TCombobox")
        self.ann_target.grid(row=0, column=3, padx=5, pady=3)

        ttk.Label(form, text="Message", style="Cyan.TLabel").grid(row=1, column=0, sticky="nw", pady=3)
        self.ann_msg = tk.Text(form, width=60, height=3, bg=C.BG_INPUT, fg=C.TEXT_PRIMARY,
                               insertbackground=C.CYAN, font=F.BODY, relief="flat")
        self.ann_msg.grid(row=1, column=1, columnspan=3, padx=5, pady=3, sticky="we")

        bf = ttk.Frame(form, style="Card.TFrame")
        bf.grid(row=2, column=0, columnspan=4, pady=8)
        ttk.Button(bf, text="Post Announcement", style="Accent.TButton",
                   command=self._post_announce).pack(side="left", padx=4)
        ttk.Button(bf, text="Delete Selected", style="Danger.TButton",
                   command=self._delete_announce).pack(side="left", padx=4)

        tf = ttk.Frame(parent, style="Card.TFrame")
        tf.pack(expand=True, fill="both", pady=5)
        cols = ("id","title","message","by","date","target")
        self.ann_tree = ttk.Treeview(tf, columns=cols, show="headings", style="Card.Treeview")
        for c, h, w in zip(cols, ["ID","Title","Message","By","Date","Target"],
                           (35, 150, 250, 80, 120, 80)):
            self.ann_tree.heading(c, text=h); self.ann_tree.column(c, width=w, anchor="w")
        self.ann_tree.pack(side="left", expand=True, fill="both")
        ttk.Scrollbar(tf, orient="vertical", command=self.ann_tree.yview).pack(side="right", fill="y")

        # Populate target combo
        targets = ["all"]
        for i, c, n in db.get_all_courses_combo():
            targets.append(f"{i}")
        self._ann_tgt_labels = {"all": "All Students"}
        for i, c, n in db.get_all_courses_combo():
            self._ann_tgt_labels[str(i)] = f"{c} - {n}"
        self.ann_target["values"] = [self._ann_tgt_labels.get(t, t) for t in targets]
        self._ann_tgt_keys = targets
        if targets: self.ann_target.current(0)
        self._load_announces()

    def _load_announces(self):
        for r in self.ann_tree.get_children(): self.ann_tree.delete(r)
        for r in db.get_announcements(): self.ann_tree.insert("", "end", values=r)

    def _post_announce(self):
        title = self.ann_title.get().strip()
        msg = self.ann_msg.get("1.0", tk.END).strip()
        if not title or not msg: messagebox.showwarning("Error", "Title and message required."); return
        idx = self.ann_target.current()
        target = self._ann_tgt_keys[idx] if idx >= 0 else "all"
        db.add_announcement(title, msg, self.app.current_user, target)
        db.log_action(self.app.current_user, "POST_ANNOUNCEMENT", title)
        messagebox.showinfo("Posted", "Announcement posted.")
        self.ann_title.delete(0, tk.END); self.ann_msg.delete("1.0", tk.END)
        self._load_announces()

    def _delete_announce(self):
        sel = self.ann_tree.selection()
        if not sel: messagebox.showwarning("Select", "Select announcement."); return
        if not messagebox.askyesno("Confirm", "Delete announcement?"): return
        db.delete_announcement(self.ann_tree.item(sel[0], "values")[0])
        messagebox.showinfo("Deleted", "Deleted."); self._load_announces()

    # ═══ AUDIT LOG ═══════════════════════════════════════════
    def _tab_audit(self, parent):
        ttk.Button(parent, text="Refresh", style="Card.TButton",
                   command=self._load_audit).pack(anchor="w", pady=(0, 8))
        tf = ttk.Frame(parent, style="Card.TFrame")
        tf.pack(expand=True, fill="both")
        cols = ("id","user","action","detail","timestamp")
        self.audit_tree = ttk.Treeview(tf, columns=cols, show="headings", style="Card.Treeview")
        for c, h, w in zip(cols, ["ID","User","Action","Detail","Timestamp"],
                           (40, 100, 140, 280, 140)):
            self.audit_tree.heading(c, text=h); self.audit_tree.column(c, width=w, anchor="w")
        self.audit_tree.pack(side="left", expand=True, fill="both")
        ttk.Scrollbar(tf, orient="vertical", command=self.audit_tree.yview).pack(side="right", fill="y")
        self._load_audit()

    def _load_audit(self):
        for r in self.audit_tree.get_children(): self.audit_tree.delete(r)
        for r in db.get_audit_log(): self.audit_tree.insert("", "end", values=r)
