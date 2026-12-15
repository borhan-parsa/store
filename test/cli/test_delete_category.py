
# test/cli/test_cli.py

import pytest
from unittest.mock import Mock, call

from CLI.category_cli import CategoryCLI
from constants.category_status import CategoryStatus
from constants.category_delete_action import CategoryDeleteAction


def setup_category_with_products(category_cli):
    category_cli.category_service.find_categories.return_value = [
        {"id": 1, "name": "Food"}
    ]

    category_cli.category_service.get_category_and_products.return_value = (
        CategoryStatus.HAS_PRODUCTS,
        [{"name": "Food"}],
        [
            {"name": "Apple", "sku": "A001"},
            {"name": "Banana", "sku": "B001"},
        ],
        [10, 20],
    )


def setup_category_without_products(category_cli):
    category_cli.category_service.find_categories.return_value = [
        {"id": 1, "name": "Food"}
    ]

    category_cli.category_service.get_category_and_products.return_value = (
        CategoryStatus.NO_PRODUCTS,
        [{"name": "Food"}],
        [],
        [],
    )


# Tests start here


# 1. Initial category lookup


def test_delete_category_when_no_categories_exist(category_cli, capsys):
    category_cli.category_service.find_categories.return_value = []

    category_cli.delete_category_cli()

    assert "No categories found." in capsys.readouterr().out
    category_cli.helpers.display_items.assert_not_called()
    category_cli.helpers.get_input.assert_not_called()
    category_cli.category_service.delete_category.assert_not_called()


def test_delete_category_when_category_not_found(category_cli, capsys):
    category_cli.category_service.find_categories.return_value = [
        {"id": 1, "name": "Food"},
    ]

    category_cli.category_service.get_category_and_products.return_value = (
        CategoryStatus.NOT_FOUND,
        None,
        None,
        None,
    )

    category_cli.helpers.get_input.return_value = 999

    category_cli.delete_category_cli()

    output = capsys.readouterr().out

    assert CategoryStatus.NOT_FOUND.value in output
    category_cli.helpers.display_items.assert_called_once()
    category_cli.helpers.get_input.assert_called_once()
    category_cli.category_service.delete_category.assert_not_called()


# 2. Delete category without products


def test_delete_category_without_products(category_cli):
    setup_category_without_products(category_cli)

    category_cli.category_service.delete_category.return_value = CategoryStatus.DELETED

    inputs = iter([1, "y"])
    category_cli.helpers.get_input.side_effect = lambda *args, **kwargs: next(inputs)

    category_cli.delete_category_cli()

    category_cli.category_service.delete_category.assert_called_once_with(
        category_id=1,
        expected_category_name="Food",
        action=CategoryDeleteAction.DELETE_CATEGORY_AND_PRODUCTS,
        expected_product_ids=[],
        new_category_id=None,
        new_category_name=None,
    )


# 3. Delete category with products


@pytest.mark.parametrize(
    "inputs, action, new_category_id, new_category_name",
    [
        (
            [1, "1", "y"],
            CategoryDeleteAction.DELETE_CATEGORY_AND_PRODUCTS,
            None,
            None,
        ),
        (
            [1, "2", "y"],
            CategoryDeleteAction.SET_NULL,
            None,
            None,
        ),
        (
            [1, "3", 2, "y"],
            CategoryDeleteAction.MOVE_TO_EXISTING,
            2,
            None,
        ),
        (
            [1, "4", "New Category", "y"],
            CategoryDeleteAction.MOVE_TO_NEW,
            None,
            "New Category",
        ),
    ],
)
def test_delete_category_with_products(
    category_cli, inputs, action, new_category_id, new_category_name
):
    setup_category_with_products(category_cli)

    if action == CategoryDeleteAction.MOVE_TO_EXISTING:
        category_cli.category_service.find_categories.side_effect = [
            [{"id": 1, "name": "Food"}],
            [
                {"id": 1, "name": "Food"},
                {"id": 2, "name": "Drinks"},
            ],
        ]

    input_iterator = iter(inputs)
    category_cli.helpers.get_input.side_effect = (
        lambda *args, **kwargs: next(input_iterator)
    )

    category_cli.category_service.delete_category.return_value = CategoryStatus.DELETED

    category_cli.delete_category_cli()

    if action == CategoryDeleteAction.MOVE_TO_EXISTING:
        category_cli.helpers.display_items.assert_any_call(
            [{"id": 2, "name": "Drinks"}]
        )

    category_cli.category_service.delete_category.assert_called_once_with(
        category_id=1,
        expected_category_name="Food",
        action=action,
        expected_product_ids=[10, 20],
        new_category_id=new_category_id,
        new_category_name=new_category_name,
    )


# 4. Early exits and cancellation


def test_delete_category_with_invalid_action(category_cli, capsys):
    setup_category_with_products(category_cli)

    inputs = iter([1, "invalid"])
    category_cli.helpers.get_input.side_effect = lambda *args, **kwargs: next(inputs)

    category_cli.delete_category_cli()

    assert "Invalid choice." in capsys.readouterr().out
    category_cli.category_service.delete_category.assert_not_called()


def test_delete_category_when_no_other_categories_available(category_cli, capsys):
    setup_category_with_products(category_cli)

    inputs = iter([1, "3"])
    category_cli.helpers.get_input.side_effect = lambda *args, **kwargs: next(inputs)

    category_cli.delete_category_cli()

    assert "No other categories available." in capsys.readouterr().out
    category_cli.category_service.delete_category.assert_not_called()
    category_cli.helpers.get_input.assert_has_calls([
        call("Enter category ID: ", value_type=int, min_value=1),
        call("Enter your choice: "),
    ])


def test_delete_category_when_user_cancels(category_cli, capsys):
    setup_category_with_products(category_cli)

    inputs = iter([1, "2", "n"])
    category_cli.helpers.get_input.side_effect = lambda *args, **kwargs: next(inputs)

    category_cli.delete_category_cli()

    assert "Deletion cancelled." in capsys.readouterr().out
    category_cli.category_service.delete_category.assert_not_called()


# 5. Output and service status


def test_delete_category_displays_products_and_skus(category_cli, capsys):
    setup_category_with_products(category_cli)

    inputs = iter([1, "1", "y"])
    category_cli.helpers.get_input.side_effect = lambda *args, **kwargs: next(inputs)

    category_cli.delete_category_cli()

    output = capsys.readouterr().out

    assert "Apple (SKU: A001)" in output
    assert "Banana (SKU: B001)" in output


@pytest.mark.parametrize(
    "service_status",
    [
        CategoryStatus.DELETED,
        CategoryStatus.DATA_CHANGED,
        CategoryStatus.DELETE_FAILED,
        CategoryStatus.INVALID_TARGET,
        CategoryStatus.INVALID_NAME,
    ],
)
def test_delete_category_displays_service_status(category_cli, capsys, service_status):
    setup_category_without_products(category_cli)

    category_cli.category_service.delete_category.return_value = service_status

    inputs = iter(["1", "y"])
    category_cli.helpers.get_input.side_effect = lambda *args, **kwargs: next(inputs)

    category_cli.delete_category_cli()

    assert service_status.value in capsys.readouterr().out
    category_cli.category_service.delete_category.assert_called_once()


# pytest test/cli/test_delete_category.py -v -s
