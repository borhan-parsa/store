# CLI/product_cli.py


from CLI.product_cli_helpers import ProductCLIHelpers
from services.product_service import ProductService
from constants.product_status import ProductStatus


def menu_command(name):
    def decorator(func):
        func.menu_name = name
        return func
    return decorator

class ProductCLI:

    def __init__(self):
        self.product_service = ProductService()
        self.helpers = ProductCLIHelpers(self.product_service)

    @menu_command("Show products")
    def show_products_cli(self):
        products = self.product_service.show_products()
        self.helpers.display_items(products)

    @menu_command("Edit product")
    def edit_product_cli(self):
        product_id = self.helpers.get_input(
            "Enter product ID: ",
            value_type=int,
            min_value=1,
        )

        if not self.helpers.confirm_product(product_id):
            print("Edit cancelled.")
            return

        column_name = self.helpers.get_edit_field()

        if column_name is None:
            return

        new_value = self.helpers.get_edit_value(column_name)

        result = self.product_service.edit_product(
            product_id,
            column_name,
            new_value,
        )

        print(result.value)

    def handle_existing_product_action(
        self, choice, name, price, quantity, category_id
    ):
        if choice == "new":
            result = self.product_service.create_product(
                name,
                price,
                quantity,
                category_id,
            )
            print(result.value)

        elif choice == "edit":
            self.edit_product_cli()

    @menu_command("Add product")   
    def add_product_cli(self):
        name, price, quantity, category_id = self.helpers.get_product_input()

        result = self.product_service.add_product(
            name,
            price,
            quantity,
            category_id,
        )

        if result in (
            ProductStatus.CREATED,
            ProductStatus.CATEGORY_NOT_FOUND,
        ):
            print(result.value)

        elif result["status"] == ProductStatus.EXISTING_PRODUCT:

            choice = self.helpers.get_existing_product_action(result["products"])

            self.handle_existing_product_action(
                choice,
                name,
                price,
                quantity,
                category_id,
            )

    @menu_command("Delete product")
    def del_product_cli(self):
        product_id = self.helpers.get_input(
            "Enter product ID: ",
            value_type=int,
            min_value=1,
        )

        if not self.helpers.confirm_product(product_id):
            print("Deletion cancelled.")
            return

        result = self.product_service.del_product(product_id)

        print(result.value)


# python -m CLI.product_cli

