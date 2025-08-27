from pydantic import BaseModel, EmailStr
from typing import List
from datetime import date, time
import uuid

# =============================================
# Ingestion API Schemas
# =============================================

class IngestionResponse(BaseModel):
    """
    Response model for the document ingestion endpoint.
    """
    document_id: str
    num_chunks: int
    message: str = "Document ingested successfully."


# =============================================
# RAG API Schemas
# =============================================

class ChatMessageRequest(BaseModel):
    """
    Request model for a new chat message.
    """
    session_id: str
    message: str


class ChatMessageResponse(BaseModel):
    """
    Response model for a chat message, including the answer and context.
    """
    answer: str
    context_chunk_ids: List[str]
    session_id: str


# =============================================
# Booking API Schemas
# =============================================

class BookingRequest(BaseModel):
    """
    Request model for booking an interview.
    """
    name: str
    email: EmailStr
    booking_date: date
    booking_time: time


class BookingResponse(BaseModel):
    """
    Response model for a successful booking.
    """
    booking_id: str
    name: str
    email: EmailStr
    booking_date: date
    booking_time: time
    confirmation_message: str
