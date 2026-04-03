"""Application configuration constants."""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "cms.db")
EXPORT_DIR = os.path.join(BASE_DIR, "exports")
BG_IMAGE = os.path.join(BASE_DIR, "cyber_bg.jpg")

APP_TITLE = "Course Management System"
WINDOW_WIDTH = 1100
WINDOW_HEIGHT = 680
MIN_WIDTH = 960
MIN_HEIGHT = 600

SESSION_TIMEOUT_MS = 5 * 60 * 1000  # 5 minutes
DEFAULT_ADMIN_USER = "admin"
DEFAULT_ADMIN_PASS = "admin123"
SALT_LENGTH = 16


class Colors:
    BG_DARKEST = "#0a0f1e"
    BG_DARK = "#0f172a"
    BG_CARD = "#1e293b"
    BG_CARD_HOVER = "#253449"
    BG_INPUT = "#0f172a"
    BORDER = "#334155"
    BORDER_FOCUS = "#06b6d4"
    CYAN = "#06b6d4"
    CYAN_DARK = "#0891b2"
    CYAN_LIGHT = "#67e8f9"
    PURPLE = "#8b5cf6"
    PURPLE_DARK = "#7c3aed"
    TEAL = "#14b8a6"
    SUCCESS = "#10b981"
    WARNING = "#f59e0b"
    DANGER = "#f43f5e"
    INFO = "#3b82f6"
    TEXT_PRIMARY = "#f8fafc"
    TEXT_SECONDARY = "#94a3b8"
    TEXT_MUTED = "#64748b"
    TEXT_DARK = "#1e293b"


class Fonts:
    FAMILY = "Segoe UI"
    TITLE = (FAMILY, 22, "bold")
    SUBTITLE = (FAMILY, 13)
    HEADING = (FAMILY, 14, "bold")
    BODY = (FAMILY, 10)
    BODY_BOLD = (FAMILY, 10, "bold")
    SMALL = (FAMILY, 9)
    STAT_NUMBER = (FAMILY, 28, "bold")
    TAB = (FAMILY, 10, "bold")
    BUTTON = (FAMILY, 10)
