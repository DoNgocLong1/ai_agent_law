# AI Agent Luật Lao Động

Trợ lý hỏi đáp luật lao động Việt Nam: RAG trên văn bản luật trong `data/`, agent có tool tính trợ cấp thôi việc, API FastAPI stream câu trả lời qua SSE.

## 1. Cài đặt công cụ

| Công cụ | Bắt buộc | Dùng để |
|---|---|---|
| [uv](https://docs.astral.sh/uv/) | ✔ | Quản lý Python 3.12 và thư viện |
| [Docker](https://docs.docker.com/engine/install/) | ✔ | Chạy Qdrant (vector database) |
| Anthropic API key | ✔ | Gọi Claude, lấy tại [console.anthropic.com](https://console.anthropic.com) |
| [Claude Code](https://docs.claude.com/en/docs/claude-code) | | Dùng tool của dự án qua MCP |

```bash
# uv (Linux/macOS). uv tự tải Python 3.12 theo file .python-version
curl -LsSf https://astral.sh/uv/install.sh | sh
```

## 2. Cài đặt dự án

```bash
git clone https://github.com/DoNgocLong1/ai_agent_law.git
cd ai_agent_law

uv sync                  # tạo .venv và cài thư viện (torch bản CPU)
cp .env.example .env     # rồi điền ANTHROPIC_API_KEY
```

Các biến trong `.env`:

| Biến | Mặc định | Ý nghĩa |
|---|---|---|
| `ANTHROPIC_API_KEY` | | API key của Anthropic |
| `MODEL` | `claude-sonnet-5-5` | Model Claude dùng để trả lời |
| `QDRANT_URL` | `http://localhost:6333` | Địa chỉ Qdrant |
| `EMBEDDING_MODEL` | `BAAI/bge-m3` | Model embedding (tự tải từ Hugging Face lần đầu, khoảng 2 GB) |
| `MAX_AGENT_STEPS` | `5` | Số vòng tối đa của agent |
| `LANGFUSE_*` | | Để trống nếu không dùng tracing |

## 3. Chạy Qdrant

```bash
docker run -d --name qdrant -p 6333:6333 \
  -v "$(pwd)/qdrant_storage:/qdrant/storage" \
  qdrant/qdrant
```

Dashboard: http://localhost:6333/dashboard

> Giữ tham số `-v`: không có volume thì xóa container là mất hết dữ liệu đã nạp.
> Lần sau chỉ cần `docker start qdrant`.

## 4. Nạp dữ liệu

```bash
uv run python -m ingest.run_ingest
```

- Đọc các file `.pdf`, `.docx`, `.md` trong `data/`, cắt theo Điều, embed rồi lưu vào Qdrant.
- Lần đầu chạy lâu vì phải tải model Docling và model embedding.
- Chỉ cần chạy lại khi thêm, sửa hoặc xóa file trong `data/`. Lần chạy sau chỉ xử lý file đã thay đổi (so hash, lưu ở `data/.ingest_state.json`).

**Nạp lại toàn bộ** khi sửa `ingest/chunker.py`, đổi `EMBEDDING_MODEL`, hoặc Qdrant bị mất dữ liệu:

```bash
rm data/.ingest_state.json
curl -X DELETE http://localhost:6333/collections/luat_lao_dong
uv run python -m ingest.run_ingest
```

## 5. Chạy API

```bash
uv run fastapi dev app/main.py    # môi trường dev, tự reload khi sửa code
uv run fastapi run app/main.py    # môi trường chạy thật
```

Tài liệu API (Swagger): http://localhost:8000/docs

```bash
# Kiểm tra app
curl http://localhost:8000/health

# Hỏi đáp, câu trả lời stream theo SSE (-N để thấy chữ hiện dần)
curl -N -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "Làm việc bao lâu thì được trợ cấp thôi việc?"}'

# Đánh giá câu trả lời: score là -1, 0 hoặc 1
curl -X POST http://localhost:8000/feedback \
  -H "Content-Type: application/json" \
  -d '{"trace_id": "abc", "score": 1, "comment": "Đúng"}'
```

## 6. MCP server (dùng tool trong Claude Code hoặc IDE)

```bash
# Chạy thử
uv run python mcp_server.py

# Đăng ký với Claude Code (chạy một lần, trong thư mục dự án)
claude mcp add ai-agent-law -- uv run --directory "$(pwd)" python mcp_server.py
```

Tool có sẵn:
- `calc_severance`: tính trợ cấp thôi việc theo Điều 46 BLLĐ 2019. Không cần Qdrant.
- `search_docs`: tìm điều luật liên quan. Cần Qdrant đang chạy và đã nạp dữ liệu.

## 7. Đánh giá chất lượng

```bash
uv run python -m evals.retrieval_eval    # đo hit@5 của retriever
uv run python -m evals.answer_eval       # LLM-as-judge (chưa cài đặt)
```

- Bộ câu hỏi: `evals/datasets/rag_eval.csv`.
- Kết quả mỗi lần chạy được lưu trong `evals/results/`, để so sánh trước và sau khi sửa.

## 8. Test và kiểm tra code

```bash
uv run pytest                     # unit test, không gọi LLM thật, không cần Qdrant
uvx ruff check .                  # lint
uvx ruff format .                 # format code
uvx pyright --pythonpath .venv/bin/python app ingest evals tests mcp_server.py   # kiểm tra kiểu
```

## Cấu trúc thư mục

```
app/                    Code phục vụ người dùng
  main.py               Khởi tạo FastAPI, đăng ký router
  config.py             Đọc .env (pydantic-settings)
  api/                  /ask (SSE), /feedback, /health
  rag/                  retriever → generator → pipeline
  agent/                Vòng lặp agent và các tool (search_docs, calc_severance)
  llm/client.py         Bọc Anthropic SDK: retry, timeout
  safety/               Che PII, phát hiện nội dung nhạy cảm, kiểm tra output
  observability.py      Tracing, log token
prompts/                Prompt có version (answer_v3.md, classify_v2.md)
ingest/                 Nạp dữ liệu offline: loaders → chunker → run_ingest
evals/                  Đo chất lượng retrieval và câu trả lời
tests/                  Unit test
data/                   Văn bản luật nguồn
mcp_server.py           Bọc tool thành MCP server
```

## Lỗi thường gặp

| Lỗi | Cách xử lý |
|---|---|
| `Connection refused` tới `localhost:6333` | Qdrant chưa chạy: `docker start qdrant` |
| `/ask` lỗi `Collection luat_lao_dong not found` | Chưa nạp dữ liệu: chạy `ingest.run_ingest` |
| Ingest báo không có gì thay đổi nhưng Qdrant trống | Xóa `data/.ingest_state.json` rồi chạy lại |
| `authentication_error` từ Anthropic | Kiểm tra `ANTHROPIC_API_KEY` trong `.env` |
| VS Code báo lỗi import | Chọn interpreter `./.venv/bin/python` (Python: Select Interpreter) |
