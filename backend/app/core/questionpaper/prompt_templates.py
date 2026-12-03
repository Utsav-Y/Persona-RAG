"""
Prompt templates for question paper generation using Revised Bloom's Taxonomy (RBT).

The Six RBT Levels (lowest → highest cognitive demand):
  1. Remember  — Recall facts and basic concepts
  2. Understand — Explain ideas or concepts
  3. Apply     — Use information in new situations
  4. Analyze   — Draw connections and break information into parts
  5. Evaluate  — Justify a stand or decision
  6. Create    — Produce new or original work

Each prompt instructs the LLM to generate questions ONLY from the provided context,
tagged with their RBT level and using level-appropriate action verbs.
"""

# ── RBT level definitions with action verbs ──────────────────────

RBT_LEVELS = {
    "remember": {
        "label": "Remember",
        "description": "Recall facts, terms, basic concepts, and answers.",
        "action_verbs": "define, list, name, identify, recall, state, match, label, recognize, memorize",
        "instruction": "Generate REMEMBER-level questions. These should test the student's ability to recall or recognize factual information directly stated in the source material. Use verbs like: define, list, name, identify, recall, state.",
    },
    "understand": {
        "label": "Understand",
        "description": "Explain ideas or concepts in one's own words.",
        "action_verbs": "describe, explain, summarize, paraphrase, classify, compare, interpret, discuss, distinguish",
        "instruction": "Generate UNDERSTAND-level questions. These should test the student's ability to explain, interpret, or summarize information in their own words. Use verbs like: describe, explain, summarize, compare, interpret, discuss.",
    },
    "apply": {
        "label": "Apply",
        "description": "Use information in new or practical situations.",
        "action_verbs": "apply, demonstrate, solve, use, implement, execute, illustrate, show, compute",
        "instruction": "Generate APPLY-level questions. These should test the student's ability to use learned knowledge in new situations, solve problems, or demonstrate practical usage. Use verbs like: apply, demonstrate, solve, use, implement, illustrate.",
    },
    "analyze": {
        "label": "Analyze",
        "description": "Draw connections among ideas, break information into parts, examine relationships.",
        "action_verbs": "analyze, differentiate, compare, contrast, examine, deconstruct, organize, categorize, relate",
        "instruction": "Generate ANALYZE-level questions. These should test the student's ability to break information into parts, find patterns, identify causes, draw connections, and examine relationships. Use verbs like: analyze, differentiate, compare, contrast, examine, categorize.",
    },
    "evaluate": {
        "label": "Evaluate",
        "description": "Justify a stand or decision through critical judgement.",
        "action_verbs": "evaluate, justify, judge, critique, assess, argue, defend, prioritize, recommend",
        "instruction": "Generate EVALUATE-level questions. These should test the student's ability to make judgements, justify decisions, assess value, critique approaches, or defend positions based on evidence. Use verbs like: evaluate, justify, judge, critique, assess, argue, defend.",
    },
    "create": {
        "label": "Create",
        "description": "Produce new or original work by combining elements in novel ways.",
        "action_verbs": "create, design, propose, construct, develop, formulate, devise, plan, compose",
        "instruction": "Generate CREATE-level questions. These should test the student's ability to produce something new — design solutions, propose approaches, formulate hypotheses, or combine concepts in original ways. Use verbs like: create, design, propose, construct, develop, formulate.",
    },
}

VALID_RBT_KEYS = list(RBT_LEVELS.keys())


def _build_rbt_instruction(rbt_levels: list[str]) -> str:
    """Build combined RBT instruction when multiple levels are selected."""
    if not rbt_levels:
        rbt_levels = VALID_RBT_KEYS  # default to all levels

    parts = []
    for level in rbt_levels:
        info = RBT_LEVELS.get(level)
        if info:
            parts.append(
                f"- **{info['label']}** ({info['description']}): {info['instruction']} "
                f"Action verbs: {info['action_verbs']}."
            )

    if len(rbt_levels) == 1:
        info = RBT_LEVELS[rbt_levels[0]]
        return (
            f"RBT LEVEL: {info['label'].upper()}\n"
            f"{info['instruction']}\n"
            f"Action verbs to use: {info['action_verbs']}.\n"
            f"IMPORTANT: Tag every question with \"rbt_level\": \"{rbt_levels[0]}\"."
        )
    else:
        level_list = "\n".join(parts)
        return (
            f"REVISED BLOOM'S TAXONOMY LEVELS TO COVER:\n{level_list}\n\n"
            f"Distribute questions across the specified RBT levels. "
            f"Tag EVERY question with its \"rbt_level\" field (one of: {', '.join(rbt_levels)}). "
            f"Ensure a good spread across the requested levels."
        )


