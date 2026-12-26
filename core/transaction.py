# core/transaction.py

from contextlib import contextmanager
from pathlib import Path

from core.database import Database


@contextmanager
def transaction(*managers):
    if not managers:
        raise ValueError("At least one manager is required.")
    

    manager_ids = [id(manager) for manager in managers]

    if len(set(manager_ids)) != len(manager_ids):
        raise ValueError("Duplicate managers are not allowed.")
    

    db_paths = {
        Path(manager.db_path).resolve()
        for manager in managers
    }


    if len(db_paths) != 1:
        raise ValueError("All managers must use the same database.")
    
    old_connections = [manager.db for manager in managers]

    try:
        db_path = next(iter(db_paths))

        with Database(db_path) as db:
            db.begin("IMMEDIATE")

            for manager in managers:
                manager.db = db

            yield db

    finally:
        for manager, old_db in zip(managers, old_connections):
            manager.db = old_db