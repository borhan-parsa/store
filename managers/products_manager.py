# managers/products_manager.py


import uuid

from managers.base_manager import BaseManager
from constants.product_fields import EDITABLE_PRODUCT_FIELDS
from constants.sentinels import UNSET


 
class ProductsManager(BaseManager):
    table_name = "products"


# Read
    def get_search_conditions(self, name= UNSET, category_id= UNSET):
        conditions = []
        params = []

        if name is not UNSET:
            conditions.append("CASEFOLD(products.name) = CASEFOLD(?)")
            params.append(name)

        if category_id is not UNSET:
            if category_id is None:
                conditions.append("products.category_id IS NULL")
            else:
                conditions.append("products.category_id = ?")
                params.append(category_id)

        if conditions:
            return " WHERE " + " AND ".join(conditions), params

        return "", []

    def find_products(self, name= UNSET, category_id= UNSET):
        query = """
            SELECT
                products.*,
                categories.name AS category_name
            FROM products
            LEFT JOIN categories
                ON products.category_id = categories.id
        """

        filters, params = self.get_search_conditions(name, category_id)

        query += filters

        return self.fetch_all(query, params)
        

    # Create
    def add_product(self, name, price, quantity, category_id):
        query = f"""
            INSERT INTO {self.table_name}
            (name, price, quantity, category_id, sku)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(sku) DO NOTHING
        """

        max_attempts = 5

        for _ in range(max_attempts):
            sku = f"PRD-{uuid.uuid4().hex[:12].upper()}"

            result = self.execute_query(
                query,
                params=(name, price, quantity, category_id, sku),
                operation=lambda cursor: cursor.rowcount,
            )

            if result == 1:
                return True

        raise RuntimeError("Failed to generate a unique SKU after 5 attempts.")
    

    # Update
    def edit_product(self, product_id, column_name, new_value):
        if column_name not in EDITABLE_PRODUCT_FIELDS:
            raise ValueError("Invalid column name")

        return self.update_record(
            column_name,
            new_value,
            "id",
            product_id,
        )

    # Delete
    def delete_by_category_id(self, category_id):
        query = f"DELETE FROM {self.table_name} WHERE category_id = ?"
        params = (category_id,)

        return self.execute_query(
            query,
            params,
            operation=lambda cursor: cursor.rowcount,
        )

if __name__ == "__main__":
    manager = ProductsManager()
    products = manager.find_products()

    for product in products:
        print(dict(product))
     

# python -m managers.products_manager
    
