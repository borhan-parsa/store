# migrations/003_add_casefold_unique_index.py

def add_casefold_unique_index(db):
    db.run_query("""
        CREATE UNIQUE INDEX idx_categories_name_casefold
        ON categories(CASEFOLD(name))
    """)

migration = {
    "name": "003_add_casefold_unique_index",
    "function": add_casefold_unique_index,
}

