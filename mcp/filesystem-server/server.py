from pathlib import Path

from mcp.server.mcpserver import MCPServer

# ---常量: разрешённые папки и лимиты---
ALLOWED_DIRS = [
    Path(r"C:\Users\User\Projects"),
    Path(r"C:\Users\User\Documents"),
]

MAX_FILE_SIZE = 100 * 1024  # 100 KB: чтобы один файл не переполнил контекст модели

MAX_MATCHES = 100 # Максимальное количество совпадений для поиска

# ---функция безопасности: ваш код в трёх дырках---
def _resolve_safe(user_path: str) -> Path:
    """Resolve user_path and ensure it stays inside ALLOWED_DIRS.

    Returns the resolved absolute Path.
    Raises ValueError if the path escapes the whitelist.
    """
    # ДЫРКА 1: превратить строку user_path в честный абсолютный путь
    p = Path(user_path)
    resolved = p.resolve()
    inside = False

    # ДЫРКА 2: перебрать whitelist и вернуть путь, если он внутри одной из папок
    for allowed in ALLOWED_DIRS:
        if resolved.is_relative_to(allowed):
            inside = True
            break
    
    if inside:
        if not resolved.exists():
            raise ValueError(f"адрес {resolved} не существует")
        else:
            return resolved

    #  ДЫРКА 3: путь вне белого списка — сообщаем об отказе
    
    else:
        raise ValueError(f"адрес {resolved} вне белого списка.\n список разрешенных адресов:\n{", ".join(str(d) for d in ALLOWED_DIRS)}")

    

# ---сервер и инструменты (пока не трогаем, сначала безопасность)---
server = MCPServer("filesystem")


@server.tool()
def list_dir(path: str = ".") -> list[str]:
    """List files and directories at the given path.
    Path must be inside allowed directories.
    """
    safe = _resolve_safe(path)
    dir_list = []
    for p in safe.iterdir():
        flag = (
            'dir' if p.is_dir()
            else 'file'
        )
        dir_list.append(f"{flag}: {p}")
    list_sorted = sorted(dir_list)
    return list_sorted


@server.tool()
def read_file(path: str, start_line: int = 1, max_lines: int = 2000) -> str:
    """Read a text file. Returns numbered lines or an error message.
    Binary files and files over MAX_FILE_SIZE are rejected.
    """
    if start_line < 1:
        start_line = 1
    
    
    safe = _resolve_safe(path)
    try:
        size = safe.stat().st_size
        if size>MAX_FILE_SIZE:
            raise ValueError(f"размер файла {size} больше допустимого значения {MAX_FILE_SIZE}")
        
        if b'\x00' in safe.read_bytes()[:4096]:
            raise ValueError(f"Файл {safe} является бинарным")
        
        try:
            text = safe.read_text(encoding='utf-8')
        except UnicodeDecodeError:
            return f"Не получилось декодировать файл {safe} в UTF-8"
    
    except FileNotFoundError:
        return f"Файл {safe} не найден"
        
    formated=[]
    lines = text.splitlines()
    for i, line in enumerate(lines[start_line-1 : start_line-1 + max_lines], start = start_line ):
        formated.append(f"{i}:{line}")
        
    output = "\n".join(formated)
    
    return output

@server.tool()
def search_files(pattern: str, path: str = ".") -> list[str]:
    """Search for a text pattern in files under path (like grep -r).
    Returns matches as 'file:line: text'. Skips binary files.
    """
    safe = _resolve_safe(path)
    found=[]
    file_list = []
    for p in safe.rglob('*'):
        if p.is_file():
            file_list.append(p)
        
    for file in file_list:
        try:
            text = file.read_text(encoding='utf-8')
        except (UnicodeDecodeError, PermissionError):
            continue
        
            
        
        lines = text.splitlines()
        for i, line in enumerate(lines,start=1):
            if pattern in line:
                found.append(f"{file}:{i}: {line}")
                if len(found)>=MAX_MATCHES:
                    break
                    
            if len(found)>=MAX_MATCHES:
                break        
        if len(found)>=MAX_MATCHES:
            break
        
    
    return found

if __name__ == "__main__":
    server.run()  # stdio-транспорт: Cherry Studio запускает сервер как программу