from abc import ABC, abstractmethod
from collections.abc import AsyncIterator
from typing import Any

from agents.core.models import ModelResponse, ToolCall


class ModelProvider(ABC):
    """Интерфейс для взаимодействия с движком инференса"""
    
    @abstractmethod
    async def generate(self, messages: list[dict[str, Any]]) -> ModelResponse:
        """Метод генерирует ответ модели."""
        
    @abstractmethod
    def generate_stream(
        self,
        messages: list[dict[str, Any]],
    ) -> AsyncIterator[str]:
        """Реализуется как асинхронный генератор; вызывается без await."""


class ToolRegistry(ABC):
    """Реестр доступных инструментов"""

    @abstractmethod
    def add_tool(self, name: str, description: str, parameters: dict[str, Any]) -> None:
        """Зарегистрировать инструмент.

        Когда звать: при старте, для каждого инструмента.
        name — имя инструмента (как в MCP), description — что он делает
        (это текст увидит модель), parameters — JSON Schema аргументов.
        """

    @abstractmethod
    def tool_list(self) -> list[dict[str, Any]]:
        """Возвращает список доступных инструментов. 
        Используется харнесом при каждом запросе к модели.
        Каждый элемент — dict с ключами name, description, parameters.
        """

    @abstractmethod
    def tool_exists(self, name: str) -> bool:
        """Проверяет наличие инструмента.
        Используется при вызове инструмента.
        """
        
        
class ToolExecutor(ABC):
    """Исполнение решений модели о вызове инструментов.

    Получает ToolCall от харнеса, вызывает инструмент, возвращает
    результат текстом для модели. Предсказуемый отказ (инструмент
    не найден) — ToolError с текстом для модели; непредвиденное —
    настоящая ошибка.
    """

    @abstractmethod
    async def execute(self, tool_call: ToolCall) -> str:
        """Исполнить один вызов инструмента.

        Когда звать: харнес получает от модели tool_calls и поочерёдно
        исполняет каждый. На вход — ToolCall (имя + аргументы от модели),
        на выход — текст результата, который уйдёт модели в messages.
        """
        
        
class MemoryProvider(ABC):
    """Интерфейс для доступа к долговременной памяти.
    Реализован напрямую без MCP.
    """
    
    @abstractmethod
    def read_memory(self) -> str:
        """Чтение из долговременной памяти.
        Харнес вызывает по решению модели (tool call read_memory), когда агенту нужно вспомнить факты.
        Возвращает содержимое файла памяти.
        Если файла нет — пустая строка.
        """
    
    @abstractmethod
    def append_entry(self, text: str) -> str:
        """Добавление факта в память.
        Если секции с сегодняшней датой («## 2026-12-12») нет — создать её в конце файла.
        Пустой текст (только пробелы и переносы) — ошибка ValueError, ничего не записываем.
        Вернуть текст, который получился в файле (для подтверждения).
        """

    
class RetrievalProvider(ABC):
    """Интерфейс для RAG.
    Поиск по векторной базе Qdrant.
    """
    
    @abstractmethod
    async def search(self, query: str, top_k: int = 5) -> str:
        """Харнес вызывает по решению модели (tool call search), когда нужен поиск по базе знаний.
        Аргументы:
            query (str): запрос для поиска
            top_k (int): количество выводимых чанков
        Возвращает чанки информации в виде блоков:
        [Номер] Файл: <имя файла>
        <текст чанка>
        Если в базе нет релевантных данных, возвращает сообщение "ничего не найдено".
        """
        

class EventLogger(ABC):
    """Структурированный лог событий цикла агента.

    Реализация пишет JSONL: одна строка — одно событие шага.
    Интерфейс задаёт только контракт; источник всех метрик (раздел 6 дизайна).
    """

    @abstractmethod
    def log_event(self, event: dict[str, Any]) -> None:
        """Залогировать одно событие.

        Когда звать: 
        Харнес вызывает на каждом шаге (вызов модели, вызов инструмента, возникновение ошибки, конец прогона).
        Событие — словарь с полями из схемы раздела 6:
        ts, scenario, event, iteration, tool, tokens_in, tokens_out, latency_ms, error.
        """


class ExecutionPolicy(ABC):
    """Политики выполнения цикла: правила-решения, а не числа.

    Числа-лимиты живут в ExecutionContext; политика отвечает
    на вопросы «можно ли» и «что делать».
    """

    @abstractmethod
    def is_tool_allowed(self, tool_name: str) -> bool:
        """Можно ли вызвать инструмент в текущем сценарии.

        Когда звать: Харнес проверяет разрешение перед исполнением каждого tool_call от модели. 
        """