# PersonaRAG

**Live Demo:** https://persona--rag.vercel.app/

PersonaRAG is an 8-layer, fact-verified, audience-aware content generation platform built with FastAPI, React, and Groq or Anthropic.

It solves the problem of LLM hallucinations and generic outputs by retrieving verified facts before generating, adapting the tone and depth to a defined audience persona, detecting and removing unsupported claims, citing every fact to its source, and reformatting the content for multiple platforms simultaneously.

## 🌟 Key Features

1. **RAG-based Fact Retrieval**: Parses documents and embeds them locally using `BAAI/bge-small-en-v1.5` in Qdrant.
2. **Audience Profiling**: Defines personas with specific tones, reading levels, and vocabulary rules.
3. **Multi-Platform Generation**: Concurrently generates formats for Blog, Twitter, and LinkedIn.
4. **Hallucination Detection**: Extracts atomic claims and independently verifies them against the retrieved context.
5. **Source Citation**: Inlines citations linking directly back to the original document chunks.
6. **Quality Scoring**: Evaluates the Flesch-Kincaid Grade Level against the requested persona target.

## 🚀 Tech Stack

- **Backend**: Python, FastAPI, SQLAlchemy, SQLite, Qdrant, FastEmbed.
- **Frontend**: React, Vite, Tailwind CSS.
- **LLM**: Anthropic Claude (`claude-sonnet-4-6` and `claude-haiku-4-5`).

## 🛠️ Setup Instructions

### 1. Prerequisites
- Python 3.11+
- Node.js 20
- A Groq or Anthropic API key for AI generation. Classroom assessments work without one.

### 2. Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file in the `backend` folder:
```env
# Configure either provider:
GROQ_API_KEYS=your_groq_api_key
# ANTHROPIC_API_KEY=your_anthropic_api_key
```

Start the backend:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 3. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

The application will be available at `http://localhost:5173`.

## 📊 Running the Evaluation Harness

To prove the efficacy of the PersonaRAG system against a baseline LLM (no RAG, no verification), we provide an automated evaluation harness.

To run it:
```bash
cd backend
source venv/bin/activate
export PYTHONPATH=.
python -m app.tests.evaluation_run
```

This will output a performance report in the terminal and save `evaluation_report.json` with metrics on hallucination reduction, citation coverage, and composite quality improvement.

## Classroom question papers

Open **Generate → Question Paper → Classroom & assignments**.

- ITA, ITB, and ITC each contain 60 fictional students. The seeded roster is stable across restarts.
- Select questions from the 18-question sample bank, enter a title, and choose individual students, whole sections, or all 180 students.
- Open **Scores & analysis**, select an assignment, enter marks, and click **Save** beside each student. Saving a blank score returns the student to ungraded.
- A score of **40% or above passes**. Pending students are excluded from averages and pass/fail rates. Analysis includes counts, average, median, highest, lowest, and section comparisons.
- Questions, recipients, and scores are stored in the SQL database. Question-bank selection does not require an AI API key. **AI paper generator** remains available separately and requires a configured provider plus relevant uploaded documents or internet retrieval.

For the existing project-root virtual environment, run these in separate terminals from the project root:

```bash
./venv/bin/python -m pip install -r backend/requirements.txt
./venv/bin/python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

```bash
cd frontend
npm ci
npm run dev -- --host 127.0.0.1 --port 5173
```

Credentials are loaded from `backend/.env` regardless of the launch directory.

Run backend tests from `backend` after installing `pytest`, `pytest-asyncio`, and `httpx` in the environment:

```bash
../venv/bin/python -m pytest app/tests -q
```

## Student submissions

Open **Student section** to register with a seeded student's exact name and roll number from the classroom roster, then log in and take assigned tests. Sessions expire after 24 hours and are revoked on logout. MCQ-only papers are graded automatically; written answers await teacher review. In **Scores & analysis**, expand **Review answers** beside a student and save their total marks.

The teacher and corpus APIs are local administration tools without role-based authentication. Run on localhost; shared/public deployment needs teacher authentication and authorization across those APIs before exposing real student data or answer keys.

The embedding model loads on the first retrieval request, which may require a model download. Four provider-dependent tests are skipped by the current test suite. Local Qdrant fallback is in-memory, so use a configured Qdrant service for persistent retrieval across restarts.
