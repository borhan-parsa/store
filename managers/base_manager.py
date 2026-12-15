# managers/base_manager.py

from core import Database
from config import STORE_DATABASE_PATH



class BaseManager:
    table_name = None

    def __init__(self, db_path=STORE_DATABASE_PATH, db=None):
        self.db_path = db_path
        self.db = db
  
    def execute_query(self, query, params=None, operation=None):
        if self.db is not None:
            cursor = self.db.run_query(query, params)

            if operation:
                return operation(cursor)

            return True

        with Database(self.db_path) as db:
            cursor = db.run_query(query, params)

            if operation:
                return operation(cursor)

            return True
    
    def fetch_all(self, query, params=None):
        operation = lambda cursor: cursor.fetchall()
        return self.execute_query(query, params, operation)

    def fetch_one(self, query, params=None):
        operation = lambda cursor: cursor.fetchone()
        return self.execute_query(query, params, operation)
    
    def find_by_id(self, record_id):
        query = f"SELECT * FROM {self.table_name} WHERE id = ?"
        params = (record_id,)

        return self.fetch_one(query, params)
    
    def delete_by_id(self, record_id):
        query = f"DELETE FROM {self.table_name} WHERE id = ?"
        params = (record_id,)

        return self.execute_query(
            query,
            params,
            operation=lambda cursor: cursor.rowcount,
        )

    def update_record(
        self,
        target_column,
        new_value,
        filter_column,
        filter_value,
    ):
        query = f"""
            UPDATE {self.table_name}
            SET {target_column} = ?
            WHERE {filter_column} = ?
        """

        params = (new_value, filter_value)

        return self.execute_query(
            query,
            params,
            operation=lambda cursor: cursor.rowcount,
        )
    
    