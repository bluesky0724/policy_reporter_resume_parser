from __future__ import annotations

import os

from .client import LLMClient


class GeminiClient(LLMClient):
    """Gemini-backed LLM client.

    Requirements:
    - pip install google-generativeai
    - export GEMINI_API_KEY=...

    This class is optional and not used by default to keep the core framework lightweight.
    """

    def __init__(self, *, model: str = "gemini-1.5-flash", api_key: str | None = None) -> None:
        self.model = model
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY is required for GeminiClient.")

        try:
            import google.generativeai as genai  # type: ignore
        except ModuleNotFoundError as e:
            raise ModuleNotFoundError(
                "google-generativeai is not installed. Install with: pip install google-generativeai"
            ) from e

        genai.configure(api_key=self.api_key)
        self._client = genai.GenerativeModel(self.model)

    def generate(self, prompt: str) -> str:
        resp = self._client.generate_content(prompt)
        return getattr(resp, "text", "") or ""
