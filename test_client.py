#!/usr/bin/env python3
"""
Test client for Bluesky AI Bot Server
Provides simple examples of how to interact with the server
"""

import requests
import json
import sys


def send_request(message: str, base_url: str = "http://localhost:5000"):
    """Send a request to the Bluesky bot server"""
    print(f"\n{'='*60}")
    print(f"📤 Sending request: {message}")
    print(f"{'='*60}\n")

    try:
        response = requests.post(
            f"{base_url}/v1/chat/completions",
            json={
                "messages": [
                    {"role": "user", "content": message}
                ]
            },
            timeout=120  # 2 minutes timeout for long operations
        )

        print(f"Status Code: {response.status_code}\n")

        if response.status_code == 200:
            result = response.json()

            # Extract the assistant's message if in OpenAI format
            if 'choices' in result and len(result['choices']) > 0:
                content = result['choices'][0]['message']['content']
                print("📥 Response:")
                print(content)

                # Also print the full result if present
                if 'result' in result:
                    print("\n📊 Full Result Data:")
                    print(json.dumps(result['result'], indent=2))
            else:
                print("📥 Response:")
                print(json.dumps(result, indent=2))
        else:
            print("❌ Error:")
            try:
                print(json.dumps(response.json(), indent=2))
            except:
                print(response.text)

        print(f"\n{'='*60}\n")
        return response

    except requests.exceptions.ConnectionError:
        print("❌ ERROR: Could not connect to server.")
        print("Make sure the Flask server is running on http://localhost:5000")
        print("Start it with: python app.py")
        sys.exit(1)
    except requests.exceptions.Timeout:
        print("❌ ERROR: Request timed out.")
        print("The operation took too long. This might happen with large requests.")
        sys.exit(1)
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        sys.exit(1)


def main():
    """Run example tests"""
    print("""
╔══════════════════════════════════════════════════════════╗
║                                                          ║
║         🧪 Bluesky AI Bot Server Test Client           ║
║                                                          ║
╚══════════════════════════════════════════════════════════╝
    """)

    # Check if server is running
    try:
        response = requests.get("http://localhost:5000/health", timeout=5)
        if response.status_code == 200:
            print("✅ Server is running!\n")
        else:
            print("⚠️  Server responded but may not be healthy\n")
    except:
        print("❌ Server is not running!")
        print("Please start the server with: python app.py\n")
        sys.exit(1)

    # If a custom message is provided as argument, use it
    if len(sys.argv) > 1:
        custom_message = " ".join(sys.argv[1:])
        send_request(custom_message)
        return

    # Otherwise, run examples
    print("Running example requests...\n")

    # Example 1: Get help
    print("Example 1: Get available actions")
    response = requests.get("http://localhost:5000/help")
    print(json.dumps(response.json(), indent=2))
    print(f"\n{'='*60}\n")

    # Example 2: Get profile
    print("Example 2: Get profile information")
    send_request("Get profile for @juniperbevensee.bsky.social")

    # Example 3: Fetch posts (commented out by default to avoid rate limits)
    # print("Example 3: Fetch posts")
    # send_request("Pull 10 posts from @juniperbevensee.bsky.social")

    # Example 4: Create post (commented out by default to avoid accidental posting)
    # print("Example 4: Create a post")
    # send_request("Post this on bsky: Test post from AI bot! 🤖")

    # Example 5: Generate posts (commented out by default)
    # print("Example 5: Generate posts")
    # send_request("Pull 50 posts from @juniperbevensee.bsky.social and generate 5 new posts in her style")

    print("✅ Tests complete!")
    print("\nTo test with a custom message, run:")
    print("  python test_client.py 'your message here'")


if __name__ == "__main__":
    main()
