# Fraud Detection Backend

Python Flask API server providing real-time fraud detection using XGBoost machine learning model.

## 📋 Project Overview

This is a **credit card fraud detection system** that uses machine learning to identify fraudulent transactions in real-time. The system analyzes transaction patterns and provides instant fraud probability scores.

**Key Features:**

- **Real-time Analysis** - Instant fraud detection for incoming transactions
- **Machine Learning** - XGBoost model trained on credit card transaction data
- **REST API** - Clean API endpoints for frontend integration
- **Detailed Analytics** - Comprehensive fraud analysis with risk factors
- **Performance Optimized** - In-memory caching for fast responses

## 🛠️ Tech Stack

- **Python 3.8+** - Core programming language
- **Flask** - Web framework for REST API
- **XGBoost** - Machine learning model for fraud detection
- **Pandas & NumPy** - Data processing and analysis
- **Neo4j** - Graph database for network analysis (optional)
- **Flask-CORS** - Cross-origin resource sharing
- **Flask-SocketIO** - Real-time communication

## 📊 Dataset Information

**Dataset Used:** Credit Card Fraud Detection Dataset

- **Source:** Kaggle Credit Card Fraud Detection
- **Size:** ~284,807 transactions
- **Features:** 30 anonymized features (V1-V28, Time, Amount)
- **Target:** Class (0=Normal, 1=Fraud)
- **Fraud Rate:** ~0.17% (highly imbalanced dataset)

**Data Location:** `data/raw/creditcard.csv`

**Feature Engineering:**

- Time-based features for transaction patterns
- Amount normalization and scaling
- PCA-transformed features (V1-V28) for privacy
- Fraud probability scoring

## 🚀 Setup Instructions

### Prerequisites

- **Python 3.8+** installed on your system
- **pip** package manager
- **Git** for cloning repository

### Step 1: Clone Repository

```bash
git clone <repository-url>
cd fraud-detection-backend
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Setup Dataset (Optional)

```bash
# Download dataset from Kaggle (if not included)
# Place creditcard.csv in data/raw/ folder
mkdir -p data/raw
# Copy your creditcard.csv to data/raw/creditcard.csv
```

### Step 4: Train Model (Optional)

```bash
# Train the XGBoost model (if model files not included)
python scripts/train.py
```

### Step 5: Configure Environment (Optional)

```bash
cp .env.example .env
# Edit .env file for Neo4j settings (optional)
```

### Step 6: Start the Server

```bash
python src/api.py
```

### Step 7: Verify Installation

- **Server URL:** `http://localhost:5000`
- **Health Check:** `http://localhost:5000/health`
- **Expected Response:** `{"status": "healthy", "timestamp": 1234567890}`

### Step 8: Test API

```bash
# Test fraud prediction
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{"transaction_id": "test_123", "features": [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 1.9, 2.0, 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.8, 2.9, 100.0]}'
```

## API Endpoints

| Method | Endpoint                    | Description                       |
| ------ | --------------------------- | --------------------------------- |
| GET    | `/health`                   | Check if server is running        |
| POST   | `/predict`                  | Analyze transaction for fraud     |
| GET    | `/stats`                    | Get system statistics             |
| GET    | `/transaction/<id>/details` | Get detailed transaction analysis |
| POST   | `/graph/analyze`            | Perform network analysis          |
| GET    | `/merchants`                | Get merchant fraud statistics     |

## Example Usage

### Predict Fraud

```bash
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{"transaction_id": "test_123", "features": [0.1, 0.2, 0.3]}'
```

### Get Statistics

```bash
curl http://localhost:5000/stats
```

## Development

### Train Model

```bash
python scripts/train.py
```

### Run Tests

```bash
python -m pytest tests/
```

## 📁 Project Structure

```
fraud-detection-backend/
├── src/
│   ├── api.py              # Main Flask application & REST endpoints
│   ├── models.py           # XGBoost & Neural Network model classes
│   ├── config.py           # Configuration settings & environment variables
│   ├── cache.py            # In-memory caching system
│   ├── graph.py            # Neo4j graph database operations
│   └── data_loader.py      # Data loading and preprocessing utilities
├── scripts/
│   ├── train.py            # Model training script
│   ├── simulate.py         # Transaction simulation for testing
│   ├── setup_neo4j.py      # Neo4j database setup
│   └── add_fraud_data.py   # Add sample fraud data to Neo4j
├── tests/
│   ├── test_api.py         # API endpoint tests
│   └── test_models.py      # Model functionality tests
├── data/
│   ├── raw/
│   │   └── creditcard.csv  # Original dataset (not included in repo)
│   ├── processed/          # Processed data files
│   └── models/
│       ├── xgboost_model.pkl      # Trained XGBoost model
│       └── neural_network_model.h5 # Trained Neural Network model
├── .env.example            # Environment variables template
├── .gitignore             # Git ignore rules
├── requirements.txt       # Python dependencies
└── README.md             # This file
```

## 🔧 Configuration

### Environment Variables (.env)

```bash
# Neo4j Database (Optional)
NEO4J_URI=bolt://localhost:XYZ
NEO4J_USER=your_username
NEO4J_PASSWORD=your_password
NEO4J_DATABASE=Database_name

# Flask Settings
FLASK_PORT=5000

# Model Settings
MODEL_PATH=data/models/
FRAUD_THRESHOLD=0.1
```

### Model Parameters

- **Fraud Threshold:** 0.1 (10% - more sensitive detection)
- **Cache Size:** 1000 transactions
- **Model Type:** XGBoost Classifier
- **Features:** 30 numerical features
