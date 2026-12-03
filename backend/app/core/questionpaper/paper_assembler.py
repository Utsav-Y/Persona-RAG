"""
Paper assembler — orchestrates the full question paper generation pipeline.
Reuses the existing RAG retrieval (embedder + vector_store), runs all question
type generators in parallel, and saves the result to the database.

Now supports Revised Bloom's Taxonomy (RBT) levels for cognitive-level targeting.
"""

import asyncio
import logging
from datetime import datetime
from collections import Counter

from app.core.retrieval.internet_search import search_internet
from app.core.pipeline import expand_query
from app.core.retrieval.embedder import embedder
from app.core.retrieval.vector_store import vector_store
from app.core.questionpaper.question_generator import (
    generate_mcqs,
    generate_short_answer,
    generate_long_answer,
)
from app.core.questionpaper.prompt_templates import RBT_LEVELS, VALID_RBT_KEYS
from app.db.session import SessionLocal
from app.models.db_models import QuestionPaper

logger = logging.getLogger(__name__)


async def _empty_coro(val):
    """Helper coroutine that immediately returns a value."""
    return val


async def assemble_question_paper(
    topic: str,
    rbt_levels: list[str] = None,
    mcq_count: int = 5,
    short_count: int = 3,
    long_count: int = 2,
    retrieval_mode: str = "auto",
    document_ids: list[int] = None,
) -> dict:
    """
    Full pipeline:
    1. Retrieve relevant chunks from Knowledge Base or Web Search
    2. Generate MCQs, Short Answer, Long Answer in parallel (RBT-tagged)
    3. Assemble into a structured paper with RBT distribution stats
    4. Save to database
    """
    if rbt_levels is None:
        rbt_levels = VALID_RBT_KEYS

    # ── 1. Retrieval ──────────────────────────────────────────────
    retrieved_chunks = []
    
    if retrieval_mode == "internet":
        expanded_queries = await expand_query(topic)
        queries_to_search = [topic] + expanded_queries
        
        seen_docs = set()
        for q in queries_to_search:
            web_results = search_internet(q, limit=5)
            for res in web_results:
                doc_text = res.get("document", "")
                if doc_text not in seen_docs:
                    seen_docs.add(doc_text)
                    retrieved_chunks.append(res)
        retrieved_chunks = retrieved_chunks[:4]
    elif retrieval_mode == "kb":
        expanded_queries = await expand_query(topic)
        queries_to_search = [topic] + expanded_queries
        
        seen_ids = set()
        for q in queries_to_search:
            query_embedding = embedder.embed(q)
            # search with expand_context=True (Context Window Expansion)
            chunks = vector_store.search(query_embedding, n_results=4, expand_context=True, document_ids=document_ids)
            for chunk in chunks:
                distance = chunk.get("distance", 1.0)
                # Only keep chunks with distance <= 0.60 (similarity >= 0.40) to filter irrelevant topics
                if distance <= 0.60:
                    chunk_id = chunk.get("id")
                    if chunk_id not in seen_ids:
                        seen_ids.add(chunk_id)
                        retrieved_chunks.append(chunk)
        retrieved_chunks = retrieved_chunks[:4]
    else: # auto
        expanded_queries = await expand_query(topic)
        queries_to_search = [topic] + expanded_queries
        
        seen_ids = set()
        for q in queries_to_search:
            query_embedding = embedder.embed(q)
            chunks = vector_store.search(query_embedding, n_results=4, expand_context=True, document_ids=document_ids)
            for chunk in chunks:
                distance = chunk.get("distance", 1.0)
                # Only keep chunks with distance <= 0.60 (similarity >= 0.40) to filter irrelevant topics
                if distance <= 0.60:
                    chunk_id = chunk.get("id")
                    if chunk_id not in seen_ids:
                        seen_ids.add(chunk_id)
                        retrieved_chunks.append(chunk)
        retrieved_chunks = retrieved_chunks[:4]
        
        if not retrieved_chunks:
            seen_docs = set()
            for q in queries_to_search:
                web_results = search_internet(q, limit=5)
                for res in web_results:
                    doc_text = res.get("document", "")
                    if doc_text not in seen_docs:
                        seen_docs.add(doc_text)
                        retrieved_chunks.append(res)
            retrieved_chunks = retrieved_chunks[:4]

    if not retrieved_chunks:
        return {
            "error": "No relevant documents found in the Knowledge Base or Internet for this topic. Please upload files or adjust your search.",
            "topic": topic,
            "retrieved_chunks": 0,
        }

    logger.info(f"Retrieved {len(retrieved_chunks)} chunks using {retrieval_mode} for topic: {topic}")

    # ── 2. Parallel generation ────────────────────────────────────
    tasks = []
    if mcq_count > 0:
        tasks.append(generate_mcqs(retrieved_chunks, topic, rbt_levels, mcq_count))
    else:
        tasks.append(_empty_coro([]))

    if short_count > 0:
        tasks.append(generate_short_answer(retrieved_chunks, topic, rbt_levels, short_count))
    else:
        tasks.append(_empty_coro([]))

    if long_count > 0:
        tasks.append(generate_long_answer(retrieved_chunks, topic, rbt_levels, long_count))
    else:
        tasks.append(_empty_coro([]))

    mcqs, short_answers, long_answers = await asyncio.gather(*tasks)

    # Do not save an empty or incomplete paper when the model returns invalid JSON.
    for label, generated, expected in [
        ("MCQ", mcqs, mcq_count), ("short answer", short_answers, short_count),
        ("long answer", long_answers, long_count),
    ]:
        if len(generated) != expected:
            raise ValueError(f"The AI returned {len(generated)} of {expected} requested {label} questions. Please retry with fewer questions.")

    # ── 3. Calculate marks ────────────────────────────────────────
    mcq_total = sum(q.get("marks", 1) for q in mcqs)
    short_total = sum(q.get("marks", 3) for q in short_answers)
    long_total = sum(q.get("marks", 5) for q in long_answers)
    total_marks = mcq_total + short_total + long_total

    # ── 4. RBT distribution stats ────────────────────────────────
    all_questions = mcqs + short_answers + long_answers
    rbt_counter = Counter(q.get("rbt_level", "remember") for q in all_questions)
    rbt_distribution = {
        level: {
            "count": rbt_counter.get(level, 0),
            "label": RBT_LEVELS[level]["label"],
        }
        for level in VALID_RBT_KEYS
    }

    # ── 5. Assemble paper structure ───────────────────────────────
    paper_data = {
        "topic": topic,
        "rbt_levels": rbt_levels,
        "sections": {
            "mcq": {
                "title": "Section A — Multiple Choice Questions",
                "instructions": f"Choose the correct option for each question. Each question carries 1 mark. ({mcq_total} marks)",
                "questions": mcqs,
                "total_marks": mcq_total,
            },
            "short_answer": {
                "title": "Section B — Short Answer Questions",
                "instructions": f"Answer the following questions in 2-4 sentences. Each question carries 3 marks. ({short_total} marks)",
                "questions": short_answers,
                "total_marks": short_total,
            },
            "long_answer": {
                "title": "Section C — Long Answer Questions",
                "instructions": f"Answer the following questions in detail (8-12 sentences). Each question carries 5 marks. ({long_total} marks)",
                "questions": long_answers,
                "total_marks": long_total,
            },
        },
        "total_marks": total_marks,
        "rbt_distribution": rbt_distribution,
        "generated_at": datetime.utcnow().isoformat(),
        "retrieved_chunks": len(retrieved_chunks),
    }

    # ── 6. Persist to DB ─────────────────────────────────────────
    db = SessionLocal()
    try:
        # Store the selected RBT levels as the "difficulty" for backward compat
        difficulty_str = ",".join(rbt_levels)
        qp = QuestionPaper(
            topic=topic,
            difficulty=difficulty_str,
            paper_data=paper_data,
            total_marks=total_marks,
        )
        db.add(qp)
        db.commit()
        db.refresh(qp)
        paper_data["id"] = qp.id
    except Exception as e:
        logger.error(f"Error saving question paper to DB: {e}")
        db.rollback()
        raise
    finally:
        db.close()

    return paper_data
