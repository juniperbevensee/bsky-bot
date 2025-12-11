"""
Create Post Agent
Handles creating posts on Bluesky
"""

from typing import Dict
from .base_agent import BaseAgent
from bsky_client import get_bsky_client


class CreatePostAgent(BaseAgent):
    def get_action_name(self) -> str:
        return "CREATE_POST"

    def execute(self, parameters: Dict) -> Dict:
        """
        Create a post on Bluesky

        Expected parameters:
            text (str): The text content to post

        Returns:
            Dict with success status and post details
        """
        text = parameters.get('text', '').strip()

        if not text:
            return {
                "success": False,
                "error": "No text provided for post",
                "action": self.get_action_name()
            }

        # Get Bluesky client and create post
        bsky = get_bsky_client()
        result = bsky.create_post(text)

        result['action'] = self.get_action_name()
        return result
