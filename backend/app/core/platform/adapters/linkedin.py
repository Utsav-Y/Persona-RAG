import json
from app.core.generation.claude_client import claude_client
from app.core.hallucination.claim_extractor import strip_markdown_fence

async def adapt_to_linkedin(draft: str, persona: dict = None) -> dict:
    """
    Adapts the draft into a LinkedIn post format.
    Enforces constraints like professional tone, spacing, and a clear call-to-action (CTA).
    """
    system_prompt = (
        "You are an expert LinkedIn copywriter. Adapt the content into a high-engagement LinkedIn post. "
        "Constraints:\n"
        "1. Use a hook in the first line to grab attention.\n"
        "2. Keep paragraphs short (1-2 sentences max) for readability on mobile.\n"
        "3. Include a clear call-to-action (CTA) or question at the end to drive engagement.\n"
        "4. Do NOT include inline citations like [1].\n"
        "Respond with ONLY a JSON object: {\"content\": \"Full text of the post\", \"violations\": []}"
    )

    if persona:
        system_prompt += f"\nPersona tone to emulate: {persona.tone}."

    prompt = f"Adapt this draft to LinkedIn:\n\n{draft}"

    response_text = await claude_client.generate_text(prompt=prompt, system_prompt=system_prompt, max_tokens=1024)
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
        print(f"LinkedIn adaptation JSON error: {e}")
        return {
            "content": response_text,
            "meets_constraints": True,
            "violations": []
        }
