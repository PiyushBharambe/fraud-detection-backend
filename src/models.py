import pickle
import xgboost as xgb
from sklearn.metrics import classification_report, confusion_matrix
import numpy as np

# Optional TensorFlow import
try:
    from tensorflow.keras.models import Sequential, load_model
    from tensorflow.keras.layers import Dense, Dropout
    from tensorflow.keras.optimizers import Adam
    TF_AVAILABLE = True
except ImportError:
    TF_AVAILABLE = False

class XGBoostModel:
    def __init__(self):
        self.model = xgb.XGBClassifier(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            random_state=42
        )
    
    def train(self, X_train, y_train):
        """Train XGBoost model"""
        self.model.fit(X_train, y_train)
    
    def predict(self, X):
        """Predict fraud probability"""
        return self.model.predict_proba(X)[:, 1]
    
    def evaluate(self, X_test, y_test):
        """Evaluate model performance"""
        predictions = self.model.predict(X_test)
        return classification_report(y_test, predictions)
    
    def save_model(self, path):
        """Save trained model"""
        with open(path, 'wb') as f:
            pickle.dump(self.model, f)
    
    def load_model(self, path):
        """Load trained model"""
        with open(path, 'rb') as f:
            self.model = pickle.load(f)

class NeuralNetworkModel:
    def __init__(self, input_dim):
        if not TF_AVAILABLE:
            raise ImportError("TensorFlow not available")
        
        self.model = Sequential([
            Dense(128, activation='relu', input_shape=(input_dim,)),
            Dropout(0.3),
            Dense(64, activation='relu'),
            Dropout(0.3),
            Dense(1, activation='sigmoid')
        ])
        self.model.compile(optimizer=Adam(learning_rate=0.001), loss='binary_crossentropy', metrics=['accuracy'])

    def train(self, X_train, y_train, X_val, y_val, epochs=50, batch_size=32):
        return self.model.fit(X_train, y_train, epochs=epochs, batch_size=batch_size, validation_data=(X_val, y_val), verbose=1)

    def predict(self, X):
        return self.model.predict(X)

    def evaluate(self, X_test, y_test):
        loss, accuracy = self.model.evaluate(X_test, y_test, verbose=0)
        y_pred = (self.model.predict(X_test) > 0.5).astype("int32")
        report = classification_report(y_test, y_pred)
        return f"Loss: {loss:.4f}, Accuracy: {accuracy:.4f}\n{report}"

    def save_model(self, path):
        self.model.save(path)

    def load_model(self, path):
        self.model = load_model(path)
