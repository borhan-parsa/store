# scripts/create_tables.py
 
from core import Database
from config import STORE_DATABASE_PATH

def create_tables_func(db_path=STORE_DATABASE_PATH):

    category_table = '''CREATE TABLE IF NOT EXISTS categories(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE)'''

    product_table = '''CREATE TABLE IF NOT EXISTS products(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    name TEXT NOT NULL,

    price REAL NOT NULL,

    quantity INTEGER NOT NULL DEFAULT 0,

    category_id INTEGER,

    FOREIGN KEY(category_id) REFERENCES categories(id),

    UNIQUE(name, category_id))'''

    migration_table = '''CREATE TABLE IF NOT EXISTS migrations(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE)'''

    with Database(db_path) as db:
        db.run_query(category_table)
        db.run_query(product_table)
        db.run_query(migration_table) 

if __name__ == "__main__":
    create_tables_func()

# python -m scripts.create_tables
 