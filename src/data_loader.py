import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from imblearn.over_sampling import SMOTE

class DataLoader:
    def __init__(self):
        self.scaler = StandardScaler()
        self.smote = SMOTE(random_state=42)
    
    def load_data(self, file_path):
        """Load credit card fraud dataset"""
        df = pd.read_csv(file_path)
        return df
    
    def preprocess_data(self, df):
        """Preprocess the data for training"""
        # Separate features and target
        X = df.drop('Class', axis=1)
        y = df['Class']
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X_scaled, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Apply SMOTE to training data
        X_train_balanced, y_train_balanced = self.smote.fit_resample(X_train, y_train)
        
        return X_train_balanced, X_test, y_train_balanced, y_test
    
    def prepare_transaction(self, transaction_data):
        """Prepare single transaction for prediction"""
        return self.scaler.transform([transaction_data])