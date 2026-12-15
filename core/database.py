# core/database.py

import sqlite3

class Database:
    def __init__(self, db_path):
        self.db_path = db_path
        self.connection = None

    def __enter__(self):
        self.connection = sqlite3.connect(self.db_path)
        self.connection.row_factory = sqlite3.Row
        
        self.connection.create_function(
            "CASEFOLD",
            1,
            str.casefold,
            deterministic=True)
        
        self.connection.execute("PRAGMA foreign_keys = ON")

        return self
    
    def begin(self, mode="DEFERRED"):
        allowed_modes = {"DEFERRED", "IMMEDIATE", "EXCLUSIVE"}

        if mode not in allowed_modes:
            raise ValueError("Invalid transaction mode.")

        self.connection.execute(f"BEGIN {mode}")

    def __exit__(self, exc_type, exc_val, exc_tb):
        try:
            if exc_type is None: 
                self.connection.commit()
            else:
                self.connection.rollback()
        finally:
            self.connection.close()

        return False
    
    
    def run_query(self, query, params=None):
        cursor = self.connection.cursor()

        if params is None: 
            cursor.execute(query)
        else:
            cursor.execute(query, params)

        return cursor
        
