from enum import Enum
from typing import List
import tiktoken
from app.core.config import settings

class ChunkingStrategy(str, Enum):
    """
    Enum for the available text chunking strategies.
    """
    FIXED_SIZE = "fixed_size"
    SEMANTIC = "semantic"

def _chunk_text_fixed_size(text: str, chunk_size: int, chunk_overlap: int) -> List[str]:
    """
    Splits text into fixed-size chunks with a specified overlap.
    This is a simple sliding window approach.
    """
    if chunk_overlap >= chunk_size:
        raise ValueError("Chunk overlap must be smaller than chunk size.")

    chunks = []
    start_index = 0
    while start_index < len(text):
        end_index = start_index + chunk_size
        chunks.append(text[start_index:end_index])
        start_index += chunk_size - chunk_overlap
    return chunks

def _chunk_text_semantic(text: str, model_name: str = "gpt-3.5-turbo", max_tokens_per_chunk: int = 512) -> List[str]:
    """
    Splits text into chunks based on sentences, respecting a token limit.
    This serves as a basic semantic chunking strategy.
    """
    try:
        encoding = tiktoken.encoding_for_model(model_name)
    except KeyError:
        # Fallback for models not in tiktoken's registry
        encoding = tiktoken.get_encoding("cl100k_base")

    # A simple sentence splitter. For more complex texts, a library like NLTK would be more robust.
    sentences = text.replace("\n", " ").split('. ')
    sentences = [s.strip() for s in sentences if s.strip()]

    chunks = []
    current_chunk = ""
    current_chunk_token_count = 0

    for sentence in sentences:
        sentence_with_period = sentence + "."
        sentence_token_count = len(encoding.encode(sentence_with_period))

        if current_chunk_token_count + sentence_token_count > max_tokens_per_chunk:
            if current_chunk:
                chunks.append(current_chunk.strip())
            current_chunk = sentence_with_period
            current_chunk_token_count = sentence_token_count
        else:
            current_chunk += " " + sentence_with_period
            current_chunk_token_count += sentence_token_count

    if current_chunk:
        chunks.append(current_chunk.strip())

    return chunks

def chunk_text(text: str, strategy: ChunkingStrategy) -> List[str]:
    """
    Facade function to chunk text using the specified strategy from settings.
    """
    if strategy == ChunkingStrategy.FIXED_SIZE:
        return _chunk_text_fixed_size(
            text,
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP
        )
    elif strategy == ChunkingStrategy.SEMANTIC:
        return _chunk_text_semantic(
            text,
            max_tokens_per_chunk=settings.CHUNK_SIZE  # Using CHUNK_SIZE as a proxy for token limit
        )
    else:
        raise ValueError(f"Unsupported chunking strategy: {strategy}")
