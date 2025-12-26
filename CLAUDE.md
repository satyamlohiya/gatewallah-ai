# Claude Code Instructions

This file provides specific instructions for Claude when working on this codebase.

## Project Context

This is **Gatewallah AI**, a Python FastAPI microservice for:
- Processing educational documents (books, PYQs)
- Generating questions using LLMs
- Semantic search with vector embeddings

## Key Files to Know

| File | Purpose |
|------|---------|
| `src/main.py` | FastAPI app entry point |
| `src/config.py` | All configuration/settings |
| `src/api/routes/*.py` | API endpoints |
| `src/services/llm/base.py` | LLM interface (extend for new providers) |
| `src/processors/factory.py` | Document processor selection |
| `src/workers/tasks/*.py` | Celery background tasks |

## Code Conventions

### Style
- Use `ruff` for formatting (100 char line limit)
- Type hints required on all functions
- Google-style docstrings
- Async functions for all I/O

### Naming
- Files: `snake_case.py`
- Classes: `PascalCase`
- Functions/variables: `snake_case`
- Constants: `UPPER_SNAKE_CASE`

### Imports Order
```python
# Standard library
import os
from pathlib import Path

# Third party
from fastapi import APIRouter
from pydantic import BaseModel

# Local
from src.config import get_settings
from src.services.llm import get_llm
```

## When Adding Features

### New API Endpoint
```python
# 1. Add schema in src/models/schemas.py
class NewRequest(BaseModel):
    field: str

# 2. Create route in src/api/routes/new_route.py
router = APIRouter(prefix="/new", tags=["New"])

@router.post("")
async def new_endpoint(request: NewRequest):
    ...

# 3. Register in src/api/routes/__init__.py
api_router.include_router(new_router)
```

### New LLM Provider
```python
# 1. Create src/services/llm/gemini_llm.py
class GeminiLLM(BaseLLM):
    async def generate(self, prompt: str, ...) -> str:
        ...

# 2. Update src/services/llm/__init__.py
def get_llm(provider: str) -> BaseLLM:
    if provider == "gemini":
        return GeminiLLM(...)
```

### New Document Processor
```python
# 1. Create src/processors/new_processor.py
class NewProcessor(BaseProcessor):
    @property
    def supported_extensions(self) -> list[str]:
        return [".xyz"]

    async def extract_text(self, file_path: Path) -> str:
        ...

# 2. Register in src/processors/factory.py
_processors = [..., NewProcessor()]
```

## Common Patterns

### Getting Services
```python
from src.config import get_settings
from src.services.llm import get_llm
from src.services.embeddings import get_embeddings
from src.services.vector_store import get_vector_store

settings = get_settings()
llm = get_llm()
embeddings = get_embeddings()
vector_store = get_vector_store()
```

### Database Operations
```python
from src.db import DocumentRepository, QuestionRepository

doc_repo = DocumentRepository()
doc = await doc_repo.get_by_id(doc_id)
await doc_repo.update_status(doc_id, "completed")
```

### Background Tasks
```python
from src.workers.tasks.document_tasks import process_document

# Queue a task
process_document.delay(file_path, document_id, metadata)
```

## Don't Do

- ❌ Hardcode API keys or secrets
- ❌ Use synchronous I/O in async functions
- ❌ Commit `.env` files
- ❌ Skip type hints
- ❌ Use `print()` - use proper logging
- ❌ Hardcode OpenAI-specific code in core logic

## Do

- ✅ Use `get_settings()` for configuration
- ✅ Use abstract base classes for providers
- ✅ Write async code for I/O operations
- ✅ Add Pydantic models for request/response
- ✅ Use Celery for heavy processing
- ✅ Run `make lint` before committing

## Testing

```bash
# Run all tests
make test

# Run specific test file
pytest tests/test_api/test_documents.py -v

# Run with coverage
make test-cov
```

## Commit Convention

Use gitmoji format:
```bash
🔥 feat: Add new feature
🐛 bug: Fix something
🤖 ai: AI/ML related changes
📚 docs: Documentation
✅ test: Add tests
```

## Quick Commands

```bash
make run        # Start FastAPI server
make worker     # Start Celery worker
make lint       # Check code style
make format     # Auto-format code
make test       # Run tests
make docker-up  # Start with Docker
```
