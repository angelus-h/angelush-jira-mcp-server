"""
Utility functions for Jira MCP Server
"""

import re
from datetime import datetime
from typing import Optional, List, Dict, Any


def format_datetime(dt_string: Optional[str]) -> Optional[str]:
    """
    Format Jira datetime string to human-readable format.

    Args:
        dt_string: ISO 8601 datetime string from Jira

    Returns:
        Formatted datetime string or None
    """
    if not dt_string:
        return None

    try:
        dt = datetime.fromisoformat(dt_string.replace('Z', '+00:00'))
        return dt.strftime('%Y-%m-%d %H:%M:%S UTC')
    except Exception:
        return dt_string


def extract_issue_keys(text: str) -> List[str]:
    """
    Extract Jira issue keys from text.

    Args:
        text: Text containing potential issue keys

    Returns:
        List of found issue keys (e.g., ['PROJ-123', 'PROJ-456'])
    """
    # Match pattern: 1+ uppercase letters, dash, 1+ digits
    pattern = r'\b[A-Z]+-\d+\b'
    return list(set(re.findall(pattern, text)))


def parse_description(description: Optional[Dict[str, Any]]) -> str:
    """
    Parse Jira description from ADF (Atlassian Document Format) to plain text.

    Args:
        description: ADF description object

    Returns:
        Plain text description
    """
    if not description:
        return ""

    if isinstance(description, str):
        return description

    # Handle ADF format
    if isinstance(description, dict) and description.get("type") == "doc":
        return _extract_text_from_adf(description)

    return str(description)


def _extract_text_from_adf(node: Dict[str, Any]) -> str:
    """
    Recursively extract text from ADF nodes.

    Args:
        node: ADF node

    Returns:
        Extracted text
    """
    text_parts = []

    if node.get("type") == "text":
        return node.get("text", "")

    if "content" in node:
        for child in node["content"]:
            text_parts.append(_extract_text_from_adf(child))

    return "\n".join(filter(None, text_parts))


def build_jql(filters: Dict[str, Any]) -> str:
    """
    Build JQL query from filter dictionary.

    Args:
        filters: Dictionary of filter criteria

    Returns:
        JQL query string
    """
    clauses = []

    if "project" in filters:
        clauses.append(f'project = "{filters["project"]}"')

    if "status" in filters:
        if isinstance(filters["status"], list):
            statuses = ", ".join([f'"{s}"' for s in filters["status"]])
            clauses.append(f"status IN ({statuses})")
        else:
            clauses.append(f'status = "{filters["status"]}"')

    if "assignee" in filters:
        if filters["assignee"] == "currentUser()":
            clauses.append("assignee = currentUser()")
        else:
            clauses.append(f'assignee = "{filters["assignee"]}"')

    if "labels" in filters:
        if isinstance(filters["labels"], list):
            for label in filters["labels"]:
                clauses.append(f'labels = "{label}"')
        else:
            clauses.append(f'labels = "{filters["labels"]}"')

    if "updated_since" in filters:
        clauses.append(f'updated >= {filters["updated_since"]}')

    order_by = filters.get("order_by", "updated DESC")

    jql = " AND ".join(clauses)
    if order_by:
        jql += f" ORDER BY {order_by}"

    return jql


def sanitize_jql(jql: str) -> str:
    """
    Sanitize JQL query to prevent injection.

    Args:
        jql: Raw JQL query

    Returns:
        Sanitized JQL query
    """
    # Basic sanitization - remove potentially dangerous characters
    # This is a simple implementation; expand based on security needs
    dangerous_patterns = [
        r';\s*DROP\s+TABLE',
        r';\s*DELETE\s+FROM',
        r'<script',
    ]

    sanitized = jql
    for pattern in dangerous_patterns:
        sanitized = re.sub(pattern, '', sanitized, flags=re.IGNORECASE)

    return sanitized.strip()
