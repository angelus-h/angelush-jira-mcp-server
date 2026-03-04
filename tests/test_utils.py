"""
Tests for utility functions
"""

import pytest
from src.helpers.utils import (
    extract_issue_keys,
    build_jql,
    parse_description,
)


def test_extract_issue_keys():
    """Test extracting Jira issue keys from text"""
    text = "Fixed PROJ-123 and KFLUX-456 in this commit"
    keys = extract_issue_keys(text)
    assert "PROJ-123" in keys
    assert "KFLUX-456" in keys
    assert len(keys) == 2


def test_extract_issue_keys_no_match():
    """Test text with no issue keys"""
    text = "This has no Jira issues"
    keys = extract_issue_keys(text)
    assert len(keys) == 0


def test_build_jql_project():
    """Test JQL building with project filter"""
    filters = {"project": "KFLUXINFRA"}
    jql = build_jql(filters)
    assert 'project = "KFLUXINFRA"' in jql


def test_build_jql_multiple_filters():
    """Test JQL with multiple filters"""
    filters = {
        "project": "PROJ",
        "status": "Open",
        "assignee": "currentUser()",
    }
    jql = build_jql(filters)
    assert 'project = "PROJ"' in jql
    assert 'status = "Open"' in jql
    assert "assignee = currentUser()" in jql


def test_parse_description_string():
    """Test parsing plain string description"""
    desc = "This is a simple description"
    result = parse_description(desc)
    assert result == "This is a simple description"


def test_parse_description_none():
    """Test parsing None description"""
    result = parse_description(None)
    assert result == ""


def test_parse_description_adf():
    """Test parsing ADF format description"""
    adf = {
        "type": "doc",
        "version": 1,
        "content": [
            {
                "type": "paragraph",
                "content": [
                    {
                        "type": "text",
                        "text": "Test content"
                    }
                ]
            }
        ]
    }
    result = parse_description(adf)
    assert "Test content" in result
