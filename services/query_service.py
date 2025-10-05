from pathlib import Path
from services.data_generator import load_transactions
from services.embedding_service import generate_query_embedding
from services.vector_store import VectorStore
from services.date_parser import parse_date_range_from_query
from typing import List, Dict, Any
from datetime import datetime
from collections import Counter

class QueryService:
    """
    A service to handle natural language queries against financial data for multiple users.
    """
    def __init__(self):
        """
        Initializes the QueryService with a cache for user data.
        """
        print("Initializing QueryService...")
        self.user_transactions_cache = {}

    def _get_user_transactions(self, user_id: str) -> List[Dict[str, Any]]:
        """Loads and caches transactions for a given user."""
        if user_id not in self.user_transactions_cache:
            print(f"Cache miss. Loading transactions for {user_id}...")
            file_path = Path(f"data/{user_id}_transactions.json")
            if not file_path.exists():
                raise FileNotFoundError(f"Transaction file for {user_id} not found.")
            self.user_transactions_cache[user_id] = load_transactions(file_path)
        return self.user_transactions_cache[user_id]

    def perform_query(self, user_id: str, query: str, k: int = 10) -> Dict[str, Any]:
        """
        Performs a query for a specific user.
        """
        all_user_transactions = self._get_user_transactions(user_id)
        vector_store = VectorStore(index_path=f"embeddings/{user_id}_vector_store.faiss")

        start_date, end_date, cleaned_query = parse_date_range_from_query(query)
        
        query_embedding = generate_query_embedding(cleaned_query or query)

        distances, indices = vector_store.search(query_embedding, k=k)
        relevant_transactions = [all_user_transactions[i] for i in indices[0]]

        final_transactions = []
        if start_date and end_date:
            print(f"Applying date filter: {start_date.date()} to {end_date.date()}")
            for txn in relevant_transactions:
                txn_date = datetime.fromisoformat(txn['date'])
                if start_date <= txn_date <= end_date:
                    final_transactions.append(txn)
        else:
            final_transactions = relevant_transactions

        summary = self._generate_summary(query, final_transactions)

        # Sort transactions by amount (price) in descending order
        final_transactions.sort(key=lambda x: x.get('amount', 0), reverse=True)

        return {
            "summary": summary,
            "transactions": final_transactions
        }

    def _generate_summary(self, query: str, transactions: List[Dict[str, Any]]) -> str:
        """
        Generates a more intelligent, LLM-like summary of the query results.
        """
        if not transactions:
            return "No relevant transactions found for your query."

        num_transactions = len(transactions)
        total_amount = sum(t['amount'] for t in transactions)

        is_total_query = "how much" in query.lower() or "total" in query.lower()
        is_top_query = "biggest" in query.lower() or "top" in query.lower()

        if is_total_query:
            return f"The total amount for the {num_transactions} matching transactions is ₹{total_amount:,.2f}."

        if is_top_query:
            top_txn = max(transactions, key=lambda t: t.get('amount', 0))
            return f"Your single biggest expense matching the query was ₹{top_txn['amount']:,.2f} for \"{top_txn['description']}\" on {top_txn['date']}."

        categories = [t['category'] for t in transactions if t['type'] == 'Debit']
        if categories:
            most_common_category = Counter(categories).most_common(1)[0][0]
            summary = (
                f"I found {num_transactions} transactions totaling ₹{total_amount:,.2f}. "
                f"Your spending was primarily in the '{most_common_category}' category."
            )
        else:
            summary = f"I found {num_transactions} transactions, mostly credits, totaling ₹{total_amount:,.2f}."
        
        return summary