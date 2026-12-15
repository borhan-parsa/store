# managers/categories_manager

from managers.base_manager import BaseManager
from constants.sentinels import UNSET


class CategoriesManager(BaseManager):
    table_name = "categories"

    
    def get_search_conditions(self, name= UNSET, category_id= UNSET):
        conditions = []
        params = []

        if name is not UNSET:
            conditions.append("CASEFOLD(name) = CASEFOLD(?)")
            params.append(name)

        if category_id is not UNSET:
            conditions.append("id = ?")
            params.append(category_id)

        if conditions:
            return " WHERE " + " AND ".join(conditions), params

        return "", []
    
    def find_categories(self, name=UNSET, category_id=UNSET):
        query = f"SELECT * FROM {self.table_name}"

        filters, params = self.get_search_conditions(name, category_id)

        query += filters

        return self.fetch_all(query, params)
    
    def add_category(self, name):
        query = f"INSERT INTO {self.table_name} (name) VALUES (?)"
        params = (name,)

        return self.execute_query(
            query,
            params,
            lambda cursor: cursor.lastrowid
        )



# python -m managers.categories_manager
        