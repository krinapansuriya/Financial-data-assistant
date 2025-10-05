
from pathlib import Path
from services.data_generator import (
    generate_transactions, 
    save_transactions, 
    load_transactions,
    GeneratorConfig
)
from services.embedding_service import generate_embeddings
from services.vector_store import VectorStore

def setup_pipeline_for_user(user_id: str):
    """Runs the full data-to-embedding pipeline for a single user."""
    print(f"--- Starting Pipeline for {user_id} ---")
    
    # 1. Generate and save transaction data
    config = GeneratorConfig(months=12)
    transactions = generate_transactions(user_ids=[user_id], config=config)
    
    data_dir = Path("data")
    transactions_path = data_dir / f"{user_id}_transactions.json"
    save_transactions(transactions, transactions_path)
    print(f"Saved {len(transactions)} transactions to {transactions_path}")

    # 2. Generate embeddings
    embeddings = generate_embeddings(transactions)

    # 3. Build and save the FAISS vector store
    vector_store = VectorStore(index_path=f"embeddings/{user_id}_vector_store.faiss")
    vector_store.build_index(embeddings)
    vector_store.save_index()
    print(f"--- Pipeline for {user_id} Completed Successfully! ---")

if __name__ == "__main__":
    user_list = ["user_1", "user_2"]
    for user in user_list:
        setup_pipeline_for_user(user)
