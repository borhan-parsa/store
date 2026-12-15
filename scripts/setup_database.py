# scripts/setup_database.py

from scripts.create_tables import create_tables_func
from scripts.migration_runner import run_migrations
from config import MIGRATIONS_DIR_PATH, STORE_DATABASE_PATH

create_tables_func(STORE_DATABASE_PATH)

run_migrations(
    MIGRATIONS_DIR_PATH,
    STORE_DATABASE_PATH,
)

# python -m scripts.setup_database
