import textstat
from app.models.db_models import Persona

# Configurable scoring weights from §4.6
SCORING_WEIGHTS = {
    "factuality": 0.30,
    "audience_alignment": 0.25,
    "citation_coverage": 0.20,
    "platform_compliance": 0.15,
    "readability_match": 0.10,
}


def score_quality(
    draft: str,
    persona: Persona = None,
    hallucination_rate: float = 0.0,
    citation_coverage: float = 0.0,
    platform_results: dict = None,
    audience_alignment_score: float = None,
) -> dict:
    """
    Computes a composite quality score using the 5-part formula from §4.6.
    
    quality_score = 0.30 × factuality_score
                  + 0.25 × audience_alignment_score
                  + 0.20 × citation_coverage
                  + 0.15 × platform_compliance
                  + 0.10 × readability_match
    
    Returns the full breakdown alongside the composite so the frontend can show
    a radar/bar chart.
    """
    if not draft or not draft.strip():
        return {
            "composite_score": 0.0,
            "grade_level": 0.0,
            "reading_ease": 0.0,
            "adherence_score": 0.0,
            "target_grade": 0,
            "breakdown": {
                "factuality": 0.0,
                "audience_alignment": 0.0,
                "citation_coverage": 0.0,
                "platform_compliance": 0.0,
                "readability_match": 0.0,
            },
        }

    # --- Readability ---
    grade_level = textstat.flesch_kincaid_grade(draft)
    reading_ease = textstat.flesch_reading_ease(draft)
    target_grade = persona.reading_level if persona else 10

    # readability_match: 100 − |actual_grade − persona.reading_level| × 10, floored at 0
    readability_match = max(0.0, 100.0 - abs(grade_level - target_grade) * 10.0)

    # --- Factuality ---
    # factuality_score = (1 − hallucination_rate) × 100
    factuality_score = (1.0 - hallucination_rate) * 100.0

    # --- Citation Coverage ---
    # Already 0-100 scale
    citation_cov_score = citation_coverage * 100.0 if citation_coverage <= 1.0 else citation_coverage

    # --- Platform Compliance ---
    platform_compliance = 100.0
    if platform_results:
        total = len(platform_results)
        passing = sum(1 for r in platform_results.values() if r.get("meets_constraints", False))
        platform_compliance = (passing / total * 100.0) if total > 0 else 100.0

    # --- Audience Alignment ---
    # If not provided externally (from a Claude judge call), estimate from readability
    if audience_alignment_score is not None:
        aud_align = audience_alignment_score
    else:
        # Heuristic fallback: scale readability_match up a bit
        aud_align = min(100.0, readability_match * 1.1)

    # --- Composite ---
    composite = (
        SCORING_WEIGHTS["factuality"] * factuality_score
        + SCORING_WEIGHTS["audience_alignment"] * aud_align
        + SCORING_WEIGHTS["citation_coverage"] * citation_cov_score
        + SCORING_WEIGHTS["platform_compliance"] * platform_compliance
        + SCORING_WEIGHTS["readability_match"] * readability_match
    )

    # Keep backward compat with the old "adherence_score" field
    adherence_score = readability_match

    return {
        "composite_score": round(composite, 1),
        "grade_level": round(grade_level, 1),
        "reading_ease": round(reading_ease, 1),
        "adherence_score": round(adherence_score, 1),
        "target_grade": target_grade,
        "breakdown": {
            "factuality": round(factuality_score, 1),
            "audience_alignment": round(aud_align, 1),
            "citation_coverage": round(citation_cov_score, 1),
            "platform_compliance": round(platform_compliance, 1),
            "readability_match": round(readability_match, 1),
        },
    }
