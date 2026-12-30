"""Database layer for The Crown Collective.

This file does ALL the SQLite work. The screens (login, catalogue, cart,
checkout, admin) never write SQL themselves - they just call the small
functions below, one function per database job. The tables mirror your
Delphi/PAT Access database (tblUsers, tblCategories, tblItems,
tblItemSizes, tblCart, tblOrders, tblOrderItems).

Every query uses parameterised SQL (the '?' placeholders). That means the
values are passed separately from the SQL text, which keeps the database
safe and stops broken queries when a name contains an apostrophe, etc.

The database file is created automatically the first time the app runs.
"""

import os
import sqlite3
from datetime import datetime

# The folder this file lives in, and the database file inside it.
APP_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_DIR = os.path.join(APP_DIR, "database")
DEFAULT_DB_PATH = os.path.join(DATABASE_DIR, "crown_collective.db")


def connect(db_path=DEFAULT_DB_PATH):
    """Open a connection to the SQLite database and return it."""
    folder = os.path.dirname(db_path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row  # so rows can be read by column name
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def now_text():
    """Current date/time as text, e.g. '2026-12-16 09:30:00'."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# --------------------------------------------------------------------------
# Table creation
# --------------------------------------------------------------------------

CREATE_TABLES_SQL = """
CREATE TABLE IF NOT EXISTS tbl_categories (
    category_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    category_name TEXT UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS tbl_users (
    user_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name   TEXT NOT NULL,
    email       TEXT UNIQUE NOT NULL,
    password    TEXT NOT NULL,
    user_role   TEXT NOT NULL DEFAULT 'Customer',
    date_joined TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS tbl_items (
    item_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    item_name   TEXT NOT NULL,
    category_id INTEGER NOT NULL REFERENCES tbl_categories(category_id),
    description TEXT,
    price       REAL NOT NULL,
    image_path  TEXT
);

CREATE TABLE IF NOT EXISTS tbl_item_sizes (
    size_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id   INTEGER NOT NULL REFERENCES tbl_items(item_id) ON DELETE CASCADE,
    size      TEXT NOT NULL,
    stock_qty INTEGER NOT NULL DEFAULT 0,
    UNIQUE(item_id, size)
);

CREATE TABLE IF NOT EXISTS tbl_cart (
    cart_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER NOT NULL REFERENCES tbl_users(user_id) ON DELETE CASCADE,
    item_id    INTEGER NOT NULL REFERENCES tbl_items(item_id) ON DELETE CASCADE,
    size       TEXT NOT NULL,
    quantity   INTEGER NOT NULL,
    date_added TEXT NOT NULL,
    UNIQUE(user_id, item_id, size)
);

CREATE TABLE IF NOT EXISTS tbl_orders (
    order_id         INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id          INTEGER NOT NULL REFERENCES tbl_users(user_id),
    order_date       TEXT NOT NULL,
    delivery_address TEXT NOT NULL,
    total_amount     REAL NOT NULL,
    order_status     TEXT NOT NULL DEFAULT 'Placed'
);

CREATE TABLE IF NOT EXISTS tbl_order_items (
    order_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id      INTEGER NOT NULL REFERENCES tbl_orders(order_id) ON DELETE CASCADE,
    item_id       INTEGER NOT NULL REFERENCES tbl_items(item_id),
    size          TEXT NOT NULL,
    quantity      INTEGER NOT NULL,
    unit_price    REAL NOT NULL
);
"""


def create_tables(conn):
    """Create all seven tables if they do not exist yet."""
    conn.executescript(CREATE_TABLES_SQL)


# --------------------------------------------------------------------------
# Starter (seed) data - used the first time the database is created
# --------------------------------------------------------------------------

SEED_CATEGORIES = ["Streetwear", "Formal", "Casual", "Accessories"]

# The default administrator from your Delphi PAT user guide.
SEED_ADMIN = ("Admin User", "admin@store.com", "Admin123")

# (name, category, price, description, image file, [(size, stock), ...])
SEED_ITEMS = [
    ("Casual Hoodie", "Casual", 700.00,
     "A soft, cosy hoodie for everyday casual wear.",
     "casual_hoodie.jpg",
     [("S", 12), ("M", 15), ("L", 10), ("XL", 6)]),
    ("Oversized T-Shirt", "Casual", 350.00,
     "Relaxed-fit oversized t-shirt in a premium cotton blend.",
     "oversized_t-shirt.png",
     [("S", 20), ("M", 25), ("L", 18), ("XL", 9)]),
    ("Casual Polo Shirt", "Casual", 450.00,
     "Classic polo shirt, smart enough for casual Fridays.",
     "casual_polo_shirt.png",
     [("M", 14), ("L", 11), ("XL", 8)]),
    ("Casual T-Shirt", "Casual", 299.00,
     "Everyday t-shirt with a clean, minimal look.",
     "casual_t-shirt.png",
     [("S", 22), ("M", 19), ("L", 13)]),
    ("Stylish Streetwear Shoes", "Streetwear", 3700.00,
     "Statement streetwear shoes built for the city.",
     "Streetwear.png",
     [("6", 4), ("7", 4), ("8", 4), ("9", 4)]),
    ("Baggy Jeans", "Streetwear", 650.00,
     "Baggy-fit jeans with a vintage wash.",
     "baggyJeans.webp",
     [("S", 9), ("M", 12), ("L", 7), ("XL", 5)]),
    ("Tailored Blazer", "Formal", 899.99,
     "Sharp tailored blazer for formal occasions.",
     "suit_jacket.png",
     [("S", 6), ("M", 8), ("L", 5), ("XL", 3)]),
    ("Suit Pants", "Formal", 750.00,
     "Matching suit pants with a clean finish.",
     "suit_pants.png",
     [("S", 8), ("M", 10), ("L", 9), ("XL", 4)]),
    ("Formal Shirt", "Formal", 550.00,
     "Crisp formal shirt, perfect under a blazer.",
     "formal_shirt.png",
     [("M", 13), ("L", 10), ("XL", 7)]),
    ("Formal Shoe", "Formal", 1200.00,
     "Polished formal shoe for weddings and work.",
     "formalShoe.png",
     [("6", 2), ("7", 2), ("8", 2), ("9", 2)]),
    ("Knit Sweater", "Casual", 480.00,
     "Warm knit sweater for cooler days.",
     "knitSweater.png",
     [("M", 11), ("L", 9), ("XL", 6)]),
    ("Long Skirt", "Casual", 620.00,
     "Flowing long skirt with an elegant drape.",
     "longSkirt.png",
     [("S", 7), ("M", 9), ("L", 6)]),
    ("Women's Sweats", "Streetwear", 520.00,
     "Comfortable matching sweat set.",
     "womensSweats.png",
     [("S", 10), ("M", 12), ("L", 8), ("XL", 5)]),
    ("Statement Necklace", "Accessories", 399.00,
     "Bold statement necklace to finish any outfit.",
     "statements_necklace.png",
     [("One Size", 15)]),
    ("Bucket Hat", "Accessories", 250.00,
     "The Crown Collective bucket hat.",
     "tcc_bucket_hat.png",
     [("One Size", 18)]),
]


def seed_database(conn):
    """Fill a brand-new database with categories, the admin user and items.

    Only runs when there are no categories yet, so restarting the app
    never creates duplicates.
    """
    count = conn.execute("SELECT COUNT(*) FROM tbl_categories").fetchone()[0]
    if count > 0:
        return

    category_ids = {}
    for name in SEED_CATEGORIES:
        cur = conn.execute(
            "INSERT INTO tbl_categories (category_name) VALUES (?)", (name,))
        category_ids[name] = cur.lastrowid

    conn.execute(
        "INSERT INTO tbl_users (full_name, email, password, user_role, date_joined) "
        "VALUES (?, ?, ?, 'Admin', ?)",
        (SEED_ADMIN[0], SEED_ADMIN[1], SEED_ADMIN[2], now_text()))

    for name, category, price, description, image, sizes in SEED_ITEMS:
        cur = conn.execute(
            "INSERT INTO tbl_items (item_name, category_id, description, price, image_path) "
            "VALUES (?, ?, ?, ?, ?)",
            (name, category_ids[category], description, price, image))
        item_id = cur.lastrowid
        for size, stock in sizes:
            conn.execute(
                "INSERT INTO tbl_item_sizes (item_id, size, stock_qty) VALUES (?, ?, ?)",
                (item_id, size, stock))
    conn.commit()


def initialise_database(db_path=DEFAULT_DB_PATH):
    """Create the tables (if needed), seed starter data, return the connection."""
    conn = connect(db_path)
    create_tables(conn)
    seed_database(conn)
    return conn


# --------------------------------------------------------------------------
# Categories
# --------------------------------------------------------------------------

def get_all_categories(conn):
    """Return every category as a list of (category_id, category_name)."""
    rows = conn.execute(
        "SELECT category_id, category_name FROM tbl_categories ORDER BY category_name"
    ).fetchall()
    return [(row["category_id"], row["category_name"]) for row in rows]


def get_category_id_by_name(conn, category_name):
    """Return the CategoryID for a category name, or None if not found."""
    row = conn.execute(
        "SELECT category_id FROM tbl_categories WHERE category_name = ?",
        (category_name,)).fetchone()
    return row["category_id"] if row else None


def get_category_name(conn, category_id):
    """Return the category name for a CategoryID, or '' if not found."""
    row = conn.execute(
        "SELECT category_name FROM tbl_categories WHERE category_id = ?",
        (category_id,)).fetchone()
    return row["category_name"] if row else ""


# --------------------------------------------------------------------------
# Users (login and registration)
# --------------------------------------------------------------------------

def find_user_by_email(conn, email):
    """Return the user row for an email (case-insensitive), or None."""
    row = conn.execute(
        "SELECT * FROM tbl_users WHERE UPPER(email) = UPPER(?)", (email,)
    ).fetchone()
    return row


def create_customer(conn, full_name, email, password):
    """Insert a new Customer account and return its UserID."""
    cur = conn.execute(
        "INSERT INTO tbl_users (full_name, email, password, user_role, date_joined) "
        "VALUES (?, ?, ?, 'Customer', ?)",
        (full_name, email, password, now_text()))
    conn.commit()
    return cur.lastrowid


def get_user_by_id(conn, user_id):
    """Return the user row for a UserID, or None."""
    return conn.execute(
        "SELECT * FROM tbl_users WHERE user_id = ?", (user_id,)).fetchone()


# --------------------------------------------------------------------------
# Items (catalogue)
# --------------------------------------------------------------------------

def get_items(conn, category_id=None, search_text="", sort_desc=False):
    """Return catalogue rows, optionally filtered by category and search text.

    sort_desc=False sorts A-Z by name; True sorts Z-A.
    """
    sql = ("SELECT i.*, c.category_name AS cat_name "
           "FROM tbl_items i JOIN tbl_categories c ON c.category_id = i.category_id")
    conditions = []
    params = []
    if category_id:
        conditions.append("i.category_id = ?")
        params.append(category_id)
    if search_text:
        conditions.append("UPPER(i.item_name) LIKE ?")
        params.append("%" + search_text.upper() + "%")
    if conditions:
        sql += " WHERE " + " AND ".join(conditions)
    sql += " ORDER BY i.item_name " + ("DESC" if sort_desc else "ASC")
    return conn.execute(sql, params).fetchall()


def get_item_by_id(conn, item_id):
    """Return one item row (including its category name), or None."""
    return conn.execute(
        "SELECT i.*, c.category_name AS cat_name FROM tbl_items i "
        "JOIN tbl_categories c ON c.category_id = i.category_id "
        "WHERE i.item_id = ?", (item_id,)).fetchone()


def add_item(conn, item_name, category_id, description, price, image_path):
    """Insert a new item and return its ItemID."""
    cur = conn.execute(
        "INSERT INTO tbl_items (item_name, category_id, description, price, image_path) "
        "VALUES (?, ?, ?, ?, ?)",
        (item_name, category_id, description, price, image_path))
    conn.commit()
    return cur.lastrowid


def update_item(conn, item_id, item_name, category_id, description, price, image_path):
    """Update an existing item's details."""
    conn.execute(
        "UPDATE tbl_items SET item_name = ?, category_id = ?, description = ?, "
        "price = ?, image_path = ? WHERE item_id = ?",
        (item_name, category_id, description, price, image_path, item_id))
    conn.commit()


def delete_item(conn, item_id):
    """Delete an item together with its sizes and cart lines.

    (Sales history in tbl_order_items is left untouched.)
    """
    conn.execute("DELETE FROM tbl_item_sizes WHERE item_id = ?", (item_id,))
    conn.execute("DELETE FROM tbl_cart WHERE item_id = ?", (item_id,))
    conn.execute("DELETE FROM tbl_items WHERE item_id = ?", (item_id,))
    conn.commit()


# --------------------------------------------------------------------------
# Sizes and stock
# --------------------------------------------------------------------------

def get_sizes_for_item(conn, item_id):
    """Return [(size_name, stock_qty), ...] for one item, in size order."""
    rows = conn.execute(
        "SELECT size, stock_qty FROM tbl_item_sizes WHERE item_id = ? "
        "ORDER BY size", (item_id,)).fetchall()
    return [(row["size"], row["stock_qty"]) for row in rows]


def get_stock(conn, item_id, size):
    """Return the stock qty for one item+size, or None if that size doesn't exist."""
    row = conn.execute(
        "SELECT stock_qty FROM tbl_item_sizes "
        "WHERE item_id = ? AND UPPER(size) = UPPER(?)",
        (item_id, size)).fetchone()
    return row["stock_qty"] if row else None


def get_all_sizes(conn):
    """Return every size row joined with the item name (for the admin grid)."""
    return conn.execute(
        "SELECT s.size_id, s.item_id, i.item_name, s.size, s.stock_qty "
        "FROM tbl_item_sizes s JOIN tbl_items i ON i.item_id = s.item_id "
        "ORDER BY i.item_name, s.size").fetchall()


def add_item_size(conn, item_id, size, stock_qty):
    """Add a new size to an item. Returns False if the size already exists."""
    if get_stock(conn, item_id, size) is not None:
        return False
    conn.execute(
        "INSERT INTO tbl_item_sizes (item_id, size, stock_qty) VALUES (?, ?, ?)",
        (item_id, size, stock_qty))
    conn.commit()
    return True


def update_item_size(conn, size_id, new_size, new_stock):
    """Update a size row's name and stock quantity."""
    conn.execute(
        "UPDATE tbl_item_sizes SET size = ?, stock_qty = ? WHERE size_id = ?",
        (new_size, new_stock, size_id))
    conn.commit()


def delete_item_size(conn, size_id):
    """Delete one size row."""
    conn.execute("DELETE FROM tbl_item_sizes WHERE size_id = ?", (size_id,))
    conn.commit()


# --------------------------------------------------------------------------
# Cart (stored in the database, so it survives between logins)
# --------------------------------------------------------------------------

def add_to_cart(conn, user_id, item_id, size, quantity):
    """Add a quantity to the cart.

    If this user already has this item in this size, the existing line's
    quantity is increased instead of adding a duplicate line.
    """
    row = conn.execute(
        "SELECT cart_id, quantity FROM tbl_cart WHERE user_id = ? "
        "AND item_id = ? AND UPPER(size) = UPPER(?)",
        (user_id, item_id, size)).fetchone()
    if row:
        conn.execute(
            "UPDATE tbl_cart SET quantity = ? WHERE cart_id = ?",
            (row["quantity"] + quantity, row["cart_id"]))
    else:
        conn.execute(
            "INSERT INTO tbl_cart (user_id, item_id, size, quantity, date_added) "
            "VALUES (?, ?, ?, ?, ?)",
            (user_id, item_id, size, quantity, now_text()))
    conn.commit()


def get_cart_lines(conn, user_id):
    """Return a user's cart lines with item name, unit price and line total."""
    return conn.execute(
        "SELECT c.cart_id, c.item_id, c.size, c.quantity, "
        "i.item_name, i.price AS unit_price, (c.quantity * i.price) AS line_total "
        "FROM tbl_cart c JOIN tbl_items i ON i.item_id = c.item_id "
        "WHERE c.user_id = ? ORDER BY c.cart_id", (user_id,)).fetchall()


def update_cart_quantity(conn, cart_id, new_quantity):
    """Set a cart line's quantity. A quantity of 0 or less removes the line."""
    if new_quantity <= 0:
        conn.execute("DELETE FROM tbl_cart WHERE cart_id = ?", (cart_id,))
    else:
        conn.execute(
            "UPDATE tbl_cart SET quantity = ? WHERE cart_id = ?",
            (new_quantity, cart_id))
    conn.commit()


def remove_cart_line(conn, cart_id):
    """Delete one cart line."""
    conn.execute("DELETE FROM tbl_cart WHERE cart_id = ?", (cart_id,))
    conn.commit()


def clear_cart(conn, user_id):
    """Delete every cart line belonging to one user."""
    conn.execute("DELETE FROM tbl_cart WHERE user_id = ?", (user_id,))
    conn.commit()


# --------------------------------------------------------------------------
# Orders (checkout)
# --------------------------------------------------------------------------

def place_order(conn, user_id, delivery_address):
    """Place an order for everything in the user's cart.

    Steps (same as the Delphi checkout):
      1. work out the cart total,
      2. insert the order header and read its new OrderID,
      3. insert one order-item row per cart line,
      4. take the bought quantities off the per-size stock,
      5. empty the cart.
    Returns a dict with everything needed to write the receipt.
    """
    lines = get_cart_lines(conn, user_id)
    total = sum(line["line_total"] for line in lines)

    cur = conn.execute(
        "INSERT INTO tbl_orders (user_id, order_date, delivery_address, total_amount, order_status) "
        "VALUES (?, ?, ?, ?, 'Placed')",
        (user_id, now_text(), delivery_address, total))
    order_id = cur.lastrowid

    for line in lines:
        conn.execute(
            "INSERT INTO tbl_order_items (order_id, item_id, size, quantity, unit_price) "
            "VALUES (?, ?, ?, ?, ?)",
            (order_id, line["item_id"], line["size"],
             line["quantity"], line["unit_price"]))
        conn.execute(
            "UPDATE tbl_item_sizes SET stock_qty = stock_qty - ? "
            "WHERE item_id = ? AND UPPER(size) = UPPER(?)",
            (line["quantity"], line["item_id"], line["size"]))

    clear_cart(conn, user_id)
    conn.commit()

    return {
        "order_id": order_id,
        "order_date": now_text(),
        "delivery_address": delivery_address,
        "total": total,
        "lines": [(line["quantity"], line["item_name"], line["size"],
                   line["line_total"]) for line in lines],
    }


# --------------------------------------------------------------------------
# Sales report (admin)
# --------------------------------------------------------------------------

def get_sales_report(conn):
    """Return [(item_name, units_sold, revenue), ...] for everything ever sold."""
    rows = conn.execute(
        "SELECT i.item_name, SUM(o.quantity) AS units_sold, "
        "SUM(o.quantity * o.unit_price) AS revenue "
        "FROM tbl_order_items o JOIN tbl_items i ON i.item_id = o.item_id "
        "GROUP BY i.item_name ORDER BY revenue DESC").fetchall()
    return [(row["item_name"], row["units_sold"], row["revenue"]) for row in rows]
