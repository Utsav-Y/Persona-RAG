"""Tests for the hallucination detection pipeline (claim extraction + verification)."""
import pytest
import json
from app.core.hallucination.claim_extractor import strip_markdown_fence


class TestStripMarkdownFence:
    """Tests for the utility that strips markdown code fences from LLM output."""

    def test_strips_json_fence(self):
        text = '```json\n["claim one", "claim two"]\n```'
        result = strip_markdown_fence(text)
        parsed = json.loads(result)
        assert isinstance(parsed, list)
        assert len(parsed) == 2

    def test_strips_plain_fence(self):
        text = '```\n{"key": "value"}\n```'
        result = strip_markdown_fence(text)
        parsed = json.loads(result)
        assert parsed["key"] == "value"

    def test_no_fence_passthrough(self):
        text = '["already clean"]'
        result = strip_markdown_fence(text)
        parsed = json.loads(result)
        assert parsed == ["already clean"]

    def test_empty_string(self):
        assert strip_markdown_fence("") == ""

    def test_whitespace_handling(self):
        text = '  ```json\n["a"]\n```  '
        result = strip_markdown_fence(text.strip())
        parsed = json.loads(result)
        assert parsed == ["a"]


class TestClaimExtraction:
    """Integration tests for claim extraction (requires API key)."""

    @pytest.mark.skipif(
        True,  # Set to False when ANTHROPIC_API_KEY is available
        reason="Requires a valid ANTHROPIC_API_KEY to call Claude"
    )
    @pytest.mark.asyncio
    async def test_extract_claims_returns_list(self):
        from app.core.hallucination.claim_extractor import extract_claims
        claims = await extract_claims("Python was created by Guido van Rossum in 1991.")
        assert isinstance(claims, list)
        assert len(claims) > 0


class TestVerification:
    """Integration tests for claim verification (requires API key)."""

    @pytest.mark.skipif(
        True,  # Set to False when ANTHROPIC_API_KEY is available
        reason="Requires a valid ANTHROPIC_API_KEY to call Claude"
    )
    @pytest.mark.asyncio
    async def test_verify_returns_results(self):
        from app.core.hallucination.verifier import verify_claims_batch
        claims = ["Python was created by Guido van Rossum."]
        context = [{"text": "Python is a programming language created by Guido van Rossum.", "metadata": {}}]
        results = await verify_claims_batch(claims, context)
        assert isinstance(results, list)
        assert len(results) == 1
