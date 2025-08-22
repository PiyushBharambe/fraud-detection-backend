import unittest
import numpy as np
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from models import XGBoostModel, NeuralNetworkModel

class TestModels(unittest.TestCase):
    def setUp(self):
        # Create sample data
        self.X_train = np.random.rand(100, 30)
        self.y_train = np.random.randint(0, 2, 100)
        self.X_test = np.random.rand(20, 30)
        self.y_test = np.random.randint(0, 2, 20)

    def test_xgboost_model(self):
        """Test XGBoost model training and prediction"""
        model = XGBoostModel()
        
        # Test training
        model.train(self.X_train, self.y_train)
        
        # Test prediction
        predictions = model.predict(self.X_test)
        self.assertEqual(len(predictions), len(self.X_test))
        
        # Check prediction range (probabilities should be 0-1)
        self.assertTrue(all(0 <= p <= 1 for p in predictions))

    def test_neural_network_model(self):
        """Test Neural Network model creation"""
        model = NeuralNetworkModel(input_dim=30)
        
        # Test model structure
        self.assertIsNotNone(model.model)
        
        # Test prediction shape
        predictions = model.predict(self.X_test)
        self.assertEqual(len(predictions), len(self.X_test))

if __name__ == '__main__':
    unittest.main()