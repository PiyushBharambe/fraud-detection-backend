import unittest
import json
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from api import app

class TestAPI(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    def test_health_check(self):
        """Test health check endpoint"""
        response = self.app.get('/health')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'healthy')

    def test_predict_fraud(self):
        """Test fraud prediction endpoint"""
        test_data = {
            'transaction_id': 'test_tx_1',
            'features': [0.1] * 30  # 30 features
        }
        
        response = self.app.post('/predict',
                               data=json.dumps(test_data),
                               content_type='application/json')
        
        # Should return 400 if model not loaded, or 200 if loaded
        self.assertIn(response.status_code, [200, 400])

    def test_stats_endpoint(self):
        """Test stats endpoint"""
        response = self.app.get('/stats')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('cache_size', data)
        self.assertIn('fraud_threshold', data)

if __name__ == '__main__':
    unittest.main()