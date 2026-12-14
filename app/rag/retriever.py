"""Tìm kiếm: vector + BM25, lọc văn bản còn hiệu lực, rerank."""

from dataclasses import dataclass, field
from functools import cached_property, lru_cache

from app.config import Settings, get_settings


@dataclass
class Chunk:
    text: str
    source: str
    article: str = ""  # ví dụ "Điều 46"
    metadata: dict = field(default_factory=dict)
    score: float = 0.0


class Retriever:
    def __init__(self, settings: Settings):
        self.settings = settings

    @cached_property
    def _client(self):
        from qdrant_client import QdrantClient

        return QdrantClient(url=self.settings.qdrant_url)

    @cached_property
    def _embedder(self):
        # Import chậm để test và khởi động API không phải tải model
        from sentence_transformers import SentenceTransformer

        return SentenceTransformer(self.settings.embedding_model)

    def search(self, query: str, top_k: int | None = None) -> list[Chunk]:
        from qdrant_client import models

        top_k = top_k or self.settings.top_k
        vector = self._embedder.encode(query, normalize_embeddings=True).tolist()
        hits = self._client.query_points(
            collection_name=self.settings.qdrant_collection,
            query=vector,
            limit=top_k * 4,  # lấy dư để rerank
            query_filter=models.Filter(
                must=[
                    models.FieldCondition(
                        key="con_hieu_luc", match=models.MatchValue(value=True)
                    )
                ]
            ),
            with_payload=True,
        ).points
        chunks = []
        for h in hits:
            payload = h.payload or {}
            chunks.append(
                Chunk(
                    text=payload.get("text", ""),
                    source=payload.get("source", ""),
                    article=payload.get("article", ""),
                    metadata=payload,
                    score=h.score,
                )
            )
        # TODO: trộn thêm kết quả BM25 (RRF) và rerank bằng cross-encoder
        return chunks[:top_k]


@lru_cache
def get_retriever():
    return Retriever(get_settings())
