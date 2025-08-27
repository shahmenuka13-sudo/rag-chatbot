import os
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    """
    # Core App Settings
    PROJECT_NAME: str = "RAG Chatbot API"
    API_V1_STR: str = "/api/v1"

    # OpenAI API Key
    OPENAI_API_KEY: str

    # Vector DB (Qdrant)
    QDRANT_URL: str = "http://localhost:6333"
    QDRANT_API_KEY: str | None = None
    VECTOR_DB_COLLECTION_NAME: str = "document_chunks"

    # Redis for Chat Memory
    REDIS_URL: str = "redis://localhost:6379"

    # Metadata DB (SQLite for simplicity)
    DATABASE_URL: str = "sqlite:///./rag_chatbot.db"

    # Embedding Model
    EMBEDDING_MODEL_NAME: str = "all-MiniLM-L6-v2"

    # RAG Configuration
    TOP_K_RETRIEVAL: int = 3
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200

    class Config:
        case_sensitive = True
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()
