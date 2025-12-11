"""
Bluesky Client Wrapper
Handles authentication and interactions with Bluesky via atproto SDK
"""

import os
from typing import List, Dict, Optional
from atproto import Client
from dotenv import load_dotenv

load_dotenv()


class BskyClient:
    def __init__(self):
        self.client = None
        self.authenticated = False

    def authenticate(self) -> bool:
        """Authenticate with Bluesky using credentials from .env"""
        try:
            handle = os.getenv('BSKY_HANDLE')
            password = os.getenv('BSKY_PASSWORD')

            if not handle or not password:
                raise ValueError("BSKY_HANDLE and BSKY_PASSWORD must be set in .env file")

            self.client = Client()
            self.client.login(handle, password)
            self.authenticated = True
            print(f"✓ Authenticated as {handle}")
            return True

        except Exception as e:
            print(f"✗ Authentication failed: {str(e)}")
            self.authenticated = False
            return False

    def ensure_authenticated(self):
        """Ensure client is authenticated before operations"""
        if not self.authenticated or not self.client:
            self.authenticate()

    def create_post(self, text: str) -> Dict:
        """
        Create a post on Bluesky

        Args:
            text: The text content of the post

        Returns:
            Dict with success status and post details
        """
        self.ensure_authenticated()

        try:
            post = self.client.send_post(text=text)
            return {
                "success": True,
                "post": {
                    "uri": post.uri,
                    "cid": post.cid,
                    "text": text
                }
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def get_author_posts(self, actor: str, limit: int = 100) -> Dict:
        """
        Fetch posts from a specific author

        Args:
            actor: The handle or DID of the author (e.g., 'juniperbevensee.bsky.social')
            limit: Number of posts to fetch (default: 100)

        Returns:
            Dict with success status and list of posts
        """
        self.ensure_authenticated()

        try:
            feed = self.client.get_author_feed(actor=actor, limit=limit)

            posts = []
            for feed_item in feed.feed:
                post = feed_item.post
                posts.append({
                    "uri": post.uri,
                    "cid": post.cid,
                    "text": post.record.text,
                    "created_at": post.record.created_at,
                    "author": {
                        "handle": post.author.handle,
                        "display_name": post.author.display_name
                    },
                    "like_count": post.like_count or 0,
                    "repost_count": post.repost_count or 0,
                    "reply_count": post.reply_count or 0
                })

            return {
                "success": True,
                "posts": posts,
                "count": len(posts)
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "posts": []
            }

    def get_profile(self, actor: str) -> Dict:
        """
        Get profile information for an actor

        Args:
            actor: The handle or DID of the user

        Returns:
            Dict with profile information
        """
        self.ensure_authenticated()

        try:
            profile = self.client.get_profile(actor=actor)
            return {
                "success": True,
                "profile": {
                    "handle": profile.handle,
                    "display_name": profile.display_name,
                    "description": profile.description,
                    "followers_count": profile.followers_count,
                    "follows_count": profile.follows_count,
                    "posts_count": profile.posts_count
                }
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


# Singleton instance
_bsky_client = None

def get_bsky_client() -> BskyClient:
    """Get or create singleton Bluesky client instance"""
    global _bsky_client
    if _bsky_client is None:
        _bsky_client = BskyClient()
    return _bsky_client
