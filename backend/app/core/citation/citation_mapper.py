from app.core.generation.claude_client import claude_client

async def map_citations_and_fix_hallucinations(draft: str, verified_claims: list[dict], context_chunks: list[dict]) -> dict:
    """
    Takes the original draft and the list of verified claims.
    Re-writes the draft to:
    1. Remove or fix any contradicted/not_found claims.
    2. Insert inline citation markers [1], [2], etc. for supported claims.
    Returns the new draft, the citation list, and hallucination rate.
    """
    total_claims = len(verified_claims)
    if total_claims == 0:
        return {"draft": draft, "citations": [], "hallucination_rate": 0.0}
        
    supported_claims = []
    unsupported_claims = []
    
    for c in verified_claims:
        if c['verification']['status'] == 'supported' and c['verification']['confidence'] >= 0.6:
            supported_claims.append(c)
        else:
            unsupported_claims.append(c)
            
    hallucination_rate = len(unsupported_claims) / total_claims

    # Build reference mapping
    # We will assign a unique number [1], [2] to each unique chunk used
    used_chunks = {}
    next_id = 1
    
    citations = []
    
    for c in supported_claims:
        chunk_id = c['verification']['supporting_chunk_id']
        if chunk_id and chunk_id not in used_chunks:
            # Find the actual chunk to get metadata
            matched_chunk = next((ck for ck in context_chunks if ck['id'] == chunk_id), None)
            if matched_chunk:
                used_chunks[chunk_id] = next_id
                citations.append({
                    "id": next_id,
                    "chunk_id": chunk_id,
                    "source": matched_chunk['metadata'].get('source', 'Unknown'),
                    "snippet": matched_chunk['document'][:200] + "..." # Truncated snippet
                })
                next_id += 1

    # Now, prompt Claude to rewrite the draft with citations and fixes
    claims_instructions = "Supported claims to cite:\n"
    for c in supported_claims:
        cid = used_chunks.get(c['verification']['supporting_chunk_id'])
        if cid:
            claims_instructions += f"- Claim: \"{c['claim']}\" (Cite with [{cid}])\n"
            
    if unsupported_claims:
        claims_instructions += "\nUnsupported/Hallucinated claims to REMOVE or REWRITE based strictly on context:\n"
        for c in unsupported_claims:
            claims_instructions += f"- Claim: \"{c['claim']}\"\n"

    system_prompt = "You are an expert factual editor."
    prompt = f"""You are provided with a draft, and a list of claims extracted from it.
Your task is to output a revised version of the draft.
1. Insert inline citation markers like [1], [2] next to the supported claims.
2. If there are unsupported claims, completely remove the offending sentences or rewrite them so they no longer make the unsupported claim. Do not invent new facts.

Original Draft:
{draft}

Instructions:
{claims_instructions}

Revised Draft (output ONLY the revised text):
"""

    revised_draft = await claude_client.generate_text(prompt=prompt, system_prompt=system_prompt, max_tokens=2048)
    
    return {
        "draft": revised_draft.strip(),
        "citations": citations,
        "hallucination_rate": hallucination_rate,
        "claims_extracted": total_claims,
        "unsupported_claims_count": len(unsupported_claims)
    }
