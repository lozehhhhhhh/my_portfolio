"""Tests for The Crown Collective data layer.

These tests use a temporary database, so they never touch your real one.
Run them from the project folder with:

    python -m unittest discover -s tests -v
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import database
import receipts
from validation import email_looks_valid, format_money, try_int, try_price


class CrownCollectiveTest(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tmp.name, "test.db")
        self.conn = database.initialise_database(self.db_path)

    def tearDown(self):
        self.conn.close()
        self.tmp.cleanup()

    # -- seeding -----------------------------------------------------------

    def test_seeded_categories_and_admin(self):
        categories = [name for _id, name in database.get_all_categories(self.conn)]
        self.assertEqual(categories, ["Accessories", "Casual", "Formal", "Streetwear"])

        admin = database.find_user_by_email(self.conn, "ADMIN@store.com")
        self.assertIsNotNone(admin)
        self.assertEqual(admin["user_role"], "Admin")
        self.assertEqual(admin["password"], "Admin123")

    def test_seeded_items_have_sizes(self):
        items = database.get_items(self.conn)
        self.assertGreaterEqual(len(items), 10)
        hoodie = [i for i in items if i["item_name"] == "Casual Hoodie"][0]
        sizes = database.get_sizes_for_item(self.conn, hoodie["item_id"])
        self.assertIn(("M", 15), sizes)

    def test_shoe_items_have_numeric_sizes(self):
        items = database.get_items(self.conn)
        shoes = [i for i in items if i["item_name"] in
                 ("Stylish Streetwear Shoes", "Formal Shoe")]
        self.assertEqual(len(shoes), 2)
        for row in shoes:
            sizes = database.get_sizes_for_item(self.conn, row["item_id"])
            self.assertEqual([s for s, _q in sizes], ["6", "7", "8", "9"])

    # -- users -------------------------------------------------------------

    def test_register_and_login_lookup(self):
        user_id = database.create_customer(self.conn, "Test User", "test@example.com", "secret1")
        row = database.find_user_by_email(self.conn, "TEST@EXAMPLE.COM")
        self.assertIsNotNone(row)
        self.assertEqual(row["user_id"], user_id)
        self.assertEqual(row["user_role"], "Customer")
        self.assertEqual(row["password"], "secret1")

    # -- catalogue filtering -------------------------------------------------

    def test_filter_search_and_sort(self):
        casual = database.get_items(self.conn, category_id=database.get_category_id_by_name(self.conn, "Casual"))
        self.assertTrue(all(i["cat_name"] == "Casual" for i in casual))

        found = database.get_items(self.conn, search_text="hoodie")
        self.assertEqual([i["item_name"] for i in found], ["Casual Hoodie"])

        names_desc = [i["item_name"] for i in database.get_items(self.conn, sort_desc=True)]
        self.assertEqual(names_desc, sorted(names_desc, reverse=True))

    # -- cart --------------------------------------------------------------

    def test_add_to_cart_merges_same_item_and_size(self):
        user_id = database.create_customer(self.conn, "Cart User", "cart@example.com", "secret1")
        hoodie_id = database.get_items(self.conn, search_text="Hoodie")[0]["item_id"]

        database.add_to_cart(self.conn, user_id, hoodie_id, "M", 2)
        database.add_to_cart(self.conn, user_id, hoodie_id, "M", 3)

        lines = database.get_cart_lines(self.conn, user_id)
        self.assertEqual(len(lines), 1)
        self.assertEqual(lines[0]["quantity"], 5)
        self.assertEqual(lines[0]["line_total"], 3500.00)

    def test_update_quantity_to_zero_removes_line(self):
        user_id = database.create_customer(self.conn, "Cart User", "cart2@example.com", "secret1")
        hoodie_id = database.get_items(self.conn, search_text="Hoodie")[0]["item_id"]
        database.add_to_cart(self.conn, user_id, hoodie_id, "S", 1)
        cart_id = database.get_cart_lines(self.conn, user_id)[0]["cart_id"]

        database.update_cart_quantity(self.conn, cart_id, 0)
        self.assertEqual(database.get_cart_lines(self.conn, user_id), [])

    # -- checkout / orders ---------------------------------------------------

    def test_place_order_updates_stock_and_clears_cart(self):
        user_id = database.create_customer(self.conn, "Order User", "order@example.com", "secret1")
        blazer_id = database.get_items(self.conn, search_text="Blazer")[0]["item_id"]
        self.assertEqual(database.get_stock(self.conn, blazer_id, "S"), 6)

        database.add_to_cart(self.conn, user_id, blazer_id, "S", 2)
        order = database.place_order(self.conn, user_id, "1 Test Street")

        self.assertEqual(order["total"], 1799.98)
        self.assertEqual(database.get_cart_lines(self.conn, user_id), [])
        self.assertEqual(database.get_stock(self.conn, blazer_id, "S"), 4)

        report = database.get_sales_report(self.conn)
        self.assertIn(("Tailored Blazer", 2, 1799.98), report)

    def test_receipt_text_format(self):
        text = receipts.build_receipt_text(
            order_id=11, order_date="2026/10/07 06:03:33", customer_name="awe",
            delivery_address="mashashaneng",
            lines=[(1, "casual hoodie", "S", 700.00), (2, "Tailored Blazer", "S", 1799.98)],
            total=2499.98)
        self.assertIn("CROWN COLLECTIVE - RECEIPT", text)
        self.assertIn("Order #     : 11", text)
        self.assertIn("1 x casual hoodie (S)  R 700,00", text)
        self.assertIn("2 x Tailored Blazer (S)  R 1799,98", text)
        self.assertIn("TOTAL: R 2499,98", text)
        self.assertIn("Thank you for shopping with us!", text)

    # -- admin operations ------------------------------------------------------

    def test_admin_add_update_delete_item_and_sizes(self):
        casual_id = database.get_category_id_by_name(self.conn, "Casual")
        item_id = database.add_item(self.conn, "Test Cap", casual_id, "A cap.", 199.99, "cap.png")
        self.assertTrue(database.add_item_size(self.conn, item_id, "One Size", 5))
        self.assertFalse(database.add_item_size(self.conn, item_id, "one size", 3))  # duplicate

        database.update_item(self.conn, item_id, "Test Cap v2", casual_id, "Updated.", 249.99, "cap2.png")
        row = database.get_item_by_id(self.conn, item_id)
        self.assertEqual(row["item_name"], "Test Cap v2")
        self.assertEqual(row["price"], 249.99)

        database.delete_item(self.conn, item_id)
        self.assertIsNone(database.get_item_by_id(self.conn, item_id))
        self.assertEqual(database.get_sizes_for_item(self.conn, item_id), [])

    # -- validation helpers ----------------------------------------------------

    def test_validation_helpers(self):
        self.assertTrue(email_looks_valid("a@b.co"))
        self.assertFalse(email_looks_valid("ab.co"))
        self.assertFalse(email_looks_valid("a@bco"))
        self.assertEqual(try_int(" 3 "), 3)
        self.assertIsNone(try_int("abc"))
        self.assertEqual(try_price("12,50"), 12.50)
        self.assertEqual(format_money(1799.98), "R 1799,98")


if __name__ == "__main__":
    unittest.main()
