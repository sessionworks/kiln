from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Dict, Any, Optional
import os
import logging
from backends.adapters import get_backend_adapter

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Kiln Agent API",
    description="API for running LLM-backed tasks in Kubernetes pods",
    version="1.0.0"
)

# Request model
class RunRequest(BaseModel):
    prompt: str
    backend: str = "local"  # local, gemini, qwen, opencode
    options: Optional[Dict[str, Any]] = None

# Response model
class TokenUsage(BaseModel):
    prompt: int
    completion: int
    total: Optional[int] = None

class RunResponse(BaseModel):
    output: str
    backend_used: str
    tokens: Optional[TokenUsage] = None

@app.post("/run", response_model=RunResponse)
async def run_task(request: RunRequest):
    """
    Run a task using the specified backend
    """
    logger.info(f"Received request with backend: {request.backend}")
    
    # Get the appropriate backend adapter
    try:
        adapter = get_backend_adapter(request.backend)
        if adapter is None:
            raise HTTPException(status_code=400, detail=f"Backend '{request.backend}' not supported")
        
        # Execute the request
        result = await adapter.execute(request.prompt, request.options or {})
        
        return RunResponse(
            output=result.get('output', ''),
            backend_used=request.backend,
            tokens=result.get('tokens')
        )
    except Exception as e:
        logger.error(f"Error processing request: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)