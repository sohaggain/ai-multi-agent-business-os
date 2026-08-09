"""OpenAI provider using json_schema strict mode for structured output."""
import json
from typing import TypeVar

from openai import AsyncOpenAI
from pydantic import BaseModel

from app.llm.base import LLMProvider

T = TypeVar("T", bound=BaseModel)


class OpenAIProvider(LLMProvider):
    def __init__(self, api_key: str, model: str):
        self._client = AsyncOpenAI(api_key=api_key)
        self._model = model

    async def generate_structured(
        self, system_prompt: str, user_prompt: str, output_model: type[T]
    ) -> T:
        schema = output_model.model_json_schema()
        response = await self._client.chat.completions.create(
            model=self._model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": output_model.__name__,
                    "schema": schema,
                    "strict": True,
                },
            },
        )
        raw = response.choices[0].message.content
        return output_model.model_validate(json.loads(raw))
