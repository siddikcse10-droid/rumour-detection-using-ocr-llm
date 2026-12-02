import pytest

from backend.app.services.fact_check import _extract_output_text, analyze_claim_with_evidence


@pytest.mark.asyncio
async def test_analysis_stays_unverified_without_fact_check_api_key(monkeypatch):
    monkeypatch.delenv("GOOGLE_FACT_CHECK_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    result = await analyze_claim_with_evidence("A sample claim")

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
        import asyncio
        asyncio.run(analyze_claim_with_evidence("   "))
