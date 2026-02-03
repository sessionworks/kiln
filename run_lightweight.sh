#!/bin/bash

# Script to run the Kiln Agent in lightweight mode

echo "Starting Kiln Agent in lightweight mode..."

# Set the mode to lightweight
export MODE="lightweight"

# Check if we have an API key set for either Gemini or Qwen
if [ -z "$GEMINI_API_KEY" ] && [ -z "$QWEN_API_KEY" ]; then
    echo "Warning: No API key found. Please set either GEMINI_API_KEY or QWEN_API_KEY environment variable."
    echo "For example:"
    echo "export GEMINI_API_KEY='your_api_key_here'"
    echo "or"
    echo "export QWEN_API_KEY='your_api_key_here'"
    echo ""
    echo "Using mock backend for demonstration purposes..."
fi

# Install dependencies
pip install -r requirements.txt

# Start the agent
uvicorn main:app --host 0.0.0.0 --port 8000 --reload