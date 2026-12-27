"""Factory Stock Management System (Python + MySQL)."""
from getpass import getpass

import mysql.connector


def connect():
    user = input("MySQL username [root]: ").strip() or "root"
    password = getpass("MySQL password: ")
    return mysql.connector.connect(
        host="localhost", user=user, password=password, database="factory_stock"
    )


def ask_text(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("This cannot be empty.")


def ask_number(prompt, minimum=1):
    while True:
        value = input(prompt).strip()
        if value.isdecimal() and int(value) >= minimum:
            return int(value)
        print(f"Enter a whole number, {minimum} or more.")


def show(cursor, query, headers, params=()):
    cursor.execute(query, params)
    rows = cursor.fetchall()
    if not rows:
        print("No records found.")
        return
    print("".join(f"{h:<20}" for h in headers))
    print("-" * 20 * len(headers))
    for row in rows:
        print("".join(f"{str(v):<20}" for v in row))


def add_supplier(db, cursor):
    name = ask_text("Supplier name: ")
    phone = input("Phone: ").strip()
    cursor.execute(
        "INSERT INTO suppliers (name, phone) VALUES (%s, %s)", (name, phone)
    )
    db.commit()
    print(f"Supplier added with ID {cursor.lastrowid}.")


def add_item(db, cursor):
    show(cursor, "SELECT supplier_id, name FROM suppliers", ["ID", "Supplier"])
    name = ask_text("Item name: ")
    reorder = ask_number("Reorder level: ", 0)
    supplier_id = ask_number("Supplier ID: ")
    cursor.execute(
        "INSERT INTO items (name, reorder_level, supplier_id) VALUES (%s, %s, %s)",
        (name, reorder, supplier_id),
    )
    db.commit()
    print(f"Item added with ID {cursor.lastrowid}.")


def move_stock(db, cursor, txn_type):
    item_id = ask_number("Item ID: ")
    qty = ask_number("Quantity: ")
    if txn_type == "IN":
        cursor.execute(
            "UPDATE items SET quantity = quantity + %s WHERE item_id = %s",
            (qty, item_id),
        )
    else:
        # The quantity check stops stock from going below zero.
        cursor.execute(
            "UPDATE items SET quantity = quantity - %s "
            "WHERE item_id = %s AND quantity >= %s",
            (qty, item_id, qty),
        )
    if cursor.rowcount == 0:
        db.rollback()
        print("Failed: item not found or not enough stock.")
        return
    cursor.execute(
        "INSERT INTO transactions (item_id, txn_type, quantity) VALUES (%s, %s, %s)",
        (item_id, txn_type, qty),
    )
    db.commit()  # stock change and history are saved together
    print("Stock updated.")


def search_item(cursor):
    name = ask_text("Item name to search: ")
    show(cursor, ITEMS_QUERY + " WHERE i.name LIKE %s", ITEM_HEADERS, (f"%{name}%",))

ITEMS_QUERY = (
    "SELECT i.item_id, i.name, i.quantity, i.reorder_level, s.name "
    "FROM items i JOIN suppliers s ON i.supplier_id = s.supplier_id"
)
ITEM_HEADERS = ["ID", "Item", "Quantity", "Reorder Level", "Supplier"]

MENU = """
===== FACTORY STOCK MANAGEMENT =====
1. Add supplier
2. Add item
3. Stock IN (received)
4. Stock OUT (used)
5. View stock
6. Low stock alert
7. Transaction history
8. Search item by name
0. Exit
"""


def main():
    try:
        db = connect()
    except mysql.connector.Error as error:
        print(f"Could not connect: {error}")
        return
    cursor = db.cursor()
    actions = {
        "1": lambda: add_supplier(db, cursor),
        "2": lambda: add_item(db, cursor),
        "3": lambda: move_stock(db, cursor, "IN"),
        "4": lambda: move_stock(db, cursor, "OUT"),
        "5": lambda: show(cursor, ITEMS_QUERY, ITEM_HEADERS),
        "6": lambda: show(
            cursor, ITEMS_QUERY + " WHERE i.quantity <= i.reorder_level", ITEM_HEADERS
        ),
        "7": lambda: show(
            cursor,
            "SELECT t.txn_id, i.name, t.txn_type, t.quantity, t.txn_time "
            "FROM transactions t JOIN items i ON t.item_id = i.item_id "
            "ORDER BY t.txn_id DESC",
            ["Txn ID", "Item", "Type", "Quantity", "Time"],
        ),
        "8": lambda: search_item(cursor),
    }
    while True:
        print(MENU)
        choice = input("Choose: ").strip()
        if choice == "0":
            break
        action = actions.get(choice)
        if action is None:
            print("Invalid choice.")
            continue
        try:
            action()
            db.commit()  # end the read so the next view shows fresh data
        except mysql.connector.Error as error:
            db.rollback()
            print(f"Database error: {error}")
    cursor.close()
    db.close()


if __name__ == "__main__":
    main()
