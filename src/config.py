import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    NEO4J_URI = os.getenv('NEO4J_URI', 'bolt://localhost:7687')
    NEO4J_USER = os.getenv('NEO4J_USER', 'neo4j')
    NEO4J_PASSWORD = os.getenv('NEO4J_PASSWORD', 'password')
    NEO4J_DATABASE = os.getenv('NEO4J_DATABASE', 'neo4j')
    FLASK_PORT = int(os.getenv('FLASK_PORT', 5000))
    MODEL_PATH = os.getenv('MODEL_PATH', 'data/models/')
    
    # Model parameters
    FRAUD_THRESHOLD = 0.1  # 10% threshold - more sensitive