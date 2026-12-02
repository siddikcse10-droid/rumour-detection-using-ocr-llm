"""Safe analysis response helpers; this module does not verify factual truth."""

from dataclasses import asdict, dataclass


@dataclass
class AnalysisResult:
    label: str
    confidence: str
    explanation: str
    warning: str


def create_unverified_result(claim_text: str) -> dict[str, str]:
    """Return a conservative result until evidence-backed verification is implemented."""
    if not claim_text.strip():
        raise ValueError("Claim text cannot be empty.")
    result = AnalysisResult(
        label="UNVERIFIED",
        confidence="not_assessed",
        explanation=(
            "The text has been received, but no reliable external evidence has been checked. "
            "This system cannot determine whether the claim is true or false yet."
        ),
        warning="Do not treat this output as a fact-check. Verify the claim using reliable sources.",
    )
    return asdict(result)
