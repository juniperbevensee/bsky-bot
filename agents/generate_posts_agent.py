"""
Generate Posts Agent
Handles generating new posts based on existing posts from an account
"""

from typing import Dict
from .base_agent import BaseAgent
from bsky_client import get_bsky_client
from llm_handler import get_llm_handler


class GeneratePostsAgent(BaseAgent):
    def get_action_name(self) -> str:
        return "GENERATE_POSTS"

    def execute(self, parameters: Dict) -> Dict:
        """
        Generate new posts based on existing posts from an account

        Expected parameters:
            handle (str): The Bluesky handle to fetch posts from
            fetch_count (int, optional): Number of posts to fetch for learning (default: 100)
            generate_count (int, optional): Number of new posts to generate (default: 10)
            style_instructions (str, optional): Additional style instructions

        Returns:
            Dict with success status and generated posts
        """
        handle = parameters.get('handle', '').strip()
        fetch_count = int(parameters.get('fetch_count', 100))
        generate_count = int(parameters.get('generate_count', 10))
        style_instructions = parameters.get('style_instructions', '')

        if not handle:
            return {
                "success": False,
                "error": "No handle provided",
                "action": self.get_action_name()
            }

        # Remove @ prefix if present
        if handle.startswith('@'):
            handle = handle[1:]

        # Step 1: Fetch existing posts
        print(f"→ Fetching {fetch_count} posts from @{handle}...")
        bsky = get_bsky_client()
        fetch_result = bsky.get_author_posts(actor=handle, limit=fetch_count)

        if not fetch_result['success']:
            return {
                "success": False,
                "error": f"Failed to fetch posts: {fetch_result.get('error', 'Unknown error')}",
                "action": self.get_action_name()
            }

        if not fetch_result['posts']:
            return {
                "success": False,
                "error": "No posts found for this user",
                "action": self.get_action_name()
            }

        # Extract post texts
        existing_posts = [post['text'] for post in fetch_result['posts'] if post.get('text')]

        print(f"→ Generating {generate_count} new posts based on {len(existing_posts)} examples...")

        # Step 2: Generate new posts using LLM
        llm = get_llm_handler()
        generated_posts = llm.generate_posts(
            existing_posts=existing_posts,
            count=generate_count,
            style_instructions=style_instructions
        )

        if not generated_posts:
            return {
                "success": False,
                "error": "Failed to generate posts",
                "action": self.get_action_name()
            }

        return {
            "success": True,
            "action": self.get_action_name(),
            "handle": handle,
            "fetched_count": len(existing_posts),
            "generated_posts": generated_posts,
            "generated_count": len(generated_posts)
        }
