"""Main catalogue screen for The Crown Collective (like frmMain in Delphi).

Customers browse items here, filter by category, search by name, sort
A-Z / Z-A, click an item to see its picture and details, choose a size
and quantity, and add it to the cart.

The Admin button is only visible when the logged-in user's role is
'Admin' (exactly like the Delphi version).
"""

import os
import tkinter as tk
from tkinter import messagebox, ttk

import database
from models import Item
from theme import (BLACK, BOLD_FONT, CREAM, GOLD, GREY_TEXT, NORMAL_FONT,
                   SMALL_FONT, TITLE_FONT, WHITE)
from validation import format_money, try_int

APP_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGES_DIR = os.path.join(APP_DIR, "images")


class CatalogueWindow:
    """The main catalogue window shown after a successful login."""

    def __init__(self, root, conn, current_user, on_logout):
        self.conn = conn
        self.current_user = current_user
        self.on_logout = on_logout
        self.selected_item = None  # the Item the customer clicked (or None)
        self._photo = None         # keeps the displayed picture alive

        self.window = tk.Toplevel(root)
        self.window.title("Crown Collective - Catalogue")
        self.window.configure(bg=CREAM)
        self.window.geometry("1024x640")
        self.window.state("zoomed")  # maximised, like the Delphi form

        self._build_header()
        self._build_body()
        self._build_add_to_cart_row()

        self.load_items()  # show the full catalogue first, like FormCreate

    # -- layout -----------------------------------------------------------

    def _build_header(self):
        header = tk.Frame(self.window, bg=BLACK)
        header.pack(fill="x")

        top_row = tk.Frame(header, bg=BLACK)
        top_row.pack(fill="x", padx=16, pady=(12, 4))
        tk.Label(top_row, text="CROWN COLLECTIVE", font=TITLE_FONT,
                 fg="white", bg=BLACK).pack(side="left")
        tk.Label(top_row, text="Welcome, %s" % self.current_user.get_full_name(),
                 font=NORMAL_FONT, fg=GOLD, bg=BLACK).pack(side="left", padx=16)

        buttons = tk.Frame(top_row, bg=BLACK)
        buttons.pack(side="right")
        tk.Button(buttons, text="Cart", font=NORMAL_FONT, bg=WHITE, fg=BLACK,
                  width=9, command=self.open_cart).pack(side="left", padx=4)
        if self.current_user.get_user_role().strip().upper() == "ADMIN":
            tk.Button(buttons, text="Admin", font=NORMAL_FONT, bg=GOLD, fg=BLACK,
                      width=9, command=self.open_admin).pack(side="left", padx=4)
        tk.Button(buttons, text="About Us", font=NORMAL_FONT, bg=WHITE, fg=BLACK,
                  width=10, command=self.open_about).pack(side="left", padx=4)
        tk.Button(buttons, text="Logout", font=NORMAL_FONT, bg=WHITE, fg=BLACK,
                  width=9, command=self.logout).pack(side="left", padx=4)

        filter_row = tk.Frame(header, bg=BLACK)
        filter_row.pack(fill="x", padx=16, pady=(0, 12))

        tk.Label(filter_row, text="Search:", font=NORMAL_FONT, fg="white", bg=BLACK).pack(side="left")
        self.search_entry = tk.Entry(filter_row, font=NORMAL_FONT, width=22)
        self.search_entry.pack(side="left", padx=(6, 4))
        self.search_entry.bind("<Return>", lambda event: self.load_items())
        tk.Button(filter_row, text="Search", font=NORMAL_FONT, bg=GOLD, fg=BLACK,
                  command=self.load_items).pack(side="left", padx=(0, 14))

        tk.Label(filter_row, text="Category:", font=NORMAL_FONT, fg="white", bg=BLACK).pack(side="left")
        self.category_combo = ttk.Combobox(filter_row, font=NORMAL_FONT, width=16,
                                           state="readonly")
        self.category_combo.pack(side="left", padx=(6, 14))
        self.category_combo["values"] = ["All Categories"] + \
            [name for _id, name in database.get_all_categories(self.conn)]
        self.category_combo.current(0)

        tk.Label(filter_row, text="Sort:", font=NORMAL_FONT, fg="white", bg=BLACK).pack(side="left")
        self.sort_combo = ttk.Combobox(filter_row, font=NORMAL_FONT, width=6,
                                       state="readonly", values=["A-Z", "Z-A"])
        self.sort_combo.pack(side="left", padx=(6, 4))
        self.sort_combo.current(0)

        tk.Button(filter_row, text="Filter", font=NORMAL_FONT, bg=WHITE, fg=BLACK,
                  command=self.load_items).pack(side="left")

    def _build_body(self):
        body = tk.Frame(self.window, bg=CREAM)
        body.pack(fill="both", expand=True, padx=12, pady=8)

        # Item grid (Item, Price) on the left.
        columns = ("item_name", "price")
        self.grid = ttk.Treeview(body, columns=columns, show="headings", selectmode="browse")
        self.grid.heading("item_name", text="Item")
        self.grid.heading("price", text="Price")
        self.grid.column("item_name", width=380)
        self.grid.column("price", width=140)
        self.grid.pack(side="left", fill="both", expand=True)
        self.grid.bind("<<TreeviewSelect>>", self.item_selected)

        # Picture + details panel on the right.
        side = tk.Frame(body, bg=CREAM, width=260)
        side.pack(side="right", fill="y", padx=(12, 0))
        side.pack_propagate(False)

        self.image_label = tk.Label(side, text="Select an item to preview it here",
                                    font=SMALL_FONT, fg=GREY_TEXT, bg=CREAM,
                                    width=34, height=16, anchor="center")
        self.image_label.pack(fill="x", pady=(4, 8))

        self.details_text = tk.Text(side, font=NORMAL_FONT, bg=CREAM, relief="flat",
                                    wrap="word", height=7)
        self.details_text.pack(fill="both", expand=True)
        self.details_text.config(state="disabled")

    def _build_add_to_cart_row(self):
        row = tk.Frame(self.window, bg=CREAM)
        row.pack(fill="x", padx=16, pady=(0, 14))

        tk.Label(row, text="Size", font=BOLD_FONT, bg=CREAM).pack(side="left")
        self.size_combo = ttk.Combobox(row, font=NORMAL_FONT, width=14, state="readonly")
        self.size_combo.pack(side="left", padx=(8, 18))

        tk.Label(row, text="Qty", font=BOLD_FONT, bg=CREAM).pack(side="left")
        self.qty_entry = tk.Entry(row, font=NORMAL_FONT, width=6)
        self.qty_entry.insert(0, "1")
        self.qty_entry.pack(side="left", padx=(8, 18))

        tk.Button(row, text="Add to Cart", font=BOLD_FONT, bg=BLACK, fg="white",
                  padx=16, pady=4, command=self.add_to_cart_clicked).pack(side="left")

    # -- loading the catalogue --------------------------------------------

    def load_items(self, event=None):
        """(Re)load the grid using the category, search text and sort choice."""
        category_name = self.category_combo.get()
        if category_name == "All Categories":
            category_id = None
        else:
            category_id = database.get_category_id_by_name(self.conn, category_name)
        search_text = self.search_entry.get().strip()
        sort_desc = self.sort_combo.get() == "Z-A"

        rows = database.get_items(self.conn, category_id, search_text, sort_desc)

        for iid in self.grid.get_children():
            self.grid.delete(iid)
        for row in rows:
            self.grid.insert("", "end", iid=row["item_id"],
                             values=(row["item_name"], format_money(row["price"])))

        # Clear the preview pane until the customer clicks a row.
        self.selected_item = None
        self.image_label.config(image="", text="Select an item to preview it here")
        self._photo = None
        self.size_combo["values"] = []
        self.size_combo.set("")
        self._set_details("")
        if rows:
            first = self.grid.get_children()[0]
            self.grid.selection_set(first)
            self.item_selected()

    def _set_details(self, text):
        self.details_text.config(state="normal")
        self.details_text.delete("1.0", "end")
        self.details_text.insert("1.0", text)
        self.details_text.config(state="disabled")

    def _show_item_image(self, item):
        """Load the selected item's picture into the preview label.

        The picture is scaled down to fit the preview area (240x300),
        keeping its aspect ratio. The PhotoImage is kept in self._photo
        so it is not garbage-collected (Tkinter labels hold a reference
        to the image only while a Python reference exists).
        """
        # Reset the label to the placeholder.
        self.image_label.config(image="", text="Select an item to preview it here")
        self._photo = None

        image_name = item.get_image_path().strip()
        if not image_name:
            return
        path = os.path.join(IMAGES_DIR, image_name)
        if not os.path.isfile(path):
            return
        try:
            from PIL import Image, ImageTk
            with Image.open(path) as picture:
                picture.thumbnail((240, 300))
                photo = ImageTk.PhotoImage(picture)
            self._photo = photo
            self.image_label.config(image=photo, text="")
        except Exception:
            # A picture that cannot be shown is not fatal.
            pass

    # -- selecting an item --------------------------------------------------

    def item_selected(self, event=None):
        """Show the selected item's picture, details and available sizes."""
        selection = self.grid.selection()
        if not selection:
            return
        item_id = int(selection[0])
        row = database.get_item_by_id(self.conn, item_id)
        if row is None:
            return

        self.selected_item = Item(row["item_id"], row["category_id"], row["price"],
                                  row["item_name"], row["cat_name"],
                                  row["description"] or "", row["image_path"] or "")

        details = "\n".join([
            self.selected_item.get_item_name(),
            "%s\t%s" % (self.selected_item.get_category_name(),
                       format_money(self.selected_item.get_price())),
            "",
            self.selected_item.get_description(),
        ])
        self._set_details(details)

        # The picture (if the file exists in the images folder).
        self._show_item_image(self.selected_item)

        # The sizes this item actually comes in (read from tbl_item_sizes).
        sizes = database.get_sizes_for_item(self.conn, item_id)
        self.size_combo["values"] = [name for name, _stock in sizes]
        self.size_combo.set("")

    # -- add to cart --------------------------------------------------------

    def add_to_cart_clicked(self):
        """Add the selected item + size + quantity to the customer's cart."""
        if self.selected_item is None:
            messagebox.showwarning("Crown Collective", "Please select an item first.")
            return

        size = self.size_combo.get().strip()
        if not size:
            messagebox.showwarning("Crown Collective", "Please select a size.")
            return

        quantity = try_int(self.qty_entry.get())
        if quantity is None or quantity <= 0:
            messagebox.showwarning("Crown Collective", "Please enter a valid quantity.")
            return

        stock = database.get_stock(self.conn, self.selected_item.get_item_id(), size)
        if stock is None or stock <= 0:
            messagebox.showwarning("Crown Collective", "This size is not available for this item.")
            return
        if quantity > stock:
            messagebox.showwarning("Crown Collective", "Only %d left in that size." % stock)
            return

        database.add_to_cart(self.conn, self.current_user.get_user_id(),
                             self.selected_item.get_item_id(), size, quantity)
        messagebox.showinfo("Crown Collective",
                            "Added %d x %s (%s) to your cart." %
                            (quantity, self.selected_item.get_item_name(), size))

    # -- navigation ---------------------------------------------------------

    def open_cart(self):
        from cart import CartWindow
        CartWindow(self.window, self.conn, self.current_user)
        self.load_items()  # refresh stock/sizes after checkout, like Delphi

    def open_admin(self):
        from admin import AdminWindow
        AdminWindow(self.window, self.conn)
        self.load_items()

    def open_about(self):
        from about import AboutWindow
        AboutWindow(self.window)

    def logout(self):
        self.window.destroy()
        self.on_logout()
