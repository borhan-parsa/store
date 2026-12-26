# tests/conftest.py

import pytest
from pathlib import Path
from unittest.mock import Mock

from scripts.create_tables import create_tables_func
from scripts.migration_runner import run_migrations
from managers.categories_manager import CategoriesManager
from core.database import Database
from services.category_service import CategoryService

@pytest.fixture
def db_connection(project_test_db):
    with Database(project_test_db) as database:
        yield database

@pytest.fixture
def database_path(tmp_path):
    return tmp_path / "test.db"

@pytest.fixture
def test_db(database_path):
    with Database(database_path) as db:
        db.run_query("""
            CREATE TABLE test_items (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL
            )
        """)

    return database_path

@pytest.fixture
def project_test_db(tmp_path):
    test_db_path = tmp_path / "test.db"

    create_tables_func(test_db_path)

    project_root = Path(__file__).resolve().parent.parent
    migrations_path = project_root / "migrations"

    run_migrations(migrations_path, test_db_path)

    return test_db_path

@pytest.fixture
def category_service(project_test_db):
    return CategoryService(db_path=project_test_db)


@pytest.fixture
def categories_manager(project_test_db):
    return CategoriesManager(project_test_db)

from CLI.category_cli import CategoryCLI

@pytest.fixture
def category_cli():
    cli = CategoryCLI()
    cli.category_service = Mock()
    cli.helpers = Mock()
    return cli