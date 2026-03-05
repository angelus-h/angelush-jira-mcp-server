"""
Jira MCP Server - Main server with all tools

This module defines all MCP tools for Jira integration.
"""

import logging
from typing import Dict, Any, Optional, List
from mcp.server.fastmcp import FastMCP

from .helpers.jira_client import jira_client
from .helpers.utils import (
    format_datetime,
    parse_description,
    build_jql,
    extract_issue_keys,
)
from .helpers.constants import DEFAULT_MAX_RESULTS, STANDARD_FIELDS

logger = logging.getLogger(__name__)

# Initialize MCP server
mcp = FastMCP("jira")


@mcp.tool()
async def get_issue(issue_key: str) -> Dict[str, Any]:
    """
    Get detailed information about a Jira issue.

    Args:
        issue_key: Jira issue key (e.g., KFLUXINFRA-2992, PROJ-123)

    Returns:
        Dict with issue details including summary, status, assignee, description, etc.
    """
    try:
        data = await jira_client.get(f"issue/{issue_key}")
        fields = data.get("fields", {})

        return {
            "key": data.get("key"),
            "summary": fields.get("summary"),
            "status": fields.get("status", {}).get("name"),
            "status_category": fields.get("status", {}).get("statusCategory", {}).get("name"),
            "assignee": fields.get("assignee", {}).get("displayName") if fields.get("assignee") else None,
            "reporter": fields.get("reporter", {}).get("displayName") if fields.get("reporter") else None,
            "description": parse_description(fields.get("description")),
            "created": format_datetime(fields.get("created")),
            "updated": format_datetime(fields.get("updated")),
            "resolved": format_datetime(fields.get("resolutiondate")),
            "priority": fields.get("priority", {}).get("name") if fields.get("priority") else None,
            "labels": fields.get("labels", []),
            "components": [c.get("name") for c in fields.get("components", [])],
            "issue_type": fields.get("issuetype", {}).get("name"),
            "project": {
                "key": fields.get("project", {}).get("key"),
                "name": fields.get("project", {}).get("name"),
            },
            "url": f"{jira_client.base_url}/browse/{issue_key}",
        }
    except Exception as e:
        logger.error(f"Error fetching issue {issue_key}: {e}")
        return {"error": str(e), "issue_key": issue_key}


@mcp.tool()
async def search_issues(
    jql: str,
    max_results: int = DEFAULT_MAX_RESULTS,
    start_at: int = 0,
    fields: Optional[List[str]] = None
) -> Dict[str, Any]:
    """
    Search Jira issues using JQL (Jira Query Language).

    Args:
        jql: JQL query string (e.g., "project = KFLUXINFRA AND status = Open")
        max_results: Maximum number of results to return (default: 50, max: 100)
        start_at: Starting index for pagination (default: 0)
        fields: Optional list of field names to return (default: standard fields)

    Returns:
        Dict with total count and list of matching issues
    """
    try:
        params = {
            "jql": jql,
            "maxResults": min(max_results, 100),
            "startAt": start_at,
        }

        if fields:
            params["fields"] = ",".join(fields)
        else:
            params["fields"] = ",".join(STANDARD_FIELDS)

        data = await jira_client.get("search", params=params)

        issues = []
        for issue in data.get("issues", []):
            fields_data = issue.get("fields", {})
            issues.append({
                "key": issue.get("key"),
                "summary": fields_data.get("summary"),
                "status": fields_data.get("status", {}).get("name"),
                "assignee": fields_data.get("assignee", {}).get("displayName") if fields_data.get("assignee") else None,
                "priority": fields_data.get("priority", {}).get("name") if fields_data.get("priority") else None,
                "updated": format_datetime(fields_data.get("updated")),
                "issue_type": fields_data.get("issuetype", {}).get("name"),
                "url": f"{jira_client.base_url}/browse/{issue.get('key')}",
            })

        return {
            "total": data.get("total", 0),
            "start_at": data.get("startAt", 0),
            "max_results": data.get("maxResults", 0),
            "count": len(issues),
            "issues": issues,
            "jql_used": jql,
        }
    except Exception as e:
        logger.error(f"Error searching issues with JQL '{jql}': {e}")
        return {"error": str(e), "jql": jql}


