"""Shopping cart screen for The Crown Collective (like frmCart in Delphi).

Shows the logged-in customer's cart lines (Item, Size, Qty, Unit Price,
Line Total) and the grand total. The customer can update a line's
quantity (0 or less removes the line), remove a line, or check out.
"""

import tkinter as tk
from tkinter import messagebox, ttk

import database
from theme import (BLACK, BOLD_FONT, CREAM, DANGER_BG, NORMAL_FONT, WHITE)
from validation import format_money, try_int


class CartWindow:
    """The customer's shopping cart (modal, like the Delphi version)."""

    def __init__(self, root, conn, current_user):
        self.conn = conn
        self.current_user = current_user

        self.window = tk.Toplevel(root)
        self.window.title("Your Cart")
        self.window.configure(bg=CREAM)
        self.window.resizable(False, False)
        self.window.grab_set()  # modal, like ShowModal in Delphi

        header = tk.Frame(self.window, bg=BLACK)
        header.pack(fill="x")
        tk.Label(header, text="Your Cart", font=("Segoe UI", 16, "bold"),
                 fg="white", bg=BLACK).pack(anchor="w", padx=16, pady=10)

        columns = ("item", "size", "qty", "unit_price", "line_total")
        self.grid = ttk.Treeview(self.window, columns=columns,
                                 show="headings", selectmode="browse")
        for col, title, width in [("item", "Item", 220), ("size", "Size", 80),
                                  ("qty", "Qty", 60), ("unit_price", "Unit Price", 110),
                                  ("line_total", "Line Total", 120)]:
            self.grid.heading(col, text=title)
            self.grid.column(col, width=width)
        self.grid.pack(fill="both", expand=True, padx=12, pady=8)

        self.total_label = tk.Label(self.window, text="Grand Total: R 0,00",
                                    font=BOLD_FONT, bg=CREAM)
        self.total_label.pack(anchor="e", padx=16, pady=(0, 6))

        actions = tk.Frame(self.window, bg=CREAM)
        actions.pack(fill="x", padx=12, pady=(0, 14))

        tk.Label(actions, text="New Qty:", font=NORMAL_FONT, bg=CREAM).pack(side="left")
        self.qty_entry = tk.Entry(actions, font=NORMAL_FONT, width=6)
        self.qty_entry.insert(0, "1")
        self.qty_entry.pack(side="left", padx=(6, 10))
        tk.Button(actions, text="Update Qty", font=NORMAL_FONT, bg=BLACK, fg="white",
                  command=self.update_qty_clicked).pack(side="left", padx=4)
        tk.Button(actions, text="Remove", font=NORMAL_FONT, bg=DANGER_BG, fg="white",
                  command=self.remove_clicked).pack(side="left", padx=4)
        tk.Button(actions, text="Checkout", font=BOLD_FONT, bg=BLACK, fg="white",
                  padx=10, command=self.checkout_clicked).pack(side="right", padx=4)
        tk.Button(actions, text="Continue Shopping", font=NORMAL_FONT, bg=WHITE, fg=BLACK,
                  command=self.window.destroy).pack(side="right", padx=4)

        self.window.geometry("700x500")
        self._centre()
        self.refresh_list()

    def _centre(self):
        self.window.update_idletasks()
        width = self.window.winfo_width()
        height = self.window.winfo_height()
        x = (self.window.winfo_screenwidth() - width) // 2
        y = (self.window.winfo_screenheight() - height) // 2
        self.window.geometry("+%d+%d" % (x, y))

    def refresh_list(self):
        """Reload the grid and the grand total from the database."""
        for iid in self.grid.get_children():
            self.grid.delete(iid)
        lines = database.get_cart_lines(self.conn, self.current_user.get_user_id())
        total = 0.0
        for line in lines:
            total += line["line_total"]
            self.grid.insert("", "end", iid=line["cart_id"],
                             values=(line["item_name"], line["size"], line["quantity"],
                                     format_money(line["unit_price"]),
                                     format_money(line["line_total"])))
        self.total_label.config(text="Grand Total: %s" % format_money(total))

    def selected_cart_id(self):
        """The CartID of the selected grid row, or None if nothing is selected."""
        selection = self.grid.selection()
        if not selection:
            return None
        return int(selection[0])

    def update_qty_clicked(self):
        cart_id = self.selected_cart_id()
        if cart_id is None:
            messagebox.showwarning("Crown Collective", "Please select a cart line first.")
            return
        new_qty = try_int(self.qty_entry.get())
        if new_qty is None:
            messagebox.showwarning("Crown Collective", "Please enter a valid quantity.")
            return
        # A quantity of 0 or less removes the line (handled in the database layer).
        database.update_cart_quantity(self.conn, cart_id, new_qty)
        self.refresh_list()

    def remove_clicked(self):
        cart_id = self.selected_cart_id()
        if cart_id is None:
            messagebox.showwarning("Crown Collective", "Please select a cart line first.")
            return
        database.remove_cart_line(self.conn, cart_id)
        self.refresh_list()

    def checkout_clicked(self):
        if not self.grid.get_children():
            messagebox.showwarning("Crown Collective", "Your cart is empty.")
            return
        from checkout import CheckoutWindow
        checkout = CheckoutWindow(self.window, self.conn, self.current_user)
        self.window.wait_window(checkout)  # wait until checkout closes
        if checkout.placed:
            self.window.destroy()  # order done: back to the catalogue (like Delphi)
        else:
            self.refresh_list()
