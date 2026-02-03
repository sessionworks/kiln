# Running the Lightweight Model

The Kiln Agent supports a lightweight mode that uses external LLM APIs (like Gemini or Qwen) without requiring local model serving. This mode has minimal CPU/RAM footprint and acts as a task runner/code agent.

## Prerequisites

1. Python 3.8+
2. API key for either:
   - Google Gemini API, or
   - Qwen API (Alibaba Cloud DashScope)

## Setup Instructions

### 1. Create a Virtual Environment

```bash
python3 -m venv kiln_env
source kiln_env/bin/activate  # On Windows: kiln_env\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Set Up Environment Variables

For Google Gemini:
```bash
export GEMINI_API_KEY="your_gemini_api_key_here"
```

For Qwen API:
```bash
export QWEN_API_KEY="your_qwen_api_key_here"
export QWEN_BASE_URL="https://dashscope.aliyuncs.com/compatible-mode/v1"  # Optional, defaults to this
```

### 4. Run the Lightweight Agent

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

## Using the Lightweight Model

Once the server is running, you can send requests to the `/run` endpoint:

### Example Request

```bash
curl -X POST "http://localhost:8000/run" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Write a Python function to calculate factorial",
    "backend": "gemini",
    "options": {
      "temperature": 0.2,
      "max_tokens": 500
    }
  }'
```

### Available Backends

- `gemini`: Google Gemini API
- `qwen`: Qwen API (Alibaba Cloud)
- `opencode`: Mock backend for demonstration

## Testing the Lightweight Model

You can use the provided test script to verify the lightweight model is working:

```bash
python test_lightweight.py
```

## Alternative: Using the Provided Scripts

We've included convenience scripts to run the lightweight model:

1. Make the script executable:
   ```bash
   chmod +x run_lightweight.sh
   ```

2. Run with environment variables:
   ```bash
   GEMINI_API_KEY="your_key_here" ./run_lightweight.sh
   ```
   
   or
   
   ```bash
   QWEN_API_KEY="your_key_here" ./run_lightweight.sh
   ```