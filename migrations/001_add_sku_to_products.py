# migrations/001_add_sku_to_products.py

def add_sku_column(db):
    db.run_query(
        "ALTER TABLE products ADD COLUMN sku TEXT"
    )

    products = db.run_query(
        "SELECT id FROM products ORDER BY id"
    ).fetchall()

    for product in products:
        sku = f"PRD-{product['id']:06d}"

        db.run_query(
            "UPDATE products SET sku = ? WHERE id = ?",
            (sku, product["id"]),
        )


migration = {
    "name": "001_add_sku_to_products",
    "function": add_sku_column,
}
