import json
import re
from app.core.generation.claude_client import claude_client

def strip_markdown_fence(text: str) -> str:
    """Removes markdown code fences if present."""
    text = text.strip()
    if text.startswith("```"):
        # Find first newline
        first_newline = text.find("\n")
        if first_newline != -1:
            text = text[first_newline+1:]
        if text.endswith("```"):
            text = text[:-3]
    return text.strip()

async def extract_claims(draft_text: str) -> list[str]:
    """
    Extracts every atomic, independently-verifiable factual claim from the text using Haiku.
    """
    system_prompt = (
        "Extract up to 10 key atomic, independently-verifiable factual claims from the text. "
        "Respond with ONLY a JSON array of strings, no other text."
    )
    
    response_text = await claude_client.fast_generate(
        prompt=draft_text, 
        system_prompt=system_prompt, 
        max_tokens=2048
    )
    
    cleaned_json = strip_markdown_fence(response_text)
    try:
        claims = json.loads(cleaned_json)
        if isinstance(claims, list):
            return claims
        return []
    except json.JSONDecodeError:
        # Fallback if the model hallucinated some extra text or bad JSON
        print(f"Failed to parse JSON claims: {response_text}")
        return []
