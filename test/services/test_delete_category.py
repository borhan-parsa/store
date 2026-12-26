# test/services/test_delete_category.py

import sqlite3
import pytest

from core.database import Database
from services.category_service import CategoryService
from services.product_service import ProductService
from constants.product_status import ProductStatus
from constants.category_status import CategoryStatus
from constants.category_delete_action import CategoryDeleteAction
from test.helpers.category_helpers import create_category_with_products, create_default_category_with_products, get_category_and_products, assert_category_product_membership, get_category_by_name

def test_delete_empty_category(category_service, project_test_db):
    category_id, category_name, product_ids = create_category_with_products(
        project_test_db,
        "Food",
        [],
    )

    status = category_service.delete_category(
        category_id=category_id,
        expected_category_name=category_name,
        action=CategoryDeleteAction.DELETE_PRODUCTS,
        expected_product_ids=product_ids,
    )

    assert status == CategoryStatus.DELETED


def test_delete_category_with_products(category_service, project_test_db):
    category_id, category_name, product_ids = (
        create_default_category_with_products(project_test_db)
    )

    status = category_service.delete_category(
        category_id=category_id,
        expected_category_name=category_name,
        action=CategoryDeleteAction.DELETE_PRODUCTS,
        expected_product_ids=product_ids,
    )

    assert status == CategoryStatus.DELETED

    remaining_category, remaining_products = get_category_and_products(
        project_test_db,
        category_id=category_id,
    )

    assert remaining_products == []
    assert remaining_category is None


def test_delete_category_set_null(category_service, project_test_db):
    category_id, category_name, product_ids = (
        create_default_category_with_products(project_test_db)
    )

    status = category_service.delete_category(
        category_id=category_id,
        expected_category_name=category_name,
        action=CategoryDeleteAction.SET_NULL,
        expected_product_ids=product_ids,
    )

    assert status == CategoryStatus.DELETED

    remaining_category, remaining_products = get_category_and_products(
        project_test_db,
        category_id=category_id,
        product_ids=product_ids,
    )

    assert len(remaining_products) == 2
    assert all(product["category_id"] is None for product in remaining_products)
    assert remaining_category is None


def test_delete_category_move_to_existing(category_service, project_test_db):
    category_id, category_name, product_ids = (
        create_default_category_with_products(project_test_db)
    )

    target_category_id, _, _ = create_category_with_products(
        project_test_db,
        "Fruits",
        [],
    )

    status = category_service.delete_category(
        category_id=category_id,
        expected_category_name=category_name,
        action=CategoryDeleteAction.MOVE_TO_EXISTING,
        expected_product_ids=product_ids,
        new_category_id=target_category_id,
    )

    assert status == CategoryStatus.DELETED

    remaining_category, remaining_products = get_category_and_products(
        project_test_db,
        category_id=category_id,
        product_ids=product_ids,
    )

    assert len(remaining_products) == 2
    assert all(
        product["category_id"] == target_category_id
        for product in remaining_products
    )
    assert remaining_category is None


def test_delete_category_move_to_new(category_service, project_test_db):
    category_id, category_name, product_ids = (
        create_default_category_with_products(project_test_db)
    )

    status = category_service.delete_category(
        category_id=category_id,
        expected_category_name=category_name,
        action=CategoryDeleteAction.MOVE_TO_NEW,
        expected_product_ids=product_ids,
        new_category_name="Fruits",
    )

    assert status == CategoryStatus.DELETED

    remaining_category, remaining_products = get_category_and_products(
        project_test_db,
        category_id=category_id,
        product_ids=product_ids,
    )

    new_category = get_category_by_name(project_test_db, "Fruits")

    assert len(remaining_products) == 2
    assert new_category is not None
    assert all(
        product["category_id"] == new_category["id"]
        for product in remaining_products
    )
    assert remaining_category is None


def test_delete_nonexistent_category(category_service):
    status = category_service.delete_category(
        category_id=999,
        expected_category_name=None,
        action=CategoryDeleteAction.DELETE_PRODUCTS,
        expected_product_ids=[],
    )

    assert status == CategoryStatus.NOT_FOUND


