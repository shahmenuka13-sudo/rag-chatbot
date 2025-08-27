from sentence_transformers import SentenceTransformer
from app.core.config import settings
import numpy as np
from typing import List

class EmbeddingClient:
    """
    A client for generating text embeddings using a sentence-transformer model.
    """
    def __init__(self):
        """
        Initializes the EmbeddingClient and loads the sentence-transformer model.
        The model is loaded once and reused for all embedding operations.
        """
        # Load the model specified in the application's settings
        self.model = SentenceTransformer(settings.EMBEDDING_MODEL_NAME)

    def embed_texts(self, texts: List[str]) -> np.ndarray:
        """
        Generates embeddings for a list of text strings.

        Args:
            texts: A list of strings to be embedded.

        Returns:
            A numpy array containing the embeddings.
        """
        embeddings = self.model.encode(texts, convert_to_numpy=True)
        return embeddings

    def embed_query(self, query: str) -> np.ndarray:
        """
        Generates an embedding for a single query string.

        Args:
            query: The string to be embedded.

        Returns:
            A numpy array containing the embedding.
        """
        embedding = self.model.encode(query, convert_to_numpy=True)
        return embedding

# Create a singleton instance of the client to be used throughout the application.
# This ensures the model is loaded into memory only once.
embedding_client = EmbeddingClient()
