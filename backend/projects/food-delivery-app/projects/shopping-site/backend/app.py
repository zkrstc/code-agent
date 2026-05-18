from flask import Flask, jsonify, request
from flask_cors import CORS
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)
CORS(app)

# Database initialization
def init_db():
    conn = sqlite3.connect('shopping.db')
    cursor = conn.cursor()
    
    # Products table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            price REAL NOT NULL,
            category TEXT,
            image_url TEXT,
            stock INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Orders table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT,
            customer_email TEXT,
            total_amount REAL NOT NULL,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Order items table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER,
            product_id INTEGER,
            quantity INTEGER,
            price REAL,
            FOREIGN KEY (order_id) REFERENCES orders (id),
            FOREIGN KEY (product_id) REFERENCES products (id)
        )
    ''')
    
    # Insert sample products
    cursor.execute("SELECT COUNT(*) FROM products")
    if cursor.fetchone()[0] == 0:
        sample_products = [
            ('iPhone 15 Pro', 'Latest iPhone with advanced features', 999.99, 'Electronics', 'https://images.unsplash.com/photo-1592750475338-74b7b21085ab?w=300', 50),
            ('MacBook Pro', 'Powerful laptop for professionals', 1999.99, 'Electronics', 'https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=300', 30),
            ('AirPods Pro', 'Wireless earbuds with noise cancellation', 249.99, 'Electronics', 'https://images.unsplash.com/photo-1606220945770-b5b6c2c55bf1?w=300', 100),
            ('Nike Air Max', 'Comfortable running shoes', 129.99, 'Fashion', 'https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=300', 75),
            ('Leather Jacket', 'Premium leather jacket', 299.99, 'Fashion', 'https://images.unsplash.com/photo-1551488831-00ddcb6c6bd3?w=300', 25),
            ('Watch', 'Elegant wrist watch', 199.99, 'Fashion', 'https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=300', 40),
            ('Coffee Maker', 'Automatic coffee machine', 89.99, 'Home', 'https://images.unsplash.com/photo-1495474472287-4d71bcdd2085?w=300', 60),
            ('Desk Lamp', 'Modern LED desk lamp', 45.99, 'Home', 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=300', 80)
        ]
        cursor.executemany('''
            INSERT INTO products (name, description, price, category, image_url, stock)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', sample_products)
    
    conn.commit()
    conn.close()

@app.route('/api/products', methods=['GET'])
def get_products():
    conn = sqlite3.connect('shopping.db')
    cursor = conn.cursor()
    
    category = request.args.get('category')
    if category:
        cursor.execute('SELECT * FROM products WHERE category = ? ORDER BY name', (category,))
    else:
        cursor.execute('SELECT * FROM products ORDER BY name')
    
    products = []
    for row in cursor.fetchall():
        products.append({
            'id': row[0],
            'name': row[1],
            'description': row[2],
            'price': row[3],
            'category': row[4],
            'image_url': row[5],
            'stock': row[6]
        })
    
    conn.close()
    return jsonify(products)

@app.route('/api/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    conn = sqlite3.connect('shopping.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM products WHERE id = ?', (product_id,))
    
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return jsonify({
            'id': row[0],
            'name': row[1],
            'description': row[2],
            'price': row[3],
            'category': row[4],
            'image_url': row[5],
            'stock': row[6]
        })
    else:
        return jsonify({'error': 'Product not found'}), 404

@app.route('/api/categories', methods=['GET'])
def get_categories():
    conn = sqlite3.connect('shopping.db')
    cursor = conn.cursor()
    cursor.execute('SELECT DISTINCT category FROM products ORDER BY category')
    
    categories = [row[0] for row in cursor.fetchall()]
    conn.close()
    return jsonify(categories)

@app.route('/api/orders', methods=['POST'])
def create_order():
    data = request.get_json()
    
    if not data or 'items' not in data or 'customer' not in data:
        return jsonify({'error': 'Invalid order data'}), 400
    
    conn = sqlite3.connect('shopping.db')
    cursor = conn.cursor()
    
    try:
        # Calculate total amount
        total_amount = 0
        for item in data['items']:
            cursor.execute('SELECT price, stock FROM products WHERE id = ?', (item['product_id'],))
            product = cursor.fetchone()
            if not product:
                conn.close()
                return jsonify({'error': f'Product {item["product_id"]} not found'}), 400
            if product[1] < item['quantity']:
                conn.close()
                return jsonify({'error': f'Insufficient stock for product {item["product_id"]}'}), 400
            total_amount += product[0] * item['quantity']
        
        # Create order
        cursor.execute('''
            INSERT INTO orders (customer_name, customer_email, total_amount)
            VALUES (?, ?, ?)
        ''', (data['customer']['name'], data['customer']['email'], total_amount))
        
        order_id = cursor.lastrowid
        
        # Create order items and update stock
        for item in data['items']:
            cursor.execute('SELECT price FROM products WHERE id = ?', (item['product_id'],))
            price = cursor.fetchone()[0]
            
            cursor.execute('''
                INSERT INTO order_items (order_id, product_id, quantity, price)
                VALUES (?, ?, ?, ?)
            ''', (order_id, item['product_id'], item['quantity'], price))
            
            cursor.execute('''
                UPDATE products SET stock = stock - ? WHERE id = ?
            ''', (item['quantity'], item['product_id']))
        
        conn.commit()
        conn.close()
        
        return jsonify({
            'order_id': order_id,
            'total_amount': total_amount,
            'status': 'pending'
        }), 201
        
    except Exception as e:
        conn.rollback()
        conn.close()
        return jsonify({'error': str(e)}), 500

@app.route('/api/orders/<int:order_id>', methods=['GET'])
def get_order(order_id):
    conn = sqlite3.connect('shopping.db')
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM orders WHERE id = ?', (order_id,))
    order = cursor.fetchone()
    
    if not order:
        conn.close()
        return jsonify({'error': 'Order not found'}), 404
    
    cursor.execute('''
        SELECT oi.*, p.name, p.image_url
        FROM order_items oi
        JOIN products p ON oi.product_id = p.id
        WHERE oi.order_id = ?
    ''', (order_id,))
    
    items = []
    for row in cursor.fetchall():
        items.append({
            'product_id': row[2],
            'quantity': row[3],
            'price': row[4],
            'name': row[5],
            'image_url': row[6]
        })
    
    conn.close()
    
    return jsonify({
        'id': order[0],
        'customer_name': order[1],
        'customer_email': order[2],
        'total_amount': order[3],
        'status': order[4],
        'created_at': order[5],
        'items': items
    })

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)