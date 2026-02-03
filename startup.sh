#!/bin/bash
# Startup script for the agent

echo "Starting Kiln Agent..."

# Check if running in lightweight or full mode
MODE=${MODE:-"lightweight"}
echo "Mode: $MODE"

# Set default vLLM endpoint
export VLLM_ENDPOINT=${VLLM_ENDPOINT:-"http://localhost:8000/v1"}

# Start the FastAPI application
exec uvicorn main:app --host 0.0.0.0 --port 8000 --workers 1