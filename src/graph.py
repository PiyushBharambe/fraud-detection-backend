from neo4j import GraphDatabase
from config import Config

class Neo4jClient:
    def __init__(self):
        self.driver = GraphDatabase.driver(
            Config.NEO4J_URI,
            auth=(Config.NEO4J_USER, Config.NEO4J_PASSWORD)
        )
        self.database = Config.NEO4J_DATABASE
    
    def close(self):
        """Close database connection"""
        self.driver.close()
    
    def create_transaction_node(self, tx_id, amount, merchant, account):
        """Create transaction node"""
        with self.driver.session(database=self.database) as session:
            session.run("""
                MERGE (t:Transaction {id: $tx_id})
                SET t.amount = $amount
                MERGE (m:Merchant {name: $merchant})
                MERGE (a:Account {id: $account})
                MERGE (a)-[:MADE_TRANSACTION]->(t)
                MERGE (t)-[:AT_MERCHANT]->(m)
            """, tx_id=tx_id, amount=amount, merchant=merchant, account=account)
    
    def find_fraud_patterns(self, account_id):
        """Find potential fraud patterns"""
        with self.driver.session(database=self.database) as session:
            result = session.run("""
                MATCH (a:Account {id: $account_id})-[:MADE_TRANSACTION]->(t:Transaction)
                WITH a, count(t) as tx_count, sum(t.amount) as total_amount
                WHERE tx_count > 10 OR total_amount > 10000
                RETURN a.id, tx_count, total_amount
            """, account_id=account_id)
            return [record for record in result]
    
    def find_connected_accounts(self, account_id):
        """Find accounts with similar transaction patterns"""
        with self.driver.session(database=self.database) as session:
            result = session.run("""
                MATCH (a1:Account {id: $account_id})-[:MADE_TRANSACTION]->(t1:Transaction)-[:AT_MERCHANT]->(m:Merchant)
                MATCH (a2:Account)-[:MADE_TRANSACTION]->(t2:Transaction)-[:AT_MERCHANT]->(m)
                WHERE a1 <> a2
                WITH a1, a2, count(m) as common_merchants
                WHERE common_merchants > 3
                RETURN a2.id, common_merchants
                ORDER BY common_merchants DESC
                LIMIT 10
            """, account_id=account_id)
            return [record for record in result]
    
    def load_sample_data(self, transactions_df):
        """Load ALL transaction data into Neo4j"""
        print(f"Loading {len(transactions_df)} transactions...")
        
        with self.driver.session(database=self.database) as session:
            for i, (_, row) in enumerate(transactions_df.iterrows()):
                # Create simple account ID - 250 accounts total
                amount = float(row['Amount'])
                time_val = float(row['Time'])
                account_id = f"acc_{i % 250}"  # Simple: acc_0 to acc_249
                
                session.run("""
                    MERGE (t:Transaction {id: $tx_id})
                    SET t.amount = $amount, t.time = $time, t.class = $fraud_class
                    MERGE (a:Account {id: $account})
                    MERGE (m:Merchant {name: $merchant})
                    MERGE (a)-[:MADE_TRANSACTION]->(t)
                    MERGE (t)-[:AT_MERCHANT]->(m)
                """, 
                tx_id=f"tx_{i}",
                amount=amount,
                time=time_val,
                fraud_class=int(row['Class']),
                account=account_id,
                merchant=f"merchant_{int(amount / 50) % 50}")  # 50 merchants
                
                if i % 10000 == 0:
                    print(f"Processed {i} transactions...")
        
        print("All transactions loaded successfully!")