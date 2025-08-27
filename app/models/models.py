import uuid
from sqlalchemy import (
    create_engine,
    Column,
    String,
    Integer,
    ForeignKey,
    DateTime,
    Time,
    Date,
    Text,
)
from sqlalchemy.orm import relationship, sessionmaker, DeclarativeBase
from app.core.config import settings
from datetime import datetime as dt

def generate_uuid():
    return str(uuid.uuid4())

class Base(DeclarativeBase):
    pass

class Document(Base):
    __tablename__ = "documents"
    id = Column(String, primary_key=True, default=generate_uuid)
    filename = Column(String, nullable=False, index=True)
    ingested_at = Column(DateTime, default=dt.utcnow)

    chunks = relationship("Chunk", back_populates="document", cascade="all, delete-orphan")

class Chunk(Base):
    __tablename__ = "chunks"
    id = Column(String, primary_key=True, default=generate_uuid)
    document_id = Column(String, ForeignKey("documents.id"), nullable=False)
    chunk_index = Column(Integer, nullable=False)
    text = Column(Text, nullable=False)  # Storing chunk text for context retrieval

    document = relationship("Document", back_populates="chunks")

class Booking(Base):
    __tablename__ = "bookings"
    id = Column(String, primary_key=True, default=generate_uuid)
    name = Column(String, nullable=False)
    email = Column(String, nullable=False, index=True)
    booking_date = Column(Date, nullable=False)
    booking_time = Column(Time, nullable=False)
    created_at = Column(DateTime, default=dt.utcnow)

# Database setup
# The connect_args={"check_same_thread": False} is only needed for SQLite.
engine = create_engine(settings.DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def create_db_and_tables():
    """
    Creates the database and all tables defined in the Base metadata.
    This should be called once on application startup.
    """
    Base.metadata.create_all(bind=engine)

def get_db():
    """
    FastAPI dependency to get a DB session.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
