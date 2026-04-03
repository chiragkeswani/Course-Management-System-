"""Backend configuration for FastAPI."""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# Store DB in the root project directory so we can reuse the existing cms.db
DB_PATH = os.path.join(os.path.dirname(BASE_DIR), "cms.db")

DEFAULT_ADMIN_USER = "admin"
DEFAULT_ADMIN_PASS = "admin123"
SALT_LENGTH = 16
