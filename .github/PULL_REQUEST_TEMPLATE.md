## Description

<!-- Provide a brief description of the changes in this PR -->

## Type of Change

<!-- Mark the relevant option with an "x" -->

- [ ] Bug fix (non-breaking change which fixes an issue)
- [ ] New feature (non-breaking change which adds functionality)
- [ ] Breaking change (fix or feature that would cause existing functionality to not work as expected)
- [ ] Refactoring (no functional changes)
- [ ] Documentation update
- [ ] Performance improvement
- [ ] Code cleanup
- [ ] Dependency update

## Related Issues

<!-- Link related issues here -->

Closes #
Fixes #
Related to #

## Changes Made

<!-- Provide a detailed list of changes -->

-
-
-

## Testing

<!-- Describe the tests you ran and how to reproduce them -->

### Test Configuration

- **Python version**:
- **Database**: MongoDB
- **Environment**: Docker / Local

### Test Steps

1.
2.
3.

## Screenshots (if applicable)

<!-- Add screenshots here -->

## Checklist

<!-- Mark completed items with an "x" -->

### Code Quality

- [ ] My code follows the project's code style guidelines
- [ ] I have performed a self-review of my code
- [ ] I have commented my code, particularly in hard-to-understand areas
- [ ] I have removed any print statements and debugging code
- [ ] My changes generate no new warnings or errors
- [ ] I have run `ruff check` and `ruff format`

### Testing

- [ ] I have added tests that prove my fix is effective or that my feature works
- [ ] New and existing unit tests pass locally (`pytest`)
- [ ] I have tested the changes manually
- [ ] I have tested with Docker environment

### Documentation

- [ ] I have made corresponding changes to the documentation
- [ ] I have updated the README.md (if needed)
- [ ] I have added/updated docstrings
- [ ] I have updated the API documentation (if applicable)

### Database & Migrations

- [ ] I have tested database operations
- [ ] I have considered impact on existing data
- [ ] N/A - No database changes

### Security

- [ ] I have reviewed the code for security vulnerabilities
- [ ] I have not exposed any sensitive information (API keys, passwords, etc.)
- [ ] I have validated and sanitized user inputs
- [ ] I have followed secure coding practices

### AI/ML Specific

- [ ] I have tested with different document types
- [ ] I have verified LLM responses are handled correctly
- [ ] I have considered rate limiting and API costs
- [ ] N/A - No AI/ML changes

### Performance

- [ ] I have considered the performance impact of my changes
- [ ] I have optimized database queries (if applicable)
- [ ] I have tested with large documents
- [ ] N/A - No performance concerns

## Deployment Notes

<!-- Any special deployment considerations? -->

- [ ] Requires environment variable updates
- [ ] Requires dependency installation (`uv sync`)
- [ ] Requires Docker rebuild
- [ ] Requires Celery worker restart
- [ ] No special deployment steps needed

## Breaking Changes

<!-- If this PR introduces breaking changes, describe them here and the migration path -->

## Additional Notes

<!-- Any additional information that reviewers should know -->

## Reviewer Checklist

<!-- For reviewers only -->

- [ ] Code follows project conventions
- [ ] Tests are adequate and passing
- [ ] Documentation is updated
- [ ] No security concerns
- [ ] Performance is acceptable
- [ ] Ready to merge
