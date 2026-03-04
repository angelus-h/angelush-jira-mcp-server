#!/usr/bin/env python3
"""
Direct test script for Jira MCP Server
This allows testing the server functions without MCP transport
"""

import asyncio
import os
import sys
from pprint import pprint

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Import the tools
from server_mcp import (
    get_issue,
    search_issues,
    get_issue_comments,
    add_comment,
    get_my_issues,
    get_issue_transitions,
    get_project_info,
)


async def test_get_issue(issue_key: str):
    """Test getting a single issue"""
    print(f"\n{'='*60}")
    print(f"TEST: get_issue('{issue_key}')")
    print(f"{'='*60}")

    result = await get_issue(issue_key)

    if "error" in result:
        print(f"❌ Error: {result['error']}")
    else:
        print(f"✅ Success!")
        print(f"\nKey: {result.get('key')}")
        print(f"Summary: {result.get('summary')}")
        print(f"Status: {result.get('status')} ({result.get('status_category')})")
        print(f"Assignee: {result.get('assignee')}")
        print(f"Reporter: {result.get('reporter')}")
        print(f"Priority: {result.get('priority')}")
        print(f"Created: {result.get('created')}")
        print(f"Updated: {result.get('updated')}")
        print(f"Labels: {result.get('labels')}")
        print(f"Components: {result.get('components')}")
        print(f"\nDescription:")
        print(f"{result.get('description')[:500]}..." if len(result.get('description', '')) > 500 else result.get('description'))
        print(f"\nURL: {result.get('url')}")

    return result


async def test_get_my_issues():
    """Test getting my issues"""
    print(f"\n{'='*60}")
    print(f"TEST: get_my_issues()")
    print(f"{'='*60}")

    result = await get_my_issues(max_results=5)

    if "error" in result:
        print(f"❌ Error: {result['error']}")
    else:
        print(f"✅ Success!")
        print(f"\nTotal issues: {result.get('total')}")
        print(f"Showing: {result.get('count')}")
        print(f"\nIssues:")
        for issue in result.get('issues', []):
            print(f"  - {issue['key']}: {issue['summary']}")
            print(f"    Status: {issue['status']}, Priority: {issue['priority']}")

    return result


async def test_search_issues(jql: str):
    """Test JQL search"""
    print(f"\n{'='*60}")
    print(f"TEST: search_issues(jql='{jql}')")
    print(f"{'='*60}")

    result = await search_issues(jql, max_results=5)

    if "error" in result:
        print(f"❌ Error: {result['error']}")
    else:
        print(f"✅ Success!")
        print(f"\nTotal matches: {result.get('total')}")
        print(f"Showing: {result.get('count')}")
        print(f"\nIssues:")
        for issue in result.get('issues', []):
            print(f"  - {issue['key']}: {issue['summary']}")
            print(f"    Status: {issue['status']}, Assignee: {issue['assignee']}")

    return result


async def test_get_comments(issue_key: str):
    """Test getting comments"""
    print(f"\n{'='*60}")
    print(f"TEST: get_issue_comments('{issue_key}')")
    print(f"{'='*60}")

    result = await get_issue_comments(issue_key, max_results=5)

    if "error" in result:
        print(f"❌ Error: {result['error']}")
    else:
        print(f"✅ Success!")
        print(f"\nTotal comments: {result.get('total')}")
        print(f"Showing: {result.get('count')}")
        if result.get('comments'):
            print(f"\nLatest comments:")
            for comment in result.get('comments', [])[:3]:
                print(f"\n  Author: {comment['author']}")
                print(f"  Created: {comment['created']}")
                print(f"  Body: {comment['body'][:200]}..." if len(comment['body']) > 200 else f"  Body: {comment['body']}")
        else:
            print("\n  No comments yet")

    return result


async def test_get_project(project_key: str):
    """Test getting project info"""
    print(f"\n{'='*60}")
    print(f"TEST: get_project_info('{project_key}')")
    print(f"{'='*60}")

    result = await get_project_info(project_key)

    if "error" in result:
        print(f"❌ Error: {result['error']}")
    else:
        print(f"✅ Success!")
        print(f"\nKey: {result.get('key')}")
        print(f"Name: {result.get('name')}")
        print(f"Lead: {result.get('lead')}")
        print(f"Type: {result.get('project_type')}")
        print(f"Description: {result.get('description')}")

    return result


async def main():
    """Main test runner"""
    print("="*60)
    print("JIRA MCP SERVER - DIRECT TEST")
    print("="*60)

    # Check environment
    print("\n📋 Environment Check:")
    jira_url = os.getenv("JIRA_URL")
    jira_email = os.getenv("JIRA_EMAIL")
    jira_token = os.getenv("JIRA_TOKEN")

    print(f"  JIRA_URL: {jira_url or '❌ NOT SET'}")
    print(f"  JIRA_EMAIL: {jira_email or '❌ NOT SET'}")
    print(f"  JIRA_TOKEN: {'✅ SET' if jira_token else '❌ NOT SET'}")

    if not all([jira_url, jira_email, jira_token]):
        print("\n❌ Missing environment variables!")
        print("Please set: JIRA_URL, JIRA_EMAIL, JIRA_TOKEN")
        return

    print("\n✅ All environment variables set!")

    # Run tests
    try:
        # Test 1: Get specific issue (KFLUXINFRA-543)
        await test_get_issue("KFLUXINFRA-543")

        # Test 2: Get my issues
        await test_get_my_issues()

        # Test 3: Search for KFLUXINFRA issues
        await test_search_issues("project = KFLUXINFRA ORDER BY updated DESC")

        # Test 4: Get comments on KFLUXINFRA-543
        await test_get_comments("KFLUXINFRA-543")

        # Test 5: Get project info
        await test_get_project("KFLUXINFRA")

        print(f"\n{'='*60}")
        print("✅ ALL TESTS COMPLETED!")
        print(f"{'='*60}")

    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