def build_mcq_prompt(topic: str, context_chunks: list[dict], rbt_levels: list[str], count: int) -> str:
    context_str = _format_context(context_chunks)
    rbt_instruction = _build_rbt_instruction(rbt_levels)

    return f"""You are an expert exam question paper setter trained in Revised Bloom's Taxonomy (RBT).

TASK: Generate exactly {count} Multiple Choice Questions (MCQs) on the topic "{topic}".

{rbt_instruction}

SOURCE MATERIAL (you MUST base all questions on this context — do NOT use outside knowledge):
---
{context_str}
---

STRICT RULES:
1. Every question MUST be answerable from or grounded in the concepts of the provided source material. For mathematical or quantitative topics, you are explicitly encouraged to generate practical calculation, computation, and solving problems (e.g. solve equations, calculate values) that test the application of those concepts.
2. Each MCQ must have exactly 4 options labeled A, B, C, D.
3. Exactly ONE option must be correct.
4. Distractors (wrong options) should be plausible but clearly incorrect based on the source material.
5. Questions should cover different aspects of the topic — avoid repetition.
6. Each question carries 1 mark.
7. Each question MUST be tagged with its RBT level.
8. The question wording MUST use action verbs appropriate to its RBT level.

RESPOND WITH ONLY a valid JSON array. No other text, no markdown fences.
Each element must have this exact structure:
[
  {{
    "question": "The question text (using appropriate RBT action verbs)",
    "options": {{
      "A": "First option",
      "B": "Second option",
      "C": "Third option",
      "D": "Fourth option"
    }},
    "correct_answer": "A",
    "explanation": "Brief explanation of why this is correct, referencing the source material",
    "rbt_level": "remember",
    "marks": 1
  }}
]

Generate exactly {count} MCQs now:"""


def build_short_answer_prompt(topic: str, context_chunks: list[dict], rbt_levels: list[str], count: int) -> str:
    context_str = _format_context(context_chunks)
    rbt_instruction = _build_rbt_instruction(rbt_levels)

    return f"""You are an expert exam question paper setter trained in Revised Bloom's Taxonomy (RBT).

TASK: Generate exactly {count} Short Answer Questions on the topic "{topic}".

{rbt_instruction}

SOURCE MATERIAL (you MUST base all questions on this context — do NOT use outside knowledge):
---
{context_str}
---

STRICT RULES:
1. Every question MUST be answerable from or grounded in the concepts of the provided source material. For mathematical or quantitative topics, you are explicitly encouraged to generate practical numerical calculations or solving problems (e.g. solve equations, compute derivatives) that test the application of those concepts, and show the step-by-step solution in the expected answer.
2. Expected answers should be 2-4 sentences long (or show equivalent mathematical derivation steps).
3. Questions should use action verbs matching their RBT level.
4. Cover different aspects of the topic — avoid repetition.
5. Each question carries 3 marks.
6. Each question MUST be tagged with its RBT level.

RESPOND WITH ONLY a valid JSON array. No other text, no markdown fences.
Each element must have this exact structure:
[
  {{
    "question": "The question text (using appropriate RBT action verbs)",
    "expected_answer": "A concise 2-4 sentence model answer based on the source material",
    "key_points": ["point 1", "point 2", "point 3"],
    "rbt_level": "understand",
    "marks": 3
  }}
]

Generate exactly {count} short answer questions now:"""


def build_long_answer_prompt(topic: str, context_chunks: list[dict], rbt_levels: list[str], count: int) -> str:
    context_str = _format_context(context_chunks)
    rbt_instruction = _build_rbt_instruction(rbt_levels)

    return f"""You are an expert exam question paper setter trained in Revised Bloom's Taxonomy (RBT).

TASK: Generate exactly {count} Long Answer / Essay Questions on the topic "{topic}".

{rbt_instruction}

SOURCE MATERIAL (you MUST base all questions on this context — do NOT use outside knowledge):
---
{context_str}
---

STRICT RULES:
1. Every question MUST be answerable from or grounded in the concepts of the provided source material. For mathematical or quantitative topics, you are explicitly encouraged to generate detailed multi-step computational problems, proofs, or complex solving exercises (e.g. prove a theorem, solve a multi-step calculus problem) that apply those concepts, demonstrating the full step-by-step derivation/solution in the model answer.
2. Questions should require detailed, structured answers (8-12 sentences or equivalent mathematical derivation steps).
3. Questions should use action verbs matching their RBT level.
4. Each question should require synthesizing information from multiple parts of the source material.
5. Each question carries 5 marks.
6. Each question MUST be tagged with its RBT level.

RESPOND WITH ONLY a valid JSON array. No other text, no markdown fences.
Each element must have this exact structure:
[
  {{
    "question": "The question text (using appropriate RBT action verbs)",
    "expected_answer": "A detailed model answer covering all key aspects",
    "key_points": ["major point 1", "major point 2", "major point 3", "major point 4", "major point 5"],
    "rbt_level": "analyze",
    "marks": 5
  }}
]

Generate exactly {count} long answer questions now:"""


def _format_context(context_chunks: list[dict]) -> str:
    """Format retrieved chunks into a readable context string."""
    if not context_chunks:
        return "(No relevant context found.)"

    parts = []
    for i, chunk in enumerate(context_chunks):
        source = chunk.get("metadata", {}).get("title") or chunk.get("metadata", {}).get("source", "Unknown Source")
        text = chunk.get("document", "")
        parts.append(f"[SOURCE {i+1}: {source}]\n{text}")
    return "\n\n---\n\n".join(parts)
