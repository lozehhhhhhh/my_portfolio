"""Manual GUI smoke test for The Crown Collective (not part of unittest).

It drives the real Tkinter windows in-process:
  login window -> catalogue -> cart -> checkout -> receipt -> admin -> sales report
and saves screenshots to ../screenshots/.

IMPORTANT: it uses a temporary database, so your real database is untouched.

Run (from the project folder, after: pip install -r requirements.txt):

    python tests/gui_smoke.py

Note: message dialogs are replaced with no-ops so the test never blocks
waiting for a click.
"""

import os
import sys
import tempfile
import time
import tkinter as tk
import tkinter.messagebox as msgbox

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import database
import receipts
from admin import AdminWindow
from cart import CartWindow
from catalogue import CatalogueWindow
from checkout import CheckoutWindow
from login import LoginWindow
from models import User

# Record dialog messages instead of blocking on them.
DIALOGS = []
msgbox.showinfo = lambda title, message: DIALOGS.append(("info", message))
msgbox.showwarning = lambda title, message: DIALOGS.append(("warning", message))
msgbox.showerror = lambda title, message: DIALOGS.append(("error", message))
msgbox.askyesno = lambda title, message: True


def screenshot(window, name):
    """Save a screenshot of a window using Pillow's screen grab.

    If Pillow is not installed yet, print a note and continue - the GUI
    logic checks still run. Run `pip install -r requirements.txt` and
    re-run this script to actually capture the screenshots.
    """
    window.update_idletasks()
    try:
        from PIL import ImageGrab
    except ImportError:
        print("SKIP screenshot %s (Pillow not installed)" % name)
        return
    x = window.winfo_rootx()
    y = window.winfo_rooty()
    w = window.winfo_width()
    h = window.winfo_height()
    img = ImageGrab.grab(bbox=(x, y, x + w, y + h))
    path = os.path.join(SCREENSHOTS_DIR, name)
    img.save(path)
    print("saved", path)


def pump(root, seconds=0.4):
    end = time.time() + seconds
    while time.time() < end:
        root.update()
        time.sleep(0.05)


SCREENSHOTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "screenshots")


def main():
    tmp = tempfile.TemporaryDirectory()
    conn = database.initialise_database(os.path.join(tmp.name, "smoke.db"))

    root = tk.Tk()
    root.withdraw()

    # 1) Login window as the admin.
    holder = {}
    login = LoginWindow(root, conn, lambda user: holder.setdefault("user", user))
    login.login_email.insert(0, "admin@store.com")
    login.login_password.insert(0, "Admin123")
    login.login_clicked()
    pump(root)
    assert "user" in holder, "admin login failed"
    user = holder["user"]
    print("logged in as", user.get_full_name(), user.get_user_role())

    # 2) Catalogue: select an item, pick a size, add to cart.
    catalogue = CatalogueWindow(root, conn, user, lambda: None)
    pump(root)
    catalogue.search_entry.insert(0, "Hoodie")
    catalogue.load_items()
    pump(root)
    screenshot(catalogue.window, "01-catalogue.png")

    assert catalogue.selected_item is not None, "no item selected"
    print("selected:", catalogue.selected_item.get_item_name(),
          "| sizes:", catalogue.size_combo["values"])
    # The item picture should now be loaded on the preview label.
    img_name = catalogue.image_label.cget("image")
    assert img_name != "", "item picture did not display (label image: %r)" % img_name
    print("picture loaded:", img_name)
    catalogue.size_combo.set("M")
    catalogue.qty_entry.delete(0, "end")
    catalogue.qty_entry.insert(0, "2")
    catalogue.add_to_cart_clicked()
    pump(root)

    # 3) Cart window.
    cart = CartWindow(catalogue.window, conn, user)
    pump(root)
    screenshot(cart.window, "02-cart.png")
    print("cart total label:", cart.total_label.cget("text"))
    assert "1400" in cart.total_label.cget("text"), cart.total_label.cget("text")

    # 4) Checkout: enter address and place the order.
    checkout = CheckoutWindow(cart.window, conn, user)
    pump(root)
    screenshot(checkout, "03-checkout.png")
    checkout.address_text.insert("1.0", "12 Test Street, Pretoria")
    checkout.place_order_clicked()
    pump(root)
    assert checkout.placed, "order was not placed"
    print("order placed:", checkout.placed)

    # 5) Receipt file was written next to receipts.py.
    receipt_path = os.path.join(receipts.RECEIPT_FOLDER, "Order_1.txt")
    assert os.path.exists(receipt_path), "receipt file missing: " + receipt_path
    print("receipt exists:", receipt_path)

    # 6) Admin panel + sales report.
    admin = AdminWindow(catalogue.window, conn)
    pump(root)
    screenshot(admin.window, "04-admin.png")
    admin.generate_report_clicked()
    pump(root)
    screenshot(admin.window, "05-sales-report.png")
    report_text = admin.report_text.get("1.0", "end")
    print("report contains hoodie line:", "Casual Hoodie" in report_text)
    assert "Casual Hoodie" in report_text

    # 7) Login window screenshot (fresh temp user path is fine - just visuals).
    logout_holder = {}
    login2 = LoginWindow(root, conn, lambda u: logout_holder.setdefault("u", u))
    pump(root)
    screenshot(login2.window, "00-login.png")

    print("dialogs shown:", DIALOGS)
    print("SMOKE OK")
    conn.close()
    root.destroy()
    tmp.cleanup()


if __name__ == "__main__":
    main()
