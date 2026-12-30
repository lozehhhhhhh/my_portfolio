"""Admin panel for The Crown Collective (like frmAdmin in Delphi).

Only reachable when the logged-in user's role is 'Admin'. The admin can:
  - add, update and delete catalogue items,
  - add, update and delete an item's sizes and stock quantities,
  - generate a sales report (units sold and revenue per item), shown on
    screen and saved to reports/sales_report.txt.

Validation messages match the Delphi version.
"""

import os
import tkinter as tk
from tkinter import messagebox, ttk

import database
from theme import BOLD_FONT, BLACK, CREAM, DANGER_BG, NORMAL_FONT, WHITE
from validation import format_money, try_int, try_price

APP_DIR = os.path.dirname(os.path.abspath(__file__))
REPORT_PATH = os.path.join(APP_DIR, "reports", "sales_report.txt")


class AdminWindow:
    """The admin panel window (modal, like the Delphi version)."""

    def __init__(self, root, conn):
        self.conn = conn
        self.selected_item_id = 0  # ItemID of the row picked in the items grid

        self.window = tk.Toplevel(root)
        self.window.title("Admin Panel")
        self.window.configure(bg=CREAM)
        self.window.grab_set()

        self._build_header()
        self._build_body()
        self._build_report_area()

        self.window.geometry("1100x720")
        self._centre()
        self.refresh_items()
        self.refresh_sizes()

    # -- layout -----------------------------------------------------------

    def _build_header(self):
        header = tk.Frame(self.window, bg=BLACK)
        header.pack(fill="x")
        tk.Label(header, text="Admin Panel", font=("Segoe UI", 16, "bold"),
                 fg="white", bg=BLACK).pack(side="left", padx=16, pady=10)
        tk.Button(header, text="Close", font=NORMAL_FONT, bg=WHITE, fg=BLACK,
                  width=10, command=self.window.destroy).pack(side="right", padx=16, pady=8)

    def _build_body(self):
        body = tk.Frame(self.window, bg=CREAM)
        body.pack(fill="both", expand=True, padx=12, pady=8)

        # Left column: items grid, then the sizes grid below it.
        left = tk.Frame(body, bg=CREAM)
        left.pack(side="left", fill="both", expand=True)

        self.item_grid = ttk.Treeview(left, columns=("id", "name", "price"),
                                      show="headings", selectmode="browse", height=9)
        for col, title, width in [("id", "ID", 50), ("name", "Name", 240), ("price", "Price", 100)]:
            self.item_grid.heading(col, text=title)
            self.item_grid.column(col, width=width)
        self.item_grid.pack(fill="x")
        self.item_grid.bind("<<TreeviewSelect>>", lambda event: self.display_selected_item())

        tk.Label(left, text="Sizes for every item", font=BOLD_FONT, bg=CREAM).pack(anchor="w", pady=(10, 4))

        self.size_grid = ttk.Treeview(left, columns=("item", "size", "stock"),
                                      show="headings", selectmode="browse", height=9)
        for col, title, width in [("item", "Item", 260), ("size", "Size", 100), ("stock", "Stock Qty", 100)]:
            self.size_grid.heading(col, text=title)
            self.size_grid.column(col, width=width)
        self.size_grid.pack(fill="x")
        self.size_grid.bind("<<TreeviewSelect>>", lambda event: self.display_selected_size())

        # Size editor row (under the sizes grid).
        size_row = tk.Frame(left, bg=CREAM)
        size_row.pack(fill="x", pady=(10, 0))
        tk.Label(size_row, text="Size", font=NORMAL_FONT, bg=CREAM).pack(side="left")
        self.size_name_entry = tk.Entry(size_row, font=NORMAL_FONT, width=10)
        self.size_name_entry.pack(side="left", padx=(6, 14))
        tk.Label(size_row, text="Stock Qty", font=NORMAL_FONT, bg=CREAM).pack(side="left")
        self.size_stock_entry = tk.Entry(size_row, font=NORMAL_FONT, width=10)
        self.size_stock_entry.pack(side="left", padx=(6, 14))
        tk.Button(size_row, text="Add Size", font=NORMAL_FONT, bg=BLACK, fg="white",
                  command=self.add_size_clicked).pack(side="left", padx=4)
        tk.Button(size_row, text="Update Size", font=NORMAL_FONT, bg=BLACK, fg="white",
                  command=self.update_size_clicked).pack(side="left", padx=4)
        tk.Button(size_row, text="Delete Size", font=NORMAL_FONT, bg=DANGER_BG, fg="white",
                  command=self.delete_size_clicked).pack(side="left", padx=4)

        # Right column: item editor fields.
        right = tk.Frame(body, bg=CREAM, width=360)
        right.pack(side="right", fill="y", padx=(14, 0))
        right.pack_propagate(False)

        tk.Label(right, text="Item Name", font=NORMAL_FONT, bg=CREAM).pack(anchor="w", pady=(4, 2))
        self.name_entry = tk.Entry(right, font=NORMAL_FONT)
        self.name_entry.pack(fill="x")

        tk.Label(right, text="Category", font=NORMAL_FONT, bg=CREAM).pack(anchor="w", pady=(8, 2))
        self.category_combo = ttk.Combobox(right, font=NORMAL_FONT, state="readonly")
        self.category_combo["values"] = [name for _id, name in database.get_all_categories(self.conn)]
        if self.category_combo["values"]:
            self.category_combo.current(0)
        self.category_combo.pack(fill="x")

        tk.Label(right, text="Description", font=NORMAL_FONT, bg=CREAM).pack(anchor="w", pady=(8, 2))
        self.description_text = tk.Text(right, font=NORMAL_FONT, height=4, wrap="word")
        self.description_text.pack(fill="x")

        tk.Label(right, text="Price", font=NORMAL_FONT, bg=CREAM).pack(anchor="w", pady=(8, 2))
        self.price_entry = tk.Entry(right, font=NORMAL_FONT)
        self.price_entry.pack(fill="x")

        tk.Label(right, text="Image File (in images\\)", font=NORMAL_FONT, bg=CREAM).pack(anchor="w", pady=(8, 2))
        self.image_entry = tk.Entry(right, font=NORMAL_FONT)
        self.image_entry.pack(fill="x")

        buttons = tk.Frame(right, bg=CREAM)
        buttons.pack(fill="x", pady=(14, 0))
        tk.Button(buttons, text="Add", font=NORMAL_FONT, bg=BLACK, fg="white",
                  width=9, command=self.add_item_clicked).pack(side="left", padx=3)
        tk.Button(buttons, text="Update", font=NORMAL_FONT, bg=BLACK, fg="white",
                  width=9, command=self.update_item_clicked).pack(side="left", padx=3)
        tk.Button(buttons, text="Delete", font=NORMAL_FONT, bg=DANGER_BG, fg="white",
                  width=9, command=self.delete_item_clicked).pack(side="left", padx=3)
        tk.Button(buttons, text="Clear", font=NORMAL_FONT, bg=WHITE, fg=BLACK,
                  width=9, command=self.clear_fields).pack(side="left", padx=3)

    def _build_report_area(self):
        area = tk.Frame(self.window, bg=CREAM)
        area.pack(fill="x", padx=12, pady=(0, 12))
        tk.Button(area, text="Generate Sales Report", font=BOLD_FONT, bg=BLACK, fg="white",
                  padx=12, command=self.generate_report_clicked).pack(anchor="w", pady=(0, 6))
        self.report_text = tk.Text(area, font=NORMAL_FONT, height=7, wrap="word")
        self.report_text.pack(fill="x")

    def _centre(self):
        self.window.update_idletasks()
        width = self.window.winfo_width()
        height = self.window.winfo_height()
        x = (self.window.winfo_screenwidth() - width) // 2
        y = (self.window.winfo_screenheight() - height) // 2
        self.window.geometry("+%d+%d" % (x, y))

    # -- refreshing the grids ------------------------------------------------

    def refresh_items(self):
        """Reload the items grid, ordered by item name (like the Delphi)."""
        for iid in self.item_grid.get_children():
            self.item_grid.delete(iid)
        for row in database.get_items(self.conn):
            self.item_grid.insert("", "end", iid=row["item_id"],
                                  values=(row["item_id"], row["item_name"],
                                          format_money(row["price"])))

    def refresh_sizes(self):
        """Reload the sizes grid (every item's sizes, with the item name)."""
        for iid in self.size_grid.get_children():
            self.size_grid.delete(iid)
        for row in database.get_all_sizes(self.conn):
            self.size_grid.insert("", "end", iid=row["size_id"],
                                  values=(row["item_name"], row["size"], row["stock_qty"]))

    def display_selected_item(self):
        """Load the clicked item row into the editor fields."""
        selection = self.item_grid.selection()
        if not selection:
            return
        row = database.get_item_by_id(self.conn, int(selection[0]))
        if row is None:
            return
        self.selected_item_id = row["item_id"]
        self.name_entry.delete(0, "end")
        self.name_entry.insert(0, row["item_name"])
        self.description_text.delete("1.0", "end")
        self.description_text.insert("1.0", row["description"] or "")
        self.price_entry.delete(0, "end")
        self.price_entry.insert(0, "%.2f" % row["price"])
        self.image_entry.delete(0, "end")
        self.image_entry.insert(0, row["image_path"] or "")
        self.category_combo.set(row["cat_name"])

    def display_selected_size(self):
        """Load the clicked size row into the size editor fields."""
        selection = self.size_grid.selection()
        if not selection:
            self.size_name_entry.delete(0, "end")
            self.size_stock_entry.delete(0, "end")
            return
        size_id = int(selection[0])
        for row in database.get_all_sizes(self.conn):
            if row["size_id"] == size_id:
                self.size_name_entry.delete(0, "end")
                self.size_name_entry.insert(0, row["size"])
                self.size_stock_entry.delete(0, "end")
                self.size_stock_entry.insert(0, str(row["stock_qty"]))
                return

    def clear_fields(self):
        self.selected_item_id = 0
        self.name_entry.delete(0, "end")
        self.description_text.delete("1.0", "end")
        self.price_entry.delete(0, "end")
        self.image_entry.delete(0, "end")

    def _read_item_fields(self):
        """Read and check the item editor fields.

        Returns (name, category_id, description, price, image) or None
        after showing the matching warning message.
        """
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showwarning("Admin Panel", "Item name is required.")
            return None
        category_name = self.category_combo.get().strip()
        if not category_name:
            messagebox.showwarning("Admin Panel", "Please select a category.")
            return None
        price = try_price(self.price_entry.get())
        if price is None:
            messagebox.showwarning("Admin Panel", "Please enter a valid price.")
            return None
        category_id = database.get_category_id_by_name(self.conn, category_name)
        description = self.description_text.get("1.0", "end").strip()
        image = self.image_entry.get().strip()
        return name, category_id, description, price, image

    # -- item buttons ---------------------------------------------------------

    def add_item_clicked(self):
        fields = self._read_item_fields()
        if fields is None:
            return
        name, category_id, description, price, image = fields
        self.selected_item_id = database.add_item(
            self.conn, name, category_id, description, price, image)
        messagebox.showinfo("Admin Panel",
                            "Item added. Now add at least one size below before it can be sold.")
        self.refresh_items()
        self.refresh_sizes()

    def update_item_clicked(self):
        if self.selected_item_id == 0:
            messagebox.showwarning("Admin Panel", "Please select an item to update.")
            return
        fields = self._read_item_fields()
        if fields is None:
            return
        name, category_id, description, price, image = fields
        database.update_item(self.conn, self.selected_item_id,
                             name, category_id, description, price, image)
        messagebox.showinfo("Admin Panel", "Item updated.")
        self.refresh_items()

    def delete_item_clicked(self):
        if self.selected_item_id == 0:
            messagebox.showwarning("Admin Panel", "Please select an item to delete.")
            return
        if not messagebox.askyesno("Admin Panel",
                                   "Delete this item (and all its sizes) permanently?"):
            return
        database.delete_item(self.conn, self.selected_item_id)
        self.refresh_items()
        self.refresh_sizes()
        self.clear_fields()

    # -- size buttons ---------------------------------------------------------

    def _read_size_fields(self, need_stock=True):
        """Read and check the size editor fields. Returns (size, stock) or None."""
        size_name = self.size_name_entry.get().strip()
        if not size_name:
            messagebox.showwarning("Admin Panel", "Please enter a size (e.g. S, M, L, XL).")
            return None
        stock = try_int(self.size_stock_entry.get())
        if stock is None or stock < 0:
            messagebox.showwarning("Admin Panel", "Please enter a valid whole number (0 or more).")
            return None
        return size_name, stock

    def add_size_clicked(self):
        if self.selected_item_id == 0:
            messagebox.showwarning("Admin Panel", "Please select an item first.")
            return
        fields = self._read_size_fields()
        if fields is None:
            return
        size_name, stock = fields
        if not database.add_item_size(self.conn, self.selected_item_id, size_name, stock):
            messagebox.showwarning("Admin Panel",
                                   "This item already has that size. Use Update Size instead.")
            return
        self.refresh_sizes()

    def update_size_clicked(self):
        selection = self.size_grid.selection()
        if not selection:
            messagebox.showwarning("Admin Panel",
                                   "Click on a row in the sizes grid to choose which size to update.")
            return
        fields = self._read_size_fields()
        if fields is None:
            return
        size_name, stock = fields
        database.update_item_size(self.conn, int(selection[0]), size_name, stock)
        self.refresh_sizes()

    def delete_size_clicked(self):
        selection = self.size_grid.selection()
        if not selection:
            messagebox.showwarning("Admin Panel",
                                   "Click on a row in the sizes grid to choose which size to delete.")
            return
        if not messagebox.askyesno("Admin Panel", "Delete this size?"):
            return
        database.delete_item_size(self.conn, int(selection[0]))
        self.refresh_sizes()

    # -- sales report ---------------------------------------------------------

    def generate_report_clicked(self):
        """Show units sold + revenue per item, and save the report to a text file."""
        rows = database.get_sales_report(self.conn)

        lines = []
        lines.append("CROWN COLLECTIVE - SALES REPORT")
        lines.append("===============================")
        total_units = 0
        total_revenue = 0.0
        if rows:
            for item_name, units_sold, revenue in rows:
                total_units += units_sold
                total_revenue += revenue
                lines.append("%s: %d sold - %s" % (item_name, units_sold, format_money(revenue)))
        else:
            lines.append("No sales yet.")
        lines.append("-------------------------------")
        lines.append("Total units sold: %d" % total_units)
        lines.append("Total revenue: %s" % format_money(total_revenue))
        text = "\n".join(lines) + "\n"

        self.report_text.delete("1.0", "end")
        self.report_text.insert("1.0", text)

        os.makedirs(os.path.dirname(REPORT_PATH), exist_ok=True)
        with open(REPORT_PATH, "w", encoding="utf-8") as f:
            f.write(text)
        messagebox.showinfo("Admin Panel", "Sales report generated and saved to reports/sales_report.txt.")
