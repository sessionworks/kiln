# Kiln Agent

A Kubernetes-deployable LLM agent that supports both lightweight cloud-based and full local inference modes.

## Overview

Kiln Agent provides two deployment modes:

1. **Lightweight Pod**
   - Runs external LLM APIs (Gemini, Qwen, OpenCode)
   - No local model serving
   - Minimal CPU/RAM footprint
   - Acts as a task runner / code agent

2. **Full Pod**
   - Includes vLLM for local inference
   - Uses Qwen models locally
   - Higher resource usage
   - Same external interface as lightweight pod

## Architecture

```
Client
  |
  v
Agent API (FastAPI)
  |
  +-- External LLM (Gemini / OpenCode)  [Lightweight]
  |
  +-- vLLM (Qwen models)                [Full]
```

## API

### POST /run

Request:
```json
{
  "prompt": "Generate a Helm chart for nginx",
  "backend": "local | gemini | qwen | opencode",
  "options": {
    "temperature": 0.2,
    "max_tokens": 2048
  }
}
```

Response:
```json
{
  "output": "...",
  "backend_used": "local",
  "tokens": {
    "prompt": 123,
    "completion": 456
  }
}
```

## Deployment

### Using Helm

#### Lightweight Mode
```bash
helm install my-agent ./helm-charts/charts/agent \
  --set mode=lightweight \
  --set agent.image=your-agent-image:tag
```

#### Full Mode
```bash
helm install my-agent ./helm-charts/charts/agent \
  --set mode=full \
  --set vllm.enabled=true \
  --set agent.image=your-agent-image:tag
```

## Configuration

The agent can be configured via environment variables:

- `MODE`: Either "lightweight" or "full"
- `VLLM_ENDPOINT`: Endpoint for local vLLM service (when in full mode)
- `GEMINI_API_KEY`: API key for Google Gemini (when in lightweight mode)
- `QWEN_API_KEY`: API key for Qwen API (when in lightweight mode)
- `LOCAL_MODEL`: Model name to use with local vLLM (default: "Qwen/Qwen2.5-Coder-7B-Instruct")
- `QWEN_MODEL`: Model name to use with Qwen API (default: "qwen-max")

## Development

To run the agent locally:

```bash
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

## Testing

A simple test script is provided in `test_agent.py`.

## Security

API keys should be stored in Kubernetes secrets and mounted as environment variables in production deployments.