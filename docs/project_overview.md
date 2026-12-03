# PersonaRAG — Project Overview

## What Problem Does It Solve?

Standard AI chatbots (like a plain LLM API call) have two major weaknesses:

1. **Hallucinations**: They confidently produce facts they just "made up" because they can't verify claims in real time.
2. **Generic Output**: They don't know *who* they're writing for, so they produce the same one-size-fits-all content regardless of whether the reader is a PhD or a 10-year-old.

**PersonaRAG** solves both problems by building an 8-layer pipeline around the LLM, turning it from a free-wheeling generator into a verified, fact-grounded, audience-aware content machine.

---

## The Big Idea

> **Retrieve verified facts first → Generate content grounded in those facts → Check every claim → Cite all sources → Reformat for each platform.**

Instead of asking "Write an article about RAG," PersonaRAG:
1. Searches its own knowledge base for the most relevant information on the topic
2. Feeds that as context to the LLM — forcing it to stay grounded
3. After generation, extracts every factual claim from the text
4. Verifies each claim against the retrieved evidence
5. Removes or rewrites anything that isn't supported
6. Attaches inline citations `[1]` to everything that is supported
7. Reformats the verified article for Blog, Twitter, LinkedIn, Product Descriptions, and Email Newsletters — all simultaneously

---

## System Architecture: The 8-Layer Pipeline

```
User Topic
    │
    ▼
┌─────────────────────────────────────────────────────┐
│  Layer 1: RETRIEVAL                                 │
│  → Embed the topic as a vector                      │
│  → Search ChromaDB for the 6 most similar chunks   │
└─────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────┐
│  Layer 2: PERSONA PROFILING                         │
│  → Load the audience persona (expertise, tone,     │
│    reading level) to customize the generation      │
└─────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────┐
│  Layer 3: GROUNDED GENERATION                       │
│  → Pass retrieved chunks + persona as context      │
│  → LLM writes a draft grounded in those facts      │
└─────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────┐
│  Layer 4: HALLUCINATION DETECTION                   │
│  → Extract every atomic factual claim               │
│  → Verify each claim: supported / contradicted /   │
│    not_found                                        │
└─────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────┐
│  Layer 5: CITATION MAPPING & REWRITING              │
│  → Map supported claims to their source chunks     │
│  → Rewrite or remove unsupported claims            │
│  → Insert inline markers [1], [2], [3]...          │
└─────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────┐
│  Layer 6: MULTI-PLATFORM ADAPTATION (parallel)     │
│  → Blog, Twitter, LinkedIn, Product, Newsletter    │
│  → Each adapter enforces its own format rules      │
└─────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────┐
│  Layer 7: QUALITY SCORING                           │
│  → Composite score across 5 dimensions             │
│  → Factuality, Audience Fit, Citations, Platform   │
│    Compliance, Readability                          │
└─────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────┐
│  Layer 8: PERSISTENCE                               │
│  → Save request, draft, metrics to SQLite DB       │
│  → Visible in the History page                     │
└─────────────────────────────────────────────────────┘
    │
    ▼
Final Response → Frontend UI
```

---

## Technology Stack

| Layer | Technology |
|-------|-----------|
| **Web Framework (Backend)** | FastAPI (Python) |
| **Database (Relational)** | SQLite + SQLAlchemy ORM |
| **Database (Vector)** | ChromaDB |
| **Embeddings (local, free)** | `BAAI/bge-small-en-v1.5` via `sentence-transformers` |
| **Language Model** | Groq API (Llama 3.3 70B for generation, Llama 3.1 8B for fast tasks) |
| **Frontend** | React + Vite + Tailwind CSS |
| **Testing** | pytest |

---

## Data Flow: What Happens When You Click "Generate"

```
[Browser] → POST /api/v1/generate {topic, platforms}
                    │
                    ▼
            [generate.py route]
                    │
                    ▼
            [pipeline.py] ← The brain of the system
            ├── embedder.embed(topic)
            ├── vector_store.search(embedding, n=6)
            ├── generate_grounded_draft(topic, chunks)
            ├── extract_claims(draft)
            ├── verify_claims_batch(claims, chunks)
            ├── map_citations_and_fix_hallucinations(...)
            ├── asyncio.gather(
            │     adapt_to_blog(...),
            │     adapt_to_twitter(...),
            │     adapt_to_linkedin(...),
            │     adapt_to_product(...),
            │     adapt_to_newsletter(...)
            │   )
            ├── score_quality(draft, ...)
            └── Save to SQLite DB
                    │
                    ▼
            JSON Response → Frontend renders tabs
```

---

## Key Concepts Explained Simply

### What is RAG?
**Retrieval-Augmented Generation** — instead of asking the LLM to answer from memory (which leads to hallucinations), we first *retrieve* relevant text from a database and give it to the LLM as context. The LLM then acts like an open-book exam student rather than a student guessing from memory.

### What is a Vector Database?
Regular databases search by exact word matches. A **vector database** (ChromaDB) converts text into mathematical coordinates (vectors) where *similar meanings are close together in space*. Searching for "machine learning" will also find chunks about "neural networks" because they're semantically close.

### What are Embeddings?
An **embedding** is a list of ~384 numbers that represents the meaning of a piece of text. Our local model `BAAI/bge-small-en-v1.5` converts any text into these numbers. We embed all documents at ingestion time, and embed the user's query at search time to find the best matches.

### What is Claim Extraction + Verification?
After the LLM writes a draft, we ask it again: *"List every factual claim in this text as a JSON array."* Then for each claim, we ask: *"Is this claim supported by the retrieved context?"* — claims that aren't supported are removed before the final output.

### What is Platform Adaptation?
The same factual draft is reformatted by 5 different adapter scripts:
- **Blog**: 600–1200 words, headings, intro/conclusion
- **Twitter**: 5–8 numbered tweets, each ≤ 280 chars
- **LinkedIn**: 150–300 words, hook, 3–5 hashtags
- **Product**: 80–150 words, benefit-led, no first person
- **Newsletter**: Subject + Preheader + 300–500 word body + single CTA

---

## Quality Score Formula

```
Composite Score =
    0.30 × Factuality Score        (% of claims that are supported)
  + 0.25 × Audience Alignment      (tone + reading level match)
  + 0.20 × Citation Coverage       (% of claims with citations)
  + 0.15 × Platform Compliance     (% of adapters passing constraints)
  + 0.10 × Readability Match       (Flesch-Kincaid grade vs target)
```

---

## How to Run

```bash
# Backend
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --port 8000

# Frontend (new terminal)
cd frontend
npm run dev
```

Open `http://localhost:5173` in your browser.

### Environment Setup
Create `backend/.env`:
```env
GROQ_API_KEYS=gsk_key1,gsk_key2,gsk_key3
```
