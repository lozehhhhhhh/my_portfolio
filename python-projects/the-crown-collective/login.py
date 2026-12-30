"""Login / Register screen for The Crown Collective.

This is the first screen the customer sees (like frmLogin in Delphi).
It has two tabs:
  - Login:           email + password
  - Create Account:  full name, email, password, confirm password

Validation messages match the Delphi version exactly.
"""

import tkinter as tk
from tkinter import messagebox, ttk

import database
from models import User
from theme import BLACK, CREAM, GOLD, NORMAL_FONT, TITLE_FONT
from validation import email_looks_valid, password_is_long_enough


class LoginWindow:
    """The login/register window. Calls on_success(user) after a good login."""

    def __init__(self, root, conn, on_success):
        self.conn = conn
        self.on_success = on_success
        self.user = None  # the logged-in User object, set on success

        self.window = tk.Toplevel(root)
        self.window.title("Crown Collective - Login")
        self.window.configure(bg=CREAM)
        self.window.resizable(False, False)
        self.window.grab_set()  # like a modal dialog in Delphi

        self._build_header()
        self._build_tabs()
        self._centre_window(460, 520)

    # -- layout -----------------------------------------------------------

    def _build_header(self):
        header = tk.Frame(self.window, bg=BLACK)
        header.pack(fill="x")
        tk.Label(header, text="CROWN COLLECTIVE", font=TITLE_FONT,
                 fg="white", bg=BLACK).pack(pady=(14, 2))
        tk.Label(header, text="Premium fashion, made simple",
                 font=("Segoe UI", 10, "italic"), fg=GOLD, bg=BLACK).pack(pady=(0, 14))

    def _build_tabs(self):
        self.tabs = ttk.Notebook(self.window)
        self.tabs.pack(fill="both", expand=True, padx=20, pady=16)

        # --- Login tab ---
        login_tab = tk.Frame(self.tabs, bg=CREAM)
        self.tabs.add(login_tab, text="Login")

        tk.Label(login_tab, text="Email", font=NORMAL_FONT, bg=CREAM).pack(anchor="w", padx=24, pady=(18, 2))
        self.login_email = tk.Entry(login_tab, font=NORMAL_FONT, width=38)
        self.login_email.pack(padx=24, fill="x")

        tk.Label(login_tab, text="Password", font=NORMAL_FONT, bg=CREAM).pack(anchor="w", padx=24, pady=(12, 2))
        self.login_password = tk.Entry(login_tab, font=NORMAL_FONT, width=38, show="*")
        self.login_password.pack(padx=24, fill="x")
        self.login_password.bind("<Return>", lambda event: self.login_clicked())

        tk.Button(login_tab, text="Log In", font=NORMAL_FONT, bg=BLACK, fg="white",
                  activebackground=GOLD, padx=20, pady=6,
                  command=self.login_clicked).pack(pady=22)

        # --- Create Account tab ---
        register_tab = tk.Frame(self.tabs, bg=CREAM)
        self.tabs.add(register_tab, text="Create Account")

        tk.Label(register_tab, text="Full Name", font=NORMAL_FONT, bg=CREAM).pack(anchor="w", padx=24, pady=(14, 2))
        self.reg_name = tk.Entry(register_tab, font=NORMAL_FONT, width=38)
        self.reg_name.pack(padx=24, fill="x")

        tk.Label(register_tab, text="Email", font=NORMAL_FONT, bg=CREAM).pack(anchor="w", padx=24, pady=(10, 2))
        self.reg_email = tk.Entry(register_tab, font=NORMAL_FONT, width=38)
        self.reg_email.pack(padx=24, fill="x")

        tk.Label(register_tab, text="Password (at least 6 characters)", font=NORMAL_FONT, bg=CREAM).pack(anchor="w", padx=24, pady=(10, 2))
        self.reg_password = tk.Entry(register_tab, font=NORMAL_FONT, width=38, show="*")
        self.reg_password.pack(padx=24, fill="x")

        tk.Label(register_tab, text="Confirm Password", font=NORMAL_FONT, bg=CREAM).pack(anchor="w", padx=24, pady=(10, 2))
        self.reg_confirm = tk.Entry(register_tab, font=NORMAL_FONT, width=38, show="*")
        self.reg_confirm.pack(padx=24, fill="x")
        self.reg_confirm.bind("<Return>", lambda event: self.register_clicked())

        tk.Button(register_tab, text="Create Account", font=NORMAL_FONT, bg=BLACK, fg="white",
                  activebackground=GOLD, padx=20, pady=6,
                  command=self.register_clicked).pack(pady=18)

    def _centre_window(self, width, height):
        self.window.update_idletasks()
        x = (self.window.winfo_screenwidth() - width) // 2
        y = (self.window.winfo_screenheight() - height) // 2
        self.window.geometry("%dx%d+%d+%d" % (width, height, x, y))

    # -- button handlers ---------------------------------------------------

    def login_clicked(self):
        """Check the email/password against tbl_users (same rules as Delphi)."""
        email = self.login_email.get().strip()
        password = self.login_password.get()  # no strip: spaces count as characters

        if not email or not password:
            messagebox.showwarning("Crown Collective", "Please enter both email and password.")
            return

        row = database.find_user_by_email(self.conn, email)
        if row is None or row["password"] != password:
            messagebox.showwarning("Crown Collective", "Invalid email or password.")
            return

        self.user = User(row["user_id"], row["full_name"], row["email"], row["user_role"])
        self.window.destroy()
        self.on_success(self.user)

    def register_clicked(self):
        """Create a new Customer account (same validation as Delphi)."""
        full_name = self.reg_name.get().strip()
        email = self.reg_email.get().strip()
        password = self.reg_password.get()   # no strip, for the same reason as Delphi
        confirm = self.reg_confirm.get()

        if not full_name:
            messagebox.showwarning("Crown Collective", "Please enter your full name.")
            return
        if not email_looks_valid(email):
            messagebox.showwarning("Crown Collective", "Please enter a valid email address.")
            return
        if not password_is_long_enough(password):
            messagebox.showwarning("Crown Collective", "Password must be at least 6 characters.")
            return
        if password != confirm:
            messagebox.showwarning("Crown Collective", "Passwords do not match.")
            return
        if database.find_user_by_email(self.conn, email) is not None:
            messagebox.showwarning("Crown Collective", "An account with that email already exists.")
            return

        database.create_customer(self.conn, full_name, email, password)
        messagebox.showinfo("Crown Collective", "Account created! You can now log in.")

        # Switch to the Login tab with the email already filled in.
        self.tabs.select(0)
        self.login_email.delete(0, "end")
        self.login_email.insert(0, email)
        self.login_password.focus_set()
