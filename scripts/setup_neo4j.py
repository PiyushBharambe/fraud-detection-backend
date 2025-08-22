import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from graph import Neo4jClient
import pandas as pd

def setup_neo4j():
    """Setup Neo4j database with sample data"""
    print("Setting up Neo4j database...")
    
    try:
        # Initialize Neo4j client
        client = Neo4jClient()
        
        # Load sample transaction data
        try:
            df = pd.read_csv('data/raw/creditcard.csv')
            print(f"Loading {len(df)} transactions into Neo4j...")
            
            # Load sample data (first 1000 transactions)
            client.load_sample_data(df)
            print("Sample data loaded successfully")
            
        except FileNotFoundError:
            print("Warning: creditcard.csv not found. Creating dummy data...")
            
            # Create some dummy transactions for testing
            with client.driver.session() as session:
                # Create sample accounts and transactions
                for i in range(10):
                    session.run("""
                        MERGE (a:Account {id: $account_id})
                        MERGE (m:Merchant {name: $merchant})
                        CREATE (t:Transaction {id: $tx_id, amount: $amount, time: $time})
                        MERGE (a)-[:MADE_TRANSACTION]->(t)
                        MERGE (t)-[:AT_MERCHANT]->(m)
                    """, 
                    account_id=f"acc_{i}",
                    merchant=f"merchant_{i % 3}",
                    tx_id=f"tx_{i}",
                    amount=float(100 + i * 10),
                    time=float(i * 3600))
            
            print("Dummy data created")
        
        # Test queries
        print("\nTesting graph queries...")
        patterns = client.find_fraud_patterns("acc_1")
        print(f"Found {len(patterns)} potential fraud patterns")
        
        connected = client.find_connected_accounts("acc_1")
        print(f"Found {len(connected)} connected accounts")
        
        client.close()
        print("Neo4j setup completed successfully!")
        
    except Exception as e:
        print(f"Error setting up Neo4j: {e}")
        print("Make sure Neo4j Desktop is running and credentials are correct in .env file")

if __name__ == "__main__":
    setup_neo4j()