
# test/cli/test_add_category.py

import pytest

from constants.category_status import CategoryStatus


def test_add_category_successfully(category_cli, capsys):
    category_cli.helpers.get_input.return_value = "Food"

    category_cli.category_service.add_category.return_value = (
        CategoryStatus.CREATED,
        5,
    )

    category_cli.add_category_cli()

    output = capsys.readouterr().out

    assert "Category created successfully." in output
    assert "ID: 5" in output
    assert "Name: Food" in output

    category_cli.helpers.get_input.assert_called_once_with("Category name: ")
    category_cli.category_service.add_category.assert_called_once_with("Food")

@pytest.mark.parametrize(
    "category_name, status",
    [
        ("Food", CategoryStatus.EXISTS),
        ("Food@123", CategoryStatus.INVALID_NAME),
    ],
)
def test_add_category_when_creation_fails(category_cli, capsys, category_name, status):
    category_cli.helpers.get_input.return_value = category_name
    category_cli.category_service.add_category.return_value = (status, None)

    category_cli.add_category_cli()

    output = capsys.readouterr().out

    assert status.value in output
    assert "Category created successfully." not in output

    category_cli.helpers.get_input.assert_called_once_with("Category name: ")
    category_cli.category_service.add_category.assert_called_once_with(category_name)

# pytest test/cli/test_add_category.py -v -s
