# Contributing to Jira MCP Server

Thank you for your interest in contributing! 🎉

## Development Setup

1. **Fork and clone:**

```bash
git clone https://github.com/your-username/jira-mcp-server.git
cd jira-mcp-server
```

2. **Install dependencies:**

```bash
uv sync
```

3. **Set up environment:**

```bash
cp .env.example .env
# Edit .env with your Jira credentials
```

4. **Run tests:**

```bash
uv run pytest
```

## Making Changes

### Before You Start

- Check existing issues and PRs to avoid duplicates
- For major changes, open an issue first to discuss
- Follow the existing code style and patterns

### Code Style

- Use `black` for formatting: `uv run black .`
- Use `ruff` for linting: `uv run ruff check .`
- Add type hints to all functions
- Write docstrings for all public functions

### Adding a New Tool

1. **Define the tool** in `src/server_mcp.py`:

```python
@mcp.tool()
async def your_tool(param: str) -> Dict[str, Any]:
    """
    Brief description.

    Args:
        param: Description

    Returns:
        Dict: Return structure description
    """
    try:
        data = await jira_client.get(f"endpoint/{param}")
        return {"status": "success", "data": data}
    except Exception as e:
        logger.error(f"Error: {e}")
        return {"error": str(e)}
```

2. **Add helper functions** if needed in `src/helpers/utils.py`

3. **Write tests** in `tests/test_*.py`

4. **Update documentation** in README.md

### Testing

- Write tests for all new functionality
- Ensure all tests pass: `uv run pytest`
- Check test coverage: `uv run pytest --cov=src`
- Mock external API calls (don't hit live Jira)

### Commit Messages

Follow conventional commits:

- `feat: Add new search_users tool`
- `fix: Handle missing assignee field`
- `docs: Update README with examples`
- `test: Add tests for JQL builder`
- `refactor: Extract common parsing logic`

## Submitting Changes

1. **Create a feature branch:**

```bash
git checkout -b feature/your-feature-name
```

2. **Make your changes and commit:**

```bash
git add .
git commit -m "feat: Add awesome feature"
```

3. **Run tests and linting:**

```bash
uv run pytest
uv run black .
uv run ruff check .
```

4. **Push to your fork:**

```bash
git push origin feature/your-feature-name
```

5. **Open a Pull Request:**

- Describe what your changes do
- Reference any related issues
- Include screenshots/examples if applicable

## PR Review Process

- Maintainers will review your PR
- Address any feedback or requested changes
- Once approved, your PR will be merged
- Your contribution will be credited in the changelog

## Code of Conduct

- Be respectful and inclusive
- Focus on constructive feedback
- Help others learn and grow
- Follow the project's coding standards

## Questions?

- Open an issue for questions
- Tag issues with `question` label
- Contact: your-email@example.com

## License

By contributing, you agree that your contributions will be licensed under the Apache License 2.0.

Thank you for contributing! 🚀
