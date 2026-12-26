# test/services/test_edit_category.py

import pytest
import sqlite3

from core.database import Database
from constants.category_status import CategoryStatus


@pytest.fixture
def food_category(category_service):
    with Database(category_service.categories_manager.db_path) as db:
        cursor = db.run_query(
            "INSERT INTO categories (name) VALUES (?)",
            ("Food",),
        )
        return cursor.lastrowid


@pytest.mark.parametrize(
    "new_name",
    ["Food@", "", "   "],
    ids=["invalid_characters", "empty_name", "whitespace_name"],
)
def test_edit_category_with_invalid_name(category_service, new_name):
    status = category_service.edit_category(
        category_id= None,
        expected_category_name= None,
        new_name=new_name,
    )

    assert status == CategoryStatus.INVALID_NAME


def test_edit_category_when_category_not_found(category_service):
    status = category_service.edit_category(
        category_id=-1,
        expected_category_name="Food",
        new_name="Groceries",
    )

    assert status == CategoryStatus.NOT_FOUND


def test_edit_category_when_category_data_changed(
    category_service,
    food_category,
):
    status = category_service.edit_category(
        category_id=food_category,
        expected_category_name="Drinks",
        new_name="Groceries",
    )

    assert status == CategoryStatus.DATA_CHANGED


def test_edit_category_with_same_name(category_service, food_category):
    status = category_service.edit_category(
        category_id=food_category,
        expected_category_name="Food",
        new_name="Food",
    )

    assert status == CategoryStatus.VALUE_ALREADY_SET


def test_edit_category_with_existing_name(category_service, food_category):
    with Database(category_service.categories_manager.db_path) as db:
        db.run_query(
            "INSERT INTO categories (name) VALUES (?)",
            ("Drinks",),
        )

    status = category_service.edit_category(
        category_id=food_category,
        expected_category_name="Food",
        new_name="Drinks",
    )

    assert status == CategoryStatus.EXISTS


def test_edit_category_with_case_only_change(category_service, food_category):
    status = category_service.edit_category(
        category_id=food_category,
        expected_category_name="Food",
        new_name="FOOD",
    )

    assert status == CategoryStatus.UPDATED

    with Database(category_service.categories_manager.db_path) as db:
        cursor = db.run_query(
            "SELECT name FROM categories WHERE id = ?",
            (food_category,),
        )
        category = cursor.fetchone()

    assert category["name"] == "FOOD"


def test_edit_category_successfully(category_service, food_category):
    status = category_service.edit_category(
        category_id=food_category,
        expected_category_name="Food",
        new_name="Groceries",
    )

    assert status == CategoryStatus.UPDATED

    with Database(category_service.categories_manager.db_path) as db:
        cursor = db.run_query(
            "SELECT name FROM categories WHERE id = ?",
            (food_category,),
        )
        category = cursor.fetchone()

    assert category["name"] == "Groceries"


def test_edit_category_when_update_affects_no_rows(
    category_service,
    food_category,
    monkeypatch,
):
    monkeypatch.setattr(
        category_service.categories_manager,
        "update_category_name",
        lambda category_id, new_name: 0,
    )

    status = category_service.edit_category(
        category_id=food_category,
        expected_category_name="Food",
        new_name="Groceries",
    )

    assert status == CategoryStatus.CATEGORY_UPDATE_FAILED


def test_edit_category_with_duplicate_name(
    category_service,
    food_category,
):
    with Database(category_service.categories_manager.db_path) as db:
        cursor = db.run_query(
            "INSERT INTO categories (name) VALUES (?)",
            ("Drinks",),
        )
        drinks_id = cursor.lastrowid

    status = category_service.edit_category(
        category_id=drinks_id,
        expected_category_name="Drinks",
        new_name="FOOD",
    )

    assert status == CategoryStatus.EXISTS


def test_edit_category_when_unique_constraint_fails(
    category_service,
    food_category,
    monkeypatch,
):
    def raise_unique_error(category_id, new_name):
        raise sqlite3.IntegrityError(
            "UNIQUE constraint failed: idx_categories_name_casefold"
        )

    monkeypatch.setattr(
        category_service.categories_manager,
        "update_category_name",
        raise_unique_error,
    )

    status = category_service.edit_category(
        category_id=food_category,
        expected_category_name="Food",
        new_name="Groceries",
    )

    assert status == CategoryStatus.EXISTS


@pytest.mark.parametrize(
    "error",
    [
        sqlite3.IntegrityError("Some other integrity error"),
        sqlite3.OperationalError("Database is unavailable"),
    ],
    ids=["other_integrity_error", "operational_error"],
)
def test_edit_category_with_database_errors(
    category_service,
    food_category,
    monkeypatch,
    error,
):
    def raise_database_error(category_id, new_name):
        raise error

    monkeypatch.setattr(
        category_service.categories_manager,
        "update_category_name",
        raise_database_error,
    )

    status = category_service.edit_category(
        category_id=food_category,
        expected_category_name="Food",
        new_name="Groceries",
    )

    assert status == CategoryStatus.CATEGORY_UPDATE_FAILED


# pytest test/services/test_edit_category.py -v