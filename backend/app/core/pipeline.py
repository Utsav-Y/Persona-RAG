from app.core.retrieval.embedder import embedder
from app.core.retrieval.vector_store import vector_store
from app.core.generation.generator import generate_grounded_draft
from app.core.generation.claude_client import claude_client
from app.core.generation.quality_scorer import score_quality
from app.core.generation.prompt_templates import build_baseline_prompt
from app.core.platform.adapters.blog import adapt_to_blog
from app.core.platform.adapters.twitter import adapt_to_twitter
from app.core.platform.adapters.linkedin import adapt_to_linkedin
from app.core.platform.adapters.product import adapt_to_product
from app.core.platform.adapters.newsletter import adapt_to_newsletter
from app.core.hallucination.claim_extractor import extract_claims
from app.core.hallucination.verifier import verify_claims_batch
from app.core.citation.citation_mapper import map_citations_and_fix_hallucinations
from app.core.retrieval.internet_search import search_internet
from app.db.session import SessionLocal
from app.models.db_models import Persona, GenerationRequest, GeneratedContent, Document, DocumentChunk
from app.ingestion.chunker import chunk_text
import uuid
import asyncio
import re

async def expand_query(topic: str) -> list[str]:
    """Generates 3 diverse query variations to improve search recall."""
    prompt = f"Given the prompt: '{topic}', generate exactly 3 diverse, concise search queries that would be effective for finding relevant information in a vector database. Respond with one query per line, and absolutely nothing else."
    system_prompt = "You are a precise search query generator. Output only the queries, one per line. No numbers, no headers, no extra text."
    try:
        res = await claude_client.fast_generate(prompt=prompt, system_prompt=system_prompt)
        queries = [q.strip() for q in res.strip().split("\n") if q.strip()]
        cleaned = []
        for q in queries:
            q = re.sub(r'^(\d+[\.\-\)]\s*|[\-\*\+]\s*)', '', q)
            if q:
                cleaned.append(q)
        return cleaned[:3]
    except Exception as e:
        import logging
        logging.getLogger(__name__).warning(f"Query expansion failed: {e}")
        return []

