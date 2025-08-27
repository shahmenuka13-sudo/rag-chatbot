from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, Form
from sqlalchemy.orm import Session
from typing import Annotated

from app.services import text_extraction, chunking, database
from app.services.embedding import embedding_client
from app.services.vector_store import vector_store
from app.models.models import get_db
from app.api.v1 import schemas
from app.services.chunking import ChunkingStrategy

router = APIRouter()

@router.post("/upload", response_model=schemas.IngestionResponse)
async def upload_document(
    file: Annotated[UploadFile, File()],
    chunking_strategy: Annotated[ChunkingStrategy, Form()] = ChunkingStrategy.FIXED_SIZE,
    db: Session = Depends(get_db)
):
    """
    Endpoint to upload a document (.pdf or .txt) for ingestion.
    - Extracts text from the file.
    - Chunks the text based on the selected strategy.
    - Creates metadata records in the SQL database.
    - Generates embeddings for each chunk.
    - Upserts the embeddings and metadata into the vector store.
    """
    try:
        # 1. Extract text from the uploaded file
        file_content = await file.read()
        text = text_extraction.extract_text_from_file(file_content, file.filename)

        # 2. Chunk the extracted text
        chunks_text = chunking.chunk_text(text, strategy=chunking_strategy)
        if not chunks_text:
            raise HTTPException(status_code=400, detail="Could not extract any text chunks from the document.")

        # 3. Create document and chunk records in the database in a single transaction
        document = database.create_document_and_chunks(db, filename=file.filename, chunks_data=chunks_text)

        # 4. Generate embeddings for the text chunks
        chunk_embeddings = embedding_client.embed_texts(chunks_text)

        # 5. Prepare data for vector store upsert
        chunk_ids = [chunk.id for chunk in document.chunks]
        payloads = [
            {"document_id": document.id, "filename": document.filename, "text": chunk.text}
            for chunk in document.chunks
        ]

        # 6. Upsert vectors and payloads to Qdrant
        vector_store.upsert_vectors(
            chunk_ids=chunk_ids,
            vectors=chunk_embeddings,
            payloads=payloads
        )

        return schemas.IngestionResponse(
            document_id=document.id,
            num_chunks=len(document.chunks)
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        # In a production environment, you would log the error here.
        raise HTTPException(status_code=500, detail=f"An unexpected error occurred during document ingestion: {e}")
    finally:
        await file.close()
