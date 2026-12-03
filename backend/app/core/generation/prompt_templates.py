def build_rag_prompt(topic: str, context_chunks: list[dict]) -> str:
    """
    Constructs the RAG generation prompt. The model is explicitly instructed to
    SYNTHESIZE and BLEND the retrieved context — not copy it — answering the
    specific user query angle rather than summarising the raw chunks.
    """
    if not context_chunks:
        context_str = "(No relevant context was found in the corpus. Generate based on general knowledge but flag any uncertainty.)"
    else:
        context_parts = []
        for i, chunk in enumerate(context_chunks):
            source = chunk.get("metadata", {}).get("title") or chunk.get("metadata", {}).get("source", "Unknown Source")
            text = chunk.get("document", "")
            context_parts.append(f"[SOURCE {i+1}: {source}]\n{text}")
        context_str = "\n\n---\n\n".join(context_parts)

    prompt = f"""You are a professional content writer and subject-matter synthesiser.

Your task: Write a COMPLETELY NEW, well-structured article that answers the user's query below.

USER QUERY / TOPIC:
{topic}

RETRIEVED KNOWLEDGE BASE (your source material):
---
{context_str}
---

STRICT INSTRUCTIONS:
1. **Synthesise, do NOT copy.** The output must be a freshly written article in your own words. Never copy sentences verbatim from the source material above.
2. **Answer the specific query.** Structure the article around what the user is asking, not around the structure of the source chunks.
3. **Blend multiple sources.** If multiple source chunks are relevant, weave information from all of them into one coherent narrative.
4. **Stay grounded.** Every factual claim MUST be supported by the provided sources. Do not introduce facts that are not present in the source material.
5. **Add value.** Use clear explanations, examples, and logical flow. The result should read like a high-quality article, not a copy-paste of retrieved text.
6. **Format properly.** Use a title, clear paragraphs, and section headings where appropriate.

Write the complete synthesised article now:
"""
    return prompt


def build_baseline_prompt(topic: str) -> str:
    """
    Prompt for the baseline (no-RAG) mode. Used for evaluation comparison.
    """
    return f"""You are a professional content writer.

Write a comprehensive, well-structured article about the following topic.

TOPIC: {topic}

Write a detailed, engaging article with a clear structure. Use headings, logical flow, and thorough explanations.
"""
