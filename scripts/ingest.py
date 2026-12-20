import argparse
import uuid
from pathlib import Path

import yaml
from pydantic import ValidationError
from qdrant_client import models
from qdrant_client.models import PointStruct

from rag.config.schema import RAGConfig
from rag.services.embedding_service import EmbeddingService
from rag.services.document_parser import create_document_parser
from rag.services.text_splitter import ChunkTextSplitter
from rag.services.vector_store_service import QdrantService


CONFIG_PATH = Path(__file__).resolve().parents[1] / "rag" / "config.yaml"

def load_config() -> RAGConfig:
    """Читает rag/config.yaml и возвращает валидированный конфиг.
    Бросает FileNotFoundError и RuntimeError, если файл отсутствует или не проходит валидацию.
    """
    try:
        with open(CONFIG_PATH, encoding="utf-8") as f:
            yaml_dict = yaml.safe_load(f)
    except FileNotFoundError:
        raise FileNotFoundError(f"Файл конфига не найден: {CONFIG_PATH}") from None
    except yaml.YAMLError as e:
        raise RuntimeError(f"Конфиг {CONFIG_PATH} — невалидный YAML: {e}") from e
    try:
        return RAGConfig.model_validate(yaml_dict)
    except ValidationError as e:
        raise RuntimeError(f"Конфиг {CONFIG_PATH} не прошёл валидацию: {e}") from e

def ingest_file(qdrant_service, document_parser, splitter, embedder, path) -> int:
    """Парсит документ, режет на чанки, считает dense- и sparse-эмбеддинги
    и загружает точки в Qdrant. Возвращает число загруженных точек.
    """

    chunks = list(
        splitter.split_stream(document_parser.parse(str(path)))
    )

    print(f"Количество чанков, полученных из файла {path}: {len(chunks)}")
    if not chunks:
        raise RuntimeError(f"После разбиения документа не получено ни одного чанка: {path}")

    dense = embedder.embed_documents(chunks)
    sparse = qdrant_service.sparse_service.embed(chunks)

    sparse_vectors = []
    for vector in sparse:
        sparse_vectors.append(
            models.SparseVector(
                indices=list(vector.indices),
                values=list(vector.values),
            )
        )

    points = []
    for i, (c, d, s) in enumerate(zip(chunks, dense, sparse_vectors, strict=True)):
        points.append(
            PointStruct(
                id=str(uuid.uuid4()),
                vector={"default": d, "sparse": s},
                payload={
                    "text": c,
                    "file_name": Path(path).name,
                    "chunk_index": i,
                },
            )
        )

    qdrant_service.upsert(points=points)

    return len(points)

def main() -> None:
    parser = argparse.ArgumentParser(description="Загрузка документов в Qdrant")

    parser.add_argument(
        "files",
        nargs="+",
        type=Path,
        help="Пути к файлам для загрузки"
    )

    args = parser.parse_args()

    for p in args.files:
        if not p.is_file():
            parser.error(f"Файл не найден или путь указывает не на файл: {p}")

        if p.suffix.lower() != ".pdf":
            parser.error(f"Расширение файла не .pdf: {p}")

    config = load_config()

    embedder = EmbeddingService(config.embedding)
    qdrant_service = QdrantService(config.vector_store, embedder)
    document_parser = create_document_parser(config)
    splitter = ChunkTextSplitter(config.splitter, embedder)

    qdrant_service.create_collection(
        dimension=config.embedding.dimension
    )
    existing = qdrant_service.get_existing_file_names()
    total_points = 0
    loaded_files = 0
    errors = []
    for p in args.files:
        file_name = p.name
        if file_name in existing:
            print(f"файл {p} уже есть в векторной базе")
            continue
        try:
            n_points = ingest_file(qdrant_service, document_parser, splitter, embedder, p)
        except Exception as e:
            errors.append((p, e))
            print(f"⚠️ Пропущен {p}: {e}")
            continue
        existing.add(file_name)
        print(f"Загружен файл {p}: {n_points} точек")
        total_points += n_points
        loaded_files += 1
    print(f"Загружено {loaded_files} из {len(args.files)}, всего {total_points} чанков")
    for file, err in errors:
        print(f"Не все файлы прочитаны: {file}: {err}")


if __name__ == "__main__":

    main()