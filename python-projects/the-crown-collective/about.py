"""About Us window for The Crown Collective (like frmAboutUs in Delphi)."""

import tkinter as tk

from theme import BLACK, CREAM, NORMAL_FONT, TITLE_FONT

ABOUT_TEXT = (
    "Crown Collective is a fashion retailer bringing together streetwear, "
    "formal wear, casual essentials and accessories under one roof.\n\n"
    "This application demonstrates a simple online store built in Python, "
    "backed by a SQLite database, featuring account registration, "
    "a searchable and sortable catalogue, a shopping cart, checkout with "
    "automatic receipt generation, and an admin panel for full item "
    "management and sales reporting."
)


class AboutWindow:
    """Shows the store information and a Close button."""

    def __init__(self, root):
        self.window = tk.Toplevel(root)
        self.window.title("About Crown Collective")
        self.window.configure(bg=CREAM)
        self.window.resizable(False, False)
        self.window.grab_set()

        header = tk.Frame(self.window, bg=BLACK)
        header.pack(fill="x")
        tk.Label(header, text="About Us", font=TITLE_FONT,
                 fg="white", bg=BLACK).pack(anchor="w", padx=16, pady=10)

        text = tk.Text(self.window, font=NORMAL_FONT, bg=CREAM,
                       wrap="word", width=62, height=12, relief="flat")
        text.pack(padx=16, pady=12, fill="both", expand=True)
        text.insert("1.0", ABOUT_TEXT)
        text.config(state="disabled")  # read-only, like the Delphi memo

        tk.Button(self.window, text="Close", font=NORMAL_FONT, bg=BLACK, fg="white",
                  width=12, command=self.window.destroy).pack(pady=(0, 14))

        self.window.update_idletasks()
        width = 560
        height = 360
        x = (self.window.winfo_screenwidth() - width) // 2
        y = (self.window.winfo_screenheight() - height) // 2
        self.window.geometry("%dx%d+%d+%d" % (width, height, x, y))
