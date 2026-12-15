# constants/product_status.py

from enum import Enum


class ProductStatus(Enum):
    # Creation
    CREATED = "Product created successfully."
    EXISTING_PRODUCT = "existing_product"

    # Updates
    UPDATED = "Product updated successfully."
    QUANTITY_UPDATED = "quantity_updated"
    VALUE_ALREADY_SET = "The product already has this value."
    UPDATE_FAILED = "Error: Product update failed."

    # Deletion
    DELETED = "Product deleted successfully."
    DELETE_FAILED = "Error: Product deletion failed."

    # Errors
    PRODUCT_NOT_FOUND = "Error: Product not found."
    CATEGORY_NOT_FOUND = "Error: Category not found."

    