# PersonaRAG — Code File Reference

This document explains every file in the project, what it does, and why it exists.

---

## Project Folder Structure

```
Persona_rag/
├── backend/
│   ├── .env                        ← Your secret API keys
│   ├── requirements.txt            ← Python package list
│   ├── personarag.db               ← SQLite database (auto-created)
│   └── app/
│       ├── main.py                 ← FastAPI app entry point
│       ├── config.py               ← Reads environment variables
│       ├── models/
│       │   ├── db_models.py        ← Database table definitions
│       │   └── schemas.py          ← Request/response shapes
│       ├── db/
│       │   └── session.py          ← Database connection
│       ├── api/routes/
│       │   ├── generate.py         ← POST /generate endpoint
│       │   ├── personas.py         ← CRUD for personas
│       │   ├── corpus.py           ← Document upload + search
│       │   └── history.py          ← Past generations log
│       ├── core/
│       │   ├── pipeline.py         ← Master orchestrator (the brain)
│       │   ├── retrieval/
│       │   │   ├── embedder.py     ← Text → vector numbers
│       │   │   └── vector_store.py ← ChromaDB interface
│       │   ├── generation/
│       │   │   ├── claude_client.py← Groq/Anthropic LLM client
│       │   │   ├── generator.py    ← Writes grounded drafts
│       │   │   └── quality_scorer.py ← Calculates composite score
│       │   ├── hallucination/
│       │   │   ├── claim_extractor.py ← Pulls facts from draft
│       │   │   └── verifier.py     ← Fact-checks each claim
│       │   ├── citation/
│       │   │   └── citation_mapper.py ← Maps claims → sources
│       │   ├── persona/
│       │   │   └── profiler.py     ← Builds persona context
│       │   └── platform/adapters/
│       │       ├── blog.py         ← Blog adapter
│       │       ├── twitter.py      ← Twitter adapter
│       │       ├── linkedin.py     ← LinkedIn adapter
│       │       ├── product.py      ← Product description adapter
│       │       └── newsletter.py   ← Email newsletter adapter
│       ├── ingestion/
│       │   ├── ingestor.py         ← Reads and chunks documents
│       │   └── seed_corpus.py      ← Loads 30 demo articles
│       └── tests/
│           ├── test_retrieval.py
│           ├── test_hallucination.py
│           ├── test_scoring.py
│           └── test_pipeline.py
└── frontend/
    └── src/
        ├── main.jsx                ← React app entry point
        ├── App.jsx                 ← Navigation + page routing
        ├── components/
        │   ├── GenerateForm.jsx    ← Topic input + platform picker
        │   ├── ContentPreview.jsx  ← Shows platform-tab results
        │   ├── QualityScore.jsx    ← Shows composite score card
        │   ├── CitationPanel.jsx   ← Shows source references
        │   ├── HallucinationFlags.jsx ← Shows removed claims
        │   └── PersonaBuilder.jsx  ← Create/edit personas
        └── pages/
            ├── Dashboard.jsx       ← Stats overview page
            ├── HistoryPage.jsx     ← Past generations
            └── CorpusManager.jsx   ← Document upload + search
```

---

## Backend Files

---

### `backend/.env`
**What it is**: A plain text file that stores secret credentials. Never committed to Git.

```env
GROQ_API_KEYS=gsk_key1,gsk_key2,gsk_key3
```

The `python-dotenv` library reads this file on server startup. All keys are accessed through `config.py`.

---

### `backend/app/config.py`
**What it does**: Reads environment variables and makes them available as a typed Python object (`settings`).

```python
settings.GROQ_API_KEYS       # → "gsk_key1,gsk_key2"
settings.GROQ_GENERATION_MODEL  # → "llama-3.3-70b-versatile"
settings.DATABASE_URL        # → "sqlite:///./personarag.db"
settings.CHROMA_PERSIST_DIR  # → "./data/chroma_db"
```

**Why**: Centralizes all configuration in one place. Any file can `from app.config import settings` and get a typed, validated value.

---

### `backend/app/main.py`
**What it does**: Creates the FastAPI application, registers all API route groups, and configures CORS (Cross-Origin Resource Sharing).

**Key parts**:
- `CORSMiddleware` — allows the frontend at `localhost:5173` to call the backend at `localhost:8000` (browsers block this by default)
- `app.include_router(...)` — attaches the route files under URL prefixes like `/api/v1/generate`
- A startup event seeds default personas into the database if none exist

---

### `backend/app/db/session.py`
**What it does**: Creates the SQLAlchemy database engine and session factory.

```python
engine = create_engine("sqlite:///./personarag.db")
SessionLocal = sessionmaker(bind=engine)
```

Every API route gets a `db` session injected via FastAPI's dependency system (`Depends(get_db)`), ensuring each request has its own transaction.