@mcp.tool()
async def get_issue_comments(
    issue_key: str,
    max_results: int = 50
) -> Dict[str, Any]:
    """
    Get all comments for a Jira issue.

    Args:
        issue_key: Jira issue key
        max_results: Maximum number of comments to return (default: 50)

    Returns:
        Dict with list of comments
    """
    try:
        params = {"maxResults": max_results}
        data = await jira_client.get(f"issue/{issue_key}/comment", params=params)

        comments = []
        for comment in data.get("comments", []):
            comments.append({
                "id": comment.get("id"),
                "author": comment.get("author", {}).get("displayName"),
                "created": format_datetime(comment.get("created")),
                "updated": format_datetime(comment.get("updated")),
                "body": parse_description(comment.get("body")),
            })

        return {
            "issue_key": issue_key,
            "total": data.get("total", 0),
            "count": len(comments),
            "comments": comments,
        }
    except Exception as e:
        logger.error(f"Error fetching comments for {issue_key}: {e}")
        return {"error": str(e), "issue_key": issue_key}


@mcp.tool()
async def add_comment(
    issue_key: str,
    comment_body: str
) -> Dict[str, Any]:
    """
    Add a comment to a Jira issue.

    Args:
        issue_key: Jira issue key
        comment_body: Comment text to add

    Returns:
        Dict with created comment details
    """
    try:
        # Jira Cloud uses ADF (Atlassian Document Format)
        payload = {
            "body": {
                "type": "doc",
                "version": 1,
                "content": [
                    {
                        "type": "paragraph",
                        "content": [
                            {
                                "type": "text",
                                "text": comment_body
                            }
                        ]
                    }
                ]
            }
        }

        result = await jira_client.post(f"issue/{issue_key}/comment", json_data=payload)

        return {
            "issue_key": issue_key,
            "comment_id": result.get("id"),
            "created": format_datetime(result.get("created")),
            "author": result.get("author", {}).get("displayName"),
            "status": "success",
        }
    except Exception as e:
        logger.error(f"Error adding comment to {issue_key}: {e}")
        return {"error": str(e), "issue_key": issue_key}


@mcp.tool()
async def get_issue_transitions(issue_key: str) -> Dict[str, Any]:
    """
    Get available transitions for a Jira issue.

    Args:
        issue_key: Jira issue key

    Returns:
        Dict with list of available transitions
    """
    try:
        data = await jira_client.get(f"issue/{issue_key}/transitions")

        transitions = []
        for transition in data.get("transitions", []):
            transitions.append({
                "id": transition.get("id"),
                "name": transition.get("name"),
                "to_status": transition.get("to", {}).get("name"),
            })

        return {
            "issue_key": issue_key,
            "count": len(transitions),
            "transitions": transitions,
        }
    except Exception as e:
        logger.error(f"Error fetching transitions for {issue_key}: {e}")
        return {"error": str(e), "issue_key": issue_key}


@mcp.tool()
async def transition_issue(
    issue_key: str,
    transition_id: str,
    comment: Optional[str] = None
) -> Dict[str, Any]:
    """
    Transition a Jira issue to a new status.

    Args:
        issue_key: Jira issue key
        transition_id: ID of the transition to execute
        comment: Optional comment to add with the transition

    Returns:
        Dict with transition result
    """
    try:
        payload = {
            "transition": {
                "id": transition_id
            }
        }

        if comment:
            payload["update"] = {
                "comment": [{
                    "add": {
                        "body": {
                            "type": "doc",
                            "version": 1,
                            "content": [{
                                "type": "paragraph",
                                "content": [{
                                    "type": "text",
                                    "text": comment
                                }]
                            }]
                        }
                    }
                }]
            }

        await jira_client.post(f"issue/{issue_key}/transitions", json_data=payload)

        # Get updated issue to confirm transition
        updated_issue = await get_issue(issue_key)

        return {
            "issue_key": issue_key,
            "status": "success",
            "new_status": updated_issue.get("status"),
            "transition_id": transition_id,
        }
    except Exception as e:
        logger.error(f"Error transitioning {issue_key}: {e}")
        return {"error": str(e), "issue_key": issue_key, "transition_id": transition_id}


@mcp.tool()
async def get_my_issues(
    status: Optional[str] = None,
    max_results: int = 20
) -> Dict[str, Any]:
    """
    Get issues assigned to the current user.

    Args:
        status: Optional status filter (e.g., "Open", "In Progress", "Done")
        max_results: Maximum number of results (default: 20)

    Returns:
        Dict with list of assigned issues
    """
    jql = "assignee = currentUser()"

    if status:
        jql += f" AND status = '{status}'"

    jql += " ORDER BY updated DESC"

    return await search_issues(jql, max_results=max_results)


