# Jira MCP Server

**AI-powered Jira automation és natural language interface a Jira Issue Tracker-hez**

Model Context Protocol (MCP) server, amely 14 speciális tool-t biztosít Jira integrációhoz. Lehetővé teszi AI asszisztensek (pl. Claude) számára, hogy természetes nyelvvel kezeljék a Jira jegyeket, kommenteket, workflow-kat és projekteket.

[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/downloads/)
[![MCP](https://img.shields.io/badge/MCP-1.1.0%2B-green)](https://modelcontextprotocol.io/)

---

## 📋 Tartalomjegyzék

- [Mi az az MCP (Model Context Protocol)?](#mi-az-az-mcp-model-context-protocol)
- [Jellemzők](#jellemzők)
- [14 MCP Tool](#14-mcp-tool)
- [Telepítés](#telepítés)
- [Konfiguráció](#konfiguráció)
  - [Red Hat Jira Personal Access Token](#red-hat-jira-personal-access-token)
  - [Claude Desktop Setup](#claude-desktop-setup)
- [Használat](#használat)
  - [Példa lekérdezések](#példa-lekérdezések)
  - [Tool dokumentáció](#tool-dokumentáció)
- [Fejlesztés](#fejlesztés)
- [Troubleshooting](#troubleshooting)
- [Architektúra](#architektúra)
- [Példa Use Case-ek](#példa-use-case-ek)

---

## 🤔 Mi az az MCP (Model Context Protocol)?

Az **MCP (Model Context Protocol)** egy nyílt protokoll, amely lehetővé teszi AI alkalmazások számára, hogy külső rendszerekkel kommunikáljanak. Gondolj rá úgy, mint egy **"plugin rendszer AI-oknak"**.

### Hogyan működik?

```
┌─────────────────┐
│  Claude Desktop │ ← Te természetes nyelven kommunikálsz
└────────┬────────┘
         │ MCP Protocol
         │
┌────────▼────────────────┐
│   Jira MCP Server       │ ← 14 tool Jira műveletekhez
│   (ez a projekt)        │
└────────┬────────────────┘
         │ HTTP (Bearer Token)
         │
┌────────▼────────┐
│  Jira REST API  │ ← Red Hat Jira / Jira Data Center
└─────────────────┘
```

**Mit jelent ez a gyakorlatban?**

Ahelyett, hogy a böngészőben kattintgatnál, egyszerűen írsz Claude-nak:
- *"Show me my open Jira issues"*
- *"Add a comment to KFLUXINFRA-543 saying 'Fixed in PR #123'"*
- *"Create a bug in project ABC with high priority"*

Claude automatikusan meghívja a megfelelő MCP tool-t, és visszaadja az eredményt.

---

## ✨ Jellemzők

### 🔧 14 Specialized Tools
- **Issue Management**: get, create, update, search
- **Comments**: read, add
- **Workflow**: transitions, status changes
- **Quick Queries**: my issues, sprint issues, epic issues
- **Project Info**: project details

### 🚀 Technikai előnyök
- ✅ **Async design** - aiohttp-based, gyors API hívások
- ✅ **Red Hat Jira kompatibilis** - Bearer token authentication
- ✅ **Type safe** - Teljes Python type hints
- ✅ **Error handling** - Strukturált error responses
- ✅ **Well documented** - README, QUICKSTART, CLAUDE.md
- ✅ **Testing ready** - pytest framework
- ✅ **Production ready** - Logging, validation

### 🔐 Biztonság
- Bearer token authentication (Red Hat Jira Personal Access Token)
- Környezeti változók a credentials-hez
- Read-only default (write operations explicit)

---

## 🛠️ 14 MCP Tool

### 📊 Issue Management (4 tool)

#### 1. `get_issue(issue_key: str)`
Részletes információk egy Jira jegyről.

**Példa:**
```
"Show me details for KFLUXINFRA-543"
```

**Visszaadja:**
- Summary, Status, Assignee, Reporter
- Description (parsed from Jira format)
- Created/Updated timestamps
- Priority, Labels, Components
- URL a Jira-ban

---

#### 2. `search_issues(jql: str, max_results: int = 50)`
JQL (Jira Query Language) alapú keresés.

**Példa:**
```
"Search for all bugs assigned to me with status Open"
→ JQL: assignee = currentUser() AND issuetype = Bug AND status = Open
```

**Visszaadja:**
- Total count
- List of matching issues (key, summary, status, assignee)
- Pagination support

---

#### 3. `create_issue(project_key, summary, issue_type, ...)`
Új Jira jegy létrehozása.

**Példa:**
```
"Create a bug in project KFLUXINFRA with summary 'Login page broken' and priority High"
```

**Paraméterek:**
- `project_key` - Projekt kód (pl. KFLUXINFRA)
- `summary` - Jegy címe
- `issue_type` - Task, Bug, Story, Epic
- `description` (optional) - Részletes leírás
- `assignee` (optional) - Kinek assign-olva
- `priority` (optional) - Blocker, Critical, High, Medium, Low
- `labels` (optional) - Lista label-ekből

**Visszaadja:**
- Created issue key (pl. KFLUXINFRA-3045)
- Issue ID
- Direct URL

---

#### 4. `update_issue(issue_key, summary, description, ...)`
Meglévő jegy módosítása.

**Példa:**
```
"Update TASK-123 to set priority to Critical"
```

**Módosítható mezők:**
- Summary
- Description
- Assignee
- Priority
- Labels

---

### 💬 Comments (2 tool)

#### 5. `get_issue_comments(issue_key: str)`
Egy jegy összes kommentjének lekérése.

**Példa:**
```
"Show me all comments on KFLUXINFRA-2992"
```

**Visszaadja:**
- Total comment count
- List of comments:
  - Author name
  - Created/Updated timestamp
  - Comment body text

---

#### 6. `add_comment(issue_key: str, comment_body: str)`
Új komment hozzáadása egy jegyhez.

**Példa:**
```
"Add comment to KFLUXINFRA-543: 'Fixed in PR #456, deployed to staging'"
```

**Visszaadja:**
- Comment ID
- Created timestamp
- Author
- Status (success/error)

---

### 🔄 Workflow (2 tool)

#### 7. `get_issue_transitions(issue_key: str)`
Egy jegyhez elérhető állapotváltások lekérése.

**Példa:**
```
"What transitions are available for TASK-456?"
```

**Visszaadja:**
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
Jegy állapotának megváltoztatása.

**Példa:**
```
"Move TASK-456 to Done status with comment 'Completed and tested'"
```

**Visszaadja:**
- New status
- Transition ID used
- Success confirmation

---

### ⚡ Quick Queries (3 tool)

#### 9. `get_my_issues(status: str = None)`
Neked assigned jegyek lekérése.

**Példa:**
```
"Show my open issues"
→ Calls: get_my_issues(status="Open")
```

**Visszaadja:**
- Total count
- List of your issues (key, summary, status, priority, updated)

---

#### 10. `get_sprint_issues(sprint_id: str)`
Egy sprint összes jegyének lekérése.

**Példa:**
```
"Show me all issues in Sprint 42"
```

**Visszaadja:**
- Issues in sprint (ranked order)
- Status distribution

---

#### 11. `get_epic_issues(epic_key: str)`
Egy Epic child issue-inak lekérése.

**Példa:**
```
"Show all issues in epic EPIC-123"
```

---

### 📁 Project Info (1 tool)

#### 12. `get_project_info(project_key: str)`
Projekt részleteinek lekérése.

**Példa:**
```
"Get info about project KFLUXINFRA"
```

**Visszaadja:**
- Project name, key
- Lead person
- Project type
- Description
- Avatar URL

---

## 📥 Telepítés

### Előfeltételek

- **Python 3.10+**
- **[uv](https://docs.astral.sh/uv/)** (ajánlott) vagy pip
- **Red Hat Jira account** Personal Access Token-nel

### 1. Repository klónozása

```bash
cd ~/repos
git clone https://github.com/your-username/jira-mcp-server.git
cd jira-mcp-server
```

### 2. Dependencies telepítése

**uv-val (ajánlott):**
```bash
uv sync
```

**pip-pel:**
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -e .
```

---

## ⚙️ Konfiguráció

### Red Hat Jira Personal Access Token

Red Hat Jira (Jira Data Center/Server) **Personal Access Token (PAT)** használ, nem Atlassian Cloud API token-t!

#### Token generálás lépései:

1. **Belépés Jira-ba:**
   ```
   https://your-jira-instance.com
   ```

2. **Profile megnyitása:**
   ```
   Jobb felső sarok → Profile → Personal Access Tokens
   ```

3. **Token létrehozása:**
   - Kattints: **"Create token"**
   - Token name: `Jira MCP Server`
   - Expiry: `90 days` (vagy hosszabb)
   - Click: **"Create"**

4. **Token mentése:**
   ```bash
   # FONTOS: Csak egyszer látod, másold ki azonnal!
   export JIRA_API_TOKEN="your-token-here"
   ```

#### Environment változók beállítása:

**Temporary (jelenlegi shell):**
```bash
export JIRA_BASE_URL="https://your-jira-instance.com"
export JIRA_API_TOKEN="your-token-here"
export JIRA_EMAIL="your-email@your-company.com"  # Optional, de ajánlott
```

**Permanent (~/.bashrc vagy ~/.zshrc):**
```bash
echo 'export JIRA_BASE_URL="https://your-jira-instance.com"' >> ~/.bashrc
echo 'export JIRA_API_TOKEN="your-token-here"' >> ~/.bashrc
echo 'export JIRA_EMAIL="your-email@your-company.com"' >> ~/.bashrc
source ~/.bashrc
```

**Vagy .env file (project root):**
```bash
cp .env.example .env
# Edit .env with your credentials
```

---

### Claude Desktop Setup

#### macOS konfiguráció

Fájl: `~/Library/Application Support/Claude/claude_desktop_config.json`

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

#### Linux konfiguráció

Fájl: `~/.config/Claude/claude_desktop_config.json`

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

#### Windows konfiguráció

Fájl: `%APPDATA%/Claude/claude_desktop_config.json`

**FONTOS:**
- Cseréld ki `/home/your-username/repos/jira-mcp-server`-t a **valódi abszolút path**-ra!
- A token-t **soha ne commitold** git-be!

---

## 🚀 Használat

### Claude Desktop-ban

1. **Indítsd el Claude Desktop-ot**

2. **Ellenőrizd a kapcsolatot:**
   - Nézd meg a jobb alsó sarokban a 🔌 ikont
   - Click rá → Látnod kell: **"jira"** server connected

3. **Kezdj el beszélgetni:**

#### Példa lekérdezések:

**Issue információk:**
```
Show me details for KFLUXINFRA-543
```

```
Get info about KFLUXINFRA-2992
```

**Keresés:**
```
Search for all bugs in project KFLUXINFRA with status Open
```

```
Find all issues assigned to me that were updated in the last week
```

**Saját jegyek:**
```
Show my open Jira issues
```

```
What issues do I have in status "In Progress"?
```

**Kommentek:**
```
Show me all comments on KFLUXINFRA-543
```

```
Add a comment to KFLUXINFRA-2992 saying "Work completed, ready for review"
```

**Issue létrehozás:**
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

**Project info:**
```
Get information about project KFLUXINFRA
```

---

### Direkt Python használat (development/testing)

Ha közvetlenül Python-ból akarod hívni (MCP nélkül):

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

**Test script futtatása:**
```bash
cd ~/repos/jira-mcp-server
source ~/.bashrc  # Load env vars
uv run python test_server_direct.py
```

---

## 🧪 Fejlesztés

### Project struktúra

```
jira-mcp-server/
├── main.py                 # Entry point, env validation
├── src/
│   ├── server_mcp.py      # 14 MCP tool definitions
│   └── helpers/
│       ├── jira_client.py # Async HTTP client (aiohttp + Bearer token)
│       ├── utils.py       # Utility functions (parsing, JQL, datetime)
│       └── constants.py   # Configuration constants
├── tests/
│   ├── test_utils.py      # Unit tests
│   └── test_tools.py      # Tool integration tests
├── docs/
│   ├── QUICKSTART.md      # Quick start guide
│   └── claude_desktop_config.example.json
├── pyproject.toml         # Project config & dependencies
├── README.md              # Ez a fájl
├── CLAUDE.md              # AI development guide
└── CONTRIBUTING.md        # Contribution guide
```

### Tesztek futtatása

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

### Code quality

```bash
# Format code
uv run black .

# Lint
uv run ruff check .

# Type check (if mypy installed)
uv run mypy src/
```

### Új tool hozzáadása

1. **Definiáld a tool-t `src/server_mcp.py`-ban:**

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

2. **Adj hozzá helper function-öket `src/helpers/utils.py`-ban** (ha kell)

3. **Írj tesztet `tests/test_tools.py`-ban**

4. **Frissítsd a README-t** (ezt a fájlt)

---

## 🔧 Troubleshooting

### "Missing environment variables"

**Probléma:**
```
ValueError: Missing Jira credentials in environment variables
```

**Megoldás:**
```bash
# Ellenőrizd hogy be vannak-e állítva:
echo $JIRA_BASE_URL
echo $JIRA_API_TOKEN

# Ha üresek, állítsd be:
export JIRA_BASE_URL="https://your-jira-instance.com"
export JIRA_API_TOKEN="your-token"

# Vagy source ~/.bashrc ha ott van
source ~/.bashrc
```

---

### "401 Unauthorized"

**Probléma:**
```
Error: 401, message='Unauthorized'
```

**Lehetséges okok:**

1. **Token lejárt:**
   - Generálj új Personal Access Token-t
   - Red Hat Jira tokens: default 90 nap

2. **Rossz token formátum:**
   - Red Hat Jira: Personal Access Token (PAT)
   - **NEM** Atlassian Cloud API token!

3. **Token nincs jól beállítva:**
   ```bash
   # Ellenőrizd:
   curl -H "Authorization: Bearer $JIRA_API_TOKEN" \
        "$JIRA_BASE_URL/rest/api/2/myself"

   # Ha 401, rossz a token
   # Ha 200, jó a token, de a kód nem használja jól
   ```

**Megoldás:**
- Új token generálás (lásd fent)
- Token frissítése environment-ben

---

### "Claude Desktop nem látja a server-t"

**Probléma:**
A 🔌 ikon nem mutatja a "jira" server-t.

**Ellenőrzés:**

1. **Config file helye helyes?**
   - macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
   - Linux: `~/.config/Claude/claude_desktop_config.json`

2. **JSON valid?**
   ```bash
   cat ~/Library/Application\ Support/Claude/claude_desktop_config.json | jq .
   ```

3. **Path abszolút és helyes?**
   ```bash
   # Helyes:
   "/Users/mgreczi/repos/jira-mcp-server"

   # Helytelen:
   "~/repos/jira-mcp-server"  # ~ not expanded!
   "./jira-mcp-server"  # relative path!
   ```

4. **Restart Claude Desktop** teljesen (Quit + újraindítás)

5. **Nézd meg a logokat:**
   ```bash
   # macOS
   tail -f ~/Library/Logs/Claude/mcp*.log

   # Linux
   tail -f ~/.local/share/Claude/logs/mcp*.log
   ```

---

### "Cannot import module 'src.server_mcp'"

**Probléma:**
```
ModuleNotFoundError: No module named 'src'
```

**Megoldás:**
```bash
cd ~/repos/jira-mcp-server
uv sync  # Telepíti a dependencies-t
```

---

### "Token works in curl but not in MCP server"

**Probléma:**
Curl-lel működik, de az MCP server 401-et ad.

**Debug:**

1. **API version különbség:**
   ```bash
   # Check which API version works:
   curl -H "Authorization: Bearer $TOKEN" \
        "$JIRA_BASE_URL/rest/api/2/myself"  # v2

   curl -H "Authorization: Bearer $TOKEN" \
        "$JIRA_BASE_URL/rest/api/3/myself"  # v3
   ```

   A Jira MCP Server **API v2**-t használ (Red Hat Jira kompatibilitás miatt).

2. **Environment var naming:**
   ```python
   # A kód ezeket keresi (sorrendben):
   JIRA_URL vagy JIRA_BASE_URL
   JIRA_TOKEN vagy JIRA_API_TOKEN
   ```

   Bizonyosodj meg hogy valamelyik párt beállítottad!

---

## 🏗️ Architektúra

### High-Level Design

```
┌─────────────────────────────────────────┐
│           main.py                       │
│  • Validates JIRA_URL/JIRA_TOKEN       │
│  • Imports server_mcp.py               │
│  • Runs mcp.run() (stdio transport)    │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│       src/server_mcp.py                 │
│  • 14 @mcp.tool() async functions      │
│  • Error handling per tool             │
│  • Uses jira_client for API calls      │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│     src/helpers/jira_client.py          │
│  • JiraClient class                     │
│  • async get/post/put/delete methods   │
│  • Bearer token authentication         │
│  • API v2 for Red Hat Jira             │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│       Jira REST API v2                  │
│  • Red Hat Jira (Data Center/Server)   │
│  • https://your-jira-instance.com            │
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

6. Red Hat Jira validates token and returns response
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

## 💡 Példa Use Case-ek

### 1. Daily Standup Preparation

**Scenario:** Reggel készülsz a standup-ra, látni akarod mi történt tegnap.

**Claude query:**
```
Show me my Jira issues that were updated in the last 24 hours
```

**Mit csinál:**
- `search_issues()` JQL-lel: `assignee = currentUser() AND updated >= -1d`
- Visszaadja az összes relevant jegyet
- Status breakdown, summary

---

### 2. Sprint Planning

**Scenario:** Sprint planning meeting, látni akarod mi van a backlog-ban.

**Claude query:**
```
Search for all unassigned bugs in project KFLUXINFRA with priority High or Critical
```

**Mit csinál:**
- JQL: `project = KFLUXINFRA AND assignee is EMPTY AND issuetype = Bug AND priority IN (High, Critical)`
- List of bugs prioritization-re

---

### 3. Code Review Follow-up

**Scenario:** PR merged, frissíteni kell a kapcsolódó Jira jegyet.

**Claude query:**
```
Add comment to KFLUXINFRA-2992: "PR #456 merged to main, deployed to staging. Ready for testing."
Then move it to "Ready for QA" status.
```

**Mit csinál:**
1. `add_comment()` - Komment hozzáadása
2. `get_issue_transitions()` - Elérhető transitions
3. `transition_issue()` - Status váltás

---

### 4. Bug Reporting

**Scenario:** Prodban bug, gyorsan kell jegyet nyitni.

**Claude query:**
```
Create a critical bug in project KFLUXINFRA:
Summary: "API returns 500 error on /users endpoint"
Description: "When calling GET /api/v1/users with invalid token, server returns 500 instead of 401. Stack trace in logs."
Assign to me.
```

**Mit csinál:**
- `create_issue()` új jegy létrehozása
- Visszaadja a jegy URL-t
- Azonnal lehet tovább dolgozni

---

### 5. Epic Progress Tracking

**Scenario:** Epic owner vagy, látni akarod a progress-t.

**Claude query:**
```
Show me all issues in epic KFLUXINFRA-2756 and tell me how many are done vs in progress
```

**Mit csinál:**
1. `get_epic_issues()` - Child issues lekérése
2. Status aggregation
3. Progress report

---

### 6. Automated Reporting

**Scenario:** Heti report készítése a team-nek.

**Claude query:**
```
Search for all issues in project KFLUXINFRA that were closed in the last week, group by assignee
```

**Mit csinál:**
- JQL: `project = KFLUXINFRA AND status = Closed AND resolved >= -1w`
- Group by assignee
- Summary table

---

## 📚 További dokumentáció

- **[QUICKSTART.md](docs/QUICKSTART.md)** - 5 perces gyors setup
- **[CLAUDE.md](CLAUDE.md)** - AI development guide
- **[CONTRIBUTING.md](CONTRIBUTING.md)** - Contribution guide
- **[Jira REST API Docs](https://docs.atlassian.com/software/jira/docs/api/REST/latest/)** - Official Jira API
- **[MCP Specification](https://modelcontextprotocol.io/)** - MCP protocol docs

---

## 🤝 Contributing

Contributions welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md).

**Quick start:**
1. Fork the repo
2. Create feature branch: `git checkout -b feature/amazing-feature`
3. Make changes and test
4. Commit: `git commit -m 'Add amazing feature'`
5. Push: `git push origin feature/amazing-feature`
6. Open Pull Request

---

## 📄 License

Apache License 2.0 - see [LICENSE](LICENSE) file.

---

## 👤 Author

**Miklos Greczi** (your-email@example.com)

- GitHub: [@mgreczi](https://github.com/mgreczi)
- Red Hat Jira: [mgreczi](https://your-jira-instance.com/secure/ViewProfile.jspa?name=mgreczi)

---

## 🙏 Acknowledgments

- **MCP Protocol** - Anthropic
- **Claude** - AI assistant
- **Red Hat** - Jira infrastructure
- **Konflux Team** - Testing and feedback

---

## 📮 Support

**Issues:**
- Open GitHub issue
- Contact: your-email@example.com

**Red Hat Internal:**
- Slack: `#konflux-infra` channel
- Email: your-email@example.com

---

**Made with ❤️ for the Konflux Infrastructure Team**

Last updated: 2026-03-04
