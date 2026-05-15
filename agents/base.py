from abc import ABC, abstractmethod
from typing import Any
from pydantic import BaseModel
from google import genai
from google.genai import types
import os


class AgentOutput(BaseModel):
    status: str  # success | partial | failed | needs_human
    output: Any
    next_action: str | None = None
    confidence: float  # 0.0 - 1.0


class BaseAgent(ABC):
    def __init__(self, model: str | None = None, max_iterations: int = 10):
        self._client: genai.Client | None = None
        self.model = model or os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
        self.max_iterations = max_iterations

    @property
    def client(self) -> genai.Client:
        if self._client is None:
            api_key = os.environ.get("GOOGLE_API_KEY", "")
            if not api_key:
                raise RuntimeError("GOOGLE_API_KEY not set")
            self._client = genai.Client(api_key=api_key)
        return self._client

    @abstractmethod
    async def run(self, task: dict) -> AgentOutput:
        pass

    def _call(self, messages: list, system: str, tools: list | None = None) -> str:
        # Convert anthropic-style messages to Gemini contents
        contents = []
        for msg in messages:
            role = "user" if msg["role"] == "user" else "model"
            contents.append(types.Content(
                role=role,
                parts=[types.Part(text=msg["content"])],
            ))

        config = types.GenerateContentConfig(
            system_instruction=system,
            max_output_tokens=8192,
            temperature=0.7,
        )

        response = self.client.models.generate_content(
            model=self.model,
            contents=contents,
            config=config,
        )
        return response.text
