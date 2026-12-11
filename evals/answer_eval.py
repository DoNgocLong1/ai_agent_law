"""Chấm câu trả lời bằng LLM-as-judge.

Chạy: uv run python -m evals.answer_eval
"""
# TODO:
# 1. Với mỗi câu trong rag_eval.csv, gọi Pipeline để lấy câu trả lời.
# 2. Gửi (câu hỏi, nguồn, câu trả lời) cho model judge, chấm: đúng nguồn, trung thực với nguồn, từ chối đúng câu ngoài phạm vi.
# 3. Ghi kết quả vào evals/results/answer_<timestamp>.json để so sánh trước và sau khi sửa.


def main() -> None:
    raise NotImplementedError


if __name__ == "__main__":
    main()
