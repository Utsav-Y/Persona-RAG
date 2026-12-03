"""
Question generators for each question type (MCQ, Short Answer, Long Answer).
Each generator calls the LLM with RBT-aware prompts and parses the JSON response,
ensuring every question is tagged with its Bloom's Taxonomy cognitive level.
"""

import json
import re
import logging
from app.core.generation.claude_client import claude_client
from app.core.questionpaper.prompt_templates import (
    build_mcq_prompt,
    build_short_answer_prompt,
    build_long_answer_prompt,
    VALID_RBT_KEYS,
)

logger = logging.getLogger(__name__)


def _strip_markdown_fence(text: str) -> str:
    """Remove markdown code fences if the LLM wraps its response."""
    text = text.strip()
    if text.startswith("```"):
        first_newline = text.find("\n")
        if first_newline != -1:
            text = text[first_newline + 1:]
        if text.endswith("```"):
            text = text[:-3]
    return text.strip()


def _parse_json_array(raw: str) -> list:
    """Best-effort parse of JSON array from LLM output."""
    cleaned = _strip_markdown_fence(raw or "")
    try:
        parsed = json.loads(cleaned)
        if isinstance(parsed, list):
            return parsed
        return []
    except json.JSONDecodeError:
        # Try to extract JSON array via regex as a fallback
        match = re.search(r'\[.*\]', cleaned, re.DOTALL)
        if match:
            try:
                return json.loads(match.group())
            except json.JSONDecodeError:
                pass
        logger.error("Failed to parse question JSON: %s...", cleaned[:200])
        return []


def _normalize_rbt_level(level: str) -> str:
    """Normalize an RBT level string to a valid key, with fallback."""
    if not level:
        return "remember"
    normalized = level.strip().lower()
    if normalized in VALID_RBT_KEYS:
        return normalized
    # Try partial matching
    for key in VALID_RBT_KEYS:
        if key.startswith(normalized) or normalized.startswith(key):
            return key
    return "remember"


async def generate_mcqs(
    context_chunks: list[dict],
    topic: str,
    rbt_levels: list[str] = None,
    count: int = 5,
) -> list[dict]:
    """Generate Multiple Choice Questions from retrieved context with RBT tagging."""
    if rbt_levels is None:
        rbt_levels = VALID_RBT_KEYS

    prompt = build_mcq_prompt(topic, context_chunks, rbt_levels, count)
    system_prompt = "You are an expert exam question setter trained in Revised Bloom's Taxonomy. Respond with ONLY valid JSON arrays."

    raw = await claude_client.generate_text(
        prompt=prompt, system_prompt=system_prompt, max_tokens=max(2048, count * 400)
    )
    questions = _parse_json_array(raw)

    # Validate and normalize each MCQ
    validated = []
    for q in questions:
        if isinstance(q, dict) and all(k in q for k in ("question", "options", "correct_answer")):
            validated.append({
                "question": q["question"],
                "options": q["options"],
                "correct_answer": q["correct_answer"],
                "explanation": q.get("explanation", ""),
                "rbt_level": _normalize_rbt_level(q.get("rbt_level", "")),
                "marks": 1,
            })
    return validated


async def generate_short_answer(
    context_chunks: list[dict],
    topic: str,
    rbt_levels: list[str] = None,
    count: int = 3,
) -> list[dict]:
    """Generate Short Answer Questions from retrieved context with RBT tagging."""
    if rbt_levels is None:
        rbt_levels = VALID_RBT_KEYS

    prompt = build_short_answer_prompt(topic, context_chunks, rbt_levels, count)
    system_prompt = "You are an expert exam question setter trained in Revised Bloom's Taxonomy. Respond with ONLY valid JSON arrays."

    raw = await claude_client.generate_text(
        prompt=prompt, system_prompt=system_prompt, max_tokens=max(2048, count * 400)
    )
    questions = _parse_json_array(raw)

    validated = []
    for q in questions:
        if isinstance(q, dict) and "question" in q:
            validated.append({
                "question": q["question"],
                "expected_answer": q.get("expected_answer", ""),
                "key_points": q.get("key_points", []),
                "rbt_level": _normalize_rbt_level(q.get("rbt_level", "")),
                "marks": 3,
            })
    return validated


async def generate_long_answer(
    context_chunks: list[dict],
    topic: str,
    rbt_levels: list[str] = None,
    count: int = 2,
) -> list[dict]:
    """Generate Long Answer / Essay Questions from retrieved context with RBT tagging."""
    if rbt_levels is None:
        rbt_levels = VALID_RBT_KEYS

    prompt = build_long_answer_prompt(topic, context_chunks, rbt_levels, count)
    system_prompt = "You are an expert exam question setter trained in Revised Bloom's Taxonomy. Respond with ONLY valid JSON arrays."

    raw = await claude_client.generate_text(
        prompt=prompt, system_prompt=system_prompt, max_tokens=max(3000, count * 700)
    )
    questions = _parse_json_array(raw)

    validated = []
    for q in questions:
        if isinstance(q, dict) and "question" in q:
            validated.append({
                "question": q["question"],
                "expected_answer": q.get("expected_answer", ""),
                "key_points": q.get("key_points", []),
                "rbt_level": _normalize_rbt_level(q.get("rbt_level", "")),
                "marks": 5,
            })
    return validated
