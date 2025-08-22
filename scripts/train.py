import sys
import os

# Add src directory to Python path
src_path = os.path.join(os.path.dirname(__file__), '..', 'src')
sys.path.insert(0, src_path)

# Now import our modules
try:
    from data_loader import DataLoader
    from models import XGBoostModel, NeuralNetworkModel
    import pandas as pd
except ImportError as e:
    print(f"Import error: {e}")
    print("Make sure you're in the virtual environment and all packages are installed")
    sys.exit(1)

def train_models():
    """Train fraud detection models"""
    print("Starting model training...")
    
    # Load and preprocess data
    loader = DataLoader()
    
    # Load dataset (download from Kaggle first)
    try:
        data_file_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'raw', 'creditcard.csv')
        df = loader.load_data(data_file_path)
        print(f"Loaded dataset with {len(df)} transactions")
    except FileNotFoundError:
        print("Error: Please download creditcard.csv from Kaggle and place in data/raw/")
        return
    
    # Preprocess data
    X_train, X_test, y_train, y_test = loader.preprocess_data(df)
    print(f"Training set: {X_train.shape}, Test set: {X_test.shape}")
    
    # Create models directory
    os.makedirs('data/models', exist_ok=True)
    
    # Train XGBoost model
    print("\nTraining XGBoost model...")
    xgb_model = XGBoostModel()
    xgb_model.train(X_train, y_train)
    
    # Evaluate XGBoost
    print("XGBoost Evaluation:")
    print(xgb_model.evaluate(X_test, y_test))
    
    # Save XGBoost model
    xgb_model.save_model('data/models/xgboost_model.pkl')
    print("XGBoost model saved")
    
    # Train Neural Network
    print("\nTraining Neural Network...")
    nn_model = NeuralNetworkModel(X_train.shape[1])
    
    # Split training data for validation
    split_idx = int(0.8 * len(X_train))
    X_train_nn, X_val_nn = X_train[:split_idx], X_train[split_idx:]
    y_train_nn, y_val_nn = y_train[:split_idx], y_train[split_idx:]
    
    history = nn_model.train(X_train_nn, y_train_nn, X_val_nn, y_val_nn)
    
    # Save Neural Network model
    nn_model.save_model('data/models/neural_network_model.h5')
    print("Neural Network model saved")

    # Quantize and save Neural Network model as TensorFlow Lite
    print("Quantizing Neural Network model...")
    import tensorflow as tf
    converter = tf.lite.TFLiteConverter.from_keras_model(nn_model.model) # Access the Keras model directly
    converter.optimizations = [tf.lite.Optimize.DEFAULT]
    tflite_model = converter.convert()

    tflite_model_path = 'data/models/neural_network_model_quantized.tflite'
    with open(tflite_model_path, 'wb') as f:
        f.write(tflite_model)
    print(f"Quantized Neural Network model saved to {tflite_model_path}")
    
    print("\nModel training completed!")

if __name__ == "__main__":
    train_models()