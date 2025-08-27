from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import openai

from app.core.config import settings
from app.api.v1 import schemas
from app.services.database import create_booking, get_chunks_by_ids
from app.services.vector_store import vector_store
from app.services.chat_memory import chat_memory
from app.services.embedding import embedding_client
from app.models.models import get_db

router = APIRouter()

# Configure the OpenAI client with the API key from settings
if settings.OPENAI_API_KEY:
    openai.api_key = settings.OPENAI_API_KEY
else:
    # Handle the case where the API key is not set
    # You might want to log a warning or raise a configuration error
    pass

def build_prompt(query: str, context: list[str], history: list[dict]) -> str:
    """
    Builds a detailed prompt for the LLM, including context, history, and the user's query.
    """
    # Format the retrieved context
    context_str = "\n\n---\n\n".join(context)

    # Format the chat history
    history_str = "\n".join([f"{msg['role']}: {msg['content']}" for msg in history])

    prompt = f"""
You are a helpful AI assistant for our company. Please answer the user's question based on the provided context and conversation history.

**Retrieved Context:**
{context_str}

**Conversation History:**
{history_str}

**User's Question:**
{query}

**Your Answer:**
"""
    return prompt.strip()

@router.post("/chat", response_model=schemas.ChatMessageResponse)
async def chat_with_rag(
    request: schemas.ChatMessageRequest,
    db: Session = Depends(get_db)
):
    """
    Handles a conversational RAG chat message.
    - Embeds the query.
    - Retrieves relevant context from the vector store.
    - Fetches chat history from Redis.
    - Constructs a prompt and gets a response from an LLM.
    - Stores the new interaction in Redis.
    """
    if not openai.api_key:
        raise HTTPException(status_code=500, detail="OpenAI API key is not configured.")

    try:
        # 1. Embed the user's query
        query_embedding = embedding_client.embed_query(request.message)

        # 2. Retrieve relevant chunks from the vector store
        search_results = vector_store.search(
            query_embedding=query_embedding,
            top_k=settings.TOP_K_RETRIEVAL
        )
        retrieved_chunk_ids = [result['id'] for result in search_results]

        # Retrieve full chunk text from the database for better context quality
        retrieved_chunks = get_chunks_by_ids(db, chunk_ids=retrieved_chunk_ids)
        context_texts = [chunk.text for chunk in retrieved_chunks]

        # 3. Get chat history
        history = chat_memory.get_history(request.session_id)

        # 4. Build the prompt
        prompt = build_prompt(request.message, context_texts, history)

        # 5. Get response from LLM
        completion = openai.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "system", "content": prompt}],
            temperature=0.7,
        )
        answer = completion.choices[0].message.content

        # 6. Update chat history
        chat_memory.add_message_to_history(request.session_id, request.message, answer)

        return schemas.ChatMessageResponse(
            answer=answer,
            context_chunk_ids=retrieved_chunk_ids,
            session_id=request.session_id,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An error occurred during chat processing: {e}")


@router.post("/book", response_model=schemas.BookingResponse)
async def book_interview(
    request: schemas.BookingRequest,
    db: Session = Depends(get_db)
):
    """
    Handles a request to book an interview.
    Validates the request and stores the booking in the database.
    """
    try:
        booking = create_booking(db, booking_data=request)
        return schemas.BookingResponse(
            booking_id=booking.id,
            name=booking.name,
            email=booking.email,
            booking_date=booking.booking_date,
            booking_time=booking.booking_time,
            confirmation_message="Your interview has been successfully booked."
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to book interview: {e}")
