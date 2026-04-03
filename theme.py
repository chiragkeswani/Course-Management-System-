"""Premium dark theme with cyan/purple accents for ttk widgets."""
from tkinter import ttk
from config import Colors as C, Fonts as F


def apply_theme(root):
    style = ttk.Style()
    style.theme_use("clam")
    style.configure(".", font=F.BODY)

    # Frames
    style.configure("Dark.TFrame", background=C.BG_DARK)
    style.configure("Card.TFrame", background=C.BG_CARD)

    # Labels
    for name, bg, fg, font in [
        ("Dark.TLabel", C.BG_DARK, C.TEXT_PRIMARY, F.BODY),
        ("Card.TLabel", C.BG_CARD, C.TEXT_PRIMARY, F.BODY),
        ("Title.TLabel", C.BG_CARD, C.TEXT_PRIMARY, F.TITLE),
        ("Subtitle.TLabel", C.BG_CARD, C.TEXT_SECONDARY, F.SUBTITLE),
        ("Heading.TLabel", C.BG_CARD, C.TEXT_PRIMARY, F.HEADING),
        ("Muted.TLabel", C.BG_CARD, C.TEXT_MUTED, F.SMALL),
        ("Cyan.TLabel", C.BG_CARD, C.CYAN, F.BODY_BOLD),
        ("StatNum.TLabel", C.BG_CARD, C.TEXT_PRIMARY, F.STAT_NUMBER),
        ("Success.TLabel", C.BG_CARD, C.SUCCESS, F.BODY_BOLD),
        ("Warning.TLabel", C.BG_CARD, C.WARNING, F.BODY_BOLD),
        ("Danger.TLabel", C.BG_CARD, C.DANGER, F.BODY_BOLD),
    ]:
        style.configure(name, background=bg, foreground=fg, font=font)

    # Entries
    style.configure("Card.TEntry", fieldbackground=C.BG_INPUT, foreground=C.TEXT_PRIMARY, borderwidth=1)

    # Buttons
    for name, bg, fg, hover in [
        ("Accent.TButton", C.CYAN, C.TEXT_DARK, C.CYAN_DARK),
        ("Card.TButton", C.BORDER, C.TEXT_PRIMARY, C.BG_CARD_HOVER),
        ("Danger.TButton", C.DANGER, "#ffffff", "#e11d48"),
        ("Success.TButton", C.SUCCESS, "#ffffff", "#059669"),
        ("Purple.TButton", C.PURPLE, "#ffffff", C.PURPLE_DARK),
    ]:
        style.configure(name, background=bg, foreground=fg, padding=(12, 6), font=F.BUTTON, relief="flat")
        style.map(name, background=[("active", hover), ("pressed", hover)])

    # Notebook
    style.configure("TNotebook", background=C.BG_CARD, borderwidth=0)
    style.configure("TNotebook.Tab", background=C.BG_DARK, foreground=C.TEXT_SECONDARY,
                    padding=[14, 6], font=F.TAB)
    style.map("TNotebook.Tab", background=[("selected", C.BG_CARD)],
              foreground=[("selected", C.CYAN)])

    # Treeview
    style.configure("Card.Treeview", background=C.BG_INPUT, foreground=C.TEXT_PRIMARY,
                    fieldbackground=C.BG_INPUT, rowheight=28, borderwidth=0)
    style.configure("Card.Treeview.Heading", background=C.BG_DARK,
                    foreground=C.CYAN_LIGHT, font=F.BODY_BOLD)
    style.map("Card.Treeview", background=[("selected", C.CYAN_DARK)],
              foreground=[("selected", "#ffffff")])

    # Radiobutton, Combobox, Checkbutton
    style.configure("Card.TRadiobutton", background=C.BG_CARD, foreground=C.TEXT_PRIMARY)
    style.configure("Card.TCombobox", fieldbackground=C.BG_INPUT, foreground=C.TEXT_PRIMARY,
                    background=C.BORDER)
    style.map("Card.TCombobox", fieldbackground=[("readonly", C.BG_INPUT)])
    style.configure("Card.TCheckbutton", background=C.BG_CARD, foreground=C.TEXT_PRIMARY)

    # Scrollbar
    style.configure("Vertical.TScrollbar", background=C.BORDER, troughcolor=C.BG_INPUT)
