"""Tests for the generation pipeline orchestration."""
import pytest
from app.core.pipeline import run_generation_pipeline


class TestPipelineBaseline:
    """Tests for the baseline mode of the pipeline."""

    @pytest.mark.skipif(
        True,  # Set to False when ANTHROPIC_API_KEY is available
        reason="Requires a valid ANTHROPIC_API_KEY to call Claude"
    )
    @pytest.mark.asyncio
    async def test_baseline_mode_returns_expected_keys(self):
        """Baseline mode should return the expected result structure."""
        result = await run_generation_pipeline(
            topic="What is machine learning?",
            persona_id=1,
            platforms=["blog"],
            baseline_mode=True
        )
        assert "topic" in result
        assert "draft" in result
        assert "hallucination_stats" in result
        assert "quality_metrics" in result
        assert "platforms" in result
        assert result["retrieved_chunks"] == 0
        assert result["persona_used"] == "Baseline (None)"

    @pytest.mark.skipif(
        True,  # Set to False when ANTHROPIC_API_KEY is available
        reason="Requires a valid ANTHROPIC_API_KEY to call Claude"
    )
    @pytest.mark.asyncio
    async def test_full_pipeline_returns_expected_keys(self):
        """Full pipeline should return the expected result structure."""
        result = await run_generation_pipeline(
            topic="What is machine learning?",
            persona_id=1,
            platforms=["blog"],
            baseline_mode=False
        )
        assert "topic" in result
        assert "draft" in result
        assert "hallucination_stats" in result
        assert "quality_metrics" in result
        assert "citations" in result
        assert "platforms" in result
        assert result["retrieved_chunks"] >= 0


class TestPipelineStructure:
    """Tests for pipeline function signature and structure (no API calls)."""

    def test_pipeline_is_async(self):
        """The pipeline function should be an async coroutine."""
        import asyncio
        assert asyncio.iscoroutinefunction(run_generation_pipeline)

    def test_pipeline_accepts_baseline_mode(self):
        """The pipeline function should accept baseline_mode parameter."""
        import inspect
        sig = inspect.signature(run_generation_pipeline)
        assert "baseline_mode" in sig.parameters
        assert sig.parameters["baseline_mode"].default is False

    def test_pipeline_accepts_platforms(self):
        """The pipeline function should accept platforms parameter."""
        import inspect
        sig = inspect.signature(run_generation_pipeline)
        assert "platforms" in sig.parameters
