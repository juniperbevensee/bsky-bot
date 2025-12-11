# 🦋 Bluesky AI Bot Server

A Flask server that receives natural language requests, interprets them via LM Studio, and performs actions using the Bluesky Python SDK.

## Features

- 🤖 **Natural Language Processing**: Uses LM Studio to interpret human language requests
- 🦋 **Bluesky Integration**: Full integration with Bluesky via the atproto Python SDK
- 🔄 **Multi-Step Workflows**: Can perform multiple LLM calls and Bluesky actions in sequence
- 🎯 **Agent-Based Architecture**: Modular design with specialized agents for different actions

## Supported Actions

1. **Create Post** - Post content to Bluesky
2. **Fetch Posts** - Retrieve posts from any Bluesky account
3. **Generate Posts** - Use LLM to generate new posts based on an account's existing style
4. **Get Profile** - Fetch profile information for any Bluesky account

## Prerequisites

- Python 3.8+
- [LM Studio](https://lmstudio.ai/) running locally on port 1234 (or configured port)
- Bluesky account with app password

## Installation

1. **Clone the repository**
   ```bash
   cd bsky-bot
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**
   ```bash
   cp .env.example .env
   ```

   Edit `.env` and add your credentials:
   ```env
   # Bluesky Authentication
   BSKY_HANDLE=your.handle.bsky.social
   BSKY_PASSWORD=your-app-password

   # LM Studio Configuration
   LM_STUDIO_HOST=localhost
   LM_STUDIO_PORT=1234
   LM_STUDIO_MODEL=local-model

   # Flask Configuration
   FLASK_PORT=5000
   FLASK_DEBUG=True
   ```

## Getting a Bluesky App Password

1. Log in to Bluesky
2. Go to Settings → App Passwords
3. Click "Add App Password"
4. Give it a name (e.g., "AI Bot")
5. Copy the generated password to your `.env` file

## Running the Server

1. **Start LM Studio**
   - Open LM Studio
   - Load your preferred model
   - Start the local server (default port: 1234)

2. **Start the Flask server**
   ```bash
   python app.py
   ```

   You should see:
   ```
   ╔══════════════════════════════════════════════════════════╗
   ║                                                          ║
   ║         🦋 Bluesky AI Bot Server                        ║
   ║                                                          ║
   ╚══════════════════════════════════════════════════════════╝

   Starting server on http://localhost:5000
   ```

## API Usage

The server exposes an OpenAI-compatible `/v1/chat/completions` endpoint.

### Endpoints

- `GET /` - Service information
- `GET /health` - Health check
- `GET /help` - List available actions and examples
- `POST /v1/chat/completions` - Main endpoint for processing requests

### Example Requests

#### 1. Create a Post

```bash
curl -X POST http://localhost:5000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {
        "role": "user",
        "content": "Post this on bsky: Hello from my AI bot! 🤖"
      }
    ]
  }'
```

#### 2. Fetch Posts

```bash
curl -X POST http://localhost:5000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {
        "role": "user",
        "content": "Pull 100 posts from @juniperbevensee.bsky.social"
      }
    ]
  }'
```

#### 3. Generate New Posts

```bash
curl -X POST http://localhost:5000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {
        "role": "user",
        "content": "Pull 100 posts from @juniperbevensee.bsky.social and use them to generate 10 new potential posts in her voice"
      }
    ]
  }'
```

#### 4. Get Profile Information

```bash
curl -X POST http://localhost:5000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {
        "role": "user",
        "content": "Get profile information for @juniperbevensee.bsky.social"
      }
    ]
  }'
```

### Using with Python

```python
import requests

def send_request(message):
    response = requests.post(
        'http://localhost:5000/v1/chat/completions',
        json={
            'messages': [
                {'role': 'user', 'content': message}
            ]
        }
    )
    return response.json()

# Example usage
result = send_request("Post this on bsky: Hello World!")
print(result)
```

## Project Structure

```
bsky-bot/
├── app.py                  # Main Flask application
├── bsky_client.py         # Bluesky SDK wrapper
├── llm_handler.py         # LM Studio integration
├── agents/                # Agent implementations
│   ├── __init__.py
│   ├── base_agent.py
│   ├── create_post_agent.py
│   ├── fetch_posts_agent.py
│   ├── generate_posts_agent.py
│   └── get_profile_agent.py
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── .gitignore           # Git ignore rules
└── README.md            # This file
```

## How It Works

1. **Request Reception**: The Flask server receives a natural language request via the `/v1/chat/completions` endpoint

2. **LLM Interpretation**: The request is sent to LM Studio, which interprets the user's intent and extracts:
   - Action type (CREATE_POST, FETCH_POSTS, GENERATE_POSTS, GET_PROFILE)
   - Parameters (handle, text, counts, etc.)

3. **Agent Routing**: The appropriate agent is selected based on the interpreted action

4. **Bluesky Execution**: The agent executes the Bluesky action using the atproto SDK

5. **LLM Follow-up** (if needed): For actions like GENERATE_POSTS, additional LLM calls are made to generate content

6. **Response**: Results are formatted and returned in an OpenAI-compatible format

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `BSKY_HANDLE` | Your Bluesky handle | Required |
| `BSKY_PASSWORD` | Your Bluesky app password | Required |
| `LM_STUDIO_HOST` | LM Studio server host | `localhost` |
| `LM_STUDIO_PORT` | LM Studio server port | `1234` |
| `LM_STUDIO_MODEL` | Model identifier | `local-model` |
| `FLASK_PORT` | Flask server port | `5000` |
| `FLASK_DEBUG` | Enable debug mode | `True` |

## Troubleshooting

### Authentication Issues

If you get authentication errors:
- Verify your `BSKY_HANDLE` is correct (e.g., `yourname.bsky.social`)
- Ensure you're using an **app password**, not your main account password
- Check that your `.env` file is in the project root directory

### LM Studio Connection Issues

If the LLM interpretation fails:
- Ensure LM Studio is running and the server is started
- Verify the port in `.env` matches LM Studio's server port
- Check that a model is loaded in LM Studio

### Post Generation Issues

If post generation produces poor results:
- Try using a more capable model in LM Studio
- Increase the number of posts fetched for better style learning
- Add specific style instructions in your request

## Contributing

Contributions are welcome! Feel free to:
- Add new agents for additional Bluesky features
- Improve LLM prompts for better interpretation
- Add support for rich text, images, and other media
- Enhance error handling and logging

## License

See LICENSE file for details.

## References

- [Bluesky Documentation](https://docs.bsky.app/)
- [atproto Python SDK](https://github.com/MarshalX/atproto)
- [LM Studio](https://lmstudio.ai/)
- [Local Agents Server Pattern](https://github.com/juniperbevensee/local-agents-server)

## Related Resources

- [atproto Python SDK Documentation](https://atproto.blue/en/latest/)
- [AT Protocol Specification](https://atproto.com/)
- [Bluesky API Reference](https://docs.bsky.app/docs/category/http-reference)