---

### `backend/app/models/db_models.py`
**What it does**: Defines the database tables as Python classes using SQLAlchemy ORM.

| Table | What it stores |
|-------|---------------|
| `Persona` | Audience profiles — name, expertise, tone, reading level |
| `Document` | Ingested source documents — title, filename, type |
| `DocumentChunk` | Individual text segments from each document |
| `GenerationRequest` | Each "Generate" button press — topic, platforms, timestamp |
| `GeneratedContent` | The output — draft text, final text, quality metrics as JSON |

**Why**: SQLAlchemy ORM means you never write raw SQL. You interact with Python objects and it handles the queries.

---

### `backend/app/models/schemas.py`
**What it does**: Defines the shape of API request and response bodies using Pydantic.

```python
class GenerateRequest(BaseModel):
    topic: str
    persona_id: Optional[int] = None
    platforms: List[str]
```

**Why**: FastAPI automatically validates incoming JSON against these schemas. If the request is missing a required field or has the wrong type, it returns a clear error before your code even runs.

---

### `backend/app/api/routes/generate.py`
**What it does**: Handles `POST /api/v1/generate`. Receives the topic and platform list, calls the pipeline, and returns the complete result.

**Flow**:
1. Validate the request body with `GenerateRequest`
2. Call `run_generation_pipeline(topic, persona_id, platforms)`
3. Return the pipeline's JSON result to the frontend

---

### `backend/app/api/routes/personas.py`
**What it does**: CRUD (Create, Read, Update, Delete) for audience personas.

| Endpoint | What it does |
|----------|-------------|
| `GET /personas` | List all personas |
| `POST /personas` | Create a new persona |
| `PUT /personas/{id}` | Update a persona |
| `DELETE /personas/{id}` | Delete a persona |

---

### `backend/app/api/routes/corpus.py`
**What it does**: Handles document ingestion and vector search.

| Endpoint | What it does |
|----------|-------------|
| `POST /corpus/upload` | Upload a `.txt`, `.md`, or `.pdf` file |
| `GET /corpus/documents` | List all indexed documents |
| `POST /corpus/search` | Run a raw vector similarity search |

When a file is uploaded, it calls `ingestor.py` which chunks the text, embeds each chunk, and stores it in both SQLite (metadata) and ChromaDB (vector).

---

### `backend/app/api/routes/history.py`
**What it does**: Read-only access to past generation results.

| Endpoint | What it does |
|----------|-------------|
| `GET /history` | Paginated list of all past generations |
| `GET /history/{id}` | Full detail for one generation |
| `POST /history/{id}/feedback` | Store a user rating (1–5 stars) |

---

### `backend/app/core/pipeline.py`
**What it does**: The master orchestrator. This is the most important file. It calls every other layer in the right order.

**Step-by-step what it runs**:
```python
async def run_generation_pipeline(topic, persona_id, platforms):
    # Step 1: Retrieve relevant chunks
    embedding = embedder.embed(topic)
    chunks = vector_store.search(embedding, n_results=6)

    # Step 2: Load persona profile
    persona_context = profiler.build_context(persona_id, db)

    # Step 3: Generate grounded draft
    draft = await generator.generate_grounded_draft(topic, chunks, persona_context)

    # Step 4: Extract & verify claims
    claims = await claim_extractor.extract_claims(draft)
    verified = await verifier.verify_claims_batch(claims, chunks)

    # Step 5: Map citations & fix hallucinations
    final_text, citations = citation_mapper.map_and_fix(draft, verified, chunks)

    # Step 6: Adapt to all platforms in parallel
    platform_results = await asyncio.gather(
        blog_adapter.adapt(final_text),
        twitter_adapter.adapt(final_text),
        ...
    )

    # Step 7: Score quality
    metrics = score_quality(final_text, hallucination_rate, citation_coverage, platform_results)

    # Step 8: Save to DB
    save_to_db(topic, draft, final_text, metrics, db)

    return full_result_dict
```

---

### `backend/app/core/retrieval/embedder.py`
**What it does**: Wraps the `sentence-transformers` library to convert text into a 384-dimensional vector.

```python
embedding = embedder.embed("What is RAG?")
# Returns: [0.023, -0.118, 0.445, ...]  (384 numbers)
```

The model (`BAAI/bge-small-en-v1.5`) runs **locally on your machine** — no API key or internet connection needed for embedding.

---

### `backend/app/core/retrieval/vector_store.py`
**What it does**: Wraps ChromaDB to provide simple `add_chunks` and `search` methods.

- **`add_chunks(ids, embeddings, documents, metadatas)`** — stores chunks at ingestion time
- **`search(query_embedding, n_results=6)`** — finds the most semantically similar chunks to a query vector

ChromaDB stores the vectors in `./data/chroma_db/` as persistent files so data survives restarts.

