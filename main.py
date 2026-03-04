#!/usr/bin/env python3
"""
Jira MCP Server - Entry Point

This module serves as the entry point for the Jira MCP server.
It detects the environment and selects the appropriate transport:
- stdio: For local development and Claude Desktop integration
- HTTP: For containerized deployment (future)
"""

import asyncio
import logging
import os
import sys

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """Main entry point for the Jira MCP server"""

    # Validate required environment variables
    required_vars = ["JIRA_URL", "JIRA_EMAIL", "JIRA_TOKEN"]
    missing_vars = [var for var in required_vars if not os.getenv(var)]

    if missing_vars:
        logger.error(f"Missing required environment variables: {', '.join(missing_vars)}")
        logger.error("Please set: JIRA_URL, JIRA_EMAIL, JIRA_TOKEN")
        sys.exit(1)

    logger.info("Starting Jira MCP Server...")
    logger.info(f"Jira URL: {os.getenv('JIRA_URL')}")
    logger.info(f"Jira User: {os.getenv('JIRA_EMAIL')}")

    # Import and run the MCP server
    try:
        from src.server_mcp import mcp

        # Run with stdio transport (for Claude Desktop)
        logger.info("Using stdio transport")
        mcp.run()

    except ImportError as e:
        logger.error(f"Failed to import MCP server: {e}")
        logger.error("Make sure you've installed dependencies: uv sync")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Error starting MCP server: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
