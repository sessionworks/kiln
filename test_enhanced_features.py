import sys
import os
sys.path.insert(0, os.path.abspath('.'))

def test_enhanced_features():
    """Test enhanced token accounting and streaming functionality"""
    try:
        from backends.adapters import OpenCodeAdapter
        import asyncio
        
        # Test the OpenCode adapter with streaming
        adapter = OpenCodeAdapter()
        
        # Test normal execution
        async def test_normal():
            result = await adapter.execute("Test prompt for normal execution", {"temperature": 0.5})
            return result
        
        result_normal = asyncio.run(test_normal())
        print(f"✓ Normal execution: {result_normal}")
        
        # Test streaming execution
        async def test_streaming():
            result = await adapter.execute("Test prompt for streaming execution", {"temperature": 0.5, "stream": True})
            return result
        
        result_streaming = asyncio.run(test_streaming())
        print(f"✓ Streaming execution: {result_streaming}")
        
        # Verify that tokens dictionary has the 'total' field
        assert "total" in result_normal["tokens"], "Normal execution should have 'total' in tokens"
        assert "total" in result_streaming["tokens"], "Streaming execution should have 'total' in tokens"
        print("✓ Token accounting includes 'total' field")
        
        # Test that total tokens equals prompt + completion
        normal_total = result_normal["tokens"]["total"]
        normal_calc = result_normal["tokens"]["prompt"] + result_normal["tokens"]["completion"]
        assert normal_total == normal_calc, f"Normal: total {normal_total} != prompt {result_normal['tokens']['prompt']} + completion {result_normal['tokens']['completion']}"
        
        streaming_total = result_streaming["tokens"]["total"]
        streaming_calc = result_streaming["tokens"]["prompt"] + result_streaming["tokens"]["completion"]
        assert streaming_total == streaming_calc, f"Streaming: total {streaming_total} != prompt {result_streaming['tokens']['prompt']} + completion {result_streaming['tokens']['completion']}"
        print("✓ Token accounting is mathematically correct")
        
        return True
    except Exception as e:
        print(f"✗ Error in enhanced features test: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_api_with_enhanced_features():
    """Test the API with enhanced features"""
    try:
        from main import app
        from fastapi.testclient import TestClient
        
        client = TestClient(app)
        
        # Test run endpoint with streaming option
        response = client.post("/run", json={
            "prompt": "Say hello in a streaming way",
            "backend": "opencode",
            "options": {"temperature": 0.7, "stream": True}
        })
        
        assert response.status_code == 200
        result = response.json()
        assert "output" in result
        assert "backend_used" in result
        assert "tokens" in result
        assert "total" in result["tokens"], "Response should include total token count"
        print(f"✓ API works with streaming option: {result['backend_used']}")
        
        # Test run endpoint with normal execution
        response = client.post("/run", json={
            "prompt": "Say hello in a normal way",
            "backend": "opencode",
            "options": {"temperature": 0.7, "stream": False}
        })
        
        assert response.status_code == 200
        result = response.json()
        assert "output" in result
        assert "backend_used" in result
        assert "tokens" in result
        assert "total" in result["tokens"], "Response should include total token count"
        print(f"✓ API works with normal execution: {result['backend_used']}")
        
        return True
    except ImportError:
        print("! Skipping API enhanced features test (TestClient not available)")
        return True  # Skip this test if TestClient is not available
    except Exception as e:
        print(f"✗ Error in API enhanced features test: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("Testing Enhanced Features (Token Accounting & Streaming)...")
    
    if test_enhanced_features():
        print("\nEnhanced features tests passed!")
    else:
        print("\nEnhanced features tests failed!")
        sys.exit(1)
    
    if test_api_with_enhanced_features():
        print("\nAPI enhanced features tests passed!")
    else:
        print("\nAPI enhanced features tests failed!")
        sys.exit(1)
    
    print("\nAll enhanced features tests passed! ✓")