---

### `backend/app/core/generation/claude_client.py`
**What it does**: A **unified LLM client** that supports both Groq and Anthropic with automatic key rotation.

**How key rotation works**:
1. Parses all keys from `GROQ_API_KEYS=key1,key2,key3`
2. Tries the current key on every request
3. If the call fails (rate limit, network error), rotates to the next key and retries
4. If all keys fail, raises the last error

This means if you have 5 keys, each with a rate limit of 30 req/min, you effectively have 150 req/min capacity.

```python
# Used everywhere in the pipeline:
response = await claude_client.generate_text(prompt, system_prompt)
response = await claude_client.fast_generate(prompt)  # uses smaller, faster model
```

---

### `backend/app/core/generation/generator.py`
**What it does**: Builds the prompt that asks the LLM to write a grounded draft.

The system prompt tells the model:
- "You are an expert content writer"
- "Base your response ONLY on the provided context below"
- "Do not make up any facts not present in the context"
- Any persona constraints (tone, reading level)

The user prompt is: the topic + the retrieved chunks as numbered context passages.

---

### `backend/app/core/generation/quality_scorer.py`
**What it does**: Calculates the 5-part composite quality score.

| Dimension | How it's measured |
|-----------|------------------|
| Factuality (30%) | `(1 - hallucination_rate) × 100` |
| Audience Alignment (25%) | Uses `textstat` to measure Flesch-Kincaid grade vs target |
| Citation Coverage (20%) | `citation_coverage × 100` |
| Platform Compliance (15%) | % of platforms where `meets_constraints == True` |
| Readability Match (10%) | How close the actual grade is to the target grade |

---

### `backend/app/core/hallucination/claim_extractor.py`
**What it does**: Sends the draft to the LLM with a prompt that says:
> "Extract every atomic factual claim from this text. Return ONLY a JSON array of strings."