async def run_generation_pipeline(
    topic: str, 
    persona_id: int = None, 
    platforms: list[str] = ["blog"], 
    baseline_mode: bool = False,
    retrieval_mode: str = "auto"
) -> dict:
    """
    Orchestrates the RAG generation pipeline. Supports 'kb' (Knowledge Base), 'internet' (Web Search), and 'auto' (fallback).
    """
    # Load persona
    persona = None
    if persona_id and not baseline_mode:
        db = SessionLocal()
        try:
            persona = db.query(Persona).filter(Persona.id == persona_id).first()
        finally:
            db.close()

    if baseline_mode:
        # BASELINE MODE: Direct LLM call without retrieval
        draft = await claude_client.generate_text(
            prompt=build_baseline_prompt(topic),
            system_prompt="You are a professional content writer. Write a high-quality, well-structured article.",
            max_tokens=2048
        )
        return {
            "topic": topic,
            "retrieved_chunks": 0,
            "source_type_used": "None",
            "persona_used": "Baseline (None)",
            "draft": draft,
            "original_draft": draft,
            "hallucination_stats": {
                "rate": 0,
                "total_claims": 0,
                "unsupported": 0
            },
            "quality_metrics": score_quality(draft, persona=None),
            "citations": [],
            "platforms": {"blog": {"content": draft, "meets_constraints": True, "violations": []}}
        }

    # 1. Retrieve
    retrieved_chunks = []
    source_type_used = "Knowledge Base"

    if retrieval_mode == "internet":
        # Internet search with query expansion
        expanded_queries = await expand_query(topic)
        queries_to_search = [topic] + expanded_queries
        
        seen_docs = set()
        for q in queries_to_search:
            web_results = search_internet(q, limit=4)
            for res in web_results:
                doc_text = res.get("document", "")
                if doc_text not in seen_docs:
                    seen_docs.add(doc_text)
                    retrieved_chunks.append(res)
        retrieved_chunks = retrieved_chunks[:4]
        source_type_used = "Internet"
    else:
        # Check Knowledge Base (kb or auto)
        expanded_queries = await expand_query(topic)
        queries_to_search = [topic] + expanded_queries
        
        seen_ids = set()
        for q in queries_to_search:
            query_embedding = embedder.embed(q)
            # search with expand_context=True (Context Window Expansion)
            chunks = vector_store.search(query_embedding, n_results=4, expand_context=True)
            for chunk in chunks:
                distance = chunk.get("distance", 1.0)
                # Only keep chunks with distance <= 0.60 (similarity >= 0.40) to filter irrelevant topics
                if distance <= 0.60:
                    chunk_id = chunk.get("id")
                    if chunk_id not in seen_ids:
                        seen_ids.add(chunk_id)
                        retrieved_chunks.append(chunk)
        
        retrieved_chunks = retrieved_chunks[:4] # Allow up to 4 context-rich chunks
        source_type_used = "Knowledge Base"
        
        if not retrieved_chunks and retrieval_mode == "auto":
            # Fallback to internet search with query expansion
            seen_docs = set()
            for q in queries_to_search:
                web_results = search_internet(q, limit=4)
                for res in web_results:
                    doc_text = res.get("document", "")
                    if doc_text not in seen_docs:
                        seen_docs.add(doc_text)
                        retrieved_chunks.append(res)
            retrieved_chunks = retrieved_chunks[:4]
            source_type_used = "Internet" if retrieved_chunks else "None"

    # 2. Generate Draft
    draft = await generate_grounded_draft(topic, retrieved_chunks, persona=persona)
    
    # 3. Hallucination Detection & Citation
    claims = await extract_claims(draft)
    verified_claims = await verify_claims_batch(claims, retrieved_chunks)
    citation_result = await map_citations_and_fix_hallucinations(draft, verified_claims, retrieved_chunks)
    revised_draft = citation_result["draft"]
    
    # 4. Adapt to platforms (Concurrently)
    results = {}
    
    tasks = []
    platform_keys = []
    
    if "blog" in platforms:
        tasks.append(adapt_to_blog(revised_draft, persona=persona))
        platform_keys.append("blog")
    if "twitter" in platforms:
        tasks.append(adapt_to_twitter(revised_draft, persona=persona))
        platform_keys.append("twitter")
    if "linkedin" in platforms:
        tasks.append(adapt_to_linkedin(revised_draft, persona=persona))
        platform_keys.append("linkedin")
    if "product" in platforms:
        tasks.append(adapt_to_product(revised_draft, persona=persona))
        platform_keys.append("product")
    if "newsletter" in platforms:
        tasks.append(adapt_to_newsletter(revised_draft, persona=persona))
        platform_keys.append("newsletter")
        
    if tasks:
        adapted_results = await asyncio.gather(*tasks)
        for key, res in zip(platform_keys, adapted_results):
            results[key] = res
    
    # 5. Quality Scoring (after platform adaptation so we can include platform compliance)
    total_claims = citation_result.get("claims_extracted", 0)
    citation_cov = 1.0 if total_claims > 0 else 0.0
    
    quality_metrics = score_quality(
        revised_draft,
        persona=persona,
        hallucination_rate=citation_result.get("hallucination_rate", 0.0),
        citation_coverage=citation_cov,
        platform_results=results,
    )
            
    # 6. Save to DB
    db = SessionLocal()
    try:
        # Create Generation Request
        req = GenerationRequest(
            topic=topic,
            persona_id=persona_id,
            platforms=platforms,
            status="completed"
        )
        db.add(req)
        db.flush() # flush to get the id
        
        # Save generated content for the main draft
        # For simplicity, we just save the revised_draft as a single record
        # In a more advanced implementation, we'd save each platform separately or as a JSON blob.
        # We will save the primary blog draft
        gc = GeneratedContent(
            request_id=req.id,
            platform="base_draft",
            draft_text=draft,
            final_text=revised_draft,
            quality_score=quality_metrics["adherence_score"],
            hallucination_rate=citation_result.get("hallucination_rate", 0.0),
            citation_coverage=100.0 if citation_result.get("claims_extracted", 0) > 0 else 0.0,
        )
        db.add(gc)
        db.flush()

        # Ingest the final revised draft back into the Knowledge Base (Self-Learning/Feedback Loop)
        try:
            chunks = chunk_text(revised_draft)
            if chunks:
                doc = Document(
                    title=f"Generated Draft: {topic}",
                    source_url_or_filename=f"generated_{uuid.uuid4().hex[:8]}.txt",
                    source_type="txt"
                )
                db.add(doc)
                db.flush()

                embeddings = embedder.embed_batch(chunks)
                ids = []
                metadatas = []

                for i, chunk_text_content in enumerate(chunks):
                    chunk_id = f"doc_{doc.id}_chunk_{i}"
                    ids.append(chunk_id)
                    metadatas.append({
                        "document_id": str(doc.id),
                        "title": f"Generated Draft: {topic}",
                        "source": f"generated_{doc.id}",
                        "chunk_index": i,
                    })

                    chunk_record = DocumentChunk(
                        document_id=doc.id,
                        content=chunk_text_content,
                        vector_embedding_id=chunk_id,
                        chunk_index=i,
                    )
                    db.add(chunk_record)

                vector_store.add_chunks(ids, embeddings, chunks, metadatas)
        except Exception as kb_err:
            print(f"Self-ingestion to Knowledge Base failed: {kb_err}")

        db.commit()
    except Exception as e:
        print(f"Error saving to DB: {e}")
        db.rollback()
    finally:
        db.close()
        
    return {
        "topic": topic,
        "retrieved_chunks": len(retrieved_chunks),
        "source_type_used": source_type_used,
        "persona_used": persona.name if persona else "None",
        "draft": revised_draft,
        "original_draft": draft,
        "hallucination_stats": {
            "rate": citation_result.get("hallucination_rate", 0.0),
            "total_claims": citation_result.get("claims_extracted", 0),
            "unsupported": citation_result.get("unsupported_claims_count", 0)
        },
        "quality_metrics": quality_metrics,
        "citations": citation_result.get("citations", []),
        "platforms": results
    }
