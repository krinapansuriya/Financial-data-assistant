from sentence_transformers import SentenceTransformer
import numpy as np
from typing import List, Dict, Any

# Define the model name as a constant
MODEL_NAME = 'sentence-transformers/all-MiniLM-L6-v2'

def create_text_representation(transaction: Dict[str, Any]) -> str:
    """
    Creates a descriptive text string for a single transaction.
    """
    return (
        f"{transaction['type']} of ₹{transaction['amount']} on {transaction['date']} "
        f"for {transaction['description']} under {transaction['category']} category."
    )

def generate_embeddings(transactions: List[Dict[str, Any]], model_name: str = MODEL_NAME) -> np.ndarray:
    """
    Generates embeddings for a list of transactions using a local model.
    """
    print(f"Loading local sentence transformer model: {model_name}")
    model = SentenceTransformer(model_name)
    
    transaction_texts = [create_text_representation(t) for t in transactions]
    
    print(f"Generating embeddings for {len(transaction_texts)} transactions...")
    embeddings = model.encode(transaction_texts, show_progress_bar=True)
    print("Embeddings generated successfully.")
    
    return embeddings

def generate_query_embedding(query: str, model_name: str = MODEL_NAME) -> np.ndarray:
    """
    Generates an embedding for a single query string using a local model.
    """
    model = SentenceTransformer(model_name)
    return model.encode(query, show_progress_bar=False)