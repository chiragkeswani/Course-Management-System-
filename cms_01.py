"""Course Management System — Main Entry Point"""
import tkinter as tk
from tkinter import ttk, messagebox
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import (APP_TITLE, WINDOW_WIDTH, WINDOW_HEIGHT, MIN_WIDTH,
                    MIN_HEIGHT, Colors as C, SESSION_TIMEOUT_MS, BG_IMAGE)
from database import init_db, log_action
from theme import apply_theme
from views.login_view import LoginView
from views.admin_dashboard import AdminDashboard
from views.student_dashboard import StudentDashboard
from views.components import StatusBar

try:
    from PIL import Image, ImageTk
except ImportError:
    Image = ImageTk = None


class CMSApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.minsize(MIN_WIDTH, MIN_HEIGHT)
        self.configure(bg=C.BG_DARKEST)
        apply_theme(self)

        self.current_user = None
        self.current_role = None
        self.current_student = None
        self._timeout_id = None

        # Background image
        self.bg_label = None
        self._bg_orig = None
        self._bg_photo = None
        if Image and os.path.exists(BG_IMAGE):
            try:
                self._bg_orig = Image.open(BG_IMAGE)
                self.bg_label = tk.Label(self, borderwidth=0)
                self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
                self._resize_bg(WINDOW_WIDTH, WINDOW_HEIGHT)
                self.bind("<Configure>", self._on_configure)
            except Exception:
                pass

        # Container
        self.container = ttk.Frame(self, style="Card.TFrame")
        self.container.place(relx=0.5, rely=0.48, anchor="center", relwidth=0.42, relheight=0.62)

        # Status bar
        self.status_bar = StatusBar(self)
        self.status_bar.pack(side="bottom", fill="x")

        self.current_view = None

        # Session timeout bindings
        for ev in ("<Key>", "<Motion>", "<Button>"):
            self.bind_all(ev, self._reset_timeout)

        self.show_login()

    def _on_configure(self, event):
        if event.widget == self and event.width > 400 and event.height > 300:
            self._resize_bg(event.width, event.height)

    def _resize_bg(self, w, h):
        if self._bg_orig and self.bg_label:
            self._bg_photo = ImageTk.PhotoImage(self._bg_orig.resize((w, h), Image.LANCZOS))
            self.bg_label.configure(image=self._bg_photo)
            self.bg_label.lower()

    # ── Navigation ──────────────────────────────────────────
    def show_login(self):
        self._stop_timeout()
        if self.current_view:
            self.current_view.destroy()
        self.container.place_configure(relx=0.5, rely=0.48, relwidth=0.42, relheight=0.62)
        self.current_view = LoginView(self.container, app=self)
        self.current_view.pack(expand=True, fill="both")
        self.status_bar.set_user("guest", "Not logged in")
        self.status_bar.set_status("Please login")

    def login_success(self, role, user=None, student=None):
        self.current_role = role
        self.current_user = user
        self.current_student = student
        name = user if role == "admin" else student["name"]
        log_action(name, "LOGIN", f"{role.title()} '{name}' logged in")
        self.status_bar.set_user(role, name)
        self.status_bar.set_status("Logged in")
        self._show_dashboard()
        self._start_timeout()

    def _show_dashboard(self):
        if self.current_view:
            self.current_view.destroy()
        self.container.place_configure(relx=0.5, rely=0.47, relwidth=0.95, relheight=0.88)
        if self.current_role == "admin":
            self.current_view = AdminDashboard(self.container, app=self)
        else:
            self.current_view = StudentDashboard(self.container, app=self)
        self.current_view.pack(expand=True, fill="both")

    def logout(self):
        name = self.current_user or (self.current_student["name"] if self.current_student else "?")
        log_action(name, "LOGOUT", "User logged out")
        self.current_user = self.current_role = self.current_student = None
        self.show_login()

    # ── Session Timeout ─────────────────────────────────────
    def _start_timeout(self):
        self._stop_timeout()
        self._timeout_id = self.after(SESSION_TIMEOUT_MS, self._on_timeout)

    def _stop_timeout(self):
        if self._timeout_id:
            self.after_cancel(self._timeout_id)
            self._timeout_id = None

    def _reset_timeout(self, event=None):
        if self.current_role:
            self._start_timeout()

    def _on_timeout(self):
        if self.current_role:
            messagebox.showinfo("Session Expired", "Logged out due to inactivity.")
            self.logout()


if __name__ == "__main__":
    init_db()
    app = CMSApp()
    app.mainloop()