"""
Get Profile Agent
Handles fetching profile information from Bluesky
"""

from typing import Dict
from .base_agent import BaseAgent
from bsky_client import get_bsky_client


class GetProfileAgent(BaseAgent):
    def get_action_name(self) -> str:
        return "GET_PROFILE"

    def execute(self, parameters: Dict) -> Dict:
        """
        Get profile information for a Bluesky account

        Expected parameters:
            handle (str): The Bluesky handle to get profile for

        Returns:
            Dict with success status and profile information
        """
        handle = parameters.get('handle', '').strip()

        if not handle:
            return {
                "success": False,
                "error": "No handle provided",
                "action": self.get_action_name()
            }

        # Remove @ prefix if present
        if handle.startswith('@'):
            handle = handle[1:]

        # Get Bluesky client and fetch profile
        bsky = get_bsky_client()
        result = bsky.get_profile(actor=handle)

        result['action'] = self.get_action_name()
        result['handle'] = handle
        return result