Also contains `strip_markdown_fence()` — a utility that removes ` ```json ` wrappers that models sometimes add around their JSON output.

---

### `backend/app/core/hallucination/verifier.py`
**What it does**: For each extracted claim, asks the LLM:
> "Given this context, is this claim: SUPPORTED, CONTRADICTED, or NOT_FOUND?"

Returns a list of verification results used to calculate `hallucination_rate` and to decide which claims to remove.

---

### `backend/app/core/citation/citation_mapper.py`
**What it does**:
1. For each **supported** claim, finds which retrieved chunk it came from
2. Assigns a numeric marker `[1]`, `[2]` etc. and inserts it inline after the claim
3. Builds a reference list: `[1] Source: "Title of Document"`
4. Removes or rewrites **contradicted/not_found** claims from the text

---

### `backend/app/core/persona/profiler.py`
**What it does**: Loads a persona from the database and compiles it into a plain-text context string that gets embedded in the generation system prompt.

Example output:
```
Audience: Tech Enthusiast
Expertise Level: intermediate
Preferred Tone: conversational
Target Reading Level: Grade 10 (Flesch-Kincaid)
Vocabulary: avoid heavy jargon, use analogies
```

---

### `backend/app/core/platform/adapters/blog.py`
**What it does**: Takes the final verified draft and asks the LLM to format it as a blog post:
- 600–1200 words
- Clear H2 section headings
- Introduction paragraph and conclusion
- Validates word count after generation

---

### `backend/app/core/platform/adapters/twitter.py`
**What it does**: Reformats the draft as a numbered tweet thread:
- Each tweet ≤ 280 characters
- 5–8 tweets total
- Ends with a call-to-action tweet
- Validates character count per tweet

---

### `backend/app/core/platform/adapters/linkedin.py`
**What it does**: Reformats the draft as a LinkedIn post:
- 150–300 words
- No headers — conversational flow
- Opens with a strong hook sentence
- Ends with 3–5 relevant hashtags

---

### `backend/app/core/platform/adapters/product.py`
**What it does**: Reformats the draft as a product/feature description:
- 80–150 words
- Benefit-led (starts with what the reader gains)
- No first-person language ("I", "we")
- Action-oriented tone

---

### `backend/app/core/platform/adapters/newsletter.py`
**What it does**: Reformats the draft as an email newsletter:
- Subject line (max 60 chars)
- Preheader text (max 100 chars)
- Body: 300–500 words
- Single clear call-to-action at the end

---

### `backend/app/ingestion/ingestor.py`
**What it does**: Reads uploaded documents (`.txt`, `.md`, `.pdf`) and prepares them for vector storage.

**Steps**:
1. Extract raw text (uses `PyPDF2` for PDFs)
2. Split into chunks of ~800 tokens with 15% overlap
3. Embed each chunk with `embedder.embed()`
4. Store chunk metadata in SQLite
5. Store vector + metadata in ChromaDB

---

### `backend/app/ingestion/seed_corpus.py`
**What it does**: A standalone script (run once) that pre-loads 30 hand-written AI and technology articles into the corpus so the system has something to retrieve from immediately.

```bash
python -m app.ingestion.seed_corpus
```

---

## Frontend Files

---

### `frontend/src/main.jsx`
**What it does**: The entry point of the React application. Mounts the `<App />` component into the `<div id="root">` in `index.html`.

---

### `frontend/src/App.jsx`
**What it does**: Contains the navigation bar and renders the correct page component based on which tab the user has clicked.

**Pages**:
| Tab | Component |
|-----|-----------|
| Dashboard | `Dashboard.jsx` |
| Generate | Renders `GenerateForm` + result components |
| Personas | `PersonaBuilder.jsx` |
| Corpus | `CorpusManager.jsx` |
| History | `HistoryPage.jsx` |

Also contains the `handleGenerate` function that calls `POST /api/v1/generate` and stores the result in React state.

---

### `frontend/src/components/GenerateForm.jsx`
**What it does**: The input form on the Generate page.

- Text area for typing the topic/prompt
- 5 platform checkboxes (Blog, Twitter, LinkedIn, Product, Newsletter)
- On submit: calls `onGenerate(topic, null, selectedPlatforms)`
- Shows a spinning animation while waiting for the pipeline result

---

### `frontend/src/components/ContentPreview.jsx`
**What it does**: Renders the pipeline result after generation.

- **Tab bar** — one tab per selected platform (Blog, Twitter, etc.)
- **Content area** — displays the formatted text for the active tab
- Shows constraint validation (word count passed/failed, character count etc.)
- Calls `QualityScore`, `CitationPanel`, and `HallucinationFlags` below

---

### `frontend/src/components/QualityScore.jsx`
**What it does**: Displays the quality score card.

- Large composite score number (0–100)
- Color-coded: green (≥75), orange (≥50), red (<50)
- Grid of 5 sub-scores: Factuality, Audience, Citations, Platform, Readability
- Each sub-score shows its percentage weight

---

### `frontend/src/components/CitationPanel.jsx`
**What it does**: Shows the list of source references used in the generated content.

Displays each citation as:
```
[1] Source: "Document Title" — chunk_id
```

---

### `frontend/src/components/HallucinationFlags.jsx`
**What it does**: Shows which claims were detected as hallucinations (not found in the retrieved context) and removed from the final text.

Helps users understand what the model tried to generate but couldn't verify.

---

### `frontend/src/components/PersonaBuilder.jsx`
**What it does**: A form for creating and managing audience personas.

Fields:
- Name, Expertise Level (beginner/intermediate/expert/domain-expert)
- Tone (formal, conversational, technical, casual)
- Reading Level (Flesch-Kincaid grade 1–16)
- Interests (comma-separated tags)
- Vocabulary Notes (optional free text)

Calls `POST /api/v1/personas` to save.

---

### `frontend/src/pages/Dashboard.jsx`
**What it does**: The home/overview page.

Shows summary statistics fetched from the history API:
- Total generations run
- Average composite quality score
- Average hallucination rate
- Most used platform

---

### `frontend/src/pages/HistoryPage.jsx`
**What it does**: A reverse-chronological feed of every past generation.

Each card shows topic, timestamp, platforms, and quality score. Clicking a card opens a modal with the full draft, final text, and score breakdown.

---

### `frontend/src/pages/CorpusManager.jsx`
**What it does**: Lets you manage the knowledge base.

- **Upload tab**: Drag-and-drop or file picker for `.txt`, `.md`, `.pdf` files
- **Documents tab**: Table of all indexed documents with title, type, date
- **Search tab**: Type a query and see the top vector similarity results — useful for testing what the system knows

---

## Test Files

---

### `backend/app/tests/test_retrieval.py`
Tests `embedder.embed()` and `vector_store.search()`:
- Embedding returns a list of floats
- Same input → same embedding (deterministic)
- Different inputs → different embeddings
- Search respects `n_results` limit

### `backend/app/tests/test_hallucination.py`
Tests `strip_markdown_fence()`:
- Strips ` ```json ` wrappers correctly
- Handles plain fences, no-fence, empty strings, whitespace

### `backend/app/tests/test_scoring.py`
Tests `score_quality()` and `SCORING_WEIGHTS`:
- All 5 weight keys exist and sum to exactly 1.0
- Empty draft returns 0
- Returns full breakdown dict
- Score is in 0–100 range
- Hallucination rate affects score correctly
- Platform compliance calculation is correct

### `backend/app/tests/test_pipeline.py`
Tests the pipeline function signature:
- `run_generation_pipeline` is an async function
- Accepts `baseline_mode` parameter
- Accepts `platforms` parameter
