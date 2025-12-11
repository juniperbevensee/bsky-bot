"""
LLM Handler for LM Studio Integration
Communicates with local LM Studio server for natural language understanding
"""

import os
import requests
from typing import List, Dict, Optional
from dotenv import load_dotenv

load_dotenv()


class LLMHandler:
    def __init__(self):
        self.host = os.getenv('LM_STUDIO_HOST', 'localhost')
        self.port = os.getenv('LM_STUDIO_PORT', '1234')
        self.model = os.getenv('LM_STUDIO_MODEL', 'local-model')
        self.base_url = f"http://{self.host}:{self.port}/v1"

    def chat_completion(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 2000
    ) -> Optional[str]:
        """
        Send a chat completion request to LM Studio

        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Sampling temperature (default: 0.7)
            max_tokens: Maximum tokens to generate (default: 2000)

        Returns:
            The assistant's response text or None if failed
        """
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                json={
                    "model": self.model,
                    "messages": messages,
                    "temperature": temperature,
                    "max_tokens": max_tokens
                },
                timeout=60
            )
            response.raise_for_status()

            result = response.json()
            return result['choices'][0]['message']['content']

        except requests.exceptions.RequestException as e:
            print(f"✗ LLM request failed: {str(e)}")
            return None
        except (KeyError, IndexError) as e:
            print(f"✗ Invalid LLM response format: {str(e)}")
            return None

    def interpret_request(self, user_request: str) -> Dict:
        """
        Interpret user's natural language request to determine action and parameters

        Args:
            user_request: The user's request in natural language

        Returns:
            Dict with action type and extracted parameters
        """
        system_prompt = """You are a request interpreter for a Bluesky bot.
Analyze the user's request and determine what action they want to perform.

Possible actions:
1. CREATE_POST - User wants to create a post on Bluesky
2. FETCH_POSTS - User wants to retrieve posts from an account
3. GENERATE_POSTS - User wants to generate new posts based on existing ones
4. GET_PROFILE - User wants to get profile information

Respond ONLY with a JSON object in this exact format:
{
    "action": "ACTION_NAME",
    "parameters": {
        "key": "value"
    }
}

For CREATE_POST, extract "text" parameter.
For FETCH_POSTS, extract "handle" and "limit" parameters.
For GENERATE_POSTS, extract "handle", "fetch_count", "generate_count", and "style_instructions" parameters.
For GET_PROFILE, extract "handle" parameter.

Example for "post this on bsky: Hello world!":
{
    "action": "CREATE_POST",
    "parameters": {
        "text": "Hello world!"
    }
}

Example for "pull 100 posts from @juniperbevensee.bsky.social":
{
    "action": "FETCH_POSTS",
    "parameters": {
        "handle": "juniperbevensee.bsky.social",
        "limit": 100
    }
}"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_request}
        ]

        response = self.chat_completion(messages, temperature=0.3, max_tokens=500)

        if not response:
            return {
                "action": "UNKNOWN",
                "parameters": {},
                "error": "Failed to get LLM response"
            }

        # Try to parse JSON from response
        try:
            import json
            # Extract JSON from markdown code blocks if present
            if "```json" in response:
                response = response.split("```json")[1].split("```")[0].strip()
            elif "```" in response:
                response = response.split("```")[1].split("```")[0].strip()

            result = json.loads(response)
            return result

        except json.JSONDecodeError as e:
            print(f"✗ Failed to parse LLM response as JSON: {str(e)}")
            print(f"Response was: {response}")
            return {
                "action": "UNKNOWN",
                "parameters": {},
                "error": f"Invalid JSON response: {str(e)}"
            }

    def generate_posts(
        self,
        existing_posts: List[str],
        count: int = 10,
        style_instructions: Optional[str] = None
    ) -> List[str]:
        """
        Generate new posts based on existing posts using LLM

        Args:
            existing_posts: List of existing post texts to learn from
            count: Number of posts to generate
            style_instructions: Additional instructions for post generation

        Returns:
            List of generated post texts
        """
        posts_sample = "\n\n".join(existing_posts[:50])  # Use up to 50 posts as examples

        style_note = style_instructions if style_instructions else "Match the voice, tone, and style of the examples."

        system_prompt = f"""You are a creative post generator for Bluesky.
Generate {count} new, original posts that match the style and voice of the example posts provided.

Guidelines:
- Each post should be unique and original (not copied from examples)
- Match the tone, voice, and topics of the examples
- Keep posts concise and engaging
- {style_note}
- Respond with ONLY the posts, one per line, numbered 1-{count}
- Do not include any other text or explanations

Example posts:
{posts_sample}"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Generate {count} new posts in this style."}
        ]

        response = self.chat_completion(messages, temperature=0.9, max_tokens=2000)

        if not response:
            return []

        # Parse numbered list from response
        generated = []
        for line in response.strip().split('\n'):
            line = line.strip()
            # Remove numbering (e.g., "1. ", "1) ", etc.)
            if line and (line[0].isdigit() or line.startswith('-') or line.startswith('*')):
                # Remove common list prefixes
                cleaned = line.lstrip('0123456789.-*) ').strip()
                if cleaned:
                    generated.append(cleaned)

        return generated[:count]  # Ensure we return exactly the requested count


# Singleton instance
_llm_handler = None

def get_llm_handler() -> LLMHandler:
    """Get or create singleton LLM handler instance"""
    global _llm_handler
    if _llm_handler is None:
        _llm_handler = LLMHandler()
    return _llm_handler
