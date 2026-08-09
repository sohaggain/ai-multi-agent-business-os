"""Anthropic Claude provider using forced tool-calling for structured output."""
from typing import TypeVar

from anthropic import AsyncAnthropic
from pydantic import BaseModel

from app.llm.base import LLMProvider

T = TypeVar("T", bound=BaseModel)


class AnthropicProvider(LLMProvider):
    def __init__(self, api_key: str, model: str):
        self._client = AsyncAnthropic(api_key=api_key)
        self._model = model

    async def generate_structured(
        self, system_prompt: str, user_prompt: str, output_model: type[T]
    ) -> T:
        schema = output_model.model_json_schema()
        tool_name = f"emit_{output_model.__name__.lower()}"
        response = await self._client.messages.create(
            model=self._model,
            max_tokens=2000,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
            tools=[
                {
                    "name": tool_name,
                    "description": f"Emit a validated {output_model.__name__} object.",
                    "input_schema": schema,
                }
            ],
            tool_choice={"type": "tool", "name": tool_name},
        )
        for block in response.content:
            if block.type == "tool_use" and block.name == tool_name:
                return output_model.model_validate(block.input)
        raise ValueError("Anthropic response did not contain the expected tool_use block")
