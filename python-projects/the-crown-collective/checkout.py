"""Checkout screen for The Crown Collective (like frmCheckout in Delphi).

The customer enters a delivery address, sees the order summary and
total, then clicks Place Order. Placing the order:
  1. inserts the order header and its lines,
  2. takes the quantities off the per-size stock,
  3. writes a text receipt to the receipts folder,
  4. empties the cart.
The window returns True when an order was placed successfully.
"""

import tkinter as tk
from tkinter import messagebox

import database
import receipts
from theme import BOLD_FONT, BLACK, CREAM, NORMAL_FONT, WHITE
from validation import format_money


class CheckoutWindow(tk.Toplevel):
    """Modal checkout window. `placed` is True after a successful order."""

    def __init__(self, root, conn, current_user):
        super().__init__(root)
        self.conn = conn
        self.current_user = current_user
        self.placed = False  # becomes True after a successful order

        self.title("Checkout")
        self.configure(bg=CREAM)
        self.resizable(False, False)
        self.grab_set()  # modal, like ShowModal in Delphi

        header = tk.Frame(self, bg=BLACK)
        header.pack(fill="x")
        tk.Label(header, text="Checkout", font=("Segoe UI", 16, "bold"),
                 fg="white", bg=BLACK).pack(anchor="w", padx=16, pady=10)

        tk.Label(self, text="Delivery Address", font=NORMAL_FONT, bg=CREAM).pack(anchor="w", padx=16, pady=(12, 2))
        self.address_text = tk.Text(self, font=NORMAL_FONT, width=58, height=3)
        self.address_text.pack(padx=16, fill="x")

        tk.Label(self, text="Order Summary", font=NORMAL_FONT, bg=CREAM).pack(anchor="w", padx=16, pady=(12, 2))
        self.summary_text = tk.Text(self, font=NORMAL_FONT, width=58, height=10)
        self.summary_text.pack(padx=16, fill="x")
        self.summary_text.config(state="disabled")

        self.total_label = tk.Label(self, text="Total: R 0,00", font=BOLD_FONT, bg=CREAM)
        self.total_label.pack(anchor="w", padx=16, pady=(8, 0))

        buttons = tk.Frame(self, bg=CREAM)
        buttons.pack(fill="x", padx=16, pady=14)
        tk.Button(buttons, text="Place Order", font=BOLD_FONT, bg=BLACK, fg="white",
                  padx=12, command=self.place_order_clicked).pack(side="right", padx=4)
        tk.Button(buttons, text="Cancel", font=NORMAL_FONT, bg=WHITE, fg=BLACK,
                  command=self.destroy).pack(side="right", padx=4)

        self.geometry("600x520")
        self._centre()
        self.show_summary()

    def _centre(self):
        self.update_idletasks()
        x = (self.winfo_screenwidth() - self.winfo_width()) // 2
        y = (self.winfo_screenheight() - self.winfo_height()) // 2
        self.geometry("+%d+%d" % (x, y))

    def show_summary(self):
        """Fill the summary box and total label from the cart."""
        lines = database.get_cart_lines(self.conn, self.current_user.get_user_id())
        self.summary_text.config(state="normal")
        self.summary_text.delete("1.0", "end")
        total = 0.0
        for line in lines:
            total += line["line_total"]
            self.summary_text.insert(
                "end", "%d x %s (%s)  -  %s\n" % (line["quantity"], line["item_name"],
                                                  line["size"],
                                                  format_money(line["line_total"])))
        self.summary_text.config(state="disabled")
        self.total_label.config(text="Total: %s" % format_money(total))

    def place_order_clicked(self):
        address = self.address_text.get("1.0", "end").strip()
        if not address:
            messagebox.showwarning("Crown Collective", "Please enter a delivery address.")
            return

        lines = database.get_cart_lines(self.conn, self.current_user.get_user_id())
        if not lines:
            messagebox.showwarning("Crown Collective", "Your cart is empty.")
            return

        # Save the order, order items and stock changes in the database.
        order = database.place_order(self.conn, self.current_user.get_user_id(), address)

        # Write the text receipt (the folder is created automatically).
        receipts.write_receipt(order["order_id"], order["order_date"],
                               self.current_user.get_full_name(), address,
                               order["lines"], order["total"])

        messagebox.showinfo("Crown Collective",
                            "Order #%d placed successfully! "
                            "A receipt has been saved to the receipts folder."
                            % order["order_id"])
        self.placed = True
        self.destroy()
