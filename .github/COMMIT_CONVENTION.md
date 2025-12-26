# Commit Message Convention

This project uses [Gitmoji](https://gitmoji.dev/) for clear, consistent, and visually identifiable commit history.

## Quick Reference

| Emoji | Type | Description |
|-------|------|-------------|
| 🔥 | `feat` | New features |
| 🐛 | `bug` | Bug fixes |
| ⚡ | `perf` | Performance improvements |
| 🧹 | `chore` | Maintenance, cleanup |
| 📚 | `docs` | Documentation |
| ♻️ | `refactor` | Code refactoring |
| 🚨 | `hotfix` | Critical fixes |
| ✅ | `test` | Tests |
| 🔧 | `config` | Configuration |
| 🗑️ | `remove` | Removing code/files |
| 🚀 | `deploy` | Deployment |
| 💄 | `style` | Code formatting |
| 🔒 | `security` | Security fixes |
| ⬆️ | `upgrade` | Upgrade dependencies |
| 🐳 | `docker` | Docker changes |
| 🤖 | `ai` | AI/ML related changes |
| 🗃️ | `database` | Database changes |
| 🏗️ | `arch` | Architectural changes |

## Format

```
<emoji> <type>: <description>

[optional body]

[optional footer]
```

## Examples

### 🔥 feat - New Features

```bash
🔥 feat: Add PDF document processing
🔥 feat: Implement question generation API
🔥 feat: Add support for Gemini LLM provider
```

### 🐛 bug - Bug Fixes

```bash
🐛 bug: Fix incorrect chunk splitting
🐛 bug: Resolve memory leak in document processor
🐛 bug: Fix embedding dimension mismatch
```

### ⚡ perf - Performance Improvements

```bash
⚡ perf: Optimize vector search queries
⚡ perf: Add batch processing for embeddings
⚡ perf: Reduce API response time by 40%
```

### 🧹 chore - Maintenance

```bash
🧹 chore: Update dependencies to latest versions
🧹 chore: Clean up unused imports
🧹 chore: Configure ruff linter rules
```

### 📚 docs - Documentation

```bash
📚 docs: Update API documentation
📚 docs: Add docstrings to processors
📚 docs: Update README with setup instructions
```

### ♻️ refactor - Code Refactoring

```bash
♻️ refactor: Extract LLM logic into service layer
♻️ refactor: Convert sync functions to async
♻️ refactor: Reorganize module structure
```

### 🚨 hotfix - Critical Fixes

```bash
🚨 hotfix: Fix production database connection
🚨 hotfix: Patch security vulnerability in auth
🚨 hotfix: Restore accidentally deleted embeddings
```

### ✅ test - Tests

```bash
✅ test: Add unit tests for document processor
✅ test: Update integration tests for new API
✅ test: Improve test coverage for LLM service
```

### 🔧 config - Configuration

```bash
🔧 config: Update ChromaDB settings
🔧 config: Add new environment variables
🔧 config: Configure Celery task routing
```

### 🐳 docker - Docker Changes

```bash
🐳 docker: Update Dockerfile for production
🐳 docker: Add health checks to compose
🐳 docker: Optimize image size
```

### 🤖 ai - AI/ML Changes

```bash
🤖 ai: Switch to text-embedding-3-large
🤖 ai: Improve question generation prompts
🤖 ai: Add support for Claude API
```

### 🗃️ database - Database Changes

```bash
🗃️ database: Add index for document queries
🗃️ database: Update MongoDB schema
🗃️ database: Add migration for new fields
```

## Guidelines

### DO ✅

- Keep the first line under 50 characters
- Use imperative mood ("Add" not "Added" or "Adds")
- Reference issue numbers: `🐛 bug: Fix login error (#123)`
- Be specific about what changed
- Add body for complex changes

### DON'T ❌

- End the subject line with a period
- Use vague descriptions like "Fix bug" or "Update code"
- Mix multiple types in one commit
- Write overly long commit messages

## Breaking Changes

For breaking changes, add `BREAKING:` after the type:

```bash
🔥 feat: BREAKING: Change API response format

This changes the response structure for all endpoints.
All clients will need to update their parsing logic.

Migration guide: docs/migration/v2.md
```

## Multi-line Commits

For complex changes, add a body:

```bash
🔥 feat: Add rate limiting to API endpoints

Implement rate limiting using slowapi to prevent abuse.

Changes:
- 100 requests per minute for authenticated users
- 20 requests per minute for anonymous users
- Custom error messages for rate limit exceeded

Closes #456
Related: #123, #789
```

## Setup Git Template

Configure git to use the commit template:

```bash
git config commit.template .gitmessage
```

## VS Code Integration

Install the [Gitmoji](https://marketplace.visualstudio.com/items?itemName=seatonjiang.gitmoji-vscode) extension for easy emoji insertion.

## Emoji Keyboard Shortcuts

### Windows
- `Win + .` to open emoji picker

### macOS
- `Cmd + Ctrl + Space` to open emoji picker
