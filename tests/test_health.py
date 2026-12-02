from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)


def test_health_endpoint_returns_ok() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_analyze_endpoint_returns_unverified_not_false_certainty(monkeypatch) -> None:
    monkeypatch.delenv("GOOGLE_FACT_CHECK_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    response = client.post("/api/v1/analyze", json={"text": "A sample claim"})
    assert response.status_code == 200
    assert response.json()["label"] == "UNVERIFIED"
    assert "No verdict has been established" in response.json()["warning"]
    assert response.json()["id"] > 0


def test_history_endpoint_returns_saved_claim() -> None:
    response = client.get("/api/v1/history")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_history_limit_is_validated() -> None:
    response = client.get("/api/v1/history?limit=101")
    assert response.status_code == 422


def test_analyze_endpoint_rejects_empty_text() -> None:
    response = client.post("/api/v1/analyze", json={"text": ""})
    assert response.status_code == 422


def test_ocr_endpoint_rejects_unsupported_media_type() -> None:
    response = client.post("/api/v1/ocr/extract", files={"file": ("note.txt", b"not an image", "text/plain")})
    assert response.status_code == 415


def test_ocr_endpoint_rejects_invalid_image() -> None:
    response = client.post("/api/v1/ocr/extract", files={"file": ("broken.png", b"not an image", "image/png")})
    assert response.status_code == 422


def test_ocr_endpoint_extracts_text_when_ocr_service_succeeds(monkeypatch) -> None:
    import backend.app.main as main_module
    monkeypatch.setattr(main_module, "extract_text_from_image_bytes", lambda _: "Example text from image")
    response = client.post(
        "/api/v1/ocr/extract",
        files={"file": ("sample.png", b"fake-image-bytes", "image/png")},
    )
    assert response.status_code == 200
    assert response.json()["extracted_text"] == "Example text from image"
    assert response.json()["status"] == "completed"
