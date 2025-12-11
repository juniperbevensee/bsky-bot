"""
Fetch Posts Agent
Handles fetching posts from a Bluesky account
"""

from typing import Dict
from .base_agent import BaseAgent
from bsky_client import get_bsky_client


class FetchPostsAgent(BaseAgent):
    def get_action_name(self) -> str:
        return "FETCH_POSTS"

    def execute(self, parameters: Dict) -> Dict:
        """
        Fetch posts from a Bluesky account

        Expected parameters:
            handle (str): The Bluesky handle to fetch posts from
            limit (int, optional): Number of posts to fetch (default: 100)

        Returns:
            Dict with success status and list of posts
        """
        handle = parameters.get('handle', '').strip()
        limit = int(parameters.get('limit', 100))

        if not handle:
            return {
                "success": False,
                "error": "No handle provided",
                "action": self.get_action_name()
            }

        # Remove @ prefix if present
        if handle.startswith('@'):
            handle = handle[1:]

        # Get Bluesky client and fetch posts
        bsky = get_bsky_client()
        result = bsky.get_author_posts(actor=handle, limit=limit)

        result['action'] = self.get_action_name()
        result['handle'] = handle
        return result
