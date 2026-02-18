"""
Pluggable LLM provider abstraction.
Currently backed by Groq; swap the implementation without
touching any call sites.
"""

from abc import ABC, abstractmethod

from groq import Groq

from app.config import settings


class LLMProvider(ABC):
    @abstractmethod
    def complete(self, system: str, user: str) -> str:
        """Return the assistant text for the given system + user prompt."""


class GroqProvider(LLMProvider):
    def __init__(self):
        self._client = Groq(api_key=settings.groq_api_key)

    def complete(self, system: str, user: str) -> str:
        response = self._client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        )
        return response.choices[0].message.content


# Singleton — imported by sql_generator
llm_provider: LLMProvider = GroqProvider()