def test_delete_category_when_products_changed(category_service, project_test_db):
    category_id, category_name, product_ids = (
        create_default_category_with_products(project_test_db)
    )

    with Database(project_test_db) as db:
        db.run_query(
            """
            INSERT INTO products (
                name, price, quantity, category_id, sku
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            ("Banana", 12, 4, category_id, "TEST-003"),
        )

    status = category_service.delete_category(
        category_id=category_id,
        expected_category_name=category_name,
        action=CategoryDeleteAction.DELETE_PRODUCTS,
        expected_product_ids=product_ids,
    )

    assert status == CategoryStatus.DATA_CHANGED

    remaining_category, remaining_products = get_category_and_products(
        project_test_db,
        category_id=category_id,
    )

    assert_category_product_membership(
        remaining_category,
        remaining_products,
        category_id,
        expected_product_count=3,
    )


def test_delete_category_with_invalid_action(category_service, project_test_db):
    category_id, category_name, product_ids = create_category_with_products(
        project_test_db,
        "Food",
        [],
    )

    with pytest.raises(ValueError):
        category_service.delete_category(
            category_id=category_id,
            expected_category_name=category_name,
            action="invalid_action",
            expected_product_ids=product_ids,
        )


@pytest.mark.parametrize(
    "new_category_id, expected_status",
    [
        (999, CategoryStatus.NOT_FOUND),
        ("same_category", CategoryStatus.INVALID_TARGET),
    ],
)
def test_delete_category_move_to_invalid_target(
    category_service,
    project_test_db,
    new_category_id,
    expected_status,
):
    category_id, category_name, product_ids = (
        create_default_category_with_products(project_test_db)
    )

    if new_category_id == "same_category":
        new_category_id = category_id

    status = category_service.delete_category(
        category_id=category_id,
        expected_category_name=category_name,
        action=CategoryDeleteAction.MOVE_TO_EXISTING,
        expected_product_ids=product_ids,
        new_category_id=new_category_id,
    )

    assert status == expected_status

    remaining_category, remaining_products = get_category_and_products(
        project_test_db,
        category_id=category_id,
        product_ids=product_ids,
    )

    assert_category_product_membership(
        remaining_category,
        remaining_products,
        category_id,
        expected_product_count=2,
    )


def test_delete_category_move_to_duplicate_new_category(category_service, project_test_db):
    category_id, category_name, product_ids = (
        create_default_category_with_products(project_test_db)
    )

    existing_category_id, new_category_name, _ = create_category_with_products(
        project_test_db,
        "Fruits",
        [],
    )

    status = category_service.delete_category(
        category_id=category_id,
        expected_category_name=category_name,
        action=CategoryDeleteAction.MOVE_TO_NEW,
        expected_product_ids=product_ids,
        new_category_name=new_category_name,
    )

    assert status == CategoryStatus.EXISTS

    remaining_category, remaining_products = get_category_and_products(
        project_test_db,
        category_id=category_id,
        product_ids=product_ids,
    )

    with Database(project_test_db) as db:
        cursor = db.run_query(
            "SELECT id FROM categories WHERE id IN (?, ?)",
            (category_id, existing_category_id),
        )
        remaining_categories = cursor.fetchall()

    assert_category_product_membership(
        remaining_category,
        remaining_products,
        category_id,
        expected_product_count=2,
    )
    assert len(remaining_categories) == 2


def test_delete_category_move_to_new_rolls_back_on_update_failure(
    category_service,
    project_test_db,
    monkeypatch,
):
    category_id, category_name, product_ids = (
        create_default_category_with_products(project_test_db)
    )

    new_category_name = "Fruits"

    def fail_category_change(*args, **kwargs):
        return CategoryStatus.UPDATE_FAILED

    monkeypatch.setattr(
        category_service,
        "change_products_category",
        fail_category_change,
    )

    status = category_service.delete_category(
        category_id=category_id,
        expected_category_name=category_name,
        action=CategoryDeleteAction.MOVE_TO_NEW,
        expected_product_ids=product_ids,
        new_category_name=new_category_name,
    )

    assert status == CategoryStatus.DELETE_FAILED

    old_category, remaining_products = get_category_and_products(
        project_test_db,
        category_id=category_id,
        product_ids=product_ids,
    )

    new_category = get_category_by_name(project_test_db, new_category_name)

    assert_category_product_membership(
        old_category,
        remaining_products,
        category_id,
        expected_product_count=2,
    )
    assert new_category is None


def test_delete_category_rolls_back_if_category_deletion_fails(
    category_service,
    project_test_db,
    monkeypatch,
):
    category_id, category_name, product_ids = (
        create_default_category_with_products(project_test_db)
    )

    def fail_category_deletion(*args, **kwargs):
        return 0

    monkeypatch.setattr(
        category_service.categories_manager,
        "delete_by_id",
        fail_category_deletion,
    )

    status = category_service.delete_category(
        category_id=category_id,
        expected_category_name=category_name,
        action=CategoryDeleteAction.DELETE_PRODUCTS,
        expected_product_ids=product_ids,
    )

    assert status == CategoryStatus.DELETE_FAILED

    remaining_category, remaining_products = get_category_and_products(
        project_test_db,
        category_id=category_id,
        product_ids=product_ids,
    )

    assert_category_product_membership(
        remaining_category,
        remaining_products,
        category_id,
        expected_product_count=2,
    )

def test_delete_category_when_product_membership_changed(
    category_service,
    project_test_db,
):
    category_id, category_name, product_ids = (
        create_default_category_with_products(project_test_db)
    )

    with Database(project_test_db) as db:
        db.run_query(
            "UPDATE products SET category_id = NULL WHERE id = ?",
            (product_ids[0],),
        )

        db.run_query(
            """
            INSERT INTO products (
                name, price, quantity, category_id, sku
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            ("Banana", 12, 4, category_id, "TEST-003"),
        )

    status = category_service.delete_category(
        category_id=category_id,
        expected_category_name=category_name,
        action=CategoryDeleteAction.DELETE_PRODUCTS,
        expected_product_ids=product_ids,
    )

    assert status == CategoryStatus.DATA_CHANGED

    remaining_category, current_products = get_category_and_products(
        project_test_db,
        category_id=category_id,
    )

    _, original_products = get_category_and_products(
        project_test_db,
        product_ids=product_ids,
    )

    assert len(original_products) == 2
    assert len(current_products) == 2
    assert remaining_category is not None

    # Note: product_ids order is not guaranteed by SQL.
    original_products_by_id = {
        product["id"]: product for product in original_products
    }

    assert original_products_by_id[product_ids[0]]["category_id"] is None
    assert original_products_by_id[product_ids[1]]["category_id"] == category_id

def test_delete_category_rolls_back_on_database_error(
    category_service,
    project_test_db,
    monkeypatch,
):
    category_id, category_name, product_ids = (
        create_default_category_with_products(project_test_db)
    )

    def raise_database_error(*args, **kwargs):
        raise sqlite3.IntegrityError("Simulated database error")

    monkeypatch.setattr(
        category_service.categories_manager,
        "delete_by_id",
        raise_database_error,
    )

    with pytest.raises(sqlite3.IntegrityError):
        category_service.delete_category(
            category_id=category_id,
            expected_category_name=category_name,
            action=CategoryDeleteAction.DELETE_PRODUCTS,
            expected_product_ids=product_ids,
        )

    remaining_category, remaining_products = get_category_and_products(
        project_test_db,
        category_id=category_id,
        product_ids=product_ids,
    )

    assert_category_product_membership(
        remaining_category,
        remaining_products,
        category_id,
        expected_product_count=2,
    )

def test_delete_category_when_name_changed(category_service, project_test_db):
    category_id, expected_category_name, product_ids = (
        create_default_category_with_products(project_test_db)
    )

    with Database(project_test_db) as db:
        db.run_query(
            "UPDATE categories SET name = ? WHERE id = ?",
            ("Groceries", category_id),
        )

    status = category_service.delete_category(
        category_id=category_id,
        expected_category_name=expected_category_name,
        action=CategoryDeleteAction.DELETE_PRODUCTS,
        expected_product_ids=product_ids,
    )

    assert status == CategoryStatus.DATA_CHANGED

    category, products = get_category_and_products(
        project_test_db,
        category_id=category_id,
    )

    assert category["name"] == "Groceries"
    assert len(products) == 2

def test_delete_empty_category_without_action(category_service, project_test_db):
    category_id, category_name, product_ids = create_category_with_products(
        project_test_db,
        "Food",
        [],
    )

    status = category_service.delete_category(
        category_id=category_id,
        expected_category_name=category_name,
        action=None,
        expected_product_ids=product_ids,
    )

    assert status == CategoryStatus.DELETED

# pytest test/services/test_category_service.py -v 


