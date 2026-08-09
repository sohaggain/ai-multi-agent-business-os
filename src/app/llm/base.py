"""Vendor-agnostic LLM provider interface.

All providers must return output that validates against a caller-supplied
Pydantic model, using forced structured output (tool-calling for Anthropic,
json_schema strict mode for OpenAI). This keeps agents provider-independent.
"""
from abc import ABC, abstractmethod
from typing import TypeVar

from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


class LLMProvider(ABC):
    @abstractmethod
    async def generate_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        output_model: type[T],
    ) -> T:
        """Call the LLM and return a validated instance of output_model."""
        raise NotImplementedError
