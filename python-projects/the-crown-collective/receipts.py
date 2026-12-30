"""Receipt writing for The Crown Collective.

When a customer places an order, a text receipt is saved as
receipts/Order_<OrderID>.txt - the same format as the Delphi version
(see the sample Receipts/Order_11.txt from the PAT project).
"""

import os

from validation import format_money

APP_DIR = os.path.dirname(os.path.abspath(__file__))
RECEIPT_FOLDER = os.path.join(APP_DIR, "receipts")


def build_receipt_text(order_id, order_date, customer_name, delivery_address, lines, total):
    """Build the receipt as one string.

    lines is a list of (quantity, item_name, size, line_total) tuples.
    Money is shown with a comma decimal separator, like the Delphi sample.
    """
    out = []
    out.append("========================================")
    out.append("         CROWN COLLECTIVE - RECEIPT")
    out.append("======================================")
    out.append("Order #     : %s" % order_id)
    out.append("Date        : %s" % order_date)
    out.append("Customer    : %s" % customer_name)
    out.append("Deliver to  : %s" % delivery_address)
    out.append("---------------------------------------")
    for quantity, item_name, size, line_total in lines:
        out.append("%d x %s (%s)  %s" % (quantity, item_name, size, format_money(line_total)))
    out.append("----------------------------------------")
    out.append("TOTAL: %s" % format_money(total))
    out.append("========================================")
    out.append("Thank you for shopping with us!")
    return "\n".join(out) + "\n"


def write_receipt(order_id, order_date, customer_name, delivery_address, lines, total):
    """Write the receipt file and return its full path.

    The receipts folder is created automatically if it does not exist,
    just like the Delphi version.
    """
    os.makedirs(RECEIPT_FOLDER, exist_ok=True)
    path = os.path.join(RECEIPT_FOLDER, "Order_%d.txt" % order_id)
    text = build_receipt_text(order_id, order_date, customer_name,
                              delivery_address, lines, total)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return path
