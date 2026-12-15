# scripts/migration_runner.py


import importlib.util
from pathlib import Path

from core.database import Database
 
 
def load_migration_files(folder_path):
    folder_path = Path(folder_path)

    return sorted(
        path
        for path in folder_path.iterdir()
        if path.is_file() 
        and path.suffix == ".py"
        and path.name != "__init__.py"
    )


def load_migration_module(file_path):
    path = Path(file_path)

    spec = importlib.util.spec_from_file_location(
        f"migration_{path.stem}",
        path,
    )

    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load migration file: {path}")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    return module


def validate_migration(module):
    if not hasattr(module, "migration"):
        return "Missing migration dictionary."

    migration = module.migration

    if not isinstance(migration, dict):
        return "Migration must be a dictionary."

    if "name" not in migration:
        return "Missing migration name."
    
    if not isinstance(migration["name"], str):
        return "Migration name must be a string."

    if not migration["name"]:
        return "Migration name cannot be empty."

    if not callable(migration.get("function")):
        return "Missing or invalid migration function."

    return None

def validate_duplicate_migration_names(migrations):
    names = set()

    for migration in migrations:
        if migration["name"] in names:
            raise ValueError(
                f"Duplicate migration name: {migration['name']}"
            )

        names.add(migration["name"])

def load_valid_migrations(folder_path):
    migrations = []

    for file_path in load_migration_files(folder_path):
        module = load_migration_module(file_path)

        error = validate_migration(module)

        if error:
            raise ValueError(
                f"Invalid migration file '{file_path.name}': {error}")

        migrations.append(module.migration)

    validate_duplicate_migration_names(migrations)

    return migrations

def get_executed_migration_names(db_path):
    query = "SELECT name FROM migrations"

    with Database(db_path) as db:
        rows = db.run_query(query).fetchall()

    return {row["name"] for row in rows}

def get_pending_migrations(folder_path, db_path):
    migrations = load_valid_migrations(folder_path)
    executed_names = get_executed_migration_names(db_path)

    return [
        migration
        for migration in migrations
        if migration["name"] not in executed_names
    ]

def record_migration(db, name):
    query = "INSERT INTO migrations (name) VALUES (?)"
    db.run_query(query, (name,))

# Run one migration
def run_migration(migration, db_path):
    with Database(db_path) as db:
        db.begin()

        migration["function"](db)
        record_migration(db, migration["name"])

# Run pending migrations
def run_migrations(folder_path, db_path):
    pending_migrations = get_pending_migrations(
        folder_path,
        db_path,
    )

    for migration in pending_migrations:
        run_migration(migration, db_path)

# python -m scripts.migration_runner

 