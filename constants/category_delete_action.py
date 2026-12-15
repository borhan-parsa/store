# constants/category_delete_action.py

from enum import Enum

class CategoryDeleteAction(Enum):
    DELETE_CATEGORY_AND_PRODUCTS = "delete_category_and_products"
    MOVE_TO_EXISTING = "move_to_existing"
    MOVE_TO_NEW = "move_to_new"
    SET_NULL = "set_null"