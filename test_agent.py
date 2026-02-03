#!/usr/bin/env python3
"""
Simple test script for the agent API
"""
import asyncio
import json
import aiohttp

async def test_agent():
    url = "http://localhost:8000/run"
    
    # Test payload
    payload = {
        "prompt": "Write a simple 'Hello, World!' program in Python",
        "backend": "local",  # Change this to test different backends
        "options": {
            "temperature": 0.2,
            "max_tokens": 200
        }
    }
    
    async with aiohttp.ClientSession() as session:
        try:
            async with session.post(url, json=payload) as response:
                result = await response.json()
                print("Response:")
                print(json.dumps(result, indent=2))
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_agent())