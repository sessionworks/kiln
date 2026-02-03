#!/usr/bin/env python3
"""
Test script to demonstrate using the lightweight model
"""

import requests
import json
import os

def test_lightweight_backend(backend_type="qwen"):
    """
    Test the lightweight backend by sending a request to the API
    """
    url = "http://localhost:8000/run"
    
    # Define the payload
    payload = {
        "prompt": "Write a simple 'Hello, World!' program in Python",
        "backend": backend_type,
        "options": {
            "temperature": 0.2,
            "max_tokens": 200
        }
    }
    
    headers = {
        "Content-Type": "application/json"
    }
    
    try:
        print(f"Sending request to {backend_type} backend...")
        response = requests.post(url, headers=headers, data=json.dumps(payload))
        
        if response.status_code == 200:
            result = response.json()
            print(f"Success! Backend used: {result['backend_used']}")
            print(f"Output:\n{result['output']}")
            if result.get('tokens'):
                print(f"Tokens used: {result['tokens']}")
        else:
            print(f"Error: {response.status_code} - {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to the API server.")
        print("Make sure you've started the server with: uvicorn main:app --reload --port 8000")
    except Exception as e:
        print(f"Unexpected error: {str(e)}")

if __name__ == "__main__":
    print("Testing lightweight model backends...")
    
    # Test with different backends
    backends = ["qwen", "gemini", "opencode"]
    
    for backend in backends:
        print(f"\n--- Testing {backend} backend ---")
        test_lightweight_backend(backend)