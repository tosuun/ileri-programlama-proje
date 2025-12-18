import sqlite3
import difflib

def get_order_status(order_id: int):
    conn = sqlite3.connect("food_delivery.db")
    cursor = conn.cursor()
    cursor.execute("SELECT status FROM orders WHERE order_id = ?", (order_id,))
    result = cursor.fetchone()
    conn.close()
    if result:
        return result[0]
    return None

def get_closest_food_name(item: str):
    conn = sqlite3.connect("food_delivery.db")
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM food_items")
    all_items = [row[0] for row in cursor.fetchall()]
    conn.close()
    
    matches = difflib.get_close_matches(item, all_items, n=1, cutoff=0.6)
    if matches:
        return matches[0]
    return None

def get_price(item_name: str):
    conn = sqlite3.connect("food_delivery.db")
    cursor = conn.cursor()
    cursor.execute("SELECT price FROM food_items WHERE name = ?", (item_name,))
    result = cursor.fetchone()
    conn.close()
    if result:
        return result[0]
    else:
        # Try finding a close match
        closest = get_closest_food_name(item_name)
        if closest:
             return get_price(closest)
        return -1

def insert_order(total_price: float, order_items: dict):
    conn = sqlite3.connect("food_delivery.db")
    cursor = conn.cursor()
    
    # Insert into orders
    cursor.execute("INSERT INTO orders (total_price, status) VALUES (?, ?)", (total_price, "Hazırlanıyor"))
    order_id = cursor.lastrowid
    
    # Insert into order_items
    # order_items is a dict {food_name: quantity}
    # We need item_id for each food_name
    for food_name, quantity in order_items.items():
        cursor.execute("SELECT item_id, price FROM food_items WHERE name = ?", (food_name,))
        item_result = cursor.fetchone()
        if item_result:
            item_id = item_result[0]
            price = item_result[1]
            cursor.execute("INSERT INTO order_items (order_id, item_id, quantity, price) VALUES (?, ?, ?, ?)", 
                           (order_id, item_id, quantity, price))
    
    conn.commit()
    conn.close()
    return order_id

def get_total_order_price(order_id: int):
    conn = sqlite3.connect("food_delivery.db")
    cursor = conn.cursor()
    cursor.execute("SELECT total_price FROM orders WHERE order_id = ?", (order_id,))
    result = cursor.fetchone()
    conn.close()
    if result:
        return result[0]
    return 0

def get_all_orders():
    conn = sqlite3.connect("food_delivery.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM orders")
    orders = []
    for row in cursor.fetchall():
        orders.append({
            "order_id": row[0],
            "total_price": row[1],
            "status": row[2]
        })
    conn.close()
    return orders

    conn.close()
    return orders

def update_order_status(order_id: int, status: str):
    conn = sqlite3.connect("food_delivery.db")
    cursor = conn.cursor()
    cursor.execute("UPDATE orders SET status = ? WHERE order_id = ?", (status, order_id))
    conn.commit()
    conn.close()

def delete_order(order_id: int):
    conn = sqlite3.connect("food_delivery.db")
    cursor = conn.cursor()
    # Delete from order_items first due to foreign key (though SQLite needs PRAGMA foreign_keys=ON usually, good practice)
    cursor.execute("DELETE FROM order_items WHERE order_id = ?", (order_id,))
    cursor.execute("DELETE FROM orders WHERE order_id = ?", (order_id,))
    conn.commit()
    conn.close()

def get_menu():
    conn = sqlite3.connect("food_delivery.db")
    cursor = conn.cursor()
    cursor.execute("SELECT name, price FROM food_items")
    items = cursor.fetchall()
    conn.close()
    
    # Format: "Lahmacun (50 TL), Ayran (20 TL)..."
    menu_str = ", ".join([f"{item[0]} ({int(item[1])} TL)" for item in items])
    return menu_str
