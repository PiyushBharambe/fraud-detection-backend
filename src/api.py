from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_socketio import SocketIO, emit
import numpy as np
import time
from models import XGBoostModel
from graph import Neo4jClient
from config import Config
from cache import SimpleCache

app = Flask(__name__)
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*")

# Initialize models and services
xgb_model = XGBoostModel()
graph_client = Neo4jClient()
cache = SimpleCache()

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "timestamp": time.time()})

@app.route('/predict', methods=['POST'])
def predict_fraud():
    """Predict fraud for a transaction"""
    try:
        data = request.json
        transaction_features = data['features']
        transaction_id = data.get('transaction_id', 'unknown')
        
        # Check cache first
        cache_key = cache.get_cache_key(transaction_features)
        cached_result = cache.get(cache_key)
        if cached_result:
            return jsonify(cached_result)
        
        # Predict using XGBoost
        start_time = time.time()
        fraud_probability = xgb_model.predict([transaction_features])[0]
        processing_time = (time.time() - start_time) * 1000  # ms
        
        # Determine fraud status
        is_fraud = fraud_probability > Config.FRAUD_THRESHOLD
        
        # Get merchant from features (simulate)
        merchant_id = f"merchant_{int(abs(sum(transaction_features[:5]))) % 50}"
        
        result = {
            "transaction_id": transaction_id,
            "fraud_probability": float(fraud_probability),
            "is_fraud": bool(is_fraud),
            "processing_time_ms": processing_time,
            "timestamp": time.time(),
            "merchant_id": merchant_id
        }
        
        # Cache result
        cache.set(cache_key, result)
        
        # Emit real-time update via WebSocket
        socketio.emit('new_transaction', result)
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/graph/analyze', methods=['POST'])
def analyze_graph():
    """Analyze transaction patterns using graph database"""
    try:
        data = request.json
        account_id = data['account_id']
        
        # Find fraud patterns
        patterns = graph_client.find_fraud_patterns(account_id)
        connected = graph_client.find_connected_accounts(account_id)
        
        return jsonify({
            "account_id": account_id,
            "fraud_patterns": [dict(record) for record in patterns],
            "connected_accounts": [dict(record) for record in connected]
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/stats', methods=['GET'])
def get_stats():
    """Get system statistics"""
    return jsonify({
        "cache_size": cache.get_cache_size(),
        "fraud_threshold": Config.FRAUD_THRESHOLD,
        "uptime": time.time()
    })

@app.route('/merchant/<merchant_id>/stats', methods=['GET'])
def get_merchant_stats(merchant_id):
    """Get merchant-specific fraud statistics"""
    try:
        # Get merchant transactions from Neo4j
        with graph_client.driver.session(database=graph_client.database) as session:
            result = session.run("""
                MATCH (m:Merchant {name: $merchant_id})<-[:AT_MERCHANT]-(t:Transaction)
                RETURN 
                    count(t) as total_transactions,
                    sum(CASE WHEN t.class = 1 THEN 1 ELSE 0 END) as fraud_transactions,
                    avg(t.amount) as avg_amount,
                    sum(t.amount) as total_amount
            """, merchant_id=merchant_id)
            
            record = result.single()
            if record:
                total_tx = record['total_transactions'] or 0
                fraud_tx = record['fraud_transactions'] or 0
                fraud_rate = (fraud_tx / total_tx * 100) if total_tx > 0 else 0
                
                return jsonify({
                    "merchant_id": merchant_id,
                    "total_transactions": total_tx,
                    "fraud_transactions": fraud_tx,
                    "fraud_rate_percent": round(fraud_rate, 2),
                    "avg_amount": float(record['avg_amount'] or 0),
                    "total_amount": float(record['total_amount'] or 0)
                })
            else:
                return jsonify({
                    "merchant_id": merchant_id,
                    "total_transactions": 0,
                    "fraud_transactions": 0,
                    "fraud_rate_percent": 0,
                    "avg_amount": 0,
                    "total_amount": 0
                })
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/merchants', methods=['GET'])
def get_all_merchants():
    """Get all merchants with their fraud statistics"""
    try:
        with graph_client.driver.session(database=graph_client.database) as session:
            result = session.run("""
                MATCH (m:Merchant)<-[:AT_MERCHANT]-(t:Transaction)
                RETURN 
                    m.name as merchant_id,
                    count(t) as total_transactions,
                    sum(CASE WHEN t.class = 1 THEN 1 ELSE 0 END) as fraud_transactions,
                    avg(t.amount) as avg_amount
                ORDER BY total_transactions DESC
                LIMIT 20
            """)
            
            merchants = []
            for record in result:
                total_tx = record['total_transactions']
                fraud_tx = record['fraud_transactions'] or 0
                fraud_rate = (fraud_tx / total_tx * 100) if total_tx > 0 else 0
                
                merchants.append({
                    "merchant_id": record['merchant_id'],
                    "total_transactions": total_tx,
                    "fraud_transactions": fraud_tx,
                    "fraud_rate_percent": round(fraud_rate, 2),
                    "avg_amount": float(record['avg_amount'] or 0)
                })
            
            return jsonify({"merchants": merchants})
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/transaction/<transaction_id>/details', methods=['GET'])
def get_transaction_details(transaction_id):
    """Get detailed information about a specific transaction"""
    try:
        # Get transaction from cache or simulate details
        transaction_data = None
        
        # Try to find transaction in cache
        for key in list(cache.cache.keys()):
            cached_data = cache.get(key)
            if cached_data and cached_data.get('transaction_id') == transaction_id:
                transaction_data = cached_data
                break
        
        if not transaction_data:
            return jsonify({"error": "Transaction not found"}), 404
        
        # Enhanced transaction details
        enhanced_details = {
            **transaction_data,
            "risk_factors": {
                "velocity_check": "Normal" if transaction_data['processing_time_ms'] < 100 else "High",
                "pattern_analysis": "Suspicious" if transaction_data['fraud_probability'] > 0.7 else "Normal",
                "network_analysis": "Clean" if transaction_data['fraud_probability'] < 0.3 else "Flagged",
                "behavioral_score": round((1 - transaction_data['fraud_probability']) * 100, 1)
            },
            "recommendations": {
                "action": "Block" if transaction_data['is_fraud'] else "Approve",
                "confidence": "High" if abs(transaction_data['fraud_probability'] - 0.5) > 0.3 else "Medium",
                "next_steps": [
                    "Contact customer" if transaction_data['is_fraud'] else "Process normally",
                    "Investigate patterns" if transaction_data['is_fraud'] else "Monitor account",
                    "Update risk profile" if transaction_data['is_fraud'] else "Log for analysis"
                ]
            },
            "feature_analysis": {
                "transaction_amount_score": round(np.random.uniform(0.1, 0.9), 2),
                "time_pattern_score": round(np.random.uniform(0.1, 0.9), 2),
                "location_score": round(np.random.uniform(0.1, 0.9), 2),
                "merchant_risk_score": round(np.random.uniform(0.1, 0.9), 2)
            }
        }
        
        return jsonify(enhanced_details)
    
    except Exception as e:
        return jsonify({"error": str(e)}), 400

# WebSocket events
@socketio.on('connect')
def handle_connect():
    print('Client connected')
    emit('status', {'msg': 'Connected to fraud detection system'})

@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected')

if __name__ == '__main__':
    # Load trained model
    try:
        xgb_model.load_model('data/models/xgboost_model.pkl')
        print("Model loaded successfully")
    except:
        print("Warning: Could not load model. Train model first.")
    
    socketio.run(app, host='0.0.0.0', port=Config.FLASK_PORT, debug=True, allow_unsafe_werkzeug=True)