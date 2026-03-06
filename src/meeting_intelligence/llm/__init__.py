from ..config import Config
from .base import LLMClient, LLMResponse
from .llama_client import LlamaClient
from .anthropic_client import AnthropicClient
from .gemini_client import GeminiClient

def get_llm_client(config: Config) -> LLMClient:
    """Factory: return the right backend based on config.backend."""
    if config.backend == "anthropic":
        return AnthropicClient(config)
    elif config.backend == "local":
        return LlamaClient(config)
    elif config.backend == "gemini":
        return GeminiClient(config)
    else:
        raise ValueError(f"Unknown backend: {config.backend!r}")


__all__ = ["get_llm_client", "LLMClient", "LLMResponse"]
