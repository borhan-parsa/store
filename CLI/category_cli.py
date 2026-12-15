# CLI/category_cli.py

from services.category_service import CategoryService
from CLI.cli_helpers import CLIHelpers
from constants.category_delete_action import CategoryDeleteAction
from constants.category_status import CategoryStatus


def menu_command(name):
    def decorator(func):
        func.menu_name = name
        return func
    return decorator


class CategoryCLI:
    def __init__(self):
        self.category_service = CategoryService()
        self.helpers = CLIHelpers()

    # Add category


    @menu_command("Add category")
    def add_category_cli(self):
        category_name = self.helpers.get_input("Category name: ")

        status, category_id = self.category_service.add_category(category_name)

        if status == CategoryStatus.CREATED:
            print("Category created successfully.")
            print(f"ID: {category_id}")
            print(f"Name: {category_name}")
        else:
            print(status.value)


    # Show categories
    @menu_command("Show categories")
    def show_categories_cli(self):
        categories = self.category_service.find_categories()
        self.helpers.display_items(categories)


    # Delete category
    @menu_command("Delete category")
    def delete_category_cli(self):
        categories = self.category_service.find_categories()

        if not categories:
            print("No categories found.")
            return

        self.helpers.display_items(categories)

        category_id = self.helpers.get_input(
            "Enter category ID: ",
            value_type=int,
            min_value=1,
        )

        status, category, products, product_ids = (
            self.category_service.get_category_and_products(category_id)
        )

        if status == CategoryStatus.NOT_FOUND:
            print(status.value)
            return

        print(f"\nCategory: {category[0]['name']}")

        if status == CategoryStatus.NO_PRODUCTS:
            print(status.value)
            action = CategoryDeleteAction.DELETE_CATEGORY_AND_PRODUCTS

        else:
            print(f"Found {len(products)} products in this category:")

            for product in products:
                print(f"- {product['name']} (SKU: {product['sku']})")

            print("\nWhat would you like to do with this category?")
            print("1. Delete products and category")
            print("2. Remove category from products")
            print("3. Move products to an existing category")
            print("4. Move products to a new category")

            choice = self.helpers.get_input("Enter your choice: ").strip()

            actions = {
                "1": CategoryDeleteAction.DELETE_CATEGORY_AND_PRODUCTS,
                "2": CategoryDeleteAction.SET_NULL,
                "3": CategoryDeleteAction.MOVE_TO_EXISTING,
                "4": CategoryDeleteAction.MOVE_TO_NEW,
            }

            action = actions.get(choice)

            if action is None:
                print("Invalid choice.")
                return
    
        new_category_id = None
        new_category_name = None

        if action == CategoryDeleteAction.MOVE_TO_EXISTING:
            available_categories = [
                item
                for item in self.category_service.find_categories()
                if item["id"] != category_id
            ]

            if not available_categories:
                print("No other categories available.")
                return

            self.helpers.display_items(available_categories)

            new_category_id = self.helpers.get_input(
                "Enter destination category ID: ",
                value_type=int,
                min_value=1,
            )

        elif action == CategoryDeleteAction.MOVE_TO_NEW:
            new_category_name = self.helpers.get_input(
                "Enter the new category name: "
            ).strip()

        confirm = self.helpers.get_input(
            "Are you sure you want to delete this category? (y/n): "
        ).strip().lower()

        if confirm != "y":
            print("Deletion cancelled.")
            return

        delete_status = self.category_service.delete_category(
            category_id=category_id,
            expected_category_name=category[0]["name"],
            action=action,
            expected_product_ids=product_ids,
            new_category_id=new_category_id,
            new_category_name=new_category_name,
        )

        print(delete_status.value)

        