@mcp.tool()
async def get_project_info(project_key: str) -> Dict[str, Any]:
    """
    Get information about a Jira project.

    Args:
        project_key: Project key (e.g., KFLUXINFRA, PROJ)

    Returns:
        Dict with project details
    """
    try:
        data = await jira_client.get(f"project/{project_key}")

        return {
            "key": data.get("key"),
            "name": data.get("name"),
            "description": data.get("description"),
            "lead": data.get("lead", {}).get("displayName"),
            "project_type": data.get("projectTypeKey"),
            "url": data.get("self"),
            "avatar_url": data.get("avatarUrls", {}).get("48x48"),
        }
    except Exception as e:
        logger.error(f"Error fetching project {project_key}: {e}")
        return {"error": str(e), "project_key": project_key}


@mcp.tool()
async def create_issue(
    project_key: str,
    summary: str,
    issue_type: str,
    description: Optional[str] = None,
    assignee: Optional[str] = None,
    priority: Optional[str] = None,
    labels: Optional[List[str]] = None
) -> Dict[str, Any]:
    """
    Create a new Jira issue.

    Args:
        project_key: Project key where to create the issue
        summary: Issue summary/title
        issue_type: Issue type (e.g., "Bug", "Task", "Story")
        description: Optional issue description
        assignee: Optional assignee account ID or email
        priority: Optional priority (e.g., "High", "Medium", "Low")
        labels: Optional list of labels

    Returns:
        Dict with created issue details
    """
    try:
        fields = {
            "project": {"key": project_key},
            "summary": summary,
            "issuetype": {"name": issue_type},
        }

        if description:
            fields["description"] = {
                "type": "doc",
                "version": 1,
                "content": [{
                    "type": "paragraph",
                    "content": [{
                        "type": "text",
                        "text": description
                    }]
                }]
            }

        if assignee:
            fields["assignee"] = {"name": assignee}

        if priority:
            fields["priority"] = {"name": priority}

        if labels:
            fields["labels"] = labels

        payload = {"fields": fields}

        result = await jira_client.post("issue", json_data=payload)

        return {
            "status": "success",
            "key": result.get("key"),
            "id": result.get("id"),
            "url": f"{jira_client.base_url}/browse/{result.get('key')}",
        }
    except Exception as e:
        logger.error(f"Error creating issue in {project_key}: {e}")
        return {"error": str(e), "project_key": project_key}


@mcp.tool()
async def update_issue(
    issue_key: str,
    summary: Optional[str] = None,
    description: Optional[str] = None,
    assignee: Optional[str] = None,
    priority: Optional[str] = None,
    labels: Optional[List[str]] = None
) -> Dict[str, Any]:
    """
    Update an existing Jira issue.

    Args:
        issue_key: Jira issue key
        summary: Optional new summary
        description: Optional new description
        assignee: Optional new assignee
        priority: Optional new priority
        labels: Optional new labels (replaces existing)

    Returns:
        Dict with update result
    """
    try:
        fields = {}

        if summary:
            fields["summary"] = summary

        if description:
            fields["description"] = {
                "type": "doc",
                "version": 1,
                "content": [{
                    "type": "paragraph",
                    "content": [{
                        "type": "text",
                        "text": description
                    }]
                }]
            }

        if assignee:
            fields["assignee"] = {"name": assignee}

        if priority:
            fields["priority"] = {"name": priority}

        if labels is not None:  # Allow empty list to clear labels
            fields["labels"] = labels

        if not fields:
            return {"error": "No fields to update", "issue_key": issue_key}

        payload = {"fields": fields}

        await jira_client.put(f"issue/{issue_key}", json_data=payload)

        # Get updated issue
        updated_issue = await get_issue(issue_key)

        return {
            "status": "success",
            "issue_key": issue_key,
            "updated_issue": updated_issue,
        }
    except Exception as e:
        logger.error(f"Error updating issue {issue_key}: {e}")
        return {"error": str(e), "issue_key": issue_key}


@mcp.tool()
async def get_sprint_issues(sprint_id: str) -> Dict[str, Any]:
    """
    Get all issues in a specific sprint.

    Args:
        sprint_id: Sprint ID or name

    Returns:
        Dict with list of sprint issues
    """
    jql = f"Sprint = {sprint_id} ORDER BY rank"
    return await search_issues(jql, max_results=100)


@mcp.tool()
async def get_epic_issues(epic_key: str) -> Dict[str, Any]:
    """
    Get all issues linked to an epic.

    Args:
        epic_key: Epic issue key

    Returns:
        Dict with list of epic's child issues
    """
    jql = f'"Epic Link" = {epic_key} ORDER BY rank'
    return await search_issues(jql, max_results=100)


logger.info("Jira MCP Server initialized with 14 tools")
