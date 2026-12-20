"""Тесты для MCP-сервера search-kb.

Запуск из корня проекта:
    # только юнит-тесты (не трогают Qdrant и модели):
    .venv/Scripts/python.exe -X utf8 -m pytest mcp/search-kb-server/test_server.py -m "not integration" -v
    # все тесты (нужен живой Qdrant, модели грузятся ~1 минуту):
    .venv/Scripts/python.exe -X utf8 -m pytest mcp/search-kb-server/test_server.py -v

Юнит-тесты не трогают Qdrant и модели.
Интеграционные (помечены @pytest.mark.integration) требуют запущенный Qdrant
и загружают модели эмбеддингов/реранжера — занимают ~1 минуту.
"""
import sys
from pathlib import Path

# Корень проекта — чтобы импортировались пакет rag и сам server
_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))
sys.path.insert(0, str(_HERE.parents[1]))

import pytest
from mcp.server.mcpserver.exceptions import ToolError

import server
from rag.config.schema import RAGConfig


# ---------------------------------------------------------------------------
# Юнит-тесты: load_config
# ---------------------------------------------------------------------------

def test_load_config_ok():
    """Реальный rag/config.yaml загружается и валидируется."""
    config = server.load_config()
    assert isinstance(config, RAGConfig)
    assert config.vector_store.collection_name == "knowledge_base"
    assert config.reranker.top_n_retrieval >= 1


def test_load_config_missing_file(monkeypatch, tmp_path):
    """Нет файла — ToolError с понятным сообщением."""
    monkeypatch.setattr(server, "CONFIG_PATH", tmp_path / "no_such.yaml")
    with pytest.raises(ToolError, match="не найден"):
        server.load_config()


def test_load_config_invalid_yaml(monkeypatch, tmp_path):
    """Сломанный YAML — ToolError."""
    bad = tmp_path / "bad.yaml"
    bad.write_text("key: [unclosed", encoding="utf-8")
    monkeypatch.setattr(server, "CONFIG_PATH", bad)
    with pytest.raises(ToolError, match="невалидный YAML"):
        server.load_config()


def test_load_config_invalid_schema(monkeypatch, tmp_path):
    """YAML без обязательных полей (embedding и др.) — ToolError валидации."""
    partial = tmp_path / "partial.yaml"
    partial.write_text("experiment_name: test_only\n", encoding="utf-8")
    monkeypatch.setattr(server, "CONFIG_PATH", partial)
    with pytest.raises(ToolError, match="не прошёл валидацию"):
        server.load_config()


# ---------------------------------------------------------------------------
# Юнит-тесты: валидация top_k в search_kb (до обращения к Qdrant)
# ---------------------------------------------------------------------------

def test_search_kb_top_k_too_big():
    with pytest.raises(ToolError, match="превышает максимум"):
        server.search_kb("любой запрос", top_k=server.MAX_TOP_K + 1)


def test_search_kb_top_k_too_small():
    with pytest.raises(ToolError, match="< 1"):
        server.search_kb("любой запрос", top_k=0)


# ---------------------------------------------------------------------------
# Интеграционные тесты: нужен живой Qdrant с коллекцией knowledge_base
# ---------------------------------------------------------------------------

@pytest.fixture(scope="session")
def services():
    """Инициализирует сервисы один раз на сессию (модели грузятся долго)."""
    server.init_services()
    return server


@pytest.mark.integration
def test_search_kb_finds_pump_inspection(services):
    """Ответ на вопрос про насос «Север-12» содержит интервал осмотра."""
    result = services.search_kb("как часто осматривают насос Север-12", top_k=5)
    assert "14 календарных дней" in result
    assert "rag_test_document.pdf" in result


@pytest.mark.integration
def test_search_kb_output_format(services):
    """Формат выдачи: блоки '[N] Файл: ...'."""
    result = services.search_kb("кто отвечает за проект Маяк", top_k=3)
    assert result.startswith("[1] Файл: ")


@pytest.mark.integration
def test_search_kb_respects_top_k(services):
    """top_k=1 возвращает ровно один блок."""
    result = services.search_kb("обслуживание насоса", top_k=1)
    assert result.count("[1]") == 1
    assert "[2]" not in result