"""
Backend adapters for different LLM providers
"""
import abc
import os
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class BackendAdapter(abc.ABC):
    """Abstract base class for backend adapters"""
    
    @abc.abstractmethod
    async def execute(self, prompt: str, options: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a prompt with the given options"""
        pass

class LocalVLLMAdapter(BackendAdapter):
    """Adapter for local vLLM backend"""

    def __init__(self):
        import openai
        # Use the local vLLM endpoint
        self.client = openai.AsyncOpenAI(
            base_url=os.getenv("VLLM_ENDPOINT", "http://localhost:8000/v1"),
            api_key="EMPTY"  # vLLM typically doesn't require an API key
        )
        self.model = os.getenv("LOCAL_MODEL", "Qwen/Qwen2.5-Coder-7B-Instruct")

    async def execute(self, prompt: str, options: Dict[str, Any]) -> Dict[str, Any]:
        temperature = options.get("temperature", 0.2)
        max_tokens = options.get("max_tokens", 2048)
        stream = options.get("stream", False)

        try:
            if stream:
                # For streaming, we'll collect the response
                response = await self.client.chat.completions.create(
                    model=self.model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=temperature,
                    max_tokens=max_tokens,
                    stream=True
                )

                output_parts = []
                async for chunk in response:
                    if chunk.choices and chunk.choices[0].delta.content:
                        output_parts.append(chunk.choices[0].delta.content)

                output = "".join(output_parts)
            else:
                response = await self.client.chat.completions.create(
                    model=self.model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=temperature,
                    max_tokens=max_tokens
                )

                output = response.choices[0].message.content

            # Extract token usage
            prompt_tokens = 0
            completion_tokens = 0

            if hasattr(response, 'usage'):
                if response.usage:
                    prompt_tokens = getattr(response.usage, 'prompt_tokens', 0)
                    completion_tokens = getattr(response.usage, 'completion_tokens', 0)

            # If no usage info available, estimate
            if prompt_tokens == 0:
                prompt_tokens = len(prompt.split())
            if completion_tokens == 0:
                completion_tokens = len(output.split()) if output else 0

            tokens = {
                "prompt": prompt_tokens,
                "completion": completion_tokens,
                "total": prompt_tokens + completion_tokens
            }

            return {
                "output": output,
                "tokens": tokens
            }
        except Exception as e:
            logger.error(f"Error calling local vLLM: {str(e)}")
            raise

class GeminiAdapter(BackendAdapter):
    """Adapter for Google Gemini API"""

    def __init__(self):
        import google.generativeai as genai

        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY environment variable is required")

        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-pro')

    async def execute(self, prompt: str, options: Dict[str, Any]) -> Dict[str, Any]:
        import google.generativeai as genai
        import asyncio

        temperature = options.get("temperature", 0.2)
        max_output_tokens = options.get("max_tokens", 2048)
        stream = options.get("stream", False)

        try:
            # Note: Gemini API doesn't support async directly, so we'll use a sync call
            # In a real implementation, we'd wrap this in a thread pool
            if stream:
                # For streaming, we'll use the generate_content_async method
                response = await asyncio.get_event_loop().run_in_executor(
                    None,
                    lambda: self.model.generate_content(
                        prompt,
                        generation_config=genai.types.GenerationConfig(
                            temperature=temperature,
                            max_output_tokens=max_output_tokens
                        ),
                        stream=True
                    )
                )

                # Collect streamed content
                output_parts = []
                for chunk in response:
                    output_parts.append(chunk.text)
                output = "".join(output_parts)
            else:
                response = self.model.generate_content(
                    prompt,
                    generation_config=genai.types.GenerationConfig(
                        temperature=temperature,
                        max_output_tokens=max_output_tokens
                    )
                )

                output = response.text

            # Get token counts if available
            prompt_tokens = 0
            completion_tokens = 0

            try:
                # Try to get actual token counts from usage metadata
                if hasattr(response, 'usage_metadata'):
                    usage = response.usage_metadata
                    prompt_tokens = getattr(usage, 'prompt_token_count', 0)
                    completion_tokens = getattr(usage, 'candidates_token_count', 0)
            except:
                # Fallback to estimation
                prompt_tokens = len(prompt.split())
                completion_tokens = len(output.split()) if output else 0

            tokens = {
                "prompt": prompt_tokens,
                "completion": completion_tokens,
                "total": prompt_tokens + completion_tokens
            }

            return {
                "output": output,
                "tokens": tokens
            }
        except Exception as e:
            logger.error(f"Error calling Gemini API: {str(e)}")
            raise

class QwenAPIAdapter(BackendAdapter):
    """Adapter for hosted Qwen API"""

    def __init__(self):
        import openai

        api_key = os.getenv("QWEN_API_KEY")
        base_url = os.getenv("QWEN_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1")

        if not api_key:
            raise ValueError("QWEN_API_KEY environment variable is required")

        self.client = openai.AsyncOpenAI(
            base_url=base_url,
            api_key=api_key
        )
        self.model = os.getenv("QWEN_MODEL", "qwen-max")

    async def execute(self, prompt: str, options: Dict[str, Any]) -> Dict[str, Any]:
        temperature = options.get("temperature", 0.2)
        max_tokens = options.get("max_tokens", 2048)
        stream = options.get("stream", False)

        try:
            if stream:
                response = await self.client.chat.completions.create(
                    model=self.model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=temperature,
                    max_tokens=max_tokens,
                    stream=True
                )

                output_parts = []
                async for chunk in response:
                    if chunk.choices and chunk.choices[0].delta.content:
                        output_parts.append(chunk.choices[0].delta.content)

                output = "".join(output_parts)
            else:
                response = await self.client.chat.completions.create(
                    model=self.model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=temperature,
                    max_tokens=max_tokens
                )

                output = response.choices[0].message.content

            # Extract token usage
            prompt_tokens = 0
            completion_tokens = 0

            if hasattr(response, 'usage'):
                if response.usage:
                    prompt_tokens = getattr(response.usage, 'prompt_tokens', 0)
                    completion_tokens = getattr(response.usage, 'completion_tokens', 0)

            # If no usage info available, estimate
            if prompt_tokens == 0:
                prompt_tokens = len(prompt.split())
            if completion_tokens == 0:
                completion_tokens = len(output.split()) if output else 0

            tokens = {
                "prompt": prompt_tokens,
                "completion": completion_tokens,
                "total": prompt_tokens + completion_tokens
            }

            return {
                "output": output,
                "tokens": tokens
            }
        except Exception as e:
            logger.error(f"Error calling Qwen API: {str(e)}")
            raise

class OpenCodeAdapter(BackendAdapter):
    """Adapter for OpenCode (placeholder - would connect to actual OpenCode API)"""

    def __init__(self):
        # In a real implementation, this would connect to OpenCode API
        # For now, we'll simulate it
        pass

    async def execute(self, prompt: str, options: Dict[str, Any]) -> Dict[str, Any]:
        # Simulate OpenCode API call
        # In a real implementation, this would connect to the actual OpenCode service
        import asyncio

        stream = options.get("stream", False)

        if stream:
            # Simulate streaming response
            output_parts = []
            # Split the prompt into chunks to simulate streaming
            words = prompt.split()
            for i, word in enumerate(words):
                output_parts.append(f"{word} ")
                await asyncio.sleep(0.01)  # Simulate network delay

            output = "[OpenCode Streamed Response] " + "".join(output_parts)
        else:
            # Simulate API call delay
            await asyncio.sleep(0.1)

            # For now, return a mock response
            # In a real implementation, this would call the actual OpenCode API
            output = f"[OpenCode Response] Processing: {prompt[:50]}..."

        tokens = {
            "prompt": len(prompt.split()),
            "completion": len(output.split()),
            "total": len(prompt.split()) + len(output.split())
        }

        return {
            "output": output,
            "tokens": tokens
        }

def get_backend_adapter(backend_type: str) -> Optional[BackendAdapter]:
    """Factory function to get the appropriate backend adapter"""
    adapters = {
        "local": LocalVLLMAdapter,
        "gemini": GeminiAdapter,
        "qwen": QwenAPIAdapter,
        "opencode": OpenCodeAdapter
    }
    
    adapter_class = adapters.get(backend_type)
    if adapter_class:
        try:
            return adapter_class()
        except Exception as e:
            logger.error(f"Failed to initialize {backend_type} adapter: {str(e)}")
            return None
    return None