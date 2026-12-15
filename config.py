# config.py

from pathlib import Path

BASE_DIR = Path(__file__).parent

STORE_DATABASE_PATH = BASE_DIR / "store.db"

MIGRATIONS_DIR_PATH = BASE_DIR / "migrations"
