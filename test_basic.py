import sys
import os
sys.path.insert(0, os.path.abspath('.'))

def test_imports():
    """Test that all modules can be imported without errors"""
    try:
        from main import app
        print("✓ Main app imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import main app: {e}")
        return False
    
    try:
        from backends.adapters import get_backend_adapter, LocalVLLMAdapter, GeminiAdapter, QwenAPIAdapter, OpenCodeAdapter
        print("✓ Backend adapters imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import backend adapters: {e}")
        return False
    
    try:
        import fastapi
        import pydantic
        print("✓ Dependencies imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import dependencies: {e}")
        return False
    
    return True

def test_basic_functionality():
    """Test basic functionality without external dependencies"""
    try:
        # Test the adapter factory function
        from backends.adapters import get_backend_adapter
        adapter = get_backend_adapter("opencode")  # This should work without external deps
        if adapter:
            print("✓ OpenCode adapter created successfully")
        else:
            print("✗ Failed to create OpenCode adapter")
            return False

        # Test the adapter execution (this will use mock implementation)
        import asyncio

        async def test_execute():
            result = await adapter.execute("Test prompt", {"temperature": 0.5})
            return result

        result = asyncio.run(test_execute())
        print(f"✓ Adapter execution worked: {result}")

    except Exception as e:
        print(f"✗ Error in basic functionality test: {e}")
        return False

    return True

if __name__ == "__main__":
    print("Testing Kiln Agent...")
    
    if test_imports():
        print("\nAll imports successful!")
    else:
        print("\nImport tests failed!")
        sys.exit(1)
    
    if test_basic_functionality():
        print("\nBasic functionality tests passed!")
    else:
        print("\nBasic functionality tests failed!")
        sys.exit(1)
    
    print("\nAll tests passed! ✓")