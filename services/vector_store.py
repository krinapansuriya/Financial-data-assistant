import faiss
import numpy as np
import os
from pathlib import Path

class VectorStore:
    """
    A class to manage the FAISS vector store for transaction embeddings.
    """
    def __init__(self, index_path: str = "embeddings/vector_store.faiss"):
        """
        Initializes the VectorStore.

        Args:
            index_path (str): The path to save/load the FAISS index.
        """
        self.index_path = Path(index_path)
        self.index = None

    def build_index(self, embeddings: np.ndarray):
        """
        Builds a FAISS index from the given embeddings.

        Args:
            embeddings (np.ndarray): A 2D numpy array of embeddings.
        """
        if embeddings.dtype != 'float32':
            embeddings = embeddings.astype('float32')
            
        dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatL2(dimension)  # Using L2 distance for similarity
        self.index.add(embeddings)
        print(f"Successfully built FAISS index with {self.index.ntotal} vectors.")

    def save_index(self):
        """
        Saves the FAISS index to the specified file path.
        """
        if self.index is None:
            raise ValueError("Index has not been built yet. Call build_index() first.")
        
        # Ensure the directory exists
        self.index_path.parent.mkdir(parents=True, exist_ok=True)
        
        faiss.write_index(self.index, str(self.index_path))
        print(f"FAISS index saved to {self.index_path}")

    def load_index(self):
        """
        Loads the FAISS index from the specified file path.
        """
        if not self.index_path.exists():
            raise FileNotFoundError(f"FAISS index file not found at {self.index_path}")
            
        self.index = faiss.read_index(str(self.index_path))
        print(f"FAISS index loaded from {self.index_path}. Contains {self.index.ntotal} vectors.")

    def search(self, query_embedding: np.ndarray, k: int = 5) -> tuple[np.ndarray, np.ndarray]:
        """
        Performs a similarity search on the FAISS index.

        Args:
            query_embedding (np.ndarray): The embedding of the query.
            k (int): The number of nearest neighbors to return.

        Returns:
            A tuple containing distances and indices of the top k results.
        """
        if self.index is None:
            self.load_index()

        if query_embedding.dtype != 'float32':
            query_embedding = query_embedding.astype('float32')

        # FAISS expects a 2D array for queries
        if query_embedding.ndim == 1:
            query_embedding = np.expand_dims(query_embedding, axis=0)
            
        distances, indices = self.index.search(query_embedding, k)
        return distances, indices