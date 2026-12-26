# constants/category_status.py

from enum import Enum


class CategoryStatus(Enum):
    EXISTS = "Category already exists."
    NOT_FOUND = "Category not found."

    # Creation
    CREATED = "Category created successfully."

    # Deletion
    DELETED = "Category deleted successfully."
    DELETE_FAILED = "Failed to delete category."
    HAS_PRODUCTS = "Category has products."
    INVALID_TARGET = "Invalid target category."
    INVALID_NAME = "Invalid category name."
    DATA_CHANGED = "data_changed"
    NO_PRODUCTS_FOUND = "no_products_found"
    PRODUCTS_DELETED = "products_deleted"

    # Update
    NO_PRODUCTS = "No products found in this category."
    PRODUCTS_UPDATED = "Products updated successfully."
    UPDATE_FAILED = "Failed to update products."
    VALUE_ALREADY_SET = "Category name is already set."
    UPDATED = "Category updated successfully."
    CATEGORY_UPDATE_FAILED = "Failed to update category."