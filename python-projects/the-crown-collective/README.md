# The Crown Collective

A Python clothing store management application — a faithful Python recreation of a Grade 12 Delphi IT PAT project, built for the BBD bursary portfolio.

![Python](https://img.shields.io/badge/Python-3.x-blue) ![Tkinter](https://img.shields.io/badge/GUI-Tkinter-green) ![SQLite](https://img.shields.io/badge/Database-SQLite-orange)

## Project description

The Crown Collective is a desktop clothing store application. Customers register and log in, browse a searchable catalogue of clothing items, choose a size and quantity, add items to a persistent shopping cart, and check out with a delivery address. Placing an order saves the order and its lines to the database, reduces the per-size stock, writes a text receipt, and empties the cart. Administrators can additionally manage the catalogue (items, sizes and stock) and generate a sales report.

This Python version reproduces the functionality, workflows and validation rules of the original Delphi application (`FashionStoreApp_phase2`), with an upgraded premium fashion-store interface. The original Delphi project used Microsoft Access via ADO; the Python version uses SQLite instead.

## Purpose

- To demonstrate software development, database design, and business logic in Python.
- To recreate a real Delphi application in Python, keeping its behaviour (validation messages, cart maths, receipt format, per-size stock tracking) identical.
- To form part of the developer's GitHub portfolio for the BBD bursary application.

## Features

**Customer**
- Registration with validation (name required, email must contain `@` and `.`, password ≥ 6 characters, passwords must match, unique email) and login (email case-insensitive, password exact).
- Catalogue browsing with category filter, name search, and A–Z / Z–A sorting.
- Item preview with picture, category, price and description.
- Size (per item, from the database) and quantity selection, with stock checks.
- Persistent shopping cart stored in the database (survives between logins): update quantities (0 or less removes a line) or remove lines; re-adding the same item + size increases the existing line.
- Checkout with delivery address; order and order lines saved, stock reduced per size, text receipt generated (`receipts/Order_<OrderID>.txt`), cart emptied.

**Administrator** (account with role `Admin` — default `admin@store.com` / `Admin123`)
- Add, update and delete catalogue items (with confirmation).
- Add, update and delete sizes and stock quantities per item (duplicate sizes rejected).
- Sales report: units sold and revenue per item, displayed on screen and saved to `reports/sales_report.txt`.

## Technologies

| Technology | Purpose | Extra install? |
|---|---|---|
| Python 3 | Main programming language | No (comes with Python) |
| Tkinter | Desktop graphical user interface | No (comes with Python) |
| SQLite (built-in) | Database: tables, queries, seed data | No (comes with Python) |
| Pillow | Product image handling in the catalogue preview | Yes (in `requirements.txt`) |

**Why these choices**

- **Python 3** is the main language for all application code (see the module list above).
- **Tkinter** was chosen because the original Delphi application was a desktop GUI, so Tkinter keeps that requirement while staying simple (buttons, grids, text fields) and is built into Python.
- **SQLite** was chosen instead of Microsoft Access via ADO (`pyodbc`): the database is a single `.db` file, is created automatically on first launch (`database/crown_collective.db`), needs no external drivers, and every source file in the project is self-contained.
- Alternatives considered and rejected: PyQt/wxPython (too steep a learning curve for a Grade 12 project), Matplotlib (the sales report is text, matching the Delphi version), and password hashing libraries (by your decision, passwords are stored plain, matching the Delphi version).

## Database overview

Seven tables (created automatically on first run), mirroring the Delphi Access design:

| Table | Purpose |
|---|---|
| `tbl_categories` | Product categories (Streetwear, Formal, Casual, Accessories) — PK `category_id`, unique `category_name` |
| `tbl_users` | Accounts — PK `user_id`; `full_name`, unique `email`, `password`, `user_role` (`Customer`/`Admin`), `date_joined` |
| `tbl_items` | Catalogue items — PK `item_id`; `item_name`, FK `category_id`, `description`, `price`, `image_path` (file name in `images/`) |
| `tbl_item_sizes` | Stock per size — PK `size_id`; FK `item_id` (cascade delete), `size`, `stock_qty`; unique (`item_id`, `size`) |
| `tbl_cart` | Persistent per-user cart lines — PK `cart_id`; FKs `user_id`, `item_id`; `size`, `quantity`, `date_added`; unique (`user_id`, `item_id`, `size`) |
| `tbl_orders` | Placed orders — PK `order_id`; FK `user_id`, `order_date`, `delivery_address`, `total_amount`, `order_status` |
| `tbl_order_items` | Order lines — PK `order_item_id`; FK `order_id`, `item_id`; `size`, `quantity`, `unit_price` |

All SQL is parameterised (`?` placeholders). The database is seeded on first launch with the four categories, the administrator account, and sample items matching the images in `images/`, each with sizes and stock.

## Architecture — how the parts communicate

```
main.py ──creates──► database.initialise_database() (tables + seed data)
   │
   ├─► login.py ──► LoginWindow ──(successful login: User object)──► main.py
   │                                                              │
   ├─► catalogue.py ◄─────────────────────────────────────────────┘
   │      ├─► cart.py ──► checkout.py ──► receipts.py (writes receipts/Order_<id>.txt)
   │      ├─► admin.py ──► reports/sales_report.txt
   │      └─► about.py
   └─► database.py  (every screen calls its functions; screens never write SQL)
```

- **`main.py`** — the entry point (replaces the Delphi `.dpr`). Opens the database, shows the login screen first (modal, like Delphi), and only opens the catalogue after a successful login. Logging out returns to the login screen; closing it ends the app.
- **`login.py` / `catalogue.py` / `cart.py` / `checkout.py` / `admin.py` / `about.py`** — one Tkinter window per screen, mirroring the Delphi forms. Each window receives the shared database connection and the current `User` object.
- **`database.py`** — the only file that touches SQLite: connection, table creation, seeding, and one small function per database job (lookup, insert, update, delete, cart and order operations, sales report). All queries are parameterised.
- **`models.py`** — the simple data classes `User`, `Item`, `SizeOption`, mirroring the Delphi classes `TUser`, `TItem`, `TSizeOption` (private-style fields set in the constructor, one getter per field).
- **`validation.py`** — shared input checks (`email_looks_valid`, `try_int`, `try_price`, money formatting) reproducing the Delphi validation rules.
- **`receipts.py`** — builds and writes the text receipt in the same format as the Delphi sample (`Receipts/Order_11.txt`).
- **`theme.py`** — shared colours and fonts (black header bars, cream background, gold accent) so every screen looks consistent.

Data flows in one direction: screens call `database.py` functions and display the returned rows; `place_order()` in `database.py` performs the checkout steps (order header → order lines → stock reduction → cart clear) as one unit, and the checkout screen then asks `receipts.py` to write the file.

## Installation

1. Make sure Python 3.10+ is installed (`python --version`). Tkinter and SQLite are included with Python.
2. Clone or copy this project folder, then install the one extra package:

   ```bash
   pip install -r requirements.txt
   ```

   (On Windows, `python -m pip install -r requirements.txt` also works.)

3. (Optional) copy product pictures into the `images/` folder and name them in the admin panel's *Image File* field.

## How to run

```bash
python main.py
```

- First launch creates `database/crown_collective.db` and seeds it.
- Log in as the administrator with **admin@store.com / Admin123** to reach the Admin panel, or switch to the *Create Account* tab to register a customer.
- Place an order and find the receipt in `receipts/Order_<OrderID>.txt`.

## Screenshots

| Screen | Preview |
|---|---|
| Login / Create Account | ![Login](screenshots/00-login.png) |
| Catalogue | ![Catalogue](screenshots/01-catalogue.png) |
| Cart | ![Cart](screenshots/02-cart.png) |
| Checkout | ![Checkout](screenshots/03-checkout.png) |
| Admin Panel | ![Admin Panel](screenshots/04-admin.png) |
| Sales report | ![Sales report](screenshots/05-sales-report.png) |

## Testing

Automated tests for the data layer (seeding, registration/login lookup, catalogue filter/search/sort, cart merging and quantity updates, checkout stock/cart effects, receipt format, admin CRUD, and the sales report) run against a temporary database:

```bash
python -m unittest discover -s tests -v
```

Manual checks performed: customer registration and login, administrator login, adding/editing/removing products and sizes, cart calculations, order placement, receipt generation, and invalid-input handling.

## Future improvements

- Password hashing (the PAT stored plain passwords; a production version should hash them).
- A proper graphical sales chart (matplotlib) in the admin panel.
- Editable categories (add/remove categories, not just pick from the seeded list).
- Search by description as well as name; pagination for very large catalogues.
- Item pictures inside the admin panel; image picker instead of typing a file name.

## Project structure

```
the-crown-collective/
├── main.py            # entry point (replaces the Delphi .dpr)
├── database.py        # SQLite: tables, seed data, all queries
├── models.py          # User, Item, SizeOption classes
├── validation.py      # email / number checks, money formatting
├── receipts.py        # builds and writes receipts/Order_<id>.txt
├── theme.py           # shared colours and fonts
├── login.py           # Login / Create Account window
├── catalogue.py       # main catalogue window (search, filter, sort)
├── cart.py            # shopping cart window
├── checkout.py        # checkout window (address, order, receipt)
├── admin.py           # admin panel (items, sizes, sales report)
├── about.py           # About Us window
├── images/            # product pictures
├── database/          # crown_collective.db (created on first run)
├── receipts/          # generated Order_<id>.txt files
├── reports/           # generated sales_report.txt
├── screenshots/       # README screenshots
├── tests/             # unittest suite for the data layer
├── requirements.txt
├── .gitignore
└── README.md
```
