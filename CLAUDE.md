# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Jira MCP Server is a Model Context Protocol (MCP) server providing 14 specialized tools for Jira integration. It enables AI assistants to interact with Jira issues, comments, workflows, and projects through natural language.

**Repository structure:**
- `main.py` - Entry point with environment validation
- `src/server_mcp.py` - Core MCP server with all 14 tools
- `src/helpers/` - Shared logic modules (4 files)
  - `jira_client.py` - Async HTTP client for Jira API
  - `utils.py` - Utility functions (parsing, JQL building)
  - `constants.py` - Configuration and constants
- `tests/` - Test files

## Development Commands

### Running the Server

```bash
# Local mode (stdio transport) - for Claude Desktop
cd jira-mcp-server
uv run python main.py

# Alternative: with activated venv
python main.py
```

### Dependency Management

```bash
# Install dependencies (recommended - uses uv)
cd jira-mcp-server
uv sync

# Alternative: pip-based installation
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -e .
```

### Testing

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=src

# Run specific test file
uv run pytest tests/test_utils.py
```

### Code Quality

```bash
# Format code
uv run black .

# Check linting
uv run ruff check .
```

## Architecture

### High-Level Design

```
main.py
  └─> Validates environment variables (JIRA_URL, JIRA_EMAIL, JIRA_TOKEN)
  └─> Imports src/server_mcp.py
  └─> Runs with stdio transport

src/server_mcp.py (~14 @mcp.tool() functions)
  ├─> Initializes FastMCP server
  ├─> Imports helpers for shared logic
  └─> Defines all MCP tools as async functions

src/helpers/
  ├─> jira_client.py - JiraClient class for async API calls
  ├─> utils.py - Parsing, JQL building, text extraction
  └─> constants.py - Field lists, JQL templates, defaults
```

### Key Components

- **JiraClient**: Async HTTP client using aiohttp with BasicAuth
- **FastMCP**: MCP framework for defining tools
- **Tools**: All async functions with proper error handling

## Tool Development Workflow

### Adding a New Tool

1. **Define the tool in `src/server_mcp.py`:**

```python
@mcp.tool()
async def your_new_tool(
    required_param: str,
    optional_param: Optional[str] = None
) -> Dict[str, Any]:
    """
    Brief description of what the tool does.

    Args:
        required_param: Description of this parameter.
        optional_param: Description with default behavior.

    Returns:
        Dict: Keys: field1, field2, field3. Description of structure.
    """
    try:
        # Use jira_client for API calls
        data = await jira_client.get(f"endpoint/{required_param}")

        # Process and return data
        return {
            "status": "success",
            "data": data,
        }
    except Exception as e:
        logger.error(f"Error in your_new_tool: {str(e)}")
        return {"error": str(e), "param": required_param}
```

2. **Add helper functions if needed** in `src/helpers/utils.py`

3. **Write tests** in `tests/test_*.py`

### Critical Rules

1. **Read-Only by Default:** Most tools should be read-only. Write operations (create, update, delete) should be clearly marked.
2. **Error Handling:** Always catch exceptions and return structured error data.
3. **Type Hints:** Fully typed arguments and return values.
4. **Async/Await:** Use async for all API calls via `jira_client`.
5. **Logging:** Include `logger.info` and `logger.error` statements.
6. **Docstrings:** Clear Args and Returns documentation.

## Jira API Patterns

### Using JiraClient

```python
from helpers.jira_client import jira_client

# GET request
data = await jira_client.get("issue/PROJ-123")

# GET with params
data = await jira_client.get("search", params={"jql": "project = PROJ"})

# POST request
result = await jira_client.post("issue", json_data=payload)

# PUT request
await jira_client.put("issue/PROJ-123", json_data=update_payload)
```

### ADF (Atlassian Document Format)

Jira Cloud uses ADF for rich text. Use this format for descriptions and comments:

```python
adf_content = {
    "type": "doc",
    "version": 1,
    "content": [{
        "type": "paragraph",
        "content": [{
            "type": "text",
            "text": "Your text here"
        }]
    }]
}
```

### JQL (Jira Query Language)

Use `build_jql()` from utils or write manually:

```python
from helpers.utils import build_jql

# Using helper
filters = {"project": "PROJ", "status": "Open"}
jql = build_jql(filters)

# Manual
jql = 'project = "KFLUXINFRA" AND status = "Open" ORDER BY updated DESC'
```

## Environment Variables

| Variable | Purpose | Example |
|----------|---------|---------|
| `JIRA_URL` | Jira instance URL | `https://your-domain.atlassian.net` |
| `JIRA_EMAIL` | User email for auth | `user@example.com` |
| `JIRA_TOKEN` | API token | `your-api-token-here` |

## Testing Strategy

- Place tests in `tests/` directory
- Name test files `test_*.py`
- Use pytest fixtures for common setup
- Mock `jira_client` calls for unit tests (don't call live API)
- Test return schema matches tool documentation

## Common Pitfalls to Avoid

1. **Don't forget async/await** - All Jira API calls must be async
2. **Don't skip error handling** - Always return structured errors
3. **Don't hardcode URLs** - Use `jira_client.base_url`
4. **Don't forget ADF format** - Use proper format for comments/descriptions
5. **Don't expose sensitive data** - Never log tokens or credentials
6. **Don't validate JQL too strictly** - Let Jira API handle validation

## Available Tools (14 total)

### Issue Operations
- `get_issue` - Get issue details
- `create_issue` - Create new issue
- `update_issue` - Update existing issue
- `search_issues` - Search with JQL

### Comments
- `get_issue_comments` - Get all comments
- `add_comment` - Add comment

### Workflow
- `get_issue_transitions` - Get available transitions
- `transition_issue` - Move through workflow

### Quick Queries
- `get_my_issues` - Current user's issues
- `get_sprint_issues` - Issues in sprint
- `get_epic_issues` - Issues in epic

### Project
- `get_project_info` - Project details

## Example Use Cases

1. **Issue Tracking**: "Show me my open issues"
2. **Sprint Planning**: "Get all issues in Sprint 42"
3. **Bug Management**: "Search for critical bugs in project ABC"
4. **Workflow**: "Move PROJ-123 to Done status"
5. **Communication**: "Add comment to TASK-456 with update"

## Documentation References

- **Jira REST API**: https://developer.atlassian.com/cloud/jira/platform/rest/v3/
- **MCP Specification**: https://modelcontextprotocol.io/
- **ADF Format**: https://developer.atlassian.com/cloud/jira/platform/apis/document/structure/
