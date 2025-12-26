# AI Agents Guide

This document provides context for AI assistants working on this codebase.

## Project Overview

**Gatewallah AI** is a Python-based AI microservice for:
- Document processing (PDF, DOCX, PPTX, Images with OCR)
- Vector embeddings and semantic search
- Question generation from documents
- Background task processing

## Tech Stack

| Component | Technology |
|-----------|------------|
| Framework | FastAPI |
| Task Queue | Celery + Redis |
| Vector DB | ChromaDB |
| Database | MongoDB |
| LLM | OpenAI (swappable) |
| Package Manager | uv |

## Project Structure

```
ai/
├── src/
│   ├── main.py              # FastAPI entry point
│   ├── config.py            # Settings (pydantic-settings)
│   ├── api/routes/          # API endpoints
│   ├── processors/          # Document processors (PDF, DOCX, etc.)
│   ├── services/
│   │   ├── llm/             # LLM abstraction (OpenAI, etc.)
│   │   ├── embeddings/      # Embedding providers
│   │   └── vector_store/    # ChromaDB integration
│   ├── workers/tasks/       # Celery background tasks
│   ├── db/                  # MongoDB repositories
│   └── utils/               # Helpers (text splitter, file handler)
├── tests/
├── storage/                 # Local file storage
└── docker-compose.yml
```

## Key Patterns

### 1. Provider Abstraction
All external services use abstract base classes for easy swapping:
```python
# src/services/llm/base.py
class BaseLLM(ABC):
    async def generate(self, prompt: str) -> str: ...

# Implementations: OpenAILLM, GeminiLLM, OllamaLLM
```

### 2. Factory Pattern
Document processors are selected automatically:
```python
processor = ProcessorFactory.get_processor(filename="doc.pdf")
text = await processor.extract_text(file_path)
```

### 3. Repository Pattern
Database access is abstracted:
```python
doc_repo = DocumentRepository()
doc = await doc_repo.get_by_id(document_id)
```

## Common Tasks

### Adding a New LLM Provider
1. Create `src/services/llm/new_provider.py`
2. Implement `BaseLLM` interface
3. Update `src/services/llm/__init__.py` with factory function

### Adding a New Document Type
1. Create `src/processors/new_processor.py`
2. Implement `BaseProcessor` interface
3. Register in `src/processors/factory.py`

### Adding a New API Endpoint
1. Create route in `src/api/routes/`
2. Add schemas in `src/models/schemas.py`
3. Include router in `src/api/routes/__init__.py`

## Code Style

- **Formatter**: Ruff
- **Line length**: 100 characters
- **Async**: Use `async/await` for I/O operations
- **Type hints**: Required for all functions
- **Docstrings**: Google style

## Commands

```bash
make run          # Start API server
make worker       # Start Celery worker
make test         # Run tests
make lint         # Check code
make format       # Format code
```

## Environment Variables

Key variables in `.env`:
- `OPENAI_API_KEY` - Required for LLM and embeddings
- `MONGODB_URL` - MongoDB connection string
- `REDIS_URL` - Redis for Celery
- `CHROMA_PERSIST_DIR` - Vector DB storage path

## Testing

```bash
pytest tests/ -v                    # All tests
pytest tests/test_api/ -v           # API tests only
pytest -k "test_processor" -v       # Pattern match
```

## Important Notes

1. **Async everywhere**: All I/O operations should be async
2. **No blocking calls**: Use Celery for heavy processing
3. **Provider agnostic**: Don't hardcode OpenAI specifics
4. **Type safety**: Use Pydantic models for validation
5. **Error handling**: Catch and log, don't crash workers
