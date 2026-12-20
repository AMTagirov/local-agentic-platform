from pathlib import Path

import yaml
from pydantic import ValidationError

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from rag.config.schema import RAGConfig
from rag.services.embedding_service import EmbeddingService
from rag.services.vector_store_service import QdrantService
from rag.services.reranker_service import RerankerService


CONFIG_PATH = Path(__file__).resolve().parents[2] / "rag" / "config.yaml"
MAX_TOP_K = 20


def load_config() -> RAGConfig:
    """Читает rag/config.yaml и возвращает валидированный конфиг.
    Бросает ToolError, если файл отсутствует или не проходит валидацию.
    """
    try:
        with open(CONFIG_PATH, encoding="utf-8") as f:
            yaml_dict = yaml.safe_load(f)
    except FileNotFoundError:
        raise ToolError(f"Файл конфига не найден: {CONFIG_PATH}") from None
    except yaml.YAMLError as e:
        raise ToolError(f"Конфиг {CONFIG_PATH} — невалидный YAML: {e}") from e
    try:
        return RAGConfig.model_validate(yaml_dict)

    except ValidationError as e:
        raise ToolError(f"Конфиг {CONFIG_PATH} не прошёл валидацию: {e}") from e

embedding_service = None
qdrant_service = None
reranker_service = None




def init_services() -> None:
    """Грузит модели и подключается к Qdrant. Вызывается один раз при старте."""
    global embedding_service, qdrant_service, reranker_service
    
    config = load_config()
    
    embedding_service = EmbeddingService(config.embedding)
    qdrant_service = QdrantService(config.vector_store, embedding_service)
    reranker_service = RerankerService(config.reranker)

server = MCPServer("search-kb")


@server.tool()
def search_kb(query: str, top_k: int = 5) -> str:
    """Вызывается, если нужен поиск по базе знаний. Возвращает чанки информации в виде блоков:
    [Номер] Файл:
    Текст чанка
    """
    config = load_config()
    if top_k > MAX_TOP_K:
        raise ToolError(f"top_k={top_k} превышает максимум {MAX_TOP_K}")

    if top_k < 1:
        raise ToolError(f"top_k={top_k} < 1")
    
    
    top_n_retrieval = config.reranker.top_n_retrieval
    
    try:
        points = qdrant_service.search(query_text=query, limit=top_n_retrieval)
    except Exception as e:
        raise ToolError(f"Ошибка поиска в Qdrant: {e}") from e
    
    if not points:
        return f"По запросу '{query}' ничего не найдено. База пуста или попробуй другие формулировки."
    
    result = points[:top_k]
    texts = [point.payload["text"] for point in points]
    if config.reranker.use_reranker:
        try:
            ranked = reranker_service.rerank(query, texts)
            result = [points[i] for i in ranked[:top_k]]
        except Exception as e:
            raise ToolError(f"Ошибка вызова reranker: {e}") from e


    output = "\n\n".join([f"[{i+1}] Файл: {p.payload['file_name']}\n{p.payload['text']}" for i, p in enumerate(result)])
    return output



if __name__ == "__main__":
    init_services()
    server.run()  # stdio-транспорт: Cherry Studio запускает сервер как программу