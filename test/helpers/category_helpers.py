# test/helpers/ctegory_helpers.py

from core.database import Database
from services.category_service import CategoryService


def create_category_with_products(db_path, category_name, products):
    with Database(db_path) as db:
        cursor = db.run_query(
            "INSERT INTO categories (name) VALUES (?)",
            (category_name,),
        )
        category_id = cursor.lastrowid

        product_ids = []

        for product in products:
            cursor = db.run_query(
                """
                INSERT INTO products (
                    name,
                    price,
                    quantity,
                    category_id,
                    sku
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    product["name"],
                    product["price"],
                    product["quantity"],
                    category_id,
                    product["sku"],
                ),
            )

            product_ids.append(cursor.lastrowid)

    return category_id, category_name, product_ids


def create_default_category_with_products(db_path):
    return create_category_with_products(
        db_path,
        "Food",
        [
            {"name": "Apple", "price": 10, "quantity": 5, "sku": "TEST-001"},
            {"name": "Orange", "price": 15, "quantity": 3, "sku": "TEST-002"},
        ],
    )

def get_category_and_products(
    db_path,
    category_id=None,
    product_ids=None,
):
    with Database(db_path) as db:
        cursor = db.run_query(
            "SELECT id FROM categories WHERE id = ?",
            (category_id,),
        )
        category = cursor.fetchone() if category_id is not None else None

        if product_ids is not None:
            placeholders = ", ".join("?" for _ in product_ids)

            cursor = db.run_query(
                f"""
                SELECT id, category_id
                FROM products
                WHERE id IN ({placeholders})
                """,
                tuple(product_ids),
            )

        elif category_id is not None:
            cursor = db.run_query(
                """
                SELECT id, category_id
                FROM products
                WHERE category_id = ?
                """,
                (category_id,),
            )

        else:
            raise ValueError("Either category_id or product_ids is required.")

        products = cursor.fetchall()

    return category, products

def assert_category_product_membership(
    category,
    products,
    category_id,
    expected_product_count,
):
    assert category is not None
    assert len(products) == expected_product_count
    assert all(
        product["category_id"] == category_id
        for product in products
    )

def get_category_by_name(db_path, category_name):
    with Database(db_path) as db:
        cursor = db.run_query(
            "SELECT id FROM categories WHERE name = ?",
            (category_name,),
        )
        return cursor.fetchone()
    
def get_all_categories(db_path):
    with Database(db_path) as db:
        cursor = db.run_query("SELECT id, name FROM categories")
        return cursor.fetchall()
    
