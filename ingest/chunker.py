"""Cắt văn bản theo Điều (hoặc heading nếu không có Điều), gắn metadata."""
import re
from dataclasses import dataclass, field

ARTICLE_RE = re.compile(r"^\s*(?:#+\s*)?(?:\*\*)?(Điều\s+\d+[a-z]?)\b", re.MULTILINE)
HEADING_RE = re.compile(r"^#+\s+(.+)$", re.MULTILINE)


@dataclass
class DocChunk:
    text: str
    source: str
    article: str
    metadata: dict = field(default_factory=dict)


def _split(text: str, pattern: re.Pattern) -> list[tuple[str, str]]:
    matches = list(pattern.finditer(text))
    parts = []
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        parts.append((m.group(1).strip(), text[m.start():end].strip()))
    return parts


def chunk(text: str, source: str, metadata: dict | None = None) -> list[DocChunk]:
    metadata = metadata or {}
    parts = _split(text, ARTICLE_RE) or _split(text, HEADING_RE) or [("", text.strip())]
    return [DocChunk(text=body, source=source, article=label, metadata=dict(metadata)) for label, body in parts if body]
