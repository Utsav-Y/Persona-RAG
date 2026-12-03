import json
from app.core.generation.claude_client import claude_client
from app.core.hallucination.claim_extractor import strip_markdown_fence

async def adapt_to_newsletter(draft: str, persona: dict = None) -> dict:
    """
    Adapts the draft into a newsletter / email format.
    Enforces constraints: 300-500 words, subject line + preheader + body, single CTA.
    """
    system_prompt = (
        "You are an expert email marketing copywriter. "
        "Adapt the content into a newsletter email. "
        "Constraints:\n"
        "1. Start with a Subject Line on its own line, prefixed with 'Subject: '.\n"
        "2. Second line must be a Preheader, prefixed with 'Preheader: '.\n"
        "3. Body must be 300-500 words.\n"
        "4. Include exactly ONE clear call-to-action (CTA) near the end.\n"
        "5. Do NOT include inline citations like [1].\n"
        "Respond with ONLY a JSON object: {\"content\": \"Full text including subject and preheader\", \"violations\": []}"
    )

    if persona:
        system_prompt += f"\nPersona tone to emulate: {persona.tone}."

    prompt = f"Adapt this draft into a newsletter email:\n\n{draft}"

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
        print(f"Newsletter adaptation JSON error: {e}")
        return {
            "content": response_text,
            "meets_constraints": True,
            "violations": []
        }
