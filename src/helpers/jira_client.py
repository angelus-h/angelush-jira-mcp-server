"""
Jira API client for async HTTP requests
"""

import os
import logging
from typing import Optional, Dict, Any
import aiohttp

logger = logging.getLogger(__name__)


class JiraClient:
    """Async Jira API client"""

    def __init__(self):
        # Support both JIRA_URL and JIRA_BASE_URL for compatibility
        self.base_url = (os.getenv("JIRA_URL") or os.getenv("JIRA_BASE_URL") or "").rstrip('/')
        self.token = os.getenv("JIRA_TOKEN") or os.getenv("JIRA_API_TOKEN")
        # API version 2 for Red Hat Jira compatibility
        self.api_version = "2"

        if not all([self.base_url, self.token]):
            raise ValueError("Missing Jira credentials in environment variables: JIRA_URL (or JIRA_BASE_URL) and JIRA_TOKEN (or JIRA_API_TOKEN)")

    def _get_headers(self) -> Dict[str, str]:
        """Get auth headers with Bearer token (for Red Hat Jira / Jira Data Center)"""
        return {
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/json"
        }

    def _build_url(self, path: str) -> str:
        """Build full API URL"""
        path = path.lstrip('/')
        return f"{self.base_url}/rest/api/{self.api_version}/{path}"

    async def get(
        self,
        path: str,
        params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Execute async GET request to Jira API.

        Args:
            path: API endpoint path (e.g., "issue/PROJ-123")
            params: Optional query parameters

        Returns:
            JSON response as dictionary

        Raises:
            aiohttp.ClientError: On HTTP errors
        """
        url = self._build_url(path)
        headers = self._get_headers()

        logger.debug(f"GET {url} with params {params}")

        async with aiohttp.ClientSession() as session:
            async with session.get(
                url,
                params=params,
                headers=headers,
            ) as response:
                response.raise_for_status()
                return await response.json()

    async def post(
        self,
        path: str,
        json_data: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Execute async POST request to Jira API.

        Args:
            path: API endpoint path
            json_data: JSON body data
            params: Optional query parameters

        Returns:
            JSON response as dictionary

        Raises:
            aiohttp.ClientError: On HTTP errors
        """
        url = self._build_url(path)
        headers = self._get_headers()
        headers["Content-Type"] = "application/json"

        logger.debug(f"POST {url} with body {json_data}")

        async with aiohttp.ClientSession() as session:
            async with session.post(
                url,
                json=json_data,
                params=params,
                headers=headers,
            ) as response:
                response.raise_for_status()

                # Some POST requests return 204 No Content
                if response.status == 204:
                    return {"status": "success"}

                return await response.json()

    async def put(
        self,
        path: str,
        json_data: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Execute async PUT request to Jira API.

        Args:
            path: API endpoint path
            json_data: JSON body data
            params: Optional query parameters

        Returns:
            JSON response as dictionary

        Raises:
            aiohttp.ClientError: On HTTP errors
        """
        url = self._build_url(path)
        headers = self._get_headers()
        headers["Content-Type"] = "application/json"

        logger.debug(f"PUT {url} with body {json_data}")

        async with aiohttp.ClientSession() as session:
            async with session.put(
                url,
                json=json_data,
                params=params,
                headers=headers,
            ) as response:
                response.raise_for_status()

                if response.status == 204:
                    return {"status": "success"}

                return await response.json()

    async def delete(
        self,
        path: str,
        params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Execute async DELETE request to Jira API.

        Args:
            path: API endpoint path
            params: Optional query parameters

        Returns:
            Status dictionary

        Raises:
            aiohttp.ClientError: On HTTP errors
        """
        url = self._build_url(path)
        headers = self._get_headers()

        logger.debug(f"DELETE {url}")

        async with aiohttp.ClientSession() as session:
            async with session.delete(
                url,
                params=params,
                headers=headers,
            ) as response:
                response.raise_for_status()
                return {"status": "success", "deleted": True}


# Global client instance
jira_client = JiraClient()
