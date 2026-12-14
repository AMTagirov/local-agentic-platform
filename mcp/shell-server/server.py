
from pathlib import Path
import subprocess
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

ALLOWED_DIRS = [
    Path(r"C:\Users\User\Projects"),
    Path(r"C:\Users\User\Documents"),
    ]
ALLOWED_COMMANDS = {"git"}


def _resolve_safe(user_path: str) -> Path:
    """Resolve user_path and ensure it stays inside ALLOWED_DIRS.

    Returns the resolved absolute Path.
    Raises ToolError if the path escapes the whitelist.
    """
    p = Path(user_path)
    resolved = p.resolve()
    inside = False

    for allowed in ALLOWED_DIRS:
        if resolved.is_relative_to(allowed):
            inside = True
            break
    
    if inside:
        if not resolved.exists():
            raise ToolError(f"адрес {resolved} не существует")
        else:
            return resolved

    
    else:
        raise ToolError(f"адрес {resolved} вне белого списка.\n список разрешенных адресов:\n{", ".join(str(d) for d in ALLOWED_DIRS)}")

server = MCPServer("shell")

@server.tool()
def run_command(command: str, args: list[str] = [], path: str = ".") -> str:
    """Run an allowed command in a project folder. Returns command output.

    Args:
        command: command name, e.g. "git"
        args: list of arguments, e.g. ["status"]
        path: absolute folder path to run in
    """
    
    
    if command not in ALLOWED_COMMANDS:
        raise ToolError(f"команда {command} не разрешена. Вот список разрешенных: {ALLOWED_COMMANDS}")
    
    safe = _resolve_safe(path)

    try:
        result = subprocess.run([command, *args], cwd=safe,
                                capture_output=True, timeout=30)
    except subprocess.TimeoutExpired:
        raise ToolError("команда не завершилась за 30 секунд")
    
    output = result.stdout.decode('utf-8', errors='replace') + \
            result.stderr.decode('utf-8', errors='replace')
    
    return output[:3000]


if __name__ == "__main__":
    server.run()