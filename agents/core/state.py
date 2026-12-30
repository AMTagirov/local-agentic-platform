from typing import Any, TypedDict


class AgentState(TypedDict):
    """Состояние одного прогона агента: что несут с собой узлы графа."""

    messages: list[dict[str, Any]]        # полная история: user/assistant/tool-сообщения
    iteration: int       # счётчик итераций цикла; лимит придёт из ExecutionContext
    tools_used: list[str]      # какие инструменты уже вызваны — детект зацикливания
    tokens_in: int       # накопленные входные токены
    tokens_out: int      # накопленные выходные токены
    errors: list[str]          # ошибки инструментов за прогон
    route: str | None           # решение TaskRouter; в v0.1 — всегда None
    result: str | None          # финальный ответ