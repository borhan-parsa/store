# services/category_service.py

import sqlite3
import re

from core.transaction import transaction
from core.database import Database
from managers.categories_manager import CategoriesManager
from managers.products_manager import ProductsManager
from constants.category_status import CategoryStatus
from constants.category_delete_action import CategoryDeleteAction
from config import STORE_DATABASE_PATH
from constants.sentinels import UNSET


class CategoryOperationError(Exception):
    pass

class CategoryService:
    def __init__(self, db_path=STORE_DATABASE_PATH):
        self.categories_manager = CategoriesManager(db_path)
        self.products_manager = ProductsManager(db_path)


    def find_categories(self, name=UNSET, category_id=UNSET):
        return self.categories_manager.find_categories(
            name=name,
            category_id=category_id,
        )


    def _is_valid_category_name(self, name):
        if not isinstance(name, str) or not name.strip():
            return False

        pattern = r"^[a-zA-Z0-9\u0600-\u06FF\s().&_-]+$"

        return bool(re.fullmatch(pattern, name))

    
    def add_category(self, name):
        if not self._is_valid_category_name(name):
            return CategoryStatus.INVALID_NAME, None

        existing_categories = self.categories_manager.find_categories(name=name)
        if existing_categories:
            return CategoryStatus.EXISTS, None

        try:
            category_id = self.categories_manager.add_category(name)
        except sqlite3.IntegrityError as error:
            if "idx_categories_name_casefold" in str(error):
                return CategoryStatus.EXISTS, None
            raise

        return CategoryStatus.CREATED, category_id
        
    
    def delete_category_products(self, category_id):
        if not self.categories_manager.find_categories(
            category_id=category_id
        ):
            return CategoryStatus.NOT_FOUND

        products = self.products_manager.find_products(
            category_id=category_id
        )

        if not products:
            return CategoryStatus.NO_PRODUCTS_FOUND

        deleted_count = self.products_manager.delete_by_category_id(
            category_id
        )

        if deleted_count == len(products):
            return CategoryStatus.PRODUCTS_DELETED

        return CategoryStatus.DELETE_FAILED
    
    def _validate_category_transfer(self, old_category_id, new_category_id=None):
        if new_category_id is not None:
            if old_category_id == new_category_id:
                return CategoryStatus.INVALID_TARGET

            if self.categories_manager.find_by_id(new_category_id) is None:
                return CategoryStatus.NOT_FOUND

        if self.categories_manager.find_by_id(old_category_id) is None:
            return CategoryStatus.NOT_FOUND

        return True

    def change_products_category(
    self,
    old_category_id,
    new_category_id=None,):
                
        validation = self._validate_category_transfer(
            old_category_id,
            new_category_id,
        )

        if validation is not True:
            return validation

        products = self.products_manager.find_products(
            category_id=old_category_id
        )

        if not products:
            return CategoryStatus.NO_PRODUCTS

        updated_count = self.products_manager.update_record(
            target_column="category_id",
            new_value=new_category_id,
            filter_column="category_id",
            filter_value=old_category_id,
        )

        if updated_count == len(products):
            return CategoryStatus.PRODUCTS_UPDATED

        return CategoryStatus.UPDATE_FAILED
    
    def _handle_category_change_action(
        self,
        old_category_id,
        action,
        new_category_id=None,
        new_category_name=None,
    ):
        if not isinstance(action, CategoryDeleteAction):
            raise ValueError("Invalid category change action.")

        if action == CategoryDeleteAction.MOVE_TO_EXISTING:
            if new_category_id is None:
                return CategoryStatus.INVALID_TARGET

            status = self.change_products_category(
                old_category_id,
                new_category_id,
            )

            if status == CategoryStatus.UPDATE_FAILED:
                raise CategoryOperationError

            return status
        
        elif action == CategoryDeleteAction.SET_NULL:
            status = self.change_products_category(old_category_id)

            if status == CategoryStatus.UPDATE_FAILED:
                raise CategoryOperationError

            return status

        elif action == CategoryDeleteAction.MOVE_TO_NEW:
            status, new_category_id = self.add_category(new_category_name)

            if status != CategoryStatus.CREATED:
                return status

            status = self.change_products_category(
                old_category_id,
                new_category_id,
            )

            if status != CategoryStatus.PRODUCTS_UPDATED:
                raise CategoryOperationError

            return status

        # just deleting the products not category
        elif action == CategoryDeleteAction.DELETE_CATEGORY_AND_PRODUCTS:
            status = self.delete_category_products(old_category_id)

            if status == CategoryStatus.DELETE_FAILED:
                raise CategoryOperationError

            return status

    def get_category_and_products(self, category_id):
        category = self.categories_manager.find_categories(
            category_id=category_id
        )

        if not category:
            return CategoryStatus.NOT_FOUND, None, None, None

        products = self.products_manager.find_products(
            category_id=category_id
        )

        product_ids = [product["id"] for product in products]

        if products:
            return CategoryStatus.HAS_PRODUCTS, category, products, product_ids

        return CategoryStatus.NO_PRODUCTS, category, products, product_ids
    
    def _validate_category_snapshot(
        self,
        category_id,
        expected_category_name,
        expected_product_ids,
    ):
        status, category, products, product_ids = (
            self.get_category_and_products(category_id)
        )

        if status == CategoryStatus.NOT_FOUND:
            return status, None, None

        if category[0]["name"] != expected_category_name:
            return CategoryStatus.DATA_CHANGED, None, None

        if set(product_ids) != set(expected_product_ids):
            return CategoryStatus.DATA_CHANGED, None, None

        return status, category, products

    def delete_category(
        self,
        category_id,
        expected_category_name,
        action,
        expected_product_ids,
        new_category_id=None,
        new_category_name=None,
    ):
        if not isinstance(action, CategoryDeleteAction):
            raise ValueError("Invalid category deletion action.")

        try:
            with transaction(
                self.categories_manager,
                self.products_manager,
            ):
                status, _, products = self._validate_category_snapshot(
                    category_id,
                    expected_category_name,
                    expected_product_ids,
                )

                if status in (
                    CategoryStatus.NOT_FOUND,
                    CategoryStatus.DATA_CHANGED,
                ):
                    return status

                if products:
                    status = self._handle_category_change_action(
                        category_id,
                        action,
                        new_category_id,
                        new_category_name,
                    )

                    if status not in (
                        CategoryStatus.PRODUCTS_DELETED,
                        CategoryStatus.PRODUCTS_UPDATED,
                    ):
                        return status

                deleted_count = self.categories_manager.delete_by_id(
                    category_id
                )

                if deleted_count != 1:
                    raise CategoryOperationError

                return CategoryStatus.DELETED

        except CategoryOperationError:
            return CategoryStatus.DELETE_FAILED

        except sqlite3.Error:
            return CategoryStatus.DELETE_FAILED

    def _validate_category_name_change(
        self,
        category_id,
        current_name,
        new_name,
    ):
        if current_name == new_name:
            return CategoryStatus.VALUE_ALREADY_SET

        existing_categories = self.find_categories(name=new_name)

        if any(
            category["id"] != category_id
            for category in existing_categories
        ):
            return CategoryStatus.EXISTS

        return None

    def _validate_category_state(
        self,
        category_id,
        expected_category_name,
    ):
        categories = self.find_categories(category_id=category_id)

        if not categories:
            return CategoryStatus.NOT_FOUND

        current_name = categories[0]["name"]

        if current_name != expected_category_name:
            return CategoryStatus.DATA_CHANGED

        return current_name
     

    def edit_category(
        self,
        category_id,
        expected_category_name,
        new_name,
    ):
        if not self._is_valid_category_name(new_name):
            return CategoryStatus.INVALID_NAME

        try:
            with transaction(self.categories_manager):
                current_name = self._validate_category_state(
                    category_id,
                    expected_category_name,
                )

                if current_name in (
                    CategoryStatus.NOT_FOUND,
                    CategoryStatus.DATA_CHANGED,
                ):
                    return current_name

                status = self._validate_category_name_change(
                    category_id,
                    current_name,
                    new_name,
                )

                if status is not None:
                    return status

                updated_count = self.categories_manager.update_category_name(
                    category_id,
                    new_name,
                )

                if updated_count != 1:
                    raise CategoryOperationError

                return CategoryStatus.UPDATED

        except CategoryOperationError:
            return CategoryStatus.CATEGORY_UPDATE_FAILED

        except sqlite3.IntegrityError as error:
            if "idx_categories_name_casefold" in str(error):
                return CategoryStatus.EXISTS

            return CategoryStatus.CATEGORY_UPDATE_FAILED

        except sqlite3.Error:
            return CategoryStatus.CATEGORY_UPDATE_FAILED