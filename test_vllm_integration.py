import sys
import os
sys.path.insert(0, os.path.abspath('.'))

def test_vllm_adapter():
    """Test the vLLM adapter without actually connecting to vLLM"""
    try:
        # Mock the openai module to avoid needing torch
        import unittest.mock
        import openai
        
        # Create a mock response for the vLLM client
        class MockChatCompletions:
            def __init__(self):
                pass
                
            async def create(self, model, messages, temperature, max_tokens):
                # Mock response object
                class MockChoice:
                    def __init__(self):
                        class MockMessage:
                            content = "Mocked vLLM response to: " + messages[0]["content"]
                        self.message = MockMessage()
                
                class MockUsage:
                    prompt_tokens = 10
                    completion_tokens = 20
                
                class MockResponse:
                    def __init__(self):
                        self.choices = [MockChoice()]
                        self.usage = MockUsage()
                
                return MockResponse()
        
        class MockChat:
            def __init__(self):
                self.completions = MockChatCompletions()
        
        class MockClient:
            def __init__(self, base_url=None, api_key=None):
                self.chat = MockChat()
        
        # Temporarily replace the openai client
        original_client = openai.AsyncOpenAI
        openai.AsyncOpenAI = MockClient
        
        # Now test the vLLM adapter
        from backends.adapters import LocalVLLMAdapter
        
        # Set environment variables for the test
        os.environ["VLLM_ENDPOINT"] = "http://mock-vllm:8000/v1"
        os.environ["LOCAL_MODEL"] = "Qwen/Qwen2.5-Coder-7B-Instruct"
        
        adapter = LocalVLLMAdapter()
        print("✓ LocalVLLM adapter created successfully")
        
        # Test execution
        import asyncio
        
        async def test_execute():
            result = await adapter.execute("Test prompt for vLLM", {"temperature": 0.5, "max_tokens": 100})
            return result
        
        result = asyncio.run(test_execute())
        print(f"✓ vLLM adapter execution worked: {result}")
        
        # Restore original client
        openai.AsyncOpenAI = original_client
        
        return True
    except Exception as e:
        print(f"✗ Error in vLLM adapter test: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_api_endpoint():
    """Test the API endpoint functionality"""
    try:
        from main import app, RunRequest
        from fastapi.testclient import TestClient
        
        client = TestClient(app)
        
        # Test the health endpoint
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "healthy"}
        print("✓ Health endpoint works correctly")
        
        # Test the run endpoint with mocked backend
        # Since we can't actually call the backends without API keys, we'll test validation
        response = client.post("/run", json={
            "prompt": "Say hello",
            "backend": "opencode",
            "options": {"temperature": 0.7}
        })
        
        # This should work since opencode is mocked
        assert response.status_code == 200
        result = response.json()
        assert "output" in result
        assert "backend_used" in result
        print(f"✓ Run endpoint works correctly with opencode backend")
        
        return True
    except ImportError:
        print("! Skipping API endpoint test (TestClient not available)")
        return True  # Skip this test if TestClient is not available
    except Exception as e:
        print(f"✗ Error in API endpoint test: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("Testing vLLM Integration...")
    
    if test_vllm_adapter():
        print("\nvLLM adapter tests passed!")
    else:
        print("\nvLLM adapter tests failed!")
        sys.exit(1)
    
    if test_api_endpoint():
        print("\nAPI endpoint tests passed!")
    else:
        print("\nAPI endpoint tests failed!")
        sys.exit(1)
    
    print("\nAll vLLM integration tests passed! ✓")