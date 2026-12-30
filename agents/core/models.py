from typing import Any

from pydantic import BaseModel, Field


class ToolCall(BaseModel):
    """Вызов инструмента."""

    id: str
    name: str     
    arguments: dict[str, Any]


class TokenUsage(BaseModel):
    """Статистика использования токенов при вызове языковой модели."""

    input_tokens: int = Field(ge=0)
    output_tokens: int = Field(ge=0)

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens


class ModelResponse(BaseModel):
    """Ответ языковой модели.
    """
    content: str | None = None
    tool_calls: list[ToolCall] = Field(default_factory=list)
    usage: TokenUsage | None = None
    finish_reason: str | None = None
    model: str
