"""Reusable UI components: SearchBar, StatCard, StatusBar, PasswordStrengthBar."""
import tkinter as tk
from tkinter import ttk
import datetime
from config import Colors as C, Fonts as F


class SearchBar(ttk.Frame):
    def __init__(self, parent, placeholder="Search...", command=None, **kw):
        super().__init__(parent, style="Card.TFrame", **kw)
        self.command = command
        self.placeholder = placeholder
        self.search_var = tk.StringVar()
        ttk.Label(self, text="🔍", style="Card.TLabel").pack(side="left", padx=(5, 2))
        self.entry = ttk.Entry(self, textvariable=self.search_var, width=30, style="Card.TEntry")
        self.entry.pack(side="left", padx=5, pady=5, fill="x", expand=True)
        self.entry.insert(0, placeholder)
        self.entry.config(foreground=C.TEXT_MUTED)
        self.entry.bind("<FocusIn>", self._focus_in)
        self.entry.bind("<FocusOut>", self._focus_out)
        self.entry.bind("<KeyRelease>", lambda e: self._search())
        ttk.Button(self, text="Clear", style="Card.TButton", command=self._clear).pack(side="right", padx=5)

    def _focus_in(self, e):
        if self.entry.get() == self.placeholder:
            self.entry.delete(0, tk.END); self.entry.config(foreground=C.TEXT_PRIMARY)

    def _focus_out(self, e):
        if not self.entry.get():
            self.entry.insert(0, self.placeholder); self.entry.config(foreground=C.TEXT_MUTED)

    def _clear(self):
        self.entry.delete(0, tk.END); self.entry.config(foreground=C.TEXT_MUTED)
        self.entry.insert(0, self.placeholder)
        if self.command: self.command("")

    def _search(self):
        t = self.search_var.get()
        if t == self.placeholder: t = ""
        if self.command: self.command(t)

    def get(self):
        t = self.search_var.get()
        return "" if t == self.placeholder else t


class StatCard(tk.Canvas):
    def __init__(self, parent, title="", value="0", color=C.CYAN, width=200, height=100):
        super().__init__(parent, width=width, height=height, bg=C.BG_CARD, highlightthickness=0)
        self.card_color = color
        self.card_title = title
        self.c_width = width
        self.c_height = height
        self._draw(value)

    def _rounded_rect(self, x1, y1, x2, y2, r=10, **kw):
        pts = [x1+r,y1, x2-r,y1, x2,y1, x2,y1+r, x2,y2-r, x2,y2, x2-r,y2, x1+r,y2, x1,y2, x1,y2-r, x1,y1+r, x1,y1]
        return self.create_polygon(pts, smooth=True, **kw)

    def _draw(self, value):
        self.delete("all")
        w, h, c = self.c_width, self.c_height, self.card_color
        self._rounded_rect(4, 4, w-4, h-4, r=12, fill=C.BG_DARK, outline=c, width=2)
        self.create_rectangle(20, 6, w-20, 10, fill=c, outline="")
        self.create_text(w//2, h//2-5, text=str(value), fill=c, font=F.STAT_NUMBER)
        self.create_text(w//2, h//2+28, text=self.card_title, fill=C.TEXT_SECONDARY, font=F.SMALL)

    def update_value(self, value):
        self._draw(value)


class StatusBar(ttk.Frame):
    def __init__(self, parent, **kw):
        super().__init__(parent, style="Dark.TFrame", **kw)
        self.user_lbl = ttk.Label(self, text="", style="Dark.TLabel", font=F.SMALL)
        self.user_lbl.pack(side="left", padx=10)
        self.status_lbl = ttk.Label(self, text="Ready", style="Dark.TLabel", font=F.SMALL)
        self.status_lbl.pack(side="right", padx=10)
        self.time_lbl = ttk.Label(self, text="", style="Dark.TLabel", font=F.SMALL)
        self.time_lbl.pack(side="right", padx=10)
        self._tick()

    def set_user(self, role, name):
        self.user_lbl.config(text=f"● {role.title()}: {name}", foreground=C.CYAN)

    def set_status(self, text):
        self.status_lbl.config(text=text)

    def _tick(self):
        self.time_lbl.config(text=datetime.datetime.now().strftime("%H:%M:%S"))
        self.after(1000, self._tick)


class PasswordStrengthBar(ttk.Frame):
    def __init__(self, parent, **kw):
        super().__init__(parent, style="Card.TFrame", **kw)
        self.canvas = tk.Canvas(self, width=200, height=8, bg=C.BG_DARK, highlightthickness=0)
        self.canvas.pack(side="left", padx=(0, 5))
        self.label = ttk.Label(self, text="", style="Card.TLabel", font=F.SMALL)
        self.label.pack(side="left")

    def update_strength(self, pw):
        self.canvas.delete("all")
        if not pw: self.label.config(text=""); return
        s = sum([len(pw)>=6, len(pw)>=10, any(c.isupper() for c in pw),
                 any(c.isdigit() for c in pw), any(c in "!@#$%^&*()_+-=" for c in pw)])
        colors = [C.DANGER, C.DANGER, C.WARNING, C.WARNING, C.SUCCESS, C.SUCCESS]
        labels = ["Very Weak","Weak","Fair","Good","Strong","Very Strong"]
        c, l = colors[min(s,5)], labels[min(s,5)]
        self.canvas.create_rectangle(0, 0, int(200*s/5), 8, fill=c, outline="")
        self.label.config(text=l, foreground=c)
