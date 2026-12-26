# test/core/test_transaction.py

import sqlite3

import pytest

from types import SimpleNamespace

from core.transaction import transaction
from core.database import Database

def test_transaction_without_managers():
    with pytest.raises(ValueError):
        with transaction():
            pass


def test_transaction_with_duplicate_manager():
    manager = SimpleNamespace(
        db=None,
        db_path="store.db",
    )

    with pytest.raises(ValueError):
        with transaction(manager, manager):
            pass

def test_transaction_with_different_test_dbs():
    manager1 = SimpleNamespace(
        db=None,
        db_path="store.db",
    )

    manager2 = SimpleNamespace(
        db=None,
        db_path="products.db",
    )

    with pytest.raises(ValueError) as error:
        with transaction(manager1, manager2):
            pass

    assert str(error.value)

def test_transaction_with_separate_instances_of_same_class():
    manager1 = SimpleNamespace(db=None, db_path="store.db")
    manager2 = SimpleNamespace(db=None, db_path="store.db")

    with transaction(manager1, manager2):
        assert manager1.db is not None
        assert manager1.db is manager2.db

@pytest.mark.parametrize(
    "old_db",
    [None, object()],
    ids=["none_connection", "existing_connection"],
)
def test_transaction_restores_previous_connection(old_db):
    manager = SimpleNamespace(
        db=old_db,
        db_path="store.db",
    )

    with transaction(manager):
        assert manager.db is not old_db

    assert manager.db is old_db

def test_transaction_commits_on_success(test_db):

    manager = SimpleNamespace(db=None, db_path=test_db)

    with transaction(manager):
        manager.db.run_query(
            "INSERT INTO test_items (name) VALUES (?)",
            ("Apple",),
        )

    with Database(test_db) as db:
        result = db.run_query(
            "SELECT name FROM test_items WHERE id = 1"
        ).fetchone()

    assert result["name"] == "Apple"


def test_transaction_rolls_back_on_exception(test_db):

    manager = SimpleNamespace(db=None, db_path=test_db)

    with pytest.raises(RuntimeError):
        with transaction(manager):
            manager.db.run_query(
                "INSERT INTO test_items (name) VALUES (?)",
                ("Apple",),
            )
            raise RuntimeError("Something went wrong.")

    with Database(test_db) as db:
        result = db.run_query(
            "SELECT name FROM test_items WHERE id = 1"
        ).fetchone()

    assert result is None

def test_transaction_restores_connections_after_exception():
    old_db = object()
    manager = SimpleNamespace(db=old_db, db_path="store.db")

    with pytest.raises(RuntimeError):
        with transaction(manager):
            assert manager.db is not old_db
            raise RuntimeError("Something went wrong.")

    assert manager.db is old_db


def test_transaction_prevents_another_immediate_transaction(
    test_db,
):

    manager = SimpleNamespace(db=None, db_path=test_db)

    with transaction(manager):
        second_connection = sqlite3.connect(
            test_db,
            timeout=1,
        )

        try:
            with pytest.raises(sqlite3.OperationalError):
                second_connection.execute("BEGIN IMMEDIATE")
        finally:
            second_connection.close()

            
def test_transaction_prevents_deferred_transaction_from_writing(
    test_db,
):

    manager = SimpleNamespace(db=None, db_path=test_db)

    with transaction(manager):
        second_connection = sqlite3.connect(
            test_db,
            timeout=1,
        )

        try:
            second_connection.execute("BEGIN DEFERRED")

            with pytest.raises(sqlite3.OperationalError):
                second_connection.execute(
                    "INSERT INTO test_items (name) VALUES (?)",
                    ("Apple",),
                )
        finally:
            second_connection.close()
        

# pytest test/core/test_transaction.py -v