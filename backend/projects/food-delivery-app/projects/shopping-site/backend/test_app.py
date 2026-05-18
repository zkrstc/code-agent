import unittest
import json
import sys
import os

# Add the parent directory to the path so we can import app
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app, init_db

class ShoppingSiteTestCase(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures before each test method."""
        self.app = app.test_client()
        self.app.testing = True
        # Initialize test database
        init_db()
    
    def test_get_products(self):
        """Test getting all products."""
        response = self.app.get('/api/products')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIsInstance(data, list)
        self.assertGreater(len(data), 0)
    
    def test_get_product_by_id(self):
        """Test getting a specific product."""
        # First get all products to find a valid ID
        response = self.app.get('/api/products')
        products = json.loads(response.data)
        if products:
            product_id = products[0]['id']
            response = self.app.get(f'/api/products/{product_id}')
            self.assertEqual(response.status_code, 200)
            data = json.loads(response.data)
            self.assertEqual(data['id'], product_id)
    
    def test_get_nonexistent_product(self):
        """Test getting a product that doesn't exist."""
        response = self.app.get('/api/products/99999')
        self.assertEqual(response.status_code, 404)
    
    def test_get_categories(self):
        """Test getting all categories."""
        response = self.app.get('/api/categories')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIsInstance(data, list)
        self.assertGreater(len(data), 0)
    
    def test_create_order_valid(self):
        """Test creating a valid order."""
        # First get products to use in order
        response = self.app.get('/api/products')
        products = json.loads(response.data)
        
        if products:
            order_data = {
                'customer': {
                    'name': 'Test User',
                    'email': 'test@example.com'
                },
                'items': [
                    {
                        'product_id': products[0]['id'],
                        'quantity': 1
                    }
                ]
            }
            
            response = self.app.post('/api/orders', 
                                   data=json.dumps(order_data),
                                   content_type='application/json')
            self.assertEqual(response.status_code, 201)
            data = json.loads(response.data)
            self.assertIn('order_id', data)
            self.assertIn('total_amount', data)
    
    def test_create_order_invalid_data(self):
        """Test creating an order with invalid data."""
        order_data = {
            'customer': {
                'name': 'Test User'
                # Missing email
            },
            'items': []
        }
        
        response = self.app.post('/api/orders', 
                               data=json.dumps(order_data),
                               content_type='application/json')
        self.assertEqual(response.status_code, 400)
    
    def test_create_order_insufficient_stock(self):
        """Test creating an order with insufficient stock."""
        # First get products
        response = self.app.get('/api/products')
        products = json.loads(response.data)
        
        if products:
            # Try to order more than available stock
            order_data = {
                'customer': {
                    'name': 'Test User',
                    'email': 'test@example.com'
                },
                'items': [
                    {
                        'product_id': products[0]['id'],
                        'quantity': 999  # More than available
                    }
                ]
            }
            
            response = self.app.post('/api/orders', 
                                   data=json.dumps(order_data),
                                   content_type='application/json')
            self.assertEqual(response.status_code, 400)
    
    def test_get_order(self):
        """Test getting an order by ID."""
        # First create an order
        response = self.app.get('/api/products')
        products = json.loads(response.data)
        
        if products:
            order_data = {
                'customer': {
                    'name': 'Test User',
                    'email': 'test@example.com'
                },
                'items': [
                    {
                        'product_id': products[0]['id'],
                        'quantity': 1
                    }
                ]
            }
            
            # Create order
            response = self.app.post('/api/orders', 
                                   data=json.dumps(order_data),
                                   content_type='application/json')
            order = json.loads(response.data)
            
            # Get order
            response = self.app.get(f'/api/orders/{order["order_id"]}')
            self.assertEqual(response.status_code, 200)
            data = json.loads(response.data)
            self.assertEqual(data['id'], order['order_id'])
            self.assertIn('items', data)

if __name__ == '__main__':
    unittest.main()