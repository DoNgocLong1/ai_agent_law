from ingest.chunker import chunk

TEXT = """Chương I
Điều 1. Phạm vi điều chỉnh
Nội dung điều 1.

Điều 2. Đối tượng áp dụng
Nội dung điều 2.
"""


def test_splits_by_article():
    chunks = chunk(TEXT, source="blld.pdf", metadata={"con_hieu_luc": True})
    assert [c.article for c in chunks] == ["Điều 1", "Điều 2"]
    assert chunks[1].text.startswith("Điều 2.")
    assert chunks[0].metadata == {"con_hieu_luc": True}


def test_falls_back_to_headings():
    chunks = chunk("# Câu hỏi 1\nA\n# Câu hỏi 2\nB", source="faq.md")
    assert [c.article for c in chunks] == ["Câu hỏi 1", "Câu hỏi 2"]


def test_no_structure_returns_whole_text():
    assert len(chunk("Văn bản không có cấu trúc", source="x.md")) == 1
