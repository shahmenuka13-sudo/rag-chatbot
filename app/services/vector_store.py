from qdrant_client import QdrantClient, models
from app.core.config import settings
from typing import List
import numpy as np

class VectorStoreClient:
    """
    A client to interact with the Qdrant vector database.
    """
    def __init__(self):
        """
        Initializes the Qdrant client and ensures the collection exists.
        """
        self.client = QdrantClient(
            url=settings.QDRANT_URL,
            api_key=settings.QDRANT_API_KEY
        )
        self.collection_name = settings.VECTOR_DB_COLLECTION_NAME
        self._ensure_collection_exists()

    def _ensure_collection_exists(self):
        """
        Checks if the configured collection exists in Qdrant, and if not, creates it.
        The vector size is hardcoded to match the embedding model's output.
        """
        try:
            self.client.get_collection(collection_name=self.collection_name)
        except Exception:
            # Collection does not exist, so create it.
            self.client.recreate_collection(
                collection_name=self.collection_name,
                vectors_config=models.VectorParams(
                    size=384,  # Dimension for 'all-MiniLM-L6-v2'
                    distance=models.Distance.COSINE
                ),
            )

    def upsert_vectors(self, chunk_ids: List[str], vectors: np.ndarray, payloads: List[dict]):
        """
        Upserts vectors into the Qdrant collection.

        Args:
            chunk_ids: A list of unique identifiers for each chunk.
            vectors: A numpy array of embeddings.
            payloads: A list of dictionaries containing metadata for each chunk.
        """
        if not (len(chunk_ids) == len(vectors) == len(payloads)):
            raise ValueError("The length of chunk_ids, vectors, and payloads must be the same.")

        self.client.upsert(
            collection_name=self.collection_name,
            points=models.Batch(
                ids=chunk_ids,
                vectors=vectors.tolist(),
                payloads=payloads
            ),
            wait=True  # Wait for the operation to complete
        )

    def search(self, query_embedding: np.ndarray, top_k: int) -> List[dict]:
        """
        Performs a similarity search in the Qdrant collection.

        Args:
            query_embedding: The embedding of the query text.
            top_k: The number of similar results to return.

        Returns:
            A list of search results, each containing the chunk ID, score, and payload.
        """
        search_result = self.client.search(
            collection_name=self.collection_name,
            query_vector=query_embedding.tolist(),
            limit=top_k,
            with_payload=True,
        )

        results = [
            {
                "id": point.id,
                "score": point.score,
                "payload": point.payload,
            }
            for point in search_result
        ]
        return results

# Singleton instance to be used across the application
vector_store = VectorStoreClient()
