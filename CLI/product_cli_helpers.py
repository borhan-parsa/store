# CLI/product_cli_helpers.py

from constants.product_fields import PRODUCT_FIELDS, EDITABLE_PRODUCT_FIELDS
from CLI.cli_helpers import CLIHelpers

class ProductCLIHelpers(CLIHelpers):
    def __init__(self, product_service):
        self.product_service = product_service
    
    def get_category_id(self):
        categories = self.product_service.show_categories()

        print("Available categories:")
        for category in categories:
            print(f'{category["id"]}. {category["name"]}')

        while True:
            category_name = self.get_input(
                "Category name (leave empty for no category): ",
                required=False,
            )

            if category_name is None:
                return None

            for category in categories:
                if category["name"].casefold() == category_name.casefold():
                    return category["id"]

            print("Category not found. Please enter a valid category name.")
    
    def get_product_input(self):
        name = self.get_input("Product name: ")

        price = self.get_input(
            "Product price: ",
            value_type=float,
            min_value=0,
        )

        quantity = self.get_input(
            "Product quantity: ",
            value_type=int,
            min_value=0,
        )

        category_id = self.get_category_id()

        return name, price, quantity, category_id
    
    def get_edit_value(self, column_name):
        if column_name == "category_id":
            return self.get_category_id()

        field_config = PRODUCT_FIELDS[column_name]

        return self.get_input(
            f"Enter new value for {column_name}: ",
            value_type=field_config["type"],
            required=field_config["required"],
            min_value=field_config.get("min_value"),
        )
    
    
    def get_edit_field(self):
        print("Editable fields:", ", ".join(EDITABLE_PRODUCT_FIELDS))

        column_name = self.get_input(
            "Which field do you want to edit? "
        )

        if column_name not in EDITABLE_PRODUCT_FIELDS:
            print("Invalid field.")
            return None

        return column_name
    

    def confirm_product(self, product_id):
        product = self.product_service.find_product_by_id(product_id)

        if product is None:
            print("Product not found.")
            return False

        for key in product.keys():
            print(f"{key}: {product[key]}")

        confirm = self.get_input(
            "Is this the product you want to edit? (y/n): "
        ).strip().casefold()

        return confirm == "y"

    def get_existing_product_action(self, products):
        print(
            "Products with this name and category already exist."
        )

        self.display_items(products)

        while True:
            choice = input(
                "Do you want to edit an existing product "
                "or add a new one? (edit/new): "
            ).strip().lower()

            if choice in ("new", "edit"):
                return choice

            print("Invalid choice. Please enter 'new' or 'edit'.")

