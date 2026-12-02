import asyncio

import pytest

from backend.app.services.fact_check import _extract_output_text, analyze_claim_with_evidence


def test_analysis_stays_unverified_without_fact_check_api_key(monkeypatch):
    monkeypatch.delenv("GOOGLE_FACT_CHECK_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    result = asyncio.run(analyze_claim_with_evidence("A sample claim"))

    assert result["label"] == "UNVERIFIED"
    assert result["sources"] == []
    assert result["llm_used"] is False
    assert "not configured" in result["explanation"]


def test_extract_output_text_from_responses_payload():
    payload = {
        "output": [
            {"content": [{"type": "output_text", "text": "Evidence summary."}]}
        ]
    }
    assert _extract_output_text(payload) == "Evidence summary."


def test_empty_claim_is_rejected():
    with pytest.raises(ValueError):
        asyncio.run(analyze_claim_with_evidence("   "))


def test_google_claim_response_is_parsed(monkeypatch):
    import backend.app.services.fact_check as service

    class FakeResponse:
        def raise_for_status(self):
            return None

        def json(self):
            return {
                "claims": [{
                    "text": "Sample claim",
                    "claimReview": [{
                        "publisher": {"name": "Example Fact Checker"},
                        "title": "Review title",
                        "textualRating": "False",
                        "reviewDate": "2026-01-01",
                        "url": "https://example.org/review",
                    }],
                }]
            }

    class FakeClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return None

        async def get(self, *args, **kwargs):
            return FakeResponse()

    monkeypatch.setenv("GOOGLE_FACT_CHECK_API_KEY", "test-key")
    monkeypatch.setattr(service.httpx, "AsyncClient", FakeClient)

    result = asyncio.run(service.search_fact_checks("Sample claim"))

    assert len(result) == 1
    assert result[0]["claim"] == "Sample claim"
    assert result[0]["rating"] == "False"
    assert result[0]["publisher"] == "Example Fact Checker"
