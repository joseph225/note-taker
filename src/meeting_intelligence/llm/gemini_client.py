import os

from google import genai
from google.genai import types

from ..config import Config
from .base import LLMResponse


class GeminiClient:
    """Google Gemini API backend (Gemini Developer API with API key, not Vertex AI)."""

    def __init__(self, config: Config) -> None:
        api_key = (config.gemini_api_key or "").strip()
        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY is required for the Gemini backend. "
                "Get a key at https://aistudio.google.com/apikey and set it in .env. "
                "This app uses the Gemini Developer API (API key), not Vertex AI (OAuth)."
            )
        # Force Gemini API (not Vertex): SDK otherwise may use ADC and hit Vertex, which rejects API keys
        prev_vertex = os.environ.pop("GOOGLE_GENAI_USE_VERTEXAI", None)
        try:
            self._client = genai.Client(api_key=api_key)
        finally:
            if prev_vertex is not None:
                os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = prev_vertex
        self._model_name = config.gemini_model
        self._max_tokens = config.max_tokens

    def _content_to_parts(self, raw: str | list[dict]) -> list[types.Part]:
        """Convert a message content (string or list of blocks) to Gemini Part list."""
        if isinstance(raw, str):
            return [types.Part.from_text(text=raw)]
        parts: list[types.Part] = []
        for block in raw:
            if block.get("type") == "text":
                parts.append(types.Part.from_text(text=block["text"]))
            elif block.get("type") == "tool_use":
                fc = types.FunctionCall(
                    name=block["name"],
                    args=block.get("input") or {},
                )
                # Gemini 3 requires thought_signature on function call parts when replaying history
                sig = block.get("thought_signature")
                thought_sig = sig if isinstance(sig, bytes) else b""
                parts.append(types.Part(function_call=fc, thought_signature=thought_sig))
            elif block.get("type") == "tool_result":
                content = block.get("content")
                response = (
                    content
                    if isinstance(content, dict)
                    else {"result": content if isinstance(content, str) else str(content)}
                )
                parts.append(
                    types.Part.from_function_response(
                        name=block["name"],
                        response=response,
                    )
                )
        return parts

    def chat(self, messages: list[dict], tools: list[dict], system: str) -> LLMResponse:

        # ---- Convert tools properly ----
        gemini_tools = None
        if tools:
            declarations = []
            for t in tools:
                declarations.append(
                    types.FunctionDeclaration(
                        name=t["name"],
                        description=t["description"],
                        parameters_json_schema=t["parameters"],
                    )
                )

            gemini_tools = [
                types.Tool(function_declarations=declarations)
            ]

        # ---- Convert messages ----
        contents = []

        if system:
            contents.append(types.Content(
                role="user",
                parts=[types.Part.from_text(text=system)],
            ))

        for msg in messages:
            role = "model" if msg["role"] == "assistant" else msg["role"]
            raw = msg["content"]
            parts = self._content_to_parts(raw)
            contents.append(types.Content(role=role, parts=parts))  

        # ---- Call Gemini correctly ----
        response = self._client.models.generate_content(
            model=self._model_name,
            contents=contents,
            config=types.GenerateContentConfig(
                tools=gemini_tools,
                max_output_tokens=self._max_tokens,
            )
        )

        candidate = response.candidates[0]

        # Normalize content blocks to plain dicts (preserve thought_signature for Gemini 3)
        content: list[dict] = []

        for part in candidate.content.parts:
            if getattr(part, "text", None):
                content.append({"type": "text", "text": part.text})
            elif getattr(part, "function_call", None):
                fc = part.function_call
                block = {
                    "type": "tool_use",
                    "id": getattr(fc, "id", None),
                    "name": fc.name,
                    "input": dict(fc.args or {}),
                }
                if getattr(part, "thought_signature", None):
                    block["thought_signature"] = part.thought_signature
                content.append(block)

        stop_reason = "tool_use" if response.function_calls else "end_turn"

        return LLMResponse(
            stop_reason=stop_reason,
            content=content,
            input_tokens=response.usage_metadata.prompt_token_count,
            output_tokens=response.usage_metadata.candidates_token_count,
        )