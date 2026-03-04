"""
Constants and configuration for Jira MCP Server
"""

# Jira API version
JIRA_API_VERSION = "3"

# Default pagination limits
DEFAULT_MAX_RESULTS = 50
MAX_SEARCH_RESULTS = 100

# Jira issue field names
STANDARD_FIELDS = [
    "summary",
    "status",
    "assignee",
    "reporter",
    "priority",
    "created",
    "updated",
    "description",
    "issuetype",
    "project",
    "labels",
    "components",
]

# Common JQL filters
JQL_TEMPLATES = {
    "my_open_issues": "assignee = currentUser() AND status != Done ORDER BY updated DESC",
    "my_recent": "assignee = currentUser() ORDER BY updated DESC",
    "team_current_sprint": "project = {project} AND sprint in openSprints() ORDER BY rank",
    "recently_updated": "updated >= -7d ORDER BY updated DESC",
}

# Status categories
STATUS_CATEGORIES = {
    "todo": ["To Do", "Open", "Backlog"],
    "in_progress": ["In Progress", "In Development", "In Review"],
    "done": ["Done", "Closed", "Resolved"],
}

# Priority levels
PRIORITY_LEVELS = ["Blocker", "Critical", "High", "Medium", "Low", "Trivial"]

# Issue types
ISSUE_TYPES = ["Epic", "Story", "Task", "Bug", "Sub-task"]
