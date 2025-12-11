"""
Flask Server for Bluesky AI Bot
Receives natural language requests and executes Bluesky actions
"""

import os
from flask import Flask, request, jsonify
from dotenv import load_dotenv

from llm_handler import get_llm_handler
from bsky_client import get_bsky_client
from agents import AGENTS

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)

# Configuration
FLASK_PORT = int(os.getenv('FLASK_PORT', 5000))
FLASK_DEBUG = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'


@app.route('/', methods=['GET'])
def index():
    """Health check and info endpoint"""
    return jsonify({
        "service": "Bluesky AI Bot Server",
        "status": "running",
        "version": "1.0.0",
        "endpoints": {
            "/": "This info page",
            "/health": "Health check",
            "/help": "List available agents",
            "/v1/chat/completions": "Main endpoint for processing requests"
        }
    })


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "bluesky": "ready",
        "llm": "ready"
    })


@app.route('/help', methods=['GET'])
def help_endpoint():
    """List available agents and their capabilities"""
    agents_info = []
    for agent in AGENTS:
        agents_info.append({
            "action": agent.get_action_name(),
            "description": agent.__class__.__doc__.strip() if agent.__class__.__doc__ else "No description"
        })

    return jsonify({
        "service": "Bluesky AI Bot Server",
        "available_actions": agents_info,
        "example_requests": [
            {
                "request": "Post this on bsky: Hello World!",
                "action": "CREATE_POST"
            },
            {
                "request": "Pull 100 posts from @juniperbevensee.bsky.social",
                "action": "FETCH_POSTS"
            },
            {
                "request": "Pull 100 posts from @juniperbevensee.bsky.social and use them to generate 10 new potential posts in her voice",
                "action": "GENERATE_POSTS"
            },
            {
                "request": "Get profile for @juniperbevensee.bsky.social",
                "action": "GET_PROFILE"
            }
        ]
    })


@app.route('/v1/chat/completions', methods=['POST'])
def chat_completions():
    """
    Main endpoint for processing natural language requests
    Compatible with OpenAI chat completions format
    """
    try:
        # Parse request
        data = request.get_json()

        if not data or 'messages' not in data:
            return jsonify({
                "error": "Invalid request format. Expected 'messages' field."
            }), 400

        messages = data['messages']

        # Extract the latest user message
        user_message = None
        for msg in reversed(messages):
            if msg.get('role') == 'user':
                user_message = msg.get('content', '').strip()
                break

        if not user_message:
            return jsonify({
                "error": "No user message found in request"
            }), 400

        print(f"\n{'='*60}")
        print(f"📨 Received request: {user_message}")
        print(f"{'='*60}\n")

        # Step 1: Interpret the request using LLM
        print("🤖 Interpreting request...")
        llm = get_llm_handler()
        interpretation = llm.interpret_request(user_message)

        action = interpretation.get('action', 'UNKNOWN')
        parameters = interpretation.get('parameters', {})

        print(f"✓ Interpreted action: {action}")
        print(f"✓ Parameters: {parameters}\n")

        if action == 'UNKNOWN':
            error_msg = interpretation.get('error', 'Could not understand request')
            return jsonify({
                "error": error_msg,
                "interpretation": interpretation
            }), 400

        # Step 2: Find and execute the appropriate agent
        agent = None
        for a in AGENTS:
            if a.can_handle(action):
                agent = a
                break

        if not agent:
            return jsonify({
                "error": f"No agent found to handle action: {action}",
                "interpretation": interpretation
            }), 400

        print(f"🎯 Executing {action}...")

        # Initialize Bluesky client (authenticate if needed)
        bsky = get_bsky_client()
        if not bsky.authenticated:
            auth_success = bsky.authenticate()
            if not auth_success:
                return jsonify({
                    "error": "Failed to authenticate with Bluesky. Check your credentials in .env file."
                }), 500

        # Execute the agent
        result = agent.execute(parameters)

        print(f"\n{'='*60}")
        if result.get('success'):
            print(f"✓ SUCCESS: {action} completed")
        else:
            print(f"✗ FAILED: {result.get('error', 'Unknown error')}")
        print(f"{'='*60}\n")

        # Step 3: Format response in OpenAI-compatible format
        if result.get('success'):
            # Create a human-readable summary of the result
            summary = format_result_summary(action, result)

            response = {
                "id": "chatcmpl-bsky",
                "object": "chat.completion",
                "created": 1234567890,
                "model": "bsky-bot",
                "choices": [
                    {
                        "index": 0,
                        "message": {
                            "role": "assistant",
                            "content": summary
                        },
                        "finish_reason": "stop"
                    }
                ],
                "usage": {
                    "prompt_tokens": 0,
                    "completion_tokens": 0,
                    "total_tokens": 0
                },
                "result": result  # Include full result data
            }

            return jsonify(response)

        else:
            # Return error response
            return jsonify({
                "error": result.get('error', 'Action failed'),
                "result": result
            }), 500

    except Exception as e:
        print(f"✗ Server error: {str(e)}")
        import traceback
        traceback.print_exc()

        return jsonify({
            "error": f"Server error: {str(e)}"
        }), 500


def format_result_summary(action: str, result: dict) -> str:
    """Format the result into a human-readable summary"""

    if action == "CREATE_POST":
        post = result.get('post', {})
        return f"✓ Post created successfully!\n\nText: {post.get('text', '')}\nURI: {post.get('uri', '')}"

    elif action == "FETCH_POSTS":
        count = result.get('count', 0)
        handle = result.get('handle', '')
        posts = result.get('posts', [])

        summary = f"✓ Fetched {count} posts from @{handle}\n\n"

        if posts:
            summary += "Recent posts:\n"
            for i, post in enumerate(posts[:5], 1):  # Show first 5
                text = post.get('text', '')[:100]  # Truncate long posts
                likes = post.get('like_count', 0)
                summary += f"\n{i}. {text}... (👍 {likes})"

        return summary

    elif action == "GENERATE_POSTS":
        generated = result.get('generated_posts', [])
        count = result.get('generated_count', 0)
        handle = result.get('handle', '')

        summary = f"✓ Generated {count} new posts based on @{handle}'s style\n\n"
        for i, post in enumerate(generated, 1):
            summary += f"\n{i}. {post}\n"

        return summary

    elif action == "GET_PROFILE":
        profile = result.get('profile', {})
        handle = result.get('handle', '')

        summary = f"✓ Profile for @{handle}\n\n"
        summary += f"Display Name: {profile.get('display_name', 'N/A')}\n"
        summary += f"Description: {profile.get('description', 'N/A')}\n"
        summary += f"Followers: {profile.get('followers_count', 0)}\n"
        summary += f"Following: {profile.get('follows_count', 0)}\n"
        summary += f"Posts: {profile.get('posts_count', 0)}"

        return summary

    else:
        return f"✓ Action {action} completed successfully"


if __name__ == '__main__':
    print(f"""
╔══════════════════════════════════════════════════════════╗
║                                                          ║
║         🦋 Bluesky AI Bot Server                        ║
║                                                          ║
║  Flask server with LLM-powered Bluesky integration      ║
║                                                          ║
╚══════════════════════════════════════════════════════════╝

Starting server on http://localhost:{FLASK_PORT}
Debug mode: {FLASK_DEBUG}

Endpoints:
  GET  /              - Service info
  GET  /health        - Health check
  GET  /help          - List available actions
  POST /v1/chat/completions - Process requests

Press CTRL+C to stop the server
""")

    app.run(
        host='0.0.0.0',
        port=FLASK_PORT,
        debug=FLASK_DEBUG
    )
