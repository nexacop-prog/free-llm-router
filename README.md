# Free LLM Router

Free LLM router with automatic fallback between providers. No credit card required.

## Providers (Free Tiers)

| Provider | RPM | Daily Limit | Models |
|----------|-----|-------------|--------|
| Groq | 30 | Unlimited | llama-3.1-8b-instant |
| Together AI | 3 | 1,000 | Llama-3.2-3B |
| DeepInfra | 60 | Unlimited | Llama-3.1-8B |

## Setup

```bash
pip install -e .
```

Create `.env` file:
```bash
GROQ_API_KEY=your_groq_key
TOGETHER_API_KEY=your_together_key
DEEPINFRA_API_KEY=your_deepinfra_key
```

Get free API keys:
- Groq: https://console.groq.com/keys
- Together AI: https://api.together.ai/settings/api-keys
- DeepInfra: https://deepinfra.com/dashboard

## Usage

### CLI
```bash
# Check provider status
python -m src.cli --health

# Chat with auto-fallback
python -m src.cli "Hello world"

# With system prompt
python -m src.cli "Explain code" --system "You are a senior developer"
```

### API Server
```bash
python -m src.api
```

Endpoints:
- `GET /health` - Check provider status
- `POST /chat` - Send prompt

Request:
```json
{
  "prompt": "Hello world",
  "system": "You are helpful"
}
```

Response:
```json
{
  "provider": "groq",
  "model": "llama-3.1-8b-instant",
  "content": "Hello! How can I help you?"
}
```

## Architecture

- `src/router.py` - Core routing with rate limit tracking
- `src/cli.py` - Command-line interface
- `src/api.py` - FastAPI webhook server

The router automatically tries providers in order, skipping any that are rate-limited. Falls back through all configured providers until one succeeds.
