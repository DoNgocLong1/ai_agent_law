from fastapi.testclient import TestClient

from app.main import app
from app.rag.pipeline import get_pipeline


class FakePipeline:
    async def stream(self, question: str):
        for part in ["Theo ", "Điều 46 [1]"]:
            yield part


def test_health():
    assert TestClient(app).get("/health").json() == {"status": "ok"}


def test_ask_streams_sse():
    app.dependency_overrides[get_pipeline] = FakePipeline
    try:
        resp = TestClient(app).post("/ask", json={"question": "Trợ cấp thôi việc?"})
    finally:
        app.dependency_overrides.clear()
    assert resp.headers["content-type"].startswith("text/event-stream")
    assert "data: Theo \n\n" in resp.text
    assert "event: done" in resp.text


def test_feedback_validates_score():
    client = TestClient(app)
    assert client.post("/feedback", json={"trace_id": "t1", "score": 1}).status_code == 200
    assert client.post("/feedback", json={"trace_id": "t1", "score": 5}).status_code == 422
