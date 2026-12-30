"""Simple data classes for The Crown Collective.

These mirror the three Delphi classes from the PAT project:
  TUser       -> User
  TItem       -> Item
  TSizeOption -> SizeOption

Each class just stores values and provides a getter method per field,
exactly like the Delphi originals, so the Python objects are easy to
understand and easy to explain.
"""


class User:
    """One account from tbl_users (the person currently logged in)."""

    def __init__(self, user_id, full_name, email, user_role):
        self.user_id = user_id
        self.full_name = full_name
        self.email = email
        self.user_role = user_role  # 'Customer' or 'Admin'

    def get_user_id(self):
        return self.user_id

    def get_full_name(self):
        return self.full_name

    def get_email(self):
        return self.email

    def get_user_role(self):
        return self.user_role


class Item:
    """One row from tbl_items (one clothing item in the catalogue)."""

    def __init__(self, item_id, category_id, price,
                 item_name, category_name, description, image_path):
        self.item_id = item_id
        self.category_id = category_id
        self.price = price
        self.item_name = item_name
        self.category_name = category_name  # looked up in tbl_categories
        self.description = description
        self.image_path = image_path  # file name only, kept in images\

    def get_item_id(self):
        return self.item_id

    def get_category_id(self):
        return self.category_id

    def get_item_name(self):
        return self.item_name

    def get_category_name(self):
        return self.category_name

    def get_description(self):
        return self.description

    def get_price(self):
        return self.price

    def get_image_path(self):
        return self.image_path


class SizeOption:
    """One size and its stock count for the item being looked at."""

    def __init__(self, size_name, stock_qty):
        self.size_name = size_name
        self.stock_qty = stock_qty

    def get_size_name(self):
        return self.size_name

    def get_stock_qty(self):
        return self.stock_qty
