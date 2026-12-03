# PersonaRAG System Architecture & Code Explanation

This document provides a comprehensive guide to the **PersonaRAG** architecture, explaining how the frontend and backend interact, the system flow, and the technical implementation of each code module.

---

## 🗺️ System Overview & Flow

PersonaRAG is a fact-verified, audience-aware content generation and pedagogical RAG platform. 

```mermaid
graph TD
    A[Frontend React App] -->|1. POST /api/v1/generate| B[FastAPI Backend]
    B -->|2. Get Embeddings| C[FastEmbed ONNX]
    B -->|3. Query Vector / Web| D[Qdrant Cloud / Web Search]
    D -->|4. Context Chunks| B
    B -->|5. Run Generation| E[Groq LLM Llama-3.3-70b]
    E -->|6. Hallucination Check| F[Verifier & Citation Mapper]
    F -->|7. Concurrently Adapt| G[Platform Adapters]
    G -->|8. Save to DB| H[PostgreSQL / SQLite]
    H -->|9. JSON Response| A
```

---

## 🎨 Frontend Architecture (`frontend/src/`)

Built with **React**, **Vite (v5)**, and styled using **Tailwind CSS**.

### 1. Main Application Controller (`App.jsx`)
- **State Management**: Controls routing (`currentView`), selected tabs, generation result states, and error captures.
- **Responsive Layout**: Renders a custom slide-out sidebar drawer on mobile viewports (<768px) and a horizontal navigation header on desktops.
- **Main API Caller**: Houses the `handleGenerate` fetch caller, transmitting generation requests containing `topic`, `persona_id`, `platforms`, and `retrieval_mode` to the API.

### 2. Dashboard (`pages/Dashboard.jsx`)
- Fetches all execution logs from `/api/v1/history`.
- Calculates cumulative metrics: **Total Generations**, **Average Quality Score**, and **Average Hallucination Rate** across historical content items.

### 3. Generate Form (`components/GenerateForm.jsx`)
- Renders inputs for the prompt topic, target platforms (Blog, Twitter, LinkedIn, etc.), and target personas.
- Includes a **Source Retrieval Mode Selector** dropdown to select between **Auto (Knowledge Base + Web fallback)**, **Knowledge Base Only**, or **Internet Search Only**.

### 4. Content Preview (`components/ContentPreview.jsx`)
- Renders the generated copy in tabbed interfaces for each platform.
- Implements a lightweight `SimpleMarkdown` renderer to render markdown tables and bullet lists cleanly.
- Renders metrics components (`QualityScore`, `HallucinationFlags`) and citations (`CitationPanel`).
- Displays a prominent status badge showing the factual source (e.g. `Source: Knowledge Base` or `Source: Internet`).

### 5. Corpus Manager (`pages/CorpusManager.jsx`)
- Handles file uploads (`.txt`, `.md`, `.pdf`).
- Displays the list of indexed files and allows testing semantic search directly from a vector search console.

---

## ⚙️ Backend Architecture (`backend/app/`)

Powered by **FastAPI** and **SQLAlchemy**.

### 1. Main Entrypoint (`main.py`)
- Sets up FastAPI instance, CORS headers, and includes API routers.
- Calls `warmup()` on startup to initialize and pre-cache `fastembed` weights in RAM, avoiding runtime request delays.
- Seeds default audience personas into the database if the tables are empty.

### 2. Database Session (`db/session.py`)
- Supports both **SQLite** (local file-based storage) and **PostgreSQL** (production persistent database, e.g. Neon, Supabase, or Render Postgres) out of the box.
- Automatically fixes legacy connection prefixes (e.g., converting `postgres://` to `postgresql://` for SQLAlchemy compatibility).

### 3. Embeddings Engine (`core/retrieval/embedder.py`)
- Replaces heavy PyTorch libraries with **`fastembed`** (Qdrant's lightweight ONNX-runtime vector engine).
- Runs CPU-bound vectorization locally using under **50MB RAM**, using the `BAAI/bge-small-en-v1.5` model (384 dimensions).

### 4. Vector Store (`core/retrieval/vector_store.py`)
- Interfaces with **Qdrant Cloud** or fallback in-memory instance.
- Automatically resolves vector dimension mismatches: if an existing collection is configured for 768 dimensions (legacy), it automatically deletes and recreates it with the correct 384 dimensions.
- Features dual-version compatibility supporting both `query_points()` (modern `qdrant-client` APIs) and `.search()` (legacy APIs).

### 5. Internet Web Search (`core/retrieval/internet_search.py`)
- A zero-config search module that scrapes DuckDuckGo HTML search results (`html.duckduckgo.com`).
- Parses, clean-formats results, extracts link destinations, and returns web snippets as RAG context blocks.

### 6. RAG Orchestration Pipeline (`core/pipeline.py`)
- **Step 1 (Retrieval)**: Selects chunks from Knowledge Base, Internet Search, or falls back to Web search if the local search returns nothing.
- **Step 2 (Prompt Assembly)**: Combines topic, persona specifications, and chunks into a prompt.
- **Step 3 (Draft Generation)**: Sends the payload to LLM via `claude_client.py`.
- **Step 4 (Hallucination Validation)**: Extracts claims, cross-references them against source snippets, repairs any discrepancies, and generates citations.
- **Step 5 (Format Adaptation)**: Concurrently maps the master copy into targeted formats (e.g., formatting to tweet threads or blog posts).
- **Step 6 (Persistence)**: Saves the audit metrics to the database.

### 7. LLM Client (`core/generation/claude_client.py`)
- Interacts with **Groq Cloud API** and falls back to **Anthropic** if configured.
- Contains robust **key rotation** and backoff logic to handle API timeouts, connection glitches, and rate limits transparently.

### 8. Pedagogical Generator (`core/questionpaper/`)
- Orchestrates concurrent generation of Multiple Choice Questions (MCQs), Short Answers, and Long Answers.
- Automatically tags generated questions with Revised Bloom's Taxonomy cognitive levels (Remember, Understand, Apply, Analyze, Evaluate, Create).
- Saves examination templates and answer keys to the database.
