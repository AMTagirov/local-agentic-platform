# Тесты ядра памяти. Запуск: python -m unittest test_memory -v
# (из каталога mcp/memory-server/)
#
# Каждый тест живёт в своём временном каталоге (tempfile) — настоящий
# memory/MEMORY.md тесты НЕ трогают. Именно для этого у функций есть
# аргумент path с дефолтом MEMORY_PATH.

import tempfile
import unittest
from pathlib import Path

from memory import MEMORY_PATH, append_entry, read_memory


class TestAppendEntry(unittest.TestCase):
    """Пять случаев из плана Фазы 2."""

    def setUp(self):
        # Arrange: временный каталог на время одного теста;
        # self.path — путь к «памяти», которой ещё не существует.
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "MEMORY.md"

    def tearDown(self):
        # Cleanup: удалили временный каталог — тест не оставляет мусора.
        self.tmp.cleanup()

    def test_write_to_new_file_creates_section(self):
        # Случай 1: файла нет — секция должна создаться в конце.
        result = append_entry("Проект: local-agentic-platform", path=self.path)

        self.assertTrue(self.path.exists(), "файл должен быть создан")
        header = f"## {__import__('datetime').date.today().isoformat()}"
        self.assertIn(header, result)
        self.assertIn("- Проект: local-agentic-platform", result)

        # Формат: пустая строка ДО заголовка и ДО факта (разделители).
        lines = result.splitlines()
        idx = lines.index(header)
        self.assertEqual(lines[idx - 1], "", "перед заголовком должна быть пустая строка")
        self.assertEqual(lines[idx + 1], "- Проект: local-agentic-platform",
                         "факт должен стоять сразу под заголовком")

    def test_empty_text_raises_and_writes_nothing(self):
        # Случай 2: пустой текст → ValueError и файл НЕ создан.
        # Валидация должна сработать ДО любой записи.
        with self.assertRaises(ValueError):
            append_entry("   ", path=self.path)  # только пробелы

        self.assertFalse(self.path.exists(), "файл не должен создаваться при ошибке")

    def test_second_entry_same_day_goes_to_same_section(self):
        # Случай 3: вторая запись за тот же день → обе в одной секции,
        # новый факт СВЕРХУ (newest first).
        append_entry("первый факт", path=self.path)
        result = append_entry("второй факт", path=self.path)

        header = f"## {__import__('datetime').date.today().isoformat()}"
        lines = result.splitlines()
        # Заголовок встречается ровно один раз — секция не продублировалась.
        self.assertEqual(lines.count(header), 1, "секция за день должна быть одна")
        # Порядок: новый факт стоит ПЕРЕД старым.
        self.assertLess(lines.index("- второй факт"), lines.index("- первый факт"))

    def test_header_as_first_line(self):
        # Случай 4: заголовок — самая первая строка (idx == 0).
        # Раньше здесь был тихий баг: проверка `if idx:` считала 0 за False,
        # и факт молча терялся. Теперь проверка `is None` — корректна.
        header = f"## {__import__('datetime').date.today().isoformat()}"
        self.path.write_text(header, encoding="utf-8")

        result = append_entry("факт при idx=0", path=self.path)

        lines = result.splitlines()
        self.assertEqual(lines.index(header), 0)
        self.assertIn("- факт при idx=0", result, "факт не должен теряться при idx=0")

    def test_read_memory_returns_what_append_returned(self):
        # Случай 5: read_memory после записи возвращает то же, что вернула
        # append_entry (записали из памяти — читаем то же из файла).
        result = append_entry("факт для сверки", path=self.path)
        self.assertEqual(read_memory(path=self.path), result)

        # И отдельно: read_memory на несуществующий файл → пустая строка,
        # без исключения.
        self.assertEqual(read_memory(path=Path(self.tmp.name) / "нет.md"), "")


if __name__ == "__main__":
    unittest.main()