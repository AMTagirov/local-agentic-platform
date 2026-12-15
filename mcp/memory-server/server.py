from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
import memory

mcp = MCPServer("memory")   # имя — подумай, какое дастประโยชน์ клиенту

@mcp.tool()
def append_memory(text: str) -> str:
    """Используй, когда пользователь сообщил важный факт, предпочтение или 
    договорённость, которую нужно запомнить между сессиями. Пустой текст не сохраняется."""
    try:
        return memory.append_entry(text)
    except ValueError as e:
        raise ToolError(str(e))

# второй инструмент — read_memory, без try/except, подумай почему
@mcp.tool()
def read_memory() -> str:
    """Когда использовать: в начале разговора / когда нужны важные факты из прошлых сессий.
    Возвращает: текст в формате ## Дата \n - Факт
    """
    return memory.read_memory()


if __name__ == "__main__":
    mcp.run()