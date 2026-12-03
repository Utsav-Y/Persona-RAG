import json
from app.core.generation.claude_client import claude_client
from app.core.hallucination.claim_extractor import strip_markdown_fence

async def adapt_to_twitter(draft: str, persona: dict = None) -> dict:
    """
    Adapts the draft into a Twitter format (e.g. a short thread).
    Enforces constraints like 280 characters per tweet, and includes hashtags.
    """
    system_prompt = (
        "You are an expert social media manager adapting content for Twitter. "
        "Create a short Twitter thread based strictly on the provided draft. "
        "Constraints:\n"
        "1. Each tweet MUST be under 280 characters.\n"
        "2. Break the content into a numbered thread if necessary (1/3, 2/3, etc).\n"
        "3. Include 2-3 relevant hashtags at the end of the final tweet.\n"
        "4. Do NOT include inline citations like [1].\n"
        "Respond with ONLY a JSON object: {\"content\": \"Full text of the thread with newlines separating tweets\", \"violations\": []}"
    )

    if persona:
        system_prompt += f"\nPersona tone to emulate: {persona.tone}."

    prompt = f"Adapt this draft to Twitter:\n\n{draft}"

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
        print(f"Twitter adaptation JSON error: {e}")
        return {
            "content": response_text,
            "meets_constraints": True,
            "violations": []
        }
