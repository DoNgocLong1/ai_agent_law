"""Che thông tin cá nhân trước khi gửi cho LLM hoặc ghi log."""
import re

PATTERNS = {
    "EMAIL": re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"),
    "CCCD": re.compile(r"\b\d{12}\b"),
    "PHONE": re.compile(r"(?<!\d)(?:\+84|0)\d{9}(?!\d)"),
}


def mask_pii(text: str) -> str:
    for label, pattern in PATTERNS.items():
        text = pattern.sub(f"[{label}]", text)
    return text
