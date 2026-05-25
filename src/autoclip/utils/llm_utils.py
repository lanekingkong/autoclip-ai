"""
AutoClip AI - LLM Utilities
Unified interface for multiple LLM providers (OpenAI, Anthropic, local models).
"""

import asyncio
from typing import Optional, Any
from loguru import logger

from autoclip.core.config import AutoClipConfig, LLMConfig


class LLMClient:
    """
    Unified LLM client supporting multiple providers.
    
    Providers:
        - openai: OpenAI GPT-4, GPT-4o, GPT-3.5
        - anthropic: Claude 3 Opus, Sonnet, Haiku
        - local: Ollama, LM Studio, vLLM compatible endpoints
        - custom: Any OpenAI-compatible API
    """
    
    def __init__(self, config: AutoClipConfig):
        self.config = config
        self.llm_config = config.llm
        self._client = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize the appropriate LLM client based on provider."""
        provider = self.llm_config.provider
        
        if provider == "openai":
            import openai
            self._client = openai.AsyncOpenAI(
                api_key=self.llm_config.api_key or None,
                base_url=self.llm_config.api_base,
                timeout=self.llm_config.timeout,
            )
        elif provider == "anthropic":
            import anthropic
            self._client = anthropic.AsyncAnthropic(
                api_key=self.llm_config.api_key or None,
            )
        elif provider in ("local", "custom"):
            import openai
            self._client = openai.AsyncOpenAI(
                api_key="not-needed",
                base_url=self.llm_config.api_base or "http://localhost:11434/v1",
                timeout=self.llm_config.timeout,
            )
        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")
    
    async def chat(
        self,
        messages: list[dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        response_format: Optional[dict] = None,
    ) -> str:
        """
        Send a chat completion request to the LLM.
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Override default temperature (0.0-2.0)
            max_tokens: Override default max tokens
            response_format: Optional format specification (e.g., {"type": "json_object"})
            
        Returns:
            The LLM's response text
        """
        temp = temperature if temperature is not None else self.llm_config.temperature
        tokens = max_tokens if max_tokens is not None else self.llm_config.max_tokens
        
        provider = self.llm_config.provider
        
        try:
            if provider in ("openai", "local", "custom"):
                kwargs = {
                    "model": self.llm_config.model,
                    "messages": messages,
                    "temperature": temp,
                    "max_tokens": tokens,
                }
                if response_format:
                    kwargs["response_format"] = response_format
                    
                response = await self._client.chat.completions.create(**kwargs)
                return response.choices[0].message.content or ""
            
            elif provider == "anthropic":
                # Extract system message if present
                system_msg = ""
                user_messages = []
                for msg in messages:
                    if msg["role"] == "system":
                        system_msg = msg["content"]
                    else:
                        user_messages.append(msg)
                
                response = await self._client.messages.create(
                    model=self.llm_config.model,
                    system=system_msg if system_msg else None,
                    messages=user_messages,
                    temperature=temp,
                    max_tokens=tokens,
                )
                return response.content[0].text
            
        except Exception as e:
            logger.error(f"LLM chat failed: {e}")
            raise
    
    async def chat_with_json_output(
        self,
        messages: list[dict[str, str]],
        temperature: Optional[float] = None,
    ) -> dict:
        """
        Send a chat request and parse response as JSON.
        
        Args:
            messages: Chat messages
            temperature: Optional temperature override
            
        Returns:
            Parsed JSON response as dict
        """
        import json
        
        provider = self.llm_config.provider
        
        if provider in ("openai", "local", "custom"):
            response = await self.chat(
                messages,
                temperature=temperature,
                response_format={"type": "json_object"},
            )
        else:
            # For providers without JSON mode, add instruction to messages
            messages.append({
                "role": "system",
                "content": "You must respond with valid JSON only. No other text."
            })
            response = await self.chat(messages, temperature=temperature)
        
        try:
            # Extract JSON from possible markdown code blocks
            if "```json" in response:
                response = response.split("```json")[1].split("```")[0]
            elif "```" in response:
                response = response.split("```")[1].split("```")[0]
            
            return json.loads(response.strip())
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {e}")
            logger.debug(f"Raw response: {response}")
            raise
    
    async def embed(
        self,
        texts: list[str],
        model: str = "text-embedding-3-small",
    ) -> list[list[float]]:
        """
        Generate embeddings for a list of texts.
        
        Args:
            texts: List of strings to embed
            model: Embedding model name
            
        Returns:
            List of embedding vectors
        """
        provider = self.llm_config.provider
        
        if provider in ("openai", "local", "custom"):
            response = await self._client.embeddings.create(
                model=model,
                input=texts,
            )
            return [d.embedding for d in response.data]
        else:
            logger.warning(f"Embeddings not directly supported for {provider}")
            return []


def create_system_prompt(role: str, context: str = "") -> dict:
    """
    Create a standardized system prompt message.
    
    Args:
        role: The role description for the LLM
        context: Additional context information
        
    Returns:
        System message dict
    """
    prompt = (
        f"You are {role} in the AutoClip AI video production system. "
        f"Your responses should be precise, creative, and structured for downstream processing."
    )
    if context:
        prompt += f"\n\nContext: {context}"
    
    return {"role": "system", "content": prompt}


def create_user_message(prompt: str) -> dict:
    """Create a standardized user message."""
    return {"role": "user", "content": prompt}


async def retry_async(
    func,
    *args,
    max_retries: int = 3,
    base_delay: float = 1.0,
    **kwargs,
) -> Any:
    """
    Retry an async function with exponential backoff.
    
    Args:
        func: Async function to retry
        *args: Positional arguments for func
        max_retries: Maximum number of retry attempts
        base_delay: Base delay in seconds for exponential backoff
        **kwargs: Keyword arguments for func
        
    Returns:
        Result of the function call
    """
    for attempt in range(max_retries):
        try:
            return await func(*args, **kwargs)
        except Exception as e:
            if attempt == max_retries - 1:
                raise
            wait_time = base_delay * (2 ** attempt)
            logger.warning(
                f"Attempt {attempt + 1}/{max_retries} failed: {e}. "
                f"Retrying in {wait_time:.1f}s..."
            )
            await asyncio.sleep(wait_time)
    
    # This should never be reached due to raise above
    raise RuntimeError("Max retries exceeded")