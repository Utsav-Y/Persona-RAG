"""Tests for the quality scoring module."""
import pytest
from app.core.generation.quality_scorer import score_quality, SCORING_WEIGHTS


class TestScoringWeights:
    """Tests for the configurable scoring weights."""

    def test_weights_sum_to_one(self):
        """All scoring weights should sum to 1.0."""
        total = sum(SCORING_WEIGHTS.values())
        assert abs(total - 1.0) < 0.001, f"Weights sum to {total}, expected 1.0"

    def test_all_expected_keys_present(self):
        """All 5 scoring dimensions should be present."""
        expected = {"factuality", "audience_alignment", "citation_coverage", "platform_compliance", "readability_match"}
        assert set(SCORING_WEIGHTS.keys()) == expected


class TestScoreQuality:
    """Tests for the composite quality scoring function."""

    def test_empty_draft(self):
        """An empty draft should return zero scores."""
        result = score_quality("")
        assert result["composite_score"] == 0.0
        assert result["adherence_score"] == 0.0

    def test_returns_breakdown(self):
        """Scoring should return a full breakdown dict."""
        result = score_quality("This is a test sentence for scoring purposes.")
        assert "breakdown" in result
        assert "factuality" in result["breakdown"]
        assert "audience_alignment" in result["breakdown"]
        assert "citation_coverage" in result["breakdown"]
        assert "platform_compliance" in result["breakdown"]
        assert "readability_match" in result["breakdown"]

    def test_composite_in_range(self):
        """Composite score should be between 0 and 100."""
        result = score_quality(
            "Artificial intelligence is transforming industries worldwide.",
            hallucination_rate=0.1,
            citation_coverage=0.8,
        )
        assert 0 <= result["composite_score"] <= 100

    def test_perfect_factuality(self):
        """A hallucination_rate of 0 should yield factuality=100."""
        result = score_quality(
            "Test sentence.",
            hallucination_rate=0.0,
        )
        assert result["breakdown"]["factuality"] == 100.0

    def test_high_hallucination_lowers_score(self):
        """A high hallucination rate should lower the composite score."""
        low_hallucination = score_quality("Test.", hallucination_rate=0.1)
        high_hallucination = score_quality("Test.", hallucination_rate=0.9)
        assert low_hallucination["composite_score"] > high_hallucination["composite_score"]

    def test_platform_compliance_all_passing(self):
        """When all platforms pass constraints, platform_compliance should be 100."""
        platforms = {
            "blog": {"meets_constraints": True},
            "twitter": {"meets_constraints": True},
        }
        result = score_quality("Test.", platform_results=platforms)
        assert result["breakdown"]["platform_compliance"] == 100.0

    def test_platform_compliance_partial(self):
        """When some platforms fail, compliance should be less than 100."""
        platforms = {
            "blog": {"meets_constraints": True},
            "twitter": {"meets_constraints": False},
        }
        result = score_quality("Test.", platform_results=platforms)
        assert result["breakdown"]["platform_compliance"] == 50.0
