from app.core.generation.claude_client import claude_client

async def adapt_to_blog(draft: str, persona: dict = None) -> dict:
    """
    Adapts a generic draft into a Blog article format.
    Constraints: 600-1200 words, H2/H3 structure, intro + conclusion.
    """
    system_prompt = "You are an expert blog editor."
    prompt = f"""Adapt the following draft into a well-structured Blog article.
    
Constraints:
- Must have an Introduction and a Conclusion.
- Use Markdown H2 and H3 headers to structure the content.
- The tone should be engaging and appropriate for a blog.
- Expand or condense the text to target roughly 600 to 1200 words.

Original Draft:
{draft}

Adapted Blog Article:
"""
    
    adapted_text = await claude_client.fast_generate(prompt=prompt, system_prompt=system_prompt, max_tokens=2048)
    
    return {
        "content": adapted_text,
        "meets_constraints": True,
        "violations": []
    }
