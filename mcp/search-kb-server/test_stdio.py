# Живая проверка сервера search-kb: запускает server.py как отдельную
# программу и общается с ним через stdio — так же, как это делает Cherry Studio.
#
# Запуск из папки mcp/search-kb-server:
#   python test_stdio.py

import asyncio
from pathlib import Path

from mcp.client import Client
from mcp.client.stdio import StdioServerParameters

# ГЛАВНОЕ ОТЛИЧИЕ ОТ filesystem-теста: сервер импортирует rag.*,
# поэтому ему нужно указать, где корень проекта. Без этого он упадёт
# с ModuleNotFoundError. Тот же PYTHONPATH, что мы прописывали в
# блоке "env" конфига Cherry Studio.
PROJECT_ROOT = str(Path(__file__).resolve().parents[2])


async def main() -> None:
    params = StdioServerParameters(
        command=r"..\\..\\.venv\\Scripts\\python.exe",
        args=["server.py"],
        env={"PYTHONPATH": PROJECT_ROOT},  # подмешивается к системным переменным
    )
    async with Client(params) as client:
        # 1. Список инструментов — что увидит модель
        tools = await client.list_tools()
        print("Инструментов:", len(tools.tools))
        for t in tools.tools:
            first_line = (t.description or "").splitlines()[0]
            print(f"  {t.name}: {first_line}")

        # 2. Нормальный вызов на пустой базе: поиск отработал, совпадений нет.
        #    Ожидаем is_error=False и текст «ничего не найдено» —
        #    проверка того, что guard сделан через return, а не raise.
        result = await client.call_tool("search_kb", {"query": "тест"})
        print("is_error:", result.is_error)
        print("текст для модели:", result.content[0].text)

        # 3. Отказ по top_k: ToolError должен дойти до клиента как ТЕКСТ,
        #    сервер при этом не падает.
        result = await client.call_tool("search_kb", {"query": "тест", "top_k": 100})
        print("признак ошибки:", result.is_error)
        print("текст для модели:", result.content[0].text)


asyncio.run(main())