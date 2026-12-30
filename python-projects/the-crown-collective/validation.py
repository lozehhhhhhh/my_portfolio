"""Small input-checking helpers, shared by the screens.

These reproduce the checks your Delphi app made (for example: "password
must be at least 6 characters", "email must look valid"), but as tiny
functions that return True/False or the parsed value (or None).
The screens then show the matching message, just like ShowMessage did.
"""


def email_looks_valid(email):
    """Check an email looks valid: must contain '@' and '.' (like the Delphi)."""
    if email is None:
        return False
    return "@" in email and "." in email


def password_is_long_enough(password):
    """Passwords must be at least 6 characters long."""
    return len(password) >= 6


def try_int(text):
    """Return int(text), or None if the text is not a whole number."""
    try:
        return int(str(text).strip())
    except (TypeError, ValueError):
        return None


def try_price(text):
    """Return float(text), or None if the text is not a number."""
    try:
        return float(str(text).strip().replace(",", "."))
    except (TypeError, ValueError):
        return None


def format_money(amount):
    """Format a number as Rand with a comma decimal separator, e.g. R 1 799,98."""
    return "R " + ("%.2f" % amount).replace(".", ",")
