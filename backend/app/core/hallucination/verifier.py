import json
from app.core.generation.claude_client import claude_client
from app.core.hallucination.claim_extractor import strip_markdown_fence

async def verify_claim(claim: str, context_chunks: list[dict]) -> dict:
    """
    Verifies a claim against context chunks.
    Returns {"status": "supported"|"contradicted"|"not_found", "confidence": float, "supporting_chunk_id": str|None}
    """
    # Simple semantic filter could go here (e.g. embedding the claim and finding top 1-2 chunks), 
    # but for simplicity and robustness in Phase 4 we will just pass all chunks if the context is small,
    # or compile them into a text block.
    
    context_str = ""
    for i, chunk in enumerate(context_chunks):
        context_str += f"<chunk id=\"{chunk['id']}\">\n{chunk['document']}\n</chunk>\n\n"
        
    verify_prompt = f"""Context:
{context_str}

Claim: "{claim}"

Evaluate if the claim is supported by the context.
Respond with ONLY this JSON: {{"status": "supported"|"contradicted"|"not_found", "confidence": 0.0-1.0, "supporting_chunk_id": "<id>"}}
If supported, include the supporting_chunk_id. If contradicted or not_found, set supporting_chunk_id to null."""

    response_text = await claude_client.fast_generate(prompt=verify_prompt, max_tokens=256)
    cleaned = strip_markdown_fence(response_text)
    
    try:
        result = json.loads(cleaned)
        return {
            "status": result.get("status", "not_found"),
            "confidence": float(result.get("confidence", 0.0)),
            "supporting_chunk_id": result.get("supporting_chunk_id")
        }
    except Exception as e:
        print(f"Verification JSON error: {response_text}, error: {e}")
        return {"status": "not_found", "confidence": 0.0, "supporting_chunk_id": None}

async def verify_claims_batch(claims: list[str], context_chunks: list[dict]) -> list[dict]:
    # In a production app, we would use asyncio.gather here for speed.
    # For simplicity, we can do it sequentially or with gather. Let's use gather.
    import asyncio
    tasks = [verify_claim(claim, context_chunks) for claim in claims]
    results = await asyncio.gather(*tasks)
    
    # Zip claims with results
    final_results = []
    for claim, res in zip(claims, results):
        final_results.append({
            "claim": claim,
            "verification": res
        })
    return final_results
