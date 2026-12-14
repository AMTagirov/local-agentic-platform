# Живая проверка сервера по-настоящему: запускает server.py как отдельную
# программу и общается с ним так же, как это будет делать Cherry Studio
# (через невидимый провод — stdio).
#
# Запуск из папки mcp/filesystem-server:
#   python test_stdio.py

import asyncio

from mcp.client import Client
from mcp.client.stdio import StdioServerParameters


async def main() -> None:
    params = StdioServerParameters(
        command=r"..\\..\\.venv\\Scripts\\python.exe",
        args=["server.py"],
    )
    async with Client(params) as client:
        # 1. Список инструментов — что увидит модель
        tools = await client.list_tools()
        print("Инструментов:", len(tools.tools))
        for t in tools.tools:
            first_line = (t.description or "").splitlines()[0]
            print(f"  {t.name}: {first_line}")

        # 2. Вызов инструмента — работает ли ответ
        result = await client.call_tool("list_dir", {"path": r"C:\Users\User\Documents"})
        lines = [c.text for c in result.content]
        print("list_dir вернул строк:", len(lines))
        print("первая:", lines[0])

        # 3. Отказ вне белого списка — доходит ли ТЕКСТ отказа до модели
        # (клиент не падает: сервер возвращает ответ с признаком is_error=True)
        result = await client.call_tool("list_dir", {"path": r"C:\Windows"})
        print("признак ошибки:", result.is_error)
        print("текст для модели:", result.content[0].text)


asyncio.run(main())