from fastapi import FastAPI
from contextlib import asynccontextmanager

from app.api.v1.endpoints import ingest, rag
from app.core.config import settings
from app.models.models import create_db_and_tables

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Code to run on application startup
    print("Application startup...")
    create_db_and_tables()
    print("Database tables created or already exist.")
    yield
    # Code to run on application shutdown
    print("Application shutdown...")

app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",
    lifespan=lifespan
)

# Include API routers from the /api/v1/endpoints directory
app.include_router(ingest.router, prefix=f"{settings.API_V1_STR}/ingest", tags=["Ingestion"])
app.include_router(rag.router, prefix=f"{settings.API_V1_STR}/rag", tags=["RAG & Booking"])

@app.get("/", tags=["Health Check"])
def read_root():
    """
    A simple health check endpoint to confirm the API is running.
    """
    return {"status": "ok", "project": settings.PROJECT_NAME}
