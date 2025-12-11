"""
Agent handlers for different Bluesky actions
"""

from .base_agent import BaseAgent
from .create_post_agent import CreatePostAgent
from .fetch_posts_agent import FetchPostsAgent
from .generate_posts_agent import GeneratePostsAgent
from .get_profile_agent import GetProfileAgent

# Register all agents
AGENTS = [
    CreatePostAgent(),
    FetchPostsAgent(),
    GeneratePostsAgent(),
    GetProfileAgent()
]

__all__ = ['BaseAgent', 'AGENTS']
