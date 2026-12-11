"""Nạp dữ liệu vào Qdrant: tính hash, chỉ embed file đã đổi, xóa file đã bị xóa.

Chạy: uv run python -m ingest.run_ingest
"""
import hashlib
import json
import uuid
from pathlib import Path

from app.config import get_settings
from ingest.chunker import chunk
from ingest.loaders import SUPPORTED, load

DATA_DIR = Path("data")
STATE_FILE = DATA_DIR / ".ingest_state.json"


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    from qdrant_client import QdrantClient, models
    from sentence_transformers import SentenceTransformer

    settings = get_settings()
    client = QdrantClient(url=settings.qdrant_url)
    embedder = SentenceTransformer(settings.embedding_model)

    if not client.collection_exists(settings.qdrant_collection):
        dim = embedder.get_sentence_embedding_dimension()
        if dim is None:
            raise RuntimeError(f"Không xác định được số chiều của model {settings.embedding_model}")
        client.create_collection(
            settings.qdrant_collection,
            vectors_config=models.VectorParams(size=dim, distance=models.Distance.COSINE),
        )

    old = json.loads(STATE_FILE.read_text()) if STATE_FILE.exists() else {}
    files = {str(p): p for p in DATA_DIR.iterdir() if p.suffix in SUPPORTED}
    new = {}

    def delete_source(source: str) -> None:
        client.delete(
            settings.qdrant_collection,
            points_selector=models.Filter(
                must=[models.FieldCondition(key="source", match=models.MatchValue(value=source))]
            ),
        )

    for source in old.keys() - files.keys():
        print(f"Xóa: {source}")
        delete_source(source)

    for source, path in files.items():
        h = file_hash(path)
        new[source] = h
        if old.get(source) == h:
            continue
        print(f"Embed: {source}")
        delete_source(source)
        # TODO: lấy trạng thái hiệu lực thật từ danh_sach_van_ban_luat_lao_dong.md
        chunks = chunk(load(path), source=source, metadata={"con_hieu_luc": True})
        vectors = embedder.encode([c.text for c in chunks], normalize_embeddings=True)
        client.upsert(
            settings.qdrant_collection,
            points=[
                models.PointStruct(
                    id=str(uuid.uuid4()),
                    vector=v.tolist(),
                    payload={"text": c.text, "source": c.source, "article": c.article, **c.metadata},
                )
                for c, v in zip(chunks, vectors)
            ],
        )

    STATE_FILE.write_text(json.dumps(new, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
