
# test/cli/test_show_categories.py

import pytest

@pytest.mark.parametrize(
    "categories",
    [
        [{"id": 1, "name": "Food"}],
        [],
    ],
)
def test_show_categories(category_cli, categories):
    category_cli.category_service.find_categories.return_value = categories

    category_cli.show_categories_cli()

    category_cli.category_service.find_categories.assert_called_once_with()
    category_cli.helpers.display_items.assert_called_once_with(categories)

# pytest test/cli/test_show_categories.py -v -s
