# Ядро памяти: чтение и дописывание фактов в memory/MEMORY.md.
# Без MCP: обычные функции, чтобы проверять их отдельным тестом.

from datetime import date
from pathlib import Path

# Файл лежит в memory/ в корне проекта.
# memory.py лежит в mcp/memory-server/, поэтому отсюда до корня — два уровня вверх.
MEMORY_PATH = Path(__file__).resolve().parents[2] / "memory" / "MEMORY.md"


def read_memory(path: Path = MEMORY_PATH) -> str:
    """Вернуть всё содержимое файла памяти. Если файла нет — пустая строка."""
    
    if path.exists():
        
        text = path.read_text(encoding="utf-8")
        
    else:
        text = ""
    return text


def append_entry(text: str, path: Path = MEMORY_PATH) -> str:
    """Дописать факт в файл памяти.

    Если секции с сегодняшней датой («## 2026-12-12») нет — создать её в конце файла.
    Пустой текст (только пробелы и переносы) — ошибка, ничего не записываем.
    Вернуть текст, который получился в файле (для подтверждения).
    """
    
    if not text.strip():
            raise ValueError("попытка записи в файл памяти пустой строки")
    
    current_date = date.today().isoformat()
    
    header = f"## {current_date}"
    
    
    
    if path.exists():
        lines = path.read_text(encoding="utf-8").splitlines()
        try:
            idx = lines.index(header)      # нашли — idx = позиция строки
        except ValueError:
            idx = None 
        
        
    else:
        lines=[]
        idx=None
    
    if idx is None:
        lines.append("")
        lines.append(header)
        lines.append("")
        idx = len(lines) - 2
                    
    lines.insert(idx + 1, f"- {text}")
    
    content = "\n".join(lines) + "\n"
    path.write_text(content, encoding="utf-8")
    return content