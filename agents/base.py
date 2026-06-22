from abc import ABC, abstractmethod
from typing import Any
from pydantic import BaseModel
import logging
import os
import asyncio
import threading

log = logging.getLogger(__name__)

_RETRY_DELAYS = [5, 15, 30]

GROQ_MODEL = "llama-3.3-70b-versatile"  # 14,400 req/day free, 128k context
GEMINI_DEFAULT = "gemini-2.0-flash"     # valid model, 1500 RPD free tier


class AgentOutput(BaseModel):
    status: str  # success | partial | failed | needs_human
    output: Any
    next_action: str | None = None
    confidence: float  # 0.0 - 1.0


class BaseAgent(ABC):
    def __init__(self, model: str | None = None, max_iterations: int = 10):
        self._gemini_client = None
        self._groq_client = None
        self.model = model or os.environ.get("GEMINI_MODEL", GEMINI_DEFAULT)
        self.max_iterations = max_iterations

    @property
    def client(self):
        if self._gemini_client is None:
            from google import genai
            api_key = os.environ.get("GOOGLE_API_KEY", "")
            if not api_key:
                raise RuntimeError("GOOGLE_API_KEY not set")
            self._gemini_client = genai.Client(api_key=api_key)
        return self._gemini_client

    @property
    def groq(self):
        if self._groq_client is None:
            from groq import Groq
            key = os.environ.get("GROQ_API_KEY", "")
            if not key:
                raise RuntimeError("GROQ_API_KEY not set — add it to .env")
            self._groq_client = Groq(api_key=key)
        return self._groq_client

    @abstractmethod
    async def run(self, task: dict) -> AgentOutput:
        pass

    def _call(self, messages: list, system: str, tools: list | None = None) -> str:
        """Try Gemini → auto-fallback to Groq on any failure."""
        gemini_key = os.environ.get("GOOGLE_API_KEY", "")
        groq_key   = os.environ.get("GROQ_API_KEY", "")

        if gemini_key:
            try:
                return self._call_gemini(messages, system)
            except Exception as exc:
                if groq_key:
                    log.warning("Gemini failed (%s) → Groq fallback", type(exc).__name__)
                else:
                    raise

        if groq_key:
            return self._call_groq(messages, system)

        raise RuntimeError("No LLM available. Set GROQ_API_KEY in .env.")

    async def _acall(self, messages: list, system: str, tools: list | None = None) -> str:
        return await asyncio.to_thread(self._call, messages, system, tools)

    def _call_gemini(self, messages: list, system: str) -> str:
        from google.genai import types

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

        for attempt, delay in enumerate(_RETRY_DELAYS + [None]):
            try:
                response = self.client.models.generate_content(
                    model=self.model,
                    contents=contents,
                    config=config,
                )
                return response.text
            except Exception as exc:
                msg = str(exc)
                # Transient rate limit (per-minute) — sleep & retry
                is_transient = ("429" in msg or "RESOURCE_EXHAUSTED" in msg) and "limit: 0" not in msg
                if is_transient and delay is not None:
                    import re
                    m = re.search(r"retryDelay.*?(\d+)s", msg)
                    wait = int(m.group(1)) + 1 if m else delay
                    log.warning("Gemini transient 429 — waiting %ds", wait)
                    threading.Event().wait(wait)
                    continue
                raise

    def _call_groq(self, messages: list, system: str) -> str:
        groq_messages = [{"role": "system", "content": system}]
        for msg in messages:
            groq_messages.append({"role": msg["role"], "content": msg["content"]})

        completion = self.groq.chat.completions.create(
            model=GROQ_MODEL,
            messages=groq_messages,
            max_tokens=8192,
            temperature=0.7,
        )
        log.info("Groq (%s) responded", GROQ_MODEL)
        return completion.choices[0].message.content
