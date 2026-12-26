# test/services/test_add_category

import sqlite3
import pytest

from unittest.mock import Mock
from test.helpers.category_helpers import get_all_categories, create_category_with_products
from services.category_service import CategoryService
from constants.category_status import CategoryStatus

@pytest.mark.parametrize("name", ["Food@123", "", "   "])
def test_add_category_with_invalid_name(category_service, project_test_db, name):
    status, category_id = category_service.add_category(name)

    assert status == CategoryStatus.INVALID_NAME
    assert category_id is None

    categories = get_all_categories(project_test_db)
    assert categories == []

def test_add_category_when_name_already_exists(category_service, project_test_db):
    create_category_with_products(project_test_db, "Food", [])

    status, category_id = category_service.add_category("Food")

    assert status == CategoryStatus.EXISTS
    assert category_id is None

    categories = get_all_categories(project_test_db)
    assert len(categories) == 1
    assert categories[0]["name"] == "Food"

def test_add_category_when_unique_constraint_is_violated(category_service):
    category_service.categories_manager = Mock()

    category_service.categories_manager.find_categories.return_value = []
    category_service.categories_manager.add_category.side_effect = (
        sqlite3.IntegrityError(
            "UNIQUE constraint failed: idx_categories_name_casefold"
        )
    )

    status, category_id = category_service.add_category("Food")

    assert status == CategoryStatus.EXISTS
    assert category_id is None

    category_service.categories_manager.find_categories.assert_called_once_with(name="Food")
    category_service.categories_manager.add_category.assert_called_once_with("Food")

def test_add_category_successfully(category_service, project_test_db):
    status, category_id = category_service.add_category("Food")

    assert status == CategoryStatus.CREATED
    assert category_id is not None

    categories = get_all_categories(project_test_db)

    assert len(categories) == 1
    assert categories[0]["id"] == category_id
    assert categories[0]["name"] == "Food"

def test_add_category_when_unexpected_integrity_error_occurs(category_service):
    category_service.categories_manager = Mock()
    category_service.categories_manager.find_categories.return_value = []
    category_service.categories_manager.add_category.side_effect = (
        sqlite3.IntegrityError("FOREIGN KEY constraint failed")
    )

    with pytest.raises(sqlite3.IntegrityError):
        category_service.add_category("Food")

    category_service.categories_manager.find_categories.assert_called_once_with(name="Food")
    category_service.categories_manager.add_category.assert_called_once_with("Food")


# pytest test/services/test_add_category.py -v

