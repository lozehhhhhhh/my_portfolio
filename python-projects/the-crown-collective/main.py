"""The Crown Collective - main entry point.

This replaces the Delphi FashionStoreApp.dpr file. It does three things:
  1. creates/open the SQLite database (and seeds starter data once),
  2. shows the Login screen first (like the Delphi modal login),
  3. only when login succeeds, shows the catalogue. Logging out brings
     the login screen back; closing it ends the app - exactly like Delphi.

Run it with:  python main.py
"""

import tkinter as tk

import database
from catalogue import CatalogueWindow
from login import LoginWindow


class App:
    """Holds the shared connection and current user, and swaps screens."""

    def __init__(self, root):
        self.root = root
        self.conn = database.initialise_database()
        self.current_user = None
        self.show_login()

    def show_login(self):
        """Show the login window; on success open the catalogue."""
        self.login_window = LoginWindow(self.root, self.conn, self.open_catalogue)

    def open_catalogue(self, user):
        """Called by the login screen after a successful login."""
        self.current_user = user
        self.catalogue = CatalogueWindow(self.root, self.conn, user, self.show_login)


def main():
    root = tk.Tk()
    root.withdraw()  # the login window is the first thing the user sees
    app = App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
