import requests
import json
import time
import random
import numpy as np

def simulate_transactions():
    """Simulate real-time transactions for testing"""
    api_url = "http://localhost:5000"
    
    print("Starting transaction simulation...")
    print("Make sure the API is running on localhost:5000")
    
    # Test API health
    try:
        response = requests.get(f"{api_url}/health")
        if response.status_code == 200:
            print("API is healthy")
        else:
            print("API health check failed")
            return
    except requests.exceptions.ConnectionError:
        print("Error: Cannot connect to API. Make sure it's running.")
        return
    
    # Simulate transactions
    for i in range(20):
        # Generate more diverse transaction features
        features = np.random.uniform(-5, 5, 30).tolist()  # More variety
        
        # Occasionally make it look more fraudulent
        if random.random() < 0.3:  # 30% fraud rate
            features[0] = random.uniform(3, 8)  # Much higher values
            features[1] = random.uniform(-5, -2)
            features[2] = random.uniform(4, 7)
            features[3] = random.uniform(-4, -1)
        
        transaction_data = {
            "transaction_id": f"sim_tx_{i}",
            "features": features
        }
        
        try:
            # Send prediction request
            start_time = time.time()
            response = requests.post(
                f"{api_url}/predict",
                json=transaction_data,
                headers={'Content-Type': 'application/json'}
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"Transaction {i+1}:")
                print(f"  ID: {result['transaction_id']}")
                print(f"  Fraud Probability: {result['fraud_probability']:.3f}")
                print(f"  Is Fraud: {result['is_fraud']}")
                print(f"  Processing Time: {result['processing_time_ms']:.2f}ms")
                print()
            else:
                print(f"Error: {response.status_code} - {response.text}")
        
        except Exception as e:
            print(f"Error sending request: {e}")
        
        # Wait before next transaction
        time.sleep(1)
    
    # Test graph analysis
    print("\nTesting graph analysis...")
    try:
        graph_data = {"account_id": "acc_1"}
        response = requests.post(
            f"{api_url}/graph/analyze",
            json=graph_data,
            headers={'Content-Type': 'application/json'}
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"Graph analysis for account {result['account_id']}:")
            print(f"  Fraud patterns: {len(result['fraud_patterns'])}")
            print(f"  Connected accounts: {len(result['connected_accounts'])}")
        else:
            print(f"Graph analysis error: {response.status_code}")
    
    except Exception as e:
        print(f"Graph analysis error: {e}")
    
    print("\nSimulation completed!")

if __name__ == "__main__":
    simulate_transactions()