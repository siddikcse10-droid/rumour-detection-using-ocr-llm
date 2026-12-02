"""Evidence-first claim review using Google Fact Check Tools and an optional LLM."""

import json
import os
from typing import Any

import httpx
from dotenv import load_dotenv

load_dotenv()

FACT_CHECK_URL = "https://factchecktools.googleapis.com/v1alpha1/claims:search"
OPENAI_RESPONSES_URL = "https://api.openai.com/v1/responses"


def _extract_output_text(payload: dict[str, Any]) -> str:
    """Extract text from a Responses API payload without assuming a fixed block order."""
    if isinstance(payload.get("output_text"), str):
        return payload["output_text"].strip()
    parts: list[str] = []
    for item in payload.get("output", []):
        for block in item.get("content", []):
            if block.get("type") in {"output_text", "text"} and block.get("text"):
                parts.append(block["text"])
    return "\n".join(parts).strip()


async def search_fact_checks(claim_text: str) -> list[dict[str, str]]:
    """Find published ClaimReview records. An API key is required by Google."""
    api_key = os.getenv("GOOGLE_FACT_CHECK_API_KEY")
    if not api_key:
        return []

    params = {"query": claim_text[:500], "pageSize": 5, "key": api_key}
    async with httpx.AsyncClient(timeout=12.0) as client:
        response = await client.get(FACT_CHECK_URL, params=params)
        response.raise_for_status()
        payload = response.json()

    results: list[dict[str, str]] = []
    for item in payload.get("claims", []):
        # Google returns Claim objects directly; accept a wrapped shape defensively too.\n        claim = item.get("claim", item)
        for review in claim.get("claimReview", []):
            publisher = review.get("publisher", {}).get("name", "Unknown publisher")
            url = review.get("url", "")
            if not url.startswith(("https://", "http://")):
                continue
            results.append({
                "claim": str(claim.get("text", ""))[:1000],
                "publisher": str(publisher)[:200],
                "title": str(review.get("title", "Fact-check review"))[:500],
                "rating": str(review.get("textualRating", "Not stated"))[:120],
                "review_date": str(review.get("reviewDate", ""))[:40],
                "url": url,
            })
            if len(results) >= 10:
                return results
    return results


async def _summarize_with_llm(claim_text: str, evidence: list[dict[str, str]]) -> str | None:
    """Summarize only retrieved reviews; the model must not invent a verdict or sources."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or not evidence:
        return None

    model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    prompt = (
        "You are assisting with a cautious fact-check review. The items below are published "
        "fact-check records, not necessarily independent or perfectly matched. Compare the "
        "user claim with the records. Summarize what the records say, identify uncertainty, "
        "and never infer truth beyond the cited records. Do not invent sources or ratings. "
        "Do not give a definitive true/false verdict. Keep the answer under 120 words.\n\n"
        f"USER CLAIM:\n{claim_text}\n\nRETRIEVED FACT-CHECK RECORDS:\n"
        f"{json.dumps(evidence, ensure_ascii=False)}"
    )
    async with httpx.AsyncClient(timeout=25.0) as client:
        response = await client.post(
            OPENAI_RESPONSES_URL,
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={"model": model, "input": prompt},
        )
        response.raise_for_status()
        return _extract_output_text(response.json()) or None


async def analyze_claim_with_evidence(claim_text: str) -> dict[str, Any]:
    """Return cited review records and an optional LLM summary, never a truth verdict."""
    if not claim_text.strip():
        raise ValueError("Claim text cannot be empty.")

    evidence: list[dict[str, str]] = []
    search_error = False
    if os.getenv("GOOGLE_FACT_CHECK_API_KEY"):
        try:
            evidence = await search_fact_checks(claim_text)
        except (httpx.HTTPError, ValueError):
            search_error = True

    if not evidence:
        if search_error:
            explanation = (
                "The fact-check search service could not be reached. No reliable evidence "
                "was retrieved, so this claim remains unverified."
            )
        elif not os.getenv("GOOGLE_FACT_CHECK_API_KEY"):
            explanation = (
                "Evidence search is not configured. Add GOOGLE_FACT_CHECK_API_KEY to enable "
                "searching published fact-check reviews. This claim remains unverified."
            )
        else:
            explanation = (
                "No matching published fact-check review was found. This does not prove the "
                "claim is true or false; it remains unverified."
            )
        return {
            "label": "UNVERIFIED",
            "confidence": "not_assessed",
            "explanation": explanation,
            "warning": "No verdict has been established. Check multiple reliable primary sources.",
            "sources": [],
            "llm_used": False,
        }

    llm_summary = None
    llm_error = False
    if os.getenv("OPENAI_API_KEY"):
        try:
            llm_summary = await _summarize_with_llm(claim_text, evidence)
        except (httpx.HTTPError, ValueError):
            llm_error = True

    ratings = sorted({item["rating"] for item in evidence if item["rating"] != "Not stated"})
    explanation = llm_summary or (
        f"Found {len(evidence)} published fact-check review(s). Their recorded rating(s): "
        f"{', '.join(ratings) if ratings else 'not stated'}. Read the original reviews before "
        "drawing a conclusion."
    )
    warning = (
        "These are third-party reviews, not an independent proof. Review the original sources "
        "and check whether they address the exact same claim."
    )
    if llm_error:
        warning += " The optional AI summary was unavailable; the retrieved review records are shown."
    return {
        "label": "FACT_CHECKS_FOUND",
        "confidence": "not_scored",
        "explanation": explanation,
        "warning": warning,
        "sources": evidence,
        "llm_used": bool(llm_summary),
    }
