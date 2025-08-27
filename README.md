# Advanced RAG Chatbot API

This project provides a complete, modular, and production-ready FastAPI backend for a conversational RAG (Retrieval-Augmented Generation) system. It includes document ingestion, multi-turn chat with memory, and a booking system, all built with modern best practices.

## Features

- **Document Ingestion API**: Upload `.pdf` or `.txt` files for processing.
- **Selectable Chunking Strategies**: Choose between `fixed_size` or `semantic` chunking during ingestion.
- **Vector Embeddings**: Generates embeddings for text chunks using Sentence Transformers.
- **Vector Store Integration**: Stores and retrieves embeddings from **Qdrant**.
- **Metadata & Booking Database**: Uses a SQL database (SQLite by default) to store document metadata and booking information.
- **Conversational RAG API**: Custom RAG logic (no LangChain chains) for answering questions based on ingested documents.
- **Chat Memory**: Utilizes **Redis** to maintain conversation history across multiple turns.
- **Booking API**: A simple endpoint to demonstrate saving structured data (e.g., booking an interview).
- **Containerized**: Fully containerized with Docker and Docker Compose for easy setup and deployment.
- **Clean Code**: Follows modern Python best practices, including strict typing, Pydantic models, and a modular structure.

## Tech Stack

- **Backend**: FastAPI
- **Vector Database**: Qdrant
- **Chat Memory**: Redis
- **Metadata Database**: SQLAlchemy with SQLite (easily switchable to PostgreSQL)
- **Embeddings**: Sentence Transformers (`all-MiniLM-L6-v2`)
- **LLM**: OpenAI GPT series
- **Data Validation**: Pydantic
- **Containerization**: Docker & Docker Compose

## Project Structure

```
/
|-- app/                # Main application source code
|   |-- api/            # API endpoints and schemas
|   |-- core/           # Configuration and core settings
|   |-- models/         # SQLAlchemy database models
|   |-- services/       # Business logic (chunking, embedding, db, etc.)
|   |-- main.py         # FastAPI application entrypoint
|-- .env.example        # Example environment variables
|-- requirements.txt    # Python dependencies
|-- Dockerfile          # Dockerfile for the FastAPI app
|-- docker-compose.yml  # Docker Compose for all services
|-- README.md           # This file
```

## Getting Started

### Prerequisites

- [Docker](https://www.docker.com/get-started)
- [Docker Compose](https://docs.docker.com/compose/install/)
- An [OpenAI API Key](https://platform.openai.com/api-keys)

### Installation & Setup

1.  **Clone the repository:**
    ```bash
    git clone <repository-url>
    cd rag-chatbot
    ```

2.  **Set up environment variables:**
    Copy the example `.env.example` file to `.env` and add your OpenAI API key.

    ```bash
    cp .env.example .env
    ```

    Now, open the `.env` file and paste your key:
    ```env
    OPENAI_API_KEY="sk-..."
    # Other variables can be left as default for local setup
    ```

3.  **Run the application stack:**
    Use Docker Compose to build and run all the services (FastAPI app, Qdrant, Redis).

    ```bash
    docker-compose up --build
    ```
    The API will be available at `http://localhost:8000`. You can access the OpenAPI documentation at `http://localhost:8000/docs`.

## API Usage

Here are some `curl` examples to interact with the API endpoints.

### 1. Ingest a Document

Upload a `.txt` or `.pdf` file to be processed and stored.

**With Fixed-Size Chunking (default):**
```bash
curl -X POST "http://localhost:8000/api/v1/ingest/upload" \
-H "Content-Type: multipart/form-data" \
-F "file=@/path/to/your/sample.txt" \
-F "chunking_strategy=fixed_size"
```

**With Semantic Chunking:**
```bash
curl -X POST "http://localhost:8000/api/v1/ingest/upload" \
-H "Content-Type: multipart/form-data" \
-F "file=@/path/to/your/sample.pdf" \
-F "chunking_strategy=semantic"
```

**Successful Response:**
```json
{
  "document_id": "some-uuid-string",
  "num_chunks": 15,
  "message": "Document ingested successfully."
}
```

### 2. Chat with the RAG API

Engage in a conversation. The `session_id` can be any unique string to identify a conversation.

```bash
curl -X POST "http://localhost:8000/api/v1/rag/chat" \
-H "Content-Type: application/json" \
-d '{
  "session_id": "my-first-chat-session",
  "message": "What is the main topic of the document?"
}'
```

**Successful Response:**
```json
{
  "answer": "The main topic of the document appears to be about the benefits of using renewable energy sources, specifically solar and wind power.",
  "context_chunk_ids": [
    "chunk-uuid-1",
    "chunk-uuid-2",
    "chunk-uuid-3"
  ],
  "session_id": "my-first-chat-session"
}
```

### 3. Book an Interview

Save a booking to the database.

```bash
curl -X POST "http://localhost:8000/api/v1/rag/book" \
-H "Content-Type: application/json" \
-d '{
  "name": "John Doe",
  "email": "john.doe@example.com",
  "booking_date": "2024-09-15",
  "booking_time": "14:30"
}'
```

**Successful Response:**
```json
{
  "booking_id": "booking-uuid-string",
  "name": "John Doe",
  "email": "john.doe@example.com",
  "booking_date": "2024-09-15",
  "booking_time": "14:30:00",
  "confirmation_message": "Your interview has been successfully booked."
}
```

## Database Schema

The application uses a SQL database (SQLite by default) with the following tables:

### `documents`
- `id` (String, Primary Key): Unique ID for the document.
- `filename` (String): The original name of the uploaded file.
- `ingested_at` (DateTime): Timestamp of when the document was ingested.

### `chunks`
- `id` (String, Primary Key): Unique ID for the chunk.
- `document_id` (String, Foreign Key): Links to the parent document.
- `chunk_index` (Integer): The order of the chunk within the document.
- `text` (Text): The actual text content of the chunk.

### `bookings`
- `id` (String, Primary Key): Unique ID for the booking.
- `name` (String): Name of the person booking.
- `email` (String): Email of the person booking.
- `booking_date` (Date): The date of the interview.
- `booking_time` (Time): The time of the interview.
- `created_at` (DateTime): Timestamp of when the booking was made.
