from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


# ============== Document Schemas ==============


class DocumentUploadResponse(BaseModel):
    """Response after uploading a document."""

    id: str
    filename: str
    file_size: int
    status: str
    message: str


class DocumentResponse(BaseModel):
    """Document details response."""

    id: str
    filename: str
    file_path: str
    file_size: int
    file_type: str
    status: Literal["pending", "processing", "completed", "failed"]
    chunk_count: int
    error: str | None = None
    metadata: dict = Field(default_factory=dict)
    created_at: datetime
    updated_at: datetime
    processed_at: datetime | None = None


class DocumentListResponse(BaseModel):
    """List of documents response."""

    documents: list[DocumentResponse]
    total: int
    skip: int
    limit: int


class DocumentStatusResponse(BaseModel):
    """Document processing status."""

    id: str
    status: Literal["pending", "processing", "completed", "failed"]
    chunk_count: int
    error: str | None = None


# ============== Question Schemas ==============


class QuestionGenerateRequest(BaseModel):
    """Request to generate questions."""

    topic: str | None = None
    document_id: str | None = None
    num_questions: int = Field(default=5, ge=1, le=50)
    question_type: Literal["MCQ", "short_answer", "long_answer"] = "MCQ"
    difficulty: Literal["easy", "medium", "hard"] = "medium"


class QuestionResponse(BaseModel):
    """Single question response."""

    id: str | None = None
    question: str
    question_type: str
    difficulty: str
    options: list[str] = Field(default_factory=list)
    correct_answer: str | None = None
    explanation: str | None = None
    topic: str | None = None
    document_id: str | None = None


class QuestionGenerateResponse(BaseModel):
    """Response after generating questions."""

    topic: str | None = None
    document_id: str | None = None
    question_type: str
    difficulty: str
    questions: list[QuestionResponse]
    task_id: str | None = None  # For async generation


class QuestionListResponse(BaseModel):
    """List of questions response."""

    questions: list[QuestionResponse]
    total: int
    skip: int
    limit: int


# ============== Search Schemas ==============


class SearchRequest(BaseModel):
    """Semantic search request."""

    query: str = Field(..., min_length=1)
    k: int = Field(default=5, ge=1, le=50)
    document_id: str | None = None  # Filter by document


class SearchResultItem(BaseModel):
    """Single search result."""

    content: str
    score: float
    document_id: str | None = None
    chunk_index: int | None = None
    metadata: dict = Field(default_factory=dict)


class SearchResponse(BaseModel):
    """Search results response."""

    query: str
    results: list[SearchResultItem]
    total: int


# ============== Health Check Schemas ==============


class HealthResponse(BaseModel):
    """Health check response."""

    status: Literal["healthy", "unhealthy"]
    version: str
    services: dict[str, bool]


# ============== Task Schemas ==============


class TaskStatusResponse(BaseModel):
    """Background task status."""

    task_id: str
    status: Literal["pending", "started", "success", "failure", "revoked"]
    result: dict | None = None
    error: str | None = None
