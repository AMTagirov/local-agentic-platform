"""Дымовой тест MCP-сервера: проверяет регистрацию и вызов инструментов
не поднимая транспорт (stdio). Запуск: python smoke_server.py"""
import asyncio
import tempfile
from pathlib import Path

import memory
import server  # импорт сам регистрирует инструменты через @mcp.tool()


async def main() -> None:
    # 1. Сервер видит оба инструмента? Имя + описание доходят до клиента?
    tools = await server.mcp.list_tools()
    print("Инструменты:")
    for t in tools:
        print(f"  - {t.name}: {(t.description or '').strip()[:70]}")

    # 2. read_memory вызывается и возвращает результат
    res = await server.mcp.call_tool("read_memory", {})
    print("read_memory ->", str(res)[:120])

    # 3. append_memory пишет В ВРЕМЕННЫЙ файл (настоящий MEMORY.md не трогаем)
    tmp = Path(tempfile.mkdtemp()) / "MEMORY.md"
    original = memory.append_entry
    memory.append_entry = lambda text: original(text, path=tmp)
    await server.mcp.call_tool("append_memory", {"text": "Дымовой тест сервера"})
    memory.append_entry = original  # возвращаем как было
    print("файл после append:")
    print(tmp.read_text(encoding="utf-8") if tmp.exists() else "!!! ФАЙЛ НЕ СОЗДАН")

    # 4. Путь ошибки: пустой текст -> ToolError, а не падение сервера
    try:
        await server.mcp.call_tool("append_memory", {"text": "   "})
        print("!!! пустой текст НЕ вызвал ошибку")
    except Exception as e:
        print(f"пустой текст -> {type(e).__name__}: {e}")


asyncio.run(main())