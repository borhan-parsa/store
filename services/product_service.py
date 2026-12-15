# services/product_service.py

from managers.products_manager import ProductsManager
from constants.product_status import ProductStatus
from constants.product_fields import  EDITABLE_PRODUCT_FIELDS
from config import STORE_DATABASE_PATH
from constants.sentinels import UNSET
from services.category_service import CategoryService


class ProductService:
    def __init__(self, db_path=STORE_DATABASE_PATH):
        self.products_manager = ProductsManager(db_path)
        self.category_service = CategoryService(db_path)

    def find_products(self, name= UNSET, category_id= UNSET):
        return self.products_manager.find_products(
            name=name,
            category_id=category_id,
        )

    # Create
    def add_product(self, name, price, quantity, category_id):
        products = self.products_manager.find_products(
            name=name,
            category_id=category_id,
        )

        if products:
            return {
                "status": ProductStatus.EXISTING_PRODUCT,
                "products": products,
            }

        return self.create_product(name, price, quantity, category_id)

    def create_product(self, name, price, quantity, category_id):
        if (
            category_id is not None
            and not self.category_service.find_categories(category_id=category_id)
        ):
            return ProductStatus.CATEGORY_NOT_FOUND

        self.products_manager.add_product(
            name,
            price,
            quantity,
            category_id,
        )

        return ProductStatus.CREATED
    
    def edit_product(self, product_id, column_name, new_value):
        if column_name not in EDITABLE_PRODUCT_FIELDS:
            raise ValueError("Invalid column name")

        product = self.products_manager.find_by_id(product_id)

        if product is None:
            return ProductStatus.PRODUCT_NOT_FOUND

        if column_name == "category_id" and new_value is not None:
            categories = self.category_service.find_categories(
                category_id=new_value
            )

            if not categories:
                return ProductStatus.CATEGORY_NOT_FOUND

        current_value = product[column_name]

        if current_value == new_value:
            return ProductStatus.VALUE_ALREADY_SET

        rowcount = self.products_manager.edit_product(
            product_id,
            column_name,
            new_value
        )

        if rowcount == 0:
            return ProductStatus.UPDATE_FAILED

        return ProductStatus.UPDATED
        
    def del_product(self, product_id):
        product = self.products_manager.find_by_id(product_id)

        if product is None:
            return ProductStatus.PRODUCT_NOT_FOUND

        rowcount = self.products_manager.delete_by_id(product_id)

        if rowcount == 0:
            return ProductStatus.DELETE_FAILED

        return ProductStatus.DELETED

# python -m services.product_service 

