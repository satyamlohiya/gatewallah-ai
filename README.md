# Gatewallah AI

A powerful AI microservice for document processing, vector embeddings, and intelligent question generation.

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-green.svg)](https://fastapi.tiangolo.com)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## Overview

Gatewallah AI is designed to process educational documents (books, previous year questions, notes) and generate intelligent questions using LLMs. It features semantic search capabilities powered by vector embeddings.

### Key Features

- **Document Processing** - Extract text from PDF, DOCX, PPTX, and images
- **OCR Support** - Process scanned documents and images using Tesseract
- **Question Generation** - Generate MCQs, short answer, and long answer questions
- **Semantic Search** - Find relevant content using vector embeddings
- **Background Processing** - Handle heavy tasks asynchronously with Celery
- **Provider Agnostic** - Easily swap LLM providers (OpenAI, Gemini, Ollama)

## Tech Stack

| Component | Technology |
|-----------|------------|
| **Framework** | FastAPI |
| **Task Queue** | Celery + Redis |
| **Vector Store** | ChromaDB |
| **Database** | MongoDB |
| **LLM** | OpenAI (swappable) |
| **OCR** | Tesseract |
| **Package Manager** | uv |

## Quick Start

### Prerequisites

- Python 3.11+
- Redis
- MongoDB
- Tesseract OCR (for image processing)

### Installation

```bash
# Clone the repository
git clone https://github.com/gatewallah/ai.git
cd ai

# Install dependencies
uv sync

# Copy environment file
cp .env.example .env

# Edit .env with your API keys
```

### Configuration

Edit `.env` with your settings:

```env
# Required
OPENAI_API_KEY=sk-your-api-key-here

# Optional (defaults shown)
MONGODB_URL=mongodb://localhost:27017
REDIS_URL=redis://localhost:6379/0
```

### Running Locally

```bash
# Terminal 1: Start API server
make run

# Terminal 2: Start Celery worker
make worker
```

API will be available at `http://localhost:8000`

### Running with Docker

```bash
# Start all services
make docker-up

# View logs
make docker-logs

# Stop services
make docker-down
```

## API Reference

### Documents

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/documents/upload` | Upload a document |
| `GET` | `/api/documents` | List all documents |
| `GET` | `/api/documents/{id}` | Get document details |
| `GET` | `/api/documents/{id}/status` | Check processing status |
| `DELETE` | `/api/documents/{id}` | Delete a document |

### Questions

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/questions/generate` | Generate questions |
| `POST` | `/api/questions/generate/async` | Generate questions (async) |
| `GET` | `/api/questions` | List all questions |
| `GET` | `/api/questions/random` | Get random questions |
| `GET` | `/api/questions/{id}` | Get question details |

### Search

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/search` | Semantic search |
| `POST` | `/api/search/multi` | Multi-query search |
| `GET` | `/api/search/stats` | Vector store stats |

### Health

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/health` | Service health check |

## Usage Examples

### Upload a Document

```bash
curl -X POST "http://localhost:8000/api/documents/upload" \
  -F "file=@textbook.pdf" \
  -F "title=Physics Chapter 1" \
  -F "subject=Physics"
```

### Generate Questions

```bash
curl -X POST "http://localhost:8000/api/questions/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "Newton Laws of Motion",
    "num_questions": 5,
    "question_type": "MCQ",
    "difficulty": "medium"
  }'
```

### Semantic Search

```bash
curl -X POST "http://localhost:8000/api/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is the law of inertia?",
    "k": 5
  }'
```

## Project Structure

```
ai/
├── src/
│   ├── main.py                 # FastAPI entry point
│   ├── config.py               # Configuration
│   ├── api/
│   │   └── routes/             # API endpoints
│   ├── processors/             # Document processors
│   │   ├── pdf_processor.py
│   │   ├── docx_processor.py
│   │   ├── pptx_processor.py
│   │   ├── image_processor.py
│   │   └── factory.py
│   ├── services/
│   │   ├── llm/                # LLM providers
│   │   ├── embeddings/         # Embedding providers
│   │   └── vector_store/       # Vector DB
│   ├── workers/
│   │   └── tasks/              # Celery tasks
│   ├── db/                     # Database layer
│   └── utils/                  # Utilities
├── tests/                      # Test suite
├── storage/                    # Local file storage
├── docker-compose.yml
├── Dockerfile
└── Makefile
```

## Development

### Available Commands

```bash
# Development
make run              # Start API server
make worker           # Start Celery worker
make shell            # Python shell with context

# Code Quality
make lint             # Run linter
make format           # Format code
make test             # Run tests
make test-cov         # Tests with coverage

# Docker
make docker-up        # Start containers
make docker-down      # Stop containers
make docker-logs      # View logs
```

### Adding a New LLM Provider

1. Create `src/services/llm/new_provider.py`:

```python
from .base import BaseLLM

class NewProviderLLM(BaseLLM):
    async def generate(self, prompt: str, ...) -> str:
        # Implementation
        pass
```

2. Register in `src/services/llm/__init__.py`

### Adding a New Document Type

1. Create `src/processors/new_processor.py`:

```python
from .base import BaseProcessor

class NewProcessor(BaseProcessor):
    @property
    def supported_extensions(self) -> list[str]:
        return [".xyz"]

    async def extract_text(self, file_path) -> str:
        # Implementation
        pass
```

2. Register in `src/processors/factory.py`

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      FastAPI Server                         │
│   ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌───────────┐  │
│   │ Documents│  │Questions │  │  Search  │  │  Health   │  │
│   └────┬─────┘  └────┬─────┘  └────┬─────┘  └───────────┘  │
└────────┼─────────────┼─────────────┼───────────────────────┘
         │             │             │
         ▼             ▼             ▼
┌────────────────────────────────────────────────────────────┐
│                     Core Services                           │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐ │
│  │  Processors │  │     LLM     │  │   Vector Store      │ │
│  │ PDF/DOCX/.. │  │   OpenAI*   │  │     ChromaDB        │ │
│  └──────┬──────┘  └──────┬──────┘  └──────────┬──────────┘ │
└─────────┼────────────────┼─────────────────────┼───────────┘
          │                │                     │
          ▼                │                     │
┌─────────────────┐        │        ┌────────────────────────┐
│  Celery Workers │        │        │       MongoDB          │
│     (Redis)     │        │        │    (Metadata Store)    │
└─────────────────┘        │        └────────────────────────┘
                           │
                  * Swappable Provider
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key | Required |
| `LLM_PROVIDER` | LLM provider (openai/gemini/ollama) | `openai` |
| `EMBEDDING_MODEL` | Embedding model | `text-embedding-3-small` |
| `MONGODB_URL` | MongoDB connection URL | `mongodb://localhost:27017` |
| `REDIS_URL` | Redis connection URL | `redis://localhost:6379/0` |
| `CHROMA_PERSIST_DIR` | ChromaDB storage path | `./storage/chromadb` |
| `MAX_FILE_SIZE_MB` | Max upload size | `50` |

## Testing

```bash
# Run all tests
make test

# Run with coverage
make test-cov

# Run specific tests
pytest tests/test_api/ -v
```

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feat/amazing-feature`)
3. Commit changes using [gitmoji](https://gitmoji.dev/) (`🔥 feat: Add amazing feature`)
4. Push to the branch (`git push origin feat/amazing-feature`)
5. Open a Pull Request

See [CONTRIBUTING.md](.github/CONTRIBUTING.md) for detailed guidelines.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- [FastAPI](https://fastapi.tiangolo.com/) - Modern Python web framework
- [LangChain](https://langchain.com/) - LLM application framework
- [ChromaDB](https://www.trychroma.com/) - Vector database
- [OpenAI](https://openai.com/) - LLM and embeddings

---

<p align="center">
  Made with ❤️ by the Gatewallah Team
</p>
