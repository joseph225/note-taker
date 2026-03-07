import os
from dataclasses import dataclass, field
from typing import Literal

from dotenv import load_dotenv

load_dotenv()


@dataclass
class Config:
    # Local llama.cpp server settings
    local_base_url: str = "http://localhost:8080/v1"
    local_model: str = "local"
    local_api_key: str = "sk-no-key"  # llama.cpp server ignores this
    local_ctx_size: int = 32768
    local_n_gpu_layers: int = 99

    backend: Literal["anthropic", "local", "gemini"] = "gemini"
    
    anthropic_model: str = "claude-sonnet-4-6"
    anthropic_api_key: str = field(default_factory=lambda: os.getenv("ANTHROPIC_API_KEY", ""))
    
    gemini_model: str = "gemini-3-flash-preview"
    gemini_api_key: str = field(default_factory=lambda: os.getenv("GEMINI_API_KEY", ""))
    deepgram_api_key: str = field(default_factory=lambda: os.getenv("DEEPGRAM_API_KEY", ""))
    # Agent behavior
    max_tokens: int = 8192
    max_context_messages: int = 40  # before compaction triggers
    language: str = "hi"
    deepgram_model: str = "nova-3"

def load_config() -> Config:
    """Load config from environment variables."""
    return Config(
        backend=os.getenv("MIA_BACKEND", "anthropic"),  # type: ignore[arg-type]
        anthropic_model=os.getenv("MIA_ANTHROPIC_MODEL", "claude-sonnet-4-6"),
        anthropic_api_key=os.getenv("ANTHROPIC_API_KEY", ""),
        local_base_url=os.getenv("MIA_LOCAL_BASE_URL", "http://localhost:8080/v1"),
        local_model=os.getenv("MIA_LOCAL_MODEL", "local"),
        local_ctx_size=int(os.getenv("MIA_LOCAL_CTX_SIZE", "32768")),
        local_n_gpu_layers=int(os.getenv("MIA_LOCAL_GPU_LAYERS", "99")),
        max_tokens=int(os.getenv("MIA_MAX_TOKENS", "8192")),
        max_context_messages=int(os.getenv("MIA_MAX_CONTEXT_MESSAGES", "40")),
        gemini_model=os.getenv("MIA_GEMINI_MODEL", "gemini-3-flash-preview"),
        gemini_api_key=os.getenv("GEMINI_API_KEY", ""),
        deepgram_api_key=os.getenv("DEEPGRAM_API_KEY", ""),
        language=os.getenv("MIA_LANGUAGE", "hi"),
        deepgram_model=os.getenv("MIA_DEEPGRAM_MODEL", "nova-3"),
    )
