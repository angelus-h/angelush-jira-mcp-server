# Jira MCP Server

**AI-powered Jira automation and natural language interface for Jira Issue Tracker**

Model Context Protocol (MCP) server that provides 14 specialized tools for Jira integration. Enables AI assistants (e.g., Claude) to manage Jira issues, comments, workflows, and projects using natural language.

[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/downloads/)
[![MCP](https://img.shields.io/badge/MCP-1.1.0%2B-green)](https://modelcontextprotocol.io/)

---

## 📋 Table of Contents

- [What is MCP (Model Context Protocol)?](#what-is-mcp-model-context-protocol)
- [Features](#features)
- [14 MCP Tools](#14-mcp-tools)
- [Installation](#installation)
- [Configuration](#configuration)
 - [Jira Personal Access Token](#red-hat-jira-personal-access-token)
 - [Claude Desktop Setup](#claude-desktop-setup)
- [Usage](#usage)
 - [Példa lekérdezések](#példa-lekérdezések)
 - [Tool dokumentáció](#tool-dokumentáció)
- [Development](#development)
- [Troubleshooting](#troubleshooting)
- [Architecture](#architecture)
- [Example Use Cases](#example-use-cases)

---

## 🤔 What is MCP (Model Context Protocol)?

**MCP (Model Context Protocol)** is an open protocol that enables AI applications to communicate with external systems. Think of it as a **"plugin system for AI"**.

### How does it work?

```
┌─────────────────┐
│ Claude Desktop │ ← You communicate in natural language
└────────┬────────┘
     │ MCP Protocol
     │
┌────────▼────────────────┐
│  Jira MCP Server    │ ← 14 tools for Jira operations
│  (this project)    │
└────────┬────────────────┘
     │ HTTP (Bearer Token)
     │
┌────────▼────────┐
│ Jira REST API │ ← Jira / Jira Data Center
└─────────────────┘
```

**What does this mean in practice?**

Instead of clicking around in your browser, you simply write to Claude:
- *"Show me my open Jira issues"*
- *"Add a comment to KFLUXINFRA-543 saying 'Fixed in PR #123'"*
- *"Create a bug in project ABC with high priority"*

Claude automatically calls the appropriate MCP tool and returns the result.

---

## ✨ Features

### 🔧 14 Specialized Tools
- **Issue Management**: get, create, update, search
- **Comments**: read, add
- **Workflow**: transitions, status changes
- **Quick Queries**: my issues, sprint issues, epic issues
- **Project Info**: project details

### 🚀 Technical Advantages
- ✅ **Async design** - aiohttp-based, fast API calls
- ✅ **Jira compatible** - Bearer token authentication
- ✅ **Type safe** - Full Python type hints
- ✅ **Error handling** - Structured error responses
- ✅ **Well documented** - README, QUICKSTART, CLAUDE.md
- ✅ **Testing ready** - pytest framework
- ✅ **Production ready** - Logging, validation

### 🔐 Security
- Bearer token authentication (Jira Personal Access Token)
- Environment variables for credentials
- Read-only default (write operations explicit)

---

## 🛠️ 14 MCP Tools

### 📊 Issue Management (4 tools)

#### 1. `get_issue(issue_key: str)`
Get detailed information about a Jira issue.

**Example:**
```
"Show me details for KFLUXINFRA-543"
```

**Returns:**
- Summary, Status, Assignee, Reporter
- Description (parsed from Jira format)
- Created/Updated timestamps
- Priority, Labels, Components
- URL in Jira

---

#### 2. `search_issues(jql: str, max_results: int = 50)`
Search based on JQL (Jira Query Language).

**Example:**
```
"Search for all bugs assigned to me with status Open"
→ JQL: assignee = currentUser() AND issuetype = Bug AND status = Open
```

**Returns:**
- Total count
- List of matching issues (key, summary, status, assignee)
- Pagination support

---

#### 3. `create_issue(project_key, summary, issue_type, ...)`
Create a new Jira issue.

**Example:**
```
"Create a bug in project KFLUXINFRA with summary 'Login page broken' and priority High"
```

**Parameters:**
- `project_key` - Project code (e.g., KFLUXINFRA)
- `summary` - Issue title
- `issue_type` - Task, Bug, Story, Epic
- `description` (optional) - Detailed description
- `assignee` (optional) - Assign to whom
- `priority` (optional) - Blocker, Critical, High, Medium, Low
- `labels` (optional) - List of labels

**Returns:**
- Created issue key (e.g., KFLUXINFRA-3045)
- Issue ID
- Direct URL

---

#### 4. `update_issue(issue_key, summary, description, ...)`
Modify an existing issue.

**Example:**
```
"Update TASK-123 to set priority to Critical"
```

**Modifiable fields:**
- Summary
- Description
- Assignee
- Priority
- Labels

---

### 💬 Comments (2 tools)

#### 5. `get_issue_comments(issue_key: str)`
Get all comments on an issue.

**Example:**
```
"Show me all comments on KFLUXINFRA-2992"
```

**Returns:**
- Total comment count
- List of comments:
 - Author name
 - Created/Updated timestamp
 - Comment body text

---

#### 6. `add_comment(issue_key: str, comment_body: str)`
Add a new comment to an issue.

**Example:**
```
"Add comment to KFLUXINFRA-543: 'Fixed in PR #456, deployed to staging'"
```

**Returns:**
- Comment ID
- Created timestamp
- Author
- Status (success/error)

---

### 🔄 Workflow (2 tools)

#### 7. `get_issue_transitions(issue_key: str)`
Get available status transitions for an issue.

**Example:**
```
"What transitions are available for TASK-456?"
```

**Returns:**
```json
{
 "transitions": [
  {"id": "21", "name": "In Progress", "to_status": "In Progress"},
  {"id": "31", "name": "Done", "to_status": "Done"},
  {"id": "41", "name": "Blocked", "to_status": "Blocked"}
 ]
}
```

---

#### 8. `transition_issue(issue_key, transition_id, comment)`
Change an issue's status.

**Example:**
```
"Move TASK-456 to Done status with comment 'Completed and tested'"
```

**Returns:**
- New status
- Transition ID used
- Success confirmation

---

### ⚡ Quick Queries (3 tools)

#### 9. `get_my_issues(status: str = None)`
Get issues assigned to you.

**Example:**
```
"Show my open issues"
→ Calls: get_my_issues(status="Open")
```

**Returns:**
- Total count
- List of your issues (key, summary, status, priority, updated)

---

#### 10. `get_sprint_issues(sprint_id: str)`
Get all issues in a sprint.

**Example:**
```
"Show me all issues in Sprint 42"
```

**Returns:**
- Issues in sprint (ranked order)
- Status distribution

---

#### 11. `get_epic_issues(epic_key: str)`
Get child issues of an Epic.

**Example:**
```
"Show all issues in epic EPIC-123"
```

---

### 📁 Project Info (1 tool)

#### 12. `get_project_info(project_key: str)`
Get project details.

**Example:**
```
"Get info about project KFLUXINFRA"
```

**Returns:**
- Project name, key
- Lead person
- Project type
- Description
- Avatar URL

---

## 📥 Installation

### Prerequisites

- **Python 3.10+**
- **[uv](https://docs.astral.sh/uv/)** (recommended) or pip
- **Jira account** with Personal Access Token

### 1. Clone Repository

```bash
cd ~/repos
git clone https://github.com/angelus-h/jira-mcp-server.git
cd jira-mcp-server
```

### 2. Install Dependencies

**With uv (recommended):**
```bash
uv sync
```

**With pip:**
```bash
python -m venv venv
source venv/bin/activate # Windows: venv\Scripts\activate
pip install -e .
```

---

## ⚙️ Configuration

### Jira Personal Access Token

Jira (Jira Data Center/Server) **Personal Access Token (PAT)** uses **Personal Access Token (PAT)**, not Atlassian Cloud API token!

#### Token Generation Steps:

1. **Log into Jira:**
  ```
  https://your-jira-instance.com
  ```

2. **Open Profile:**
  ```
  Top right corner → Profile → Personal Access Tokens
  ```

3. **Create Token:**
  - Click: **"Create token"**
  - Token name: `Jira MCP Server`
  - Expiry: `90 days` (or longer)
  - Click: **"Create"**

4. **Save Token:**
  ```bash
  # IMPORTANT: You'll only see it once, copy immediately!
  export JIRA_API_TOKEN="your-token-here"
  ```

#### Setting Environment Variables:

**Temporary (current shell):**
```bash
export JIRA_BASE_URL="https://your-jira-instance.com"
export JIRA_API_TOKEN="your-token-here"
export JIRA_EMAIL="your-email@your-company.com" # Optional, but recommended
```

**Permanent (~/.bashrc or ~/.zshrc):**
```bash
echo 'export JIRA_BASE_URL="https://your-jira-instance.com"' >> ~/.bashrc
echo 'export JIRA_API_TOKEN="your-token-here"' >> ~/.bashrc
echo 'export JIRA_EMAIL="your-email@your-company.com"' >> ~/.bashrc
source ~/.bashrc
```

**Or .env file (project root):**
```bash
cp .env.example .env
# Edit .env with your credentials
```

---

### Claude Desktop Setup

#### macOS Configuration

File: `~/Library/Application Support/Claude/claude_desktop_config.json`

```json
{
 "mcpServers": {
  "jira": {
   "command": "uv",
   "args": [
    "--directory",
    "/Users/your-username/repos/jira-mcp-server",
    "run",
    "python",
    "main.py"
   ],
   "env": {
    "JIRA_BASE_URL": "https://your-jira-instance.com",
    "JIRA_API_TOKEN": "your-personal-access-token-here",
    "JIRA_EMAIL": "your-email@your-company.com"
   }
  }
 }
}
```

#### Linux Configuration

File: `~/.config/Claude/claude_desktop_config.json`

```json
{
 "mcpServers": {
  "jira": {
   "command": "uv",
   "args": [
    "--directory",
    "/home/your-username/repos/jira-mcp-server",
    "run",
    "python",
    "main.py"
   ],
   "env": {
    "JIRA_BASE_URL": "https://your-jira-instance.com",
    "JIRA_API_TOKEN": "your-personal-access-token-here",
    "JIRA_EMAIL": "your-email@your-company.com"
   }
  }
 }
}
```

#### Windows Configuration

File: `%APPDATA%/Claude/claude_desktop_config.json`

**IMPORTANT:**
- Replace `/home/your-username/repos/jira-mcp-server` with the **actual absolute path**!
- **Never commit** the token to git!

---

## 🚀 Usage

### Claude Desktop-ban

1. **Launch Claude Desktop**

2. **Check Connection:**
  - Look for the 🔌 icon in the bottom right corner
  - Click rá → Látnod kell: **"jira"** server connected

3. **Start Chatting:**

#### Példa lekérdezések:

**Issue Information:**
```
Show me details for KFLUXINFRA-543
```

```
Get info about KFLUXINFRA-2992
```

**Search:**
```
Search for all bugs in project KFLUXINFRA with status Open
```

```
Find all issues assigned to me that were updated in the last week
```

**My Issues:**
```
Show my open Jira issues
```

```
What issues do I have in status "In Progress"?
```

**Comments:**
```
Show me all comments on KFLUXINFRA-543
```

```
Add a comment to KFLUXINFRA-2992 saying "Work completed, ready for review"
```

**Issue Creation:**
```
Create a bug in project KFLUXINFRA with summary "Login page returns 500 error" and priority High
```

**Workflow:**
```
What transitions are available for TASK-456?
```

```
Move KFLUXINFRA-543 to Done status
```

**Sprint & Epic:**
```
Show me all issues in Sprint 308
```

```
Get all issues in epic KFLUXINFRA-2756
```

**Project Info:**
```
Get information about project KFLUXINFRA
```

---

### Direct Python Usage (development/testing)

If you want to call directly from Python (without MCP):

```python
import asyncio
from src.server_mcp import get_issue, search_issues, add_comment

async def main():
  # Get issue
  issue = await get_issue("KFLUXINFRA-543")
  print(f"Summary: {issue['summary']}")
  print(f"Status: {issue['status']}")

  # Search issues
  results = await search_issues(
    jql="project = KFLUXINFRA AND status = Open",
    max_results=10
  )
  print(f"Found {results['total']} issues")

  # Add comment
  comment = await add_comment(
    issue_key="KFLUXINFRA-543",
    comment_body="Testing Jira MCP Server!"
  )
  print(f"Comment added: {comment['comment_id']}")

asyncio.run(main())
```

**Running test script:**
```bash
cd ~/repos/jira-mcp-server
source ~/.bashrc # Load env vars
uv run python test_server_direct.py
```

---

## 🧪 Development

### Project Structure

```
jira-mcp-server/
├── main.py         # Entry point, env validation
├── src/
│  ├── server_mcp.py   # 14 MCP tool definitions
│  └── helpers/
│    ├── jira_client.py # Async HTTP client (aiohttp + Bearer token)
│    ├── utils.py    # Utility functions (parsing, JQL, datetime)
│    └── constants.py  # Configuration constants
├── tests/
│  ├── test_utils.py   # Unit tests
│  └── test_tools.py   # Tool integration tests
├── docs/
│  ├── QUICKSTART.md   # Quick start guide
│  └── claude_desktop_config.example.json
├── pyproject.toml     # Project config & dependencies
├── README.md       # This file
├── CLAUDE.md       # AI development guide
└── CONTRIBUTING.md    # Contribution guide
```

### Running Tests

```bash
# All tests
uv run pytest

# With coverage
uv run pytest --cov=src

# Specific test file
uv run pytest tests/test_utils.py

# Verbose output
uv run pytest -v
```

### Code Quality

```bash
# Format code
uv run black .

# Lint
uv run ruff check .

# Type check (if mypy installed)
uv run mypy src/
```

### Adding a New Tool

1. **Define the tool in `src/server_mcp.py`:**

```python
@mcp.tool()
async def your_new_tool(param: str) -> Dict[str, Any]:
  """
  Tool description.

  Args:
    param: Parameter description

  Returns:
    Dict: Response structure
  """
  try:
    data = await jira_client.get(f"endpoint/{param}")
    return {"status": "success", "data": data}
  except Exception as e:
    logger.error(f"Error: {e}")
    return {"error": str(e)}
```

2. **Add helper functions in `src/helpers/utils.py`** (if needed)

3. **Write tests in `tests/test_tools.py`**

4. **Update the README** (this file)

---

## 🔧 Troubleshooting

### "Missing environment variables"

**Problem:**
```
ValueError: Missing Jira credentials in environment variables
```

**Solution:**
```bash
# Check if they're set:
echo $JIRA_BASE_URL
echo $JIRA_API_TOKEN

# If empty, set them:
export JIRA_BASE_URL="https://your-jira-instance.com"
export JIRA_API_TOKEN="your-token"

# Vagy source ~/.bashrc ha ott van
source ~/.bashrc
```

---

### "401 Unauthorized"

**Problem:**
```
Error: 401, message='Unauthorized'
```

**Lehetséges okok:**

1. **Token expired:**
  - Generate new Personal Access Token
  - Jira tokens: default 90 days

2. **Wrong token format:**
  - Jira: Personal Access Token (PAT)
  - **NOT** Atlassian Cloud API token!

3. **Token not set correctly:**
  ```bash
  # Check:
  curl -H "Authorization: Bearer $JIRA_API_TOKEN" \
    "$JIRA_BASE_URL/rest/api/2/myself"

  # If 401, bad token
  # If 200, good token, but code isn't using it correctly
  ```

**Solution:**
- Generate new token (see above)
- Update token in environment

---

### "Claude Desktop doesn't see the server"

**Problem:**
The 🔌 icon doesn't show the "jira" server.

**Ellenőrzés:**

1. **Config file location correct?**
  - macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
  - Linux: `~/.config/Claude/claude_desktop_config.json`

2. **JSON valid?**
  ```bash
  cat ~/Library/Application\ Support/Claude/claude_desktop_config.json | jq .
  ```

3. **Path absolute and correct?**
  ```bash
  # Correct:
  "/path/to/jira-mcp-server"

  # Incorrect:
  "~/repos/jira-mcp-server" # ~ not expanded!
  "./jira-mcp-server" # relative path!
  ```

4. **Restart Claude Desktop** completely (Quit + relaunch)

5. **Check the logs:**
  ```bash
  # macOS
  tail -f ~/Library/Logs/Claude/mcp*.log

  # Linux
  tail -f ~/.local/share/Claude/logs/mcp*.log
  ```

---

### "Cannot import module 'src.server_mcp'"

**Problem:**
```
ModuleNotFoundError: No module named 'src'
```

**Solution:**
```bash
cd ~/repos/jira-mcp-server
uv sync # Installs dependencies
```

---

### "Token works in curl but not in MCP server"

**Problem:**
Curl-lel működik, de az MCP server 401-et ad.

**Debug:**

1. **API version difference:**
  ```bash
  # Check which API version works:
  curl -H "Authorization: Bearer $TOKEN" \
    "$JIRA_BASE_URL/rest/api/2/myself" # v2

  curl -H "Authorization: Bearer $TOKEN" \
    "$JIRA_BASE_URL/rest/api/3/myself" # v3
  ```

  Jira MCP Server uses **API v2** (for Jira compatibility).

2. **Environment var naming:**
  ```python
  # The code looks for these (in order):
  JIRA_URL or JIRA_BASE_URL
  JIRA_TOKEN or JIRA_API_TOKEN
  ```

  Make sure you've set one of each pair!

---

## 🏗️ Architecture

### High-Level Design

```
┌─────────────────────────────────────────┐
│      main.py            │
│ • Validates JIRA_URL/JIRA_TOKEN    │
│ • Imports server_mcp.py        │
│ • Runs mcp.run() (stdio transport)  │
└──────────────┬──────────────────────────┘
        │
        ▼
┌─────────────────────────────────────────┐
│    src/server_mcp.py         │
│ • 14 @mcp.tool() async functions   │
│ • Error handling per tool       │
│ • Uses jira_client for API calls   │
└──────────────┬──────────────────────────┘
        │
        ▼
┌─────────────────────────────────────────┐
│   src/helpers/jira_client.py     │
│ • JiraClient class           │
│ • async get/post/put/delete methods  │
│ • Bearer token authentication     │
│ • API v2 for Jira       │
└──────────────┬──────────────────────────┘
        │
        ▼
┌─────────────────────────────────────────┐
│    Jira REST API v2         │
│ • Jira (Data Center/Server)  │
│ • https://your-jira-instance.com      │
└─────────────────────────────────────────┘
```

### Authentication Flow

```
1. User configures Personal Access Token in Claude Desktop config

2. Claude Desktop launches MCP server with env vars:
  - JIRA_BASE_URL
  - JIRA_API_TOKEN

3. JiraClient.__init__() reads env vars

4. When tool is called:
  jira_client._get_headers() → {"Authorization": "Bearer {token}"}

5. aiohttp session sends request with Bearer header

6. Jira validates token and returns response
```

### Tool Execution Flow

```
User: "Show me KFLUXINFRA-543"
  │
  ▼
Claude interprets → Calls get_issue("KFLUXINFRA-543")
  │
  ▼
@mcp.tool() decorator intercepts
  │
  ▼
get_issue() async function executes
  │
  ▼
jira_client.get("issue/KFLUXINFRA-543")
  │
  ▼
aiohttp GET request with Bearer token
  │
  ▼
Jira REST API responds (JSON)
  │
  ▼
Parse response, format nicely
  │
  ▼
Return Dict[str, Any] to Claude
  │
  ▼
Claude formats and shows to user
```

---

## 💡 Example Use Cases

### 1. Daily Standup Preparation

**Scenario:** Morning preparation for standup, you want to see what happened yesterday.

**Claude query:**
```
Show me my Jira issues that were updated in the last 24 hours
```

**What it does:**
- `search_issues()` with JQL: `assignee = currentUser() AND updated >= -1d`
- Returns all relevant issues
- Status breakdown, summary

---

### 2. Sprint Planning

**Scenario:** Sprint planning meeting, you want to see what's in the backlog.

**Claude query:**
```
Search for all unassigned bugs in project KFLUXINFRA with priority High or Critical
```

**What it does:**
- JQL: `project = KFLUXINFRA AND assignee is EMPTY AND issuetype = Bug AND priority IN (High, Critical)`
- List of bugs for prioritization

---

### 3. Code Review Follow-up

**Scenario:** PR merged, need to update the related Jira issue.

**Claude query:**
```
Add comment to KFLUXINFRA-2992: "PR #456 merged to main, deployed to staging. Ready for testing."
Then move it to "Ready for QA" status.
```

**What it does:**
1. `add_comment()` - Add comment
2. `get_issue_transitions()` - Get available transitions
3. `transition_issue()` - Change status

---

### 4. Bug Reporting

**Scenario:** Bug in production, need to quickly open a ticket.

**Claude query:**
```
Create a critical bug in project KFLUXINFRA:
Summary: "API returns 500 error on /users endpoint"
Description: "When calling GET /api/v1/users with invalid token, server returns 500 instead of 401. Stack trace in logs."
Assign to me.
```

**What it does:**
- `create_issue()` creates new issue
- Returns issue URL
- Can continue working immediately

---

### 5. Epic Progress Tracking

**Scenario:** You're an epic owner, want to see progress.

**Claude query:**
```
Show me all issues in epic KFLUXINFRA-2756 and tell me how many are done vs in progress
```

**What it does:**
1. `get_epic_issues()` - Fetch child issues
2. Status aggregation
3. Progress report

---

### 6. Automated Reporting

**Scenario:** Creating weekly report for the team.

**Claude query:**
```
Search for all issues in project KFLUXINFRA that were closed in the last week, group by assignee
```

**What it does:**
- JQL: `project = KFLUXINFRA AND status = Closed AND resolved >= -1w`
- Group by assignee
- Summary table

---

## 📚 Additional Documentation

- **[QUICKSTART.md](docs/QUICKSTART.md)** - 5-minute quick setup
- **[CLAUDE.md](CLAUDE.md)** - AI development guide
- **[CONTRIBUTING.md](CONTRIBUTING.md)** - Contribution guide
- **[Jira REST API Docs](https://docs.atlassian.com/software/jira/docs/api/REST/latest/)** - Official Jira API
- **[MCP Specification](https://modelcontextprotocol.io/)** - MCP protocol docs

---

## 🤝 Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

---

## 📄 License

Apache License 2.0 - see [LICENSE](LICENSE) file.

---

## 📮 Support

Open a GitHub issue if you encounter problems.

---

**Last updated:** 2026-03-11
