"""Phát hiện câu hỏi nhạy cảm hoặc ngoài phạm vi."""
# TODO: thay bằng classifier dùng prompts/classify_v2.md
BLOCKLIST: tuple[str, ...] = ()


def is_sensitive(text: str) -> bool:
    lowered = text.lower()
    return any(word in lowered for word in BLOCKLIST)
