# We bring in the standard built-in unittest module package library.
import unittest
# We import unittest.mock to handle simulating live external API server connections.
from unittest.mock import patch
# We import our main app object structure from our app.py script file container.
from app import app

# We build a simple test case class layout inheriting from unittest.TestCase.
class BeginnerInventoryTestSuite(unittest.TestCase):
    
    # This setup method runs automatically right before every individual unit test case executes.
    def setUp(self):
        # We configure our Flask application environment parameters into testing mode configurations.
        app.config['TESTING'] = True
        # We instantiate a clean testing client driver context worker.
        self.test_runner = app.test_client()

    # This test case checks if our root welcome indexing route operates cleanly.
    def test_root_welcome_endpoint(self):
        network_response = self.test_runner.get('/')
        self.assertEqual(network_response.status_code, 200)
        self.assertIn(b"Inventory Management API System", network_response.data)

    # This test case checks if our viewing inventory engine reads out list entries successfully.
    def test_view_inventory_endpoint(self):
        network_response = self.test_runner.get('/inventory')
        self.assertEqual(network_response.status_code, 200)
        self.assertIn(b"Organic Almond Milk", network_response.data)

    # This test case checks if creating and adding objects via POST processes correctly.
    def test_add_inventory_item_endpoint(self):
        mock_payload = {
            "product": {
                "product_name": "Testing Crunch Crisps",
                "brands": "Moringa Snacks",
                "ingredients_text": "Organic potatoes, pure vegetable oil, salt blend",
                "price": 180.00,
                "stock": 40
            }
        }
        network_response = self.test_runner.post('/inventory', json=mock_payload)
        self.assertEqual(network_response.status_code, 201)
        self.assertIn(b"Testing Crunch Crisps", network_response.data)

    # This test utilizes mock patching to simulate retrieving product values from the external gateway route.
    @patch('requests.get')
    def test_external_gateway_endpoint_interaction(self, mock_get_call):
        # We configure our mock method to return a valid dummy JSON file shell.
        mock_get_call.return_value.json.return_value = {
            "products": [{
                "product_name": "Mock API Apples",
                "brands": "Test Brand",
                "ingredients_text": "Apples"
            }]
        }
        network_response = self.test_runner.get('/external/fetch?query=apple')
        self.assertEqual(network_response.status_code, 200)

if __name__ == '__main__':
    unittest.main()
