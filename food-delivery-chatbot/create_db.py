import sqlite3

def create_database():
    conn = sqlite3.connect('food_delivery.db')
    cursor = conn.cursor()

    # Drop tables to ensure a clean slate
    cursor.execute('DROP TABLE IF EXISTS order_items')
    cursor.execute('DROP TABLE IF EXISTS orders')
    cursor.execute('DROP TABLE IF EXISTS food_items')

    # Create food_items table
    cursor.execute('''
        CREATE TABLE food_items (
            item_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL
        )
    ''')

    # Create orders table
    cursor.execute('''
        CREATE TABLE orders (
            order_id INTEGER PRIMARY KEY AUTOINCREMENT,
            total_price REAL NOT NULL,
            status TEXT NOT NULL
        )
    ''')

    # Create order_items table
    cursor.execute('''
        CREATE TABLE order_items (
            order_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER,
            item_id INTEGER,
            quantity INTEGER,
            price REAL,
            FOREIGN KEY (order_id) REFERENCES orders (order_id),
            FOREIGN KEY (item_id) REFERENCES food_items (item_id)
        )
    ''')

    # Seed food_items
    food_items = [
        ('Lahmacun', 50),
        ('Adana Kebap', 220),
        ('Urfa Kebap', 200),
        ('Ayran', 20),
        ('İskender', 300),
        ('Mercimek Çorbası', 60),
        ('Künefe', 100),
        ('Çiğ Köfte Dürüm', 70),
        ('Kola', 30),
        ('Çay', 10),
        ('Şalgam', 25)
    ]

    cursor.executemany('INSERT INTO food_items (name, price) VALUES (?, ?)', food_items)
    
    # Seed a few dummy orders for tracking
    orders = [
        (40, 'Yolda'),
        (41, 'Teslim Edildi')
    ]
    cursor.executemany('INSERT INTO orders (order_id, total_price, status) VALUES (?, 0, ?)', orders)

    conn.commit()
    conn.close()
    print("Database drop/create and seeded successfully.")

if __name__ == "__main__":
    create_database()
