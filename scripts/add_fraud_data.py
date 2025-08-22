import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from graph import Neo4jClient
import random

def add_fraud_transactions():
    """Add some simulated fraud transactions to make merchant dashboard interesting"""
    print("Adding fraud transactions to Neo4j...")
    
    client = Neo4jClient()
    
    with client.driver.session(database=client.database) as session:
        # Update some existing transactions to be fraud (class = 1)
        # Make certain merchants more risky
        high_risk_merchants = ['merchant_1', 'merchant_5', 'merchant_10', 'merchant_15']
        medium_risk_merchants = ['merchant_2', 'merchant_8', 'merchant_12']
        
        for merchant in high_risk_merchants:
            # Make 8-12% of transactions fraudulent for high-risk merchants
            session.run("""
                MATCH (m:Merchant {name: $merchant})<-[:AT_MERCHANT]-(t:Transaction)
                WITH t, rand() as r
                WHERE r < 0.10
                SET t.class = 1
            """, merchant=merchant)
            print(f"Updated {merchant} to high risk")
        
        for merchant in medium_risk_merchants:
            # Make 3-5% of transactions fraudulent for medium-risk merchants
            session.run("""
                MATCH (m:Merchant {name: $merchant})<-[:AT_MERCHANT]-(t:Transaction)
                WITH t, rand() as r
                WHERE r < 0.04
                SET t.class = 1
            """, merchant=merchant)
            print(f"Updated {merchant} to medium risk")
        
        # Add some random fraud across other merchants (1-2%)
        session.run("""
            MATCH (t:Transaction)
            WITH t, rand() as r
            WHERE r < 0.015 AND t.class = 0
            SET t.class = 1
        """)
        print("Added random fraud transactions")
        
        # Get fraud statistics
        result = session.run("""
            MATCH (t:Transaction)
            RETURN 
                count(t) as total,
                sum(CASE WHEN t.class = 1 THEN 1 ELSE 0 END) as fraud_count
        """)
        
        record = result.single()
        total = record['total']
        fraud_count = record['fraud_count']
        fraud_rate = (fraud_count / total * 100) if total > 0 else 0
        
        print(f"Total transactions: {total}")
        print(f"Fraud transactions: {fraud_count}")
        print(f"Overall fraud rate: {fraud_rate:.2f}%")
    
    client.close()
    print("Fraud data added successfully!")

if __name__ == "__main__":
    add_fraud_transactions()