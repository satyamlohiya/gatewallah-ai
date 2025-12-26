# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Initial project setup with FastAPI
- Document processing pipeline (PDF, DOCX, PPTX, Images)
- OCR support using Tesseract
- LLM integration with OpenAI (swappable provider architecture)
- Vector embeddings with OpenAI text-embedding-3-small
- ChromaDB for vector storage
- MongoDB for document metadata
- Celery workers for background processing
- Question generation from documents/topics
- Semantic search across documents
- Docker and Docker Compose setup
- VS Code configuration
- GitHub templates (Issues, PRs)

### API Endpoints
- `POST /api/documents/upload` - Upload documents
- `GET /api/documents` - List documents
- `GET /api/documents/{id}` - Get document details
- `DELETE /api/documents/{id}` - Delete document
- `POST /api/questions/generate` - Generate questions
- `POST /api/search` - Semantic search
- `GET /api/health` - Health check

---

## [0.1.0] - 2024-XX-XX

### Added
- 🔥 Initial release
- 🔥 Document ingestion pipeline
- 🔥 Question generation with LLM
- 🔥 Vector-based semantic search
- 🔥 Multi-format document support (PDF, DOCX, PPTX, Images)
- 🔥 Background task processing with Celery
- 🔥 RESTful API with FastAPI

---

## Version History

| Version | Date | Description |
|---------|------|-------------|
| 0.1.0 | TBD | Initial release |

---

## Commit Types

| Emoji | Type | Description |
|-------|------|-------------|
| 🔥 | feat | New features |
| 🐛 | bug | Bug fixes |
| ⚡ | perf | Performance improvements |
| 🧹 | chore | Maintenance, cleanup |
| 📚 | docs | Documentation |
| ♻️ | refactor | Code refactoring |
| 🚨 | hotfix | Critical fixes |
| ✅ | test | Tests |
| 🔧 | config | Configuration |
| 🗑️ | remove | Removing code/files |
| 🚀 | deploy | Deployment |
| 💄 | style | Code formatting |

---

[Unreleased]: https://github.com/gatewallah/ai/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/gatewallah/ai/releases/tag/v0.1.0
