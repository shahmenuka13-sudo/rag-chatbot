from sqlalchemy.orm import Session
from typing import List
from app.models import models
from app.api.v1 import schemas

# =============================================
# Document and Chunk CRUD Operations
# =============================================

def create_document_and_chunks(db: Session, filename: str, chunks_data: List[str]) -> models.Document:
    """
    Creates a document record and all its associated chunk records in a single transaction.
    """
    # 1. Create the parent Document record
    document = models.Document(filename=filename)
    db.add(document)
    db.flush()  # Use flush to get the document ID before committing

    # 2. Create Chunk records associated with the Document
    db_chunks = []
    for i, chunk_text in enumerate(chunks_data):
        chunk = models.Chunk(
            document_id=document.id,
            chunk_index=i,
            text=chunk_text
        )
        db_chunks.append(chunk)

    db.add_all(db_chunks)
    db.commit()
    db.refresh(document)

    # The relationship will automatically populate document.chunks
    return document

def get_document(db: Session, document_id: str) -> models.Document | None:
    """
    Retrieves a document by its ID.
    """
    return db.query(models.Document).filter(models.Document.id == document_id).first()

def get_chunks_by_ids(db: Session, chunk_ids: List[str]) -> List[models.Chunk]:
    """
    Retrieves a list of chunks by their IDs.
    """
    return db.query(models.Chunk).filter(models.Chunk.id.in_(chunk_ids)).all()


# =============================================
# Booking CRUD Operations
# =============================================

def create_booking(db: Session, booking_data: schemas.BookingRequest) -> models.Booking:
    """
    Creates a new booking record in the database.
    """
    booking = models.Booking(
        name=booking_data.name,
        email=booking_data.email,
        booking_date=booking_data.booking_date,
        booking_time=booking_data.booking_time,
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking
