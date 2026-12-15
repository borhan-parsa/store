# migrations/002_rebuild_products_table.py

def rebuild_products_table(db):
    products = db.run_query("""
    SELECT id, sku
    FROM products""").fetchall()

    skus = [product["sku"] for product in products]

    if any(sku is None or not sku.strip() for sku in skus):
        raise ValueError("Products contain missing or empty SKUs.")

    if len(skus) != len(set(skus)):
        raise ValueError("Products contain duplicate SKUs.")

    db.run_query("""
        CREATE TABLE products_new (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            quantity INTEGER NOT NULL DEFAULT 0,
            category_id INTEGER,
            sku TEXT NOT NULL UNIQUE,
            FOREIGN KEY(category_id) REFERENCES categories(id)
        )
    """)

    db.run_query("""
        INSERT INTO products_new
            (id, name, price, quantity, category_id, sku)
        SELECT
            id, name, price, quantity, category_id, sku
        FROM products
    """)

    db.run_query("DROP TABLE products")
    db.run_query("ALTER TABLE products_new RENAME TO products")


migration = {
    "name": "002_rebuild_products_table",
    "function": rebuild_products_table,
}
