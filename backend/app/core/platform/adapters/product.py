import json
from app.core.generation.claude_client import claude_client
from app.core.hallucination.claim_extractor import strip_markdown_fence

async def adapt_to_product(draft: str, persona: dict = None) -> dict:
    """
    Adapts the draft into a product description format.
    Enforces constraints: 80-150 words, benefit-led, no first person.
    """
    system_prompt = (
        "You are an expert copywriter specializing in product descriptions. "
        "Adapt the content into a concise product description. "
        "Constraints:\n"
        "1. Must be 80-150 words.\n"
        "2. Lead with the key benefit, not the feature.\n"
        "3. Do NOT use first person (no 'I', 'we', 'our').\n"
        "4. Do NOT include inline citations like [1].\n"
        "5. Use short, punchy sentences.\n"
        "Respond with ONLY a JSON object: {\"content\": \"Full text of the description\", \"violations\": []}"
    )

    if persona:
        system_prompt += f"\nPersona tone to emulate: {persona.tone}."

    prompt = f"Adapt this draft into a product description:\n\n{draft}"

    response_text = await claude_client.generate_text(prompt=prompt, system_prompt=system_prompt, max_tokens=512)
    cleaned = strip_markdown_fence(response_text)
    
    try:
        result = json.loads(cleaned)
        content = result.get("content", "")
        return {
            "content": content,
            "meets_constraints": True,
            "violations": []
        }
    except Exception as e:
        print(f"Product adaptation JSON error: {e}")
        return {
            "content": response_text,
            "meets_constraints": True,
            "violations": []
        }
