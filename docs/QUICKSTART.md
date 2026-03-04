# Quick Start Guide

Get started with Jira MCP Server in 5 minutes! 🚀

## Prerequisites

- Python 3.10+
- Jira account (Cloud or Server)
- Claude Desktop app (for AI integration)

## Step 1: Installation

```bash
cd jira-mcp-server
uv sync
```

Or without uv:

```bash
python -m venv venv
source venv/bin/activate
pip install -e .
```

## Step 2: Get Jira API Token

1. Go to: https://id.atlassian.com/manage-profile/security/api-tokens
2. Click "Create API token"
3. Give it a name (e.g., "MCP Server")
4. Copy the token (you won't see it again!)

## Step 3: Configure Environment

### Option A: Environment Variables (Quick Test)

```bash
export JIRA_URL="https://your-company.atlassian.net"
export JIRA_EMAIL="your-email@example.com"
export JIRA_TOKEN="your-api-token-here"

# Test it works
uv run python main.py
```

### Option B: Claude Desktop Config (Recommended)

**macOS:**
```bash
code ~/Library/Application\ Support/Claude/claude_desktop_config.json
```

**Windows:**
```bash
code %APPDATA%/Claude/claude_desktop_config.json
```

Add this configuration:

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
        "JIRA_URL": "https://your-company.atlassian.net",
        "JIRA_EMAIL": "your-email@example.com",
        "JIRA_TOKEN": "your-api-token-here"
      }
    }
  }
}
```

**Important:** Replace `/absolute/path/to/jira-mcp-server` with the actual path!

## Step 4: Restart Claude Desktop

1. Quit Claude Desktop completely
2. Reopen Claude Desktop
3. Look for 🔌 icon in bottom-right corner
4. Click it to see "jira" server connected

## Step 5: Test It!

Ask Claude:

```
Show me my open Jira issues
```

Or:

```
Get details for KFLUXINFRA-2992
```

## Example Commands

### View Issues

- "Show me my Jira issues"
- "Get details for PROJECT-123"
- "Search for all bugs in project ABC"
- "Show me issues assigned to me with status 'In Progress'"

### Create & Update

- "Create a new bug in project XYZ with summary 'Login broken'"
- "Add a comment to TASK-456 saying 'Fixed in PR #123'"
- "Update STORY-789 to set priority to High"

### Workflow

- "What transitions are available for PROJ-123?"
- "Move TASK-456 to Done status"
- "Transition BUG-789 to In Progress with comment 'Working on it'"

### Sprints & Epics

- "Show me all issues in Sprint 42"
- "Get all issues in epic EPIC-123"

## Troubleshooting

### "Missing required environment variables"

Check your config has all three:
- JIRA_URL
- JIRA_EMAIL
- JIRA_TOKEN

### "401 Unauthorized"

- Verify your API token is correct
- Check email matches your Jira account
- Ensure JIRA_URL has `https://` and no trailing slash

### Claude Desktop doesn't show the server

- Check the config file path is correct
- Verify JSON syntax (use a JSON validator)
- Look at Claude Desktop logs:
  - macOS: `~/Library/Logs/Claude/`
  - Windows: `%APPDATA%/Claude/logs/`

### "Cannot find module 'src.server_mcp'"

Run `uv sync` to install dependencies.

## Next Steps

- Read [README.md](../README.md) for full tool list
- Check [CLAUDE.md](../CLAUDE.md) for development guide
- See Jira API docs: https://developer.atlassian.com/cloud/jira/platform/rest/v3/

## Security Tips

- Never commit your API token to git
- Use environment variables or secure vaults
- Rotate tokens regularly
- Limit token permissions if possible

## Getting Help

- Check logs: Look for error messages in terminal or Claude Desktop logs
- Validate config: Ensure JSON is valid and paths are absolute
- Test connection: Run `uv run python main.py` directly to see errors

Happy Jira automation! 🎉
