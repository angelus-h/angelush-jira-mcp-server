# Jira MCP Server

Model Context Protocol (MCP) server for Jira integration - AI-powered Jira automation and analysis.

## Features

🎯 **14 Specialized Tools** for Jira operations:

### Issue Management
- `get_issue` - Get detailed issue information
- `create_issue` - Create new issues
- `update_issue` - Update existing issues
- `search_issues` - Search using JQL (Jira Query Language)

### Comments & Communication
- `get_issue_comments` - Get all comments on an issue
- `add_comment` - Add comments to issues

### Workflow
- `get_issue_transitions` - Get available transitions
- `transition_issue` - Move issues through workflow

### Quick Queries
- `get_my_issues` - Get your assigned issues
- `get_sprint_issues` - Get issues in a sprint
- `get_epic_issues` - Get issues in an epic

### Project Info
- `get_project_info` - Get project details

## Installation

### Prerequisites

- Python 3.10+
- [uv](https://docs.astral.sh/uv/) (recommended) or pip
- Jira account with API access

### Setup

1. **Clone and install:**

```bash
cd jira-mcp-server
uv sync
```

Or with pip:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -e .
```

2. **Get Jira API credentials:**

- Go to: https://id.atlassian.com/manage-profile/security/api-tokens
- Create an API token
- Save your email and token

3. **Set environment variables:**

```bash
export JIRA_URL="https://your-domain.atlassian.net"
export JIRA_EMAIL="your-email@example.com"
export JIRA_TOKEN="your-api-token"
```

## Usage

### Claude Desktop Integration

Add to your Claude Desktop config:

**macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`
**Windows:** `%APPDATA%/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "jira": {
      "command": "uv",
      "args": [
        "--directory",
        "/absolute/path/to/jira-mcp-server",
        "run",
        "python",
        "main.py"
      ],
      "env": {
        "JIRA_URL": "https://your-domain.atlassian.net",
        "JIRA_EMAIL": "your-email@example.com",
        "JIRA_TOKEN": "your-api-token"
      }
    }
  }
}
```

### Running Locally

```bash
# With uv
uv run python main.py

# With activated venv
python main.py
```

## Example Queries

Once connected to Claude Desktop, you can ask:

- "Show me my open Jira issues"
- "Get details for KFLUXINFRA-2992"
- "Search for all high priority bugs in project ABC"
- "Add a comment to PROJ-123 saying 'Fixed in PR #456'"
- "What are the available transitions for TASK-789?"
- "Create a new bug in project XYZ with summary 'Login page error'"
- "Show me all issues in sprint 'Sprint 42'"

## Project Structure

```
jira-mcp-server/
├── main.py                 # Entry point
├── src/
│   ├── server_mcp.py      # MCP server with all tools
│   └── helpers/
│       ├── constants.py   # Configuration constants
│       ├── jira_client.py # Async Jira API client
│       └── utils.py       # Utility functions
├── docs/                  # Documentation
├── tests/                 # Test files
├── pyproject.toml         # Project configuration
└── README.md              # This file
```

## Development

### Run tests

```bash
uv run pytest
```

### Format code

```bash
uv run black .
uv run ruff check .
```

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `JIRA_URL` | Yes | Jira instance URL (e.g., https://your-domain.atlassian.net) |
| `JIRA_EMAIL` | Yes | Your Jira account email |
| `JIRA_TOKEN` | Yes | Jira API token |

## Security Notes

- Never commit API tokens to version control
- Use environment variables or secure secret management
- API tokens have the same permissions as your user account
- Rotate tokens regularly

## Troubleshooting

### "Missing required environment variables"

Ensure `JIRA_URL`, `JIRA_EMAIL`, and `JIRA_TOKEN` are set.

### "401 Unauthorized"

- Check your API token is valid
- Verify email matches the token's account
- Ensure URL includes `https://` and no trailing slash

### "Failed to import MCP server"

Run `uv sync` to install dependencies.

## Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

Apache License 2.0

## Author

Miklos Greczi (mgreczi@redhat.com)

## Related Projects

- [LUMINO MCP Server](../lumino-mcp-server/) - Kubernetes/OpenShift/Tekton observability
- [MCP Specification](https://modelcontextprotocol.io/)

## Support

For issues or questions:
- Open an issue on GitHub
- Contact: mgreczi@redhat.com
