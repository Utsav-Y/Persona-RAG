"""
Seed the demo corpus with ~30 AI & technology articles.
These are short, self-contained text articles stored as .txt files and then ingested
into ChromaDB via the ingestion pipeline.

Usage:
    cd backend
    source venv/bin/activate
    export PYTHONPATH=.
    python -m app.ingestion.seed_corpus
"""
import os
import sys

# Ensure the app module can be found
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.session import engine, SessionLocal
from app.models import db_models
from app.core.retrieval.embedder import embedder
from app.core.retrieval.vector_store import vector_store

# Create tables
db_models.Base.metadata.create_all(bind=engine)

# 30 demo articles about AI & technology
DEMO_ARTICLES = [
    {
        "title": "What is Retrieval-Augmented Generation (RAG)?",
        "content": "Retrieval-Augmented Generation (RAG) is a technique that combines information retrieval with text generation. Instead of relying solely on the knowledge stored in a language model's parameters, RAG first retrieves relevant documents from an external knowledge base and then uses those documents as context for generating a response. This approach significantly reduces hallucinations because the model is grounded in real, retrieved evidence. RAG was introduced by Facebook AI Research in 2020 and has since become a foundational pattern for building reliable AI applications. The key advantage of RAG is that it allows models to access up-to-date information without retraining, making it ideal for enterprise applications where accuracy is critical."
    },
    {
        "title": "Understanding Vector Databases",
        "content": "Vector databases are specialized database systems designed to store and query high-dimensional vector embeddings efficiently. Unlike traditional databases that search by exact matches or keyword lookups, vector databases use approximate nearest neighbor (ANN) algorithms to find similar items based on their semantic meaning. Popular vector databases include ChromaDB, Pinecone, Weaviate, and Milvus. ChromaDB is particularly popular for prototyping because it runs locally with zero infrastructure requirements. Vector databases are essential for RAG systems, recommendation engines, and semantic search applications. They typically support metadata filtering alongside vector similarity search."
    },
    {
        "title": "How Transformer Models Process Text",
        "content": "Transformer models process text through a mechanism called self-attention, which allows every token in an input sequence to attend to every other token. This parallel processing capability is what makes transformers so powerful compared to earlier sequential models like RNNs and LSTMs. The transformer architecture was introduced in the 2017 paper 'Attention Is All You Need' by Vaswani et al. It consists of an encoder and decoder, each made up of multiple layers of multi-head self-attention and feed-forward neural networks. Modern large language models like GPT-4, Claude, and Llama are decoder-only transformers trained on massive text corpora using next-token prediction."
    },
    {
        "title": "Prompt Engineering Best Practices",
        "content": "Prompt engineering is the practice of designing effective inputs to large language models to elicit desired outputs. Key techniques include few-shot prompting (providing examples), chain-of-thought prompting (asking the model to reason step by step), and system prompts (setting the model's behavior and constraints). Good prompts are specific, provide context, and clearly state the desired output format. For structured outputs like JSON, explicitly requesting the format and providing a schema dramatically improves reliability. Temperature and max_tokens parameters also play crucial roles in controlling output quality and length."
    },
    {
        "title": "Hallucination Detection in LLMs",
        "content": "LLM hallucinations occur when a model generates information that sounds plausible but is factually incorrect or unsupported by its training data. Detecting hallucinations typically involves three approaches: (1) retrieval-based verification, where generated claims are checked against a knowledge base, (2) self-consistency checks, where the model is asked to regenerate and inconsistencies are flagged, and (3) entailment-based methods, where a separate model judges whether the generated text is supported by provided evidence. In production systems, claim extraction followed by individual verification against source documents is the most reliable approach."
    },
    {
        "title": "ChromaDB: A Lightweight Vector Store",
        "content": "ChromaDB is an open-source embedding database designed for simplicity and developer experience. It runs entirely in-process with Python, requiring no separate server setup, and can persist data to disk for durability. ChromaDB supports adding documents with embeddings and metadata, querying by embedding similarity, and filtering by metadata fields. It uses HNSW (Hierarchical Navigable Small World) graphs for approximate nearest neighbor search, providing fast query times even with millions of vectors. ChromaDB is ideal for prototyping RAG applications and small-to-medium scale deployments."
    },
    {
        "title": "Sentence Transformers for Text Embedding",
        "content": "Sentence Transformers is a Python library that provides pre-trained models for generating dense vector representations of text. Unlike word-level embeddings, sentence transformers produce a single vector that captures the semantic meaning of an entire sentence or paragraph. The BAAI/bge-small-en-v1.5 model is a popular choice for its balance of quality and efficiency, producing 384-dimensional embeddings. These embeddings can be used for semantic search, clustering, and retrieval tasks. The library supports both CPU and GPU inference and integrates easily with vector databases like ChromaDB."
    },
    {
        "title": "FastAPI for Building AI APIs",
        "content": "FastAPI is a modern Python web framework designed for building APIs with automatic documentation. It is async-native, meaning it can handle concurrent requests efficiently, which is crucial for AI applications that may need to call external APIs like Claude or process embeddings. FastAPI automatically generates OpenAPI documentation, supports Pydantic models for request/response validation, and provides dependency injection. For AI applications, FastAPI's async support allows multiple LLM calls or embedding computations to run in parallel, significantly improving throughput."
    },
    {
        "title": "Content Quality Scoring Metrics",
        "content": "Content quality scoring combines multiple metrics to evaluate generated text. The Flesch-Kincaid Grade Level measures readability by analyzing sentence length and syllable count, mapping to a US school grade level. The Flesch Reading Ease score ranges from 0-100, where higher scores indicate easier text. For AI-generated content, additional metrics include factuality (percentage of verifiable claims that are supported), citation coverage (percentage of claims with source attribution), audience alignment (how well the tone matches the target audience), and platform compliance (whether format constraints like word count and structure are met)."
    },
    {
        "title": "Multi-Platform Content Adaptation",
        "content": "Multi-platform content adaptation is the process of transforming a single piece of content into formats optimized for different platforms. A blog post might need to be condensed into a Twitter thread (each tweet under 280 characters), reformatted as a LinkedIn post (professional tone with hashtags), or summarized as a product description (benefit-led, under 150 words). The key principle is to generate one canonical, fact-verified draft first, then adapt it per platform. This approach ensures factual consistency across all versions while meeting each platform's unique constraints."
    },
    {
        "title": "Audience Persona Modeling for Content",
        "content": "Audience personas are fictional representations of target readers that guide content creation. A persona typically includes expertise level (beginner to expert), preferred tone (formal, casual, technical), target reading level (measured by Flesch-Kincaid grade), areas of interest, and vocabulary preferences. When generating AI content, these attributes are compiled into system prompt constraints that instruct the model to adjust its output. For example, a beginner persona might trigger instructions to avoid jargon and use analogies, while an expert persona would encourage technical depth and precise terminology."
    },
    {
        "title": "SQLAlchemy ORM for Python Applications",
        "content": "SQLAlchemy is a Python SQL toolkit and Object-Relational Mapping library that provides a full suite of enterprise-level data persistence patterns. It allows developers to define database schemas using Python classes and interact with databases using Python objects instead of raw SQL. SQLAlchemy supports multiple database backends including SQLite, PostgreSQL, and MySQL. For prototyping, SQLite provides a zero-configuration file-based database. SQLAlchemy's session management handles transactions automatically, and its query API supports both ORM-style and raw SQL queries."
    },
    {
        "title": "React with Vite for Modern Frontends",
        "content": "Vite is a next-generation frontend build tool that provides extremely fast development server startup and hot module replacement. When combined with React, Vite offers a modern development experience with near-instant feedback loops. Vite uses native ES modules in development and Rollup for production builds, resulting in optimized bundle sizes. The create-vite scaffolding tool quickly sets up a React project with TypeScript support, CSS modules, and other modern features. For AI applications, React's component model pairs well with complex UI requirements like multi-tab result views, real-time generation progress, and interactive persona builders."
    },
    {
        "title": "TailwindCSS for Rapid UI Development",
        "content": "TailwindCSS is a utility-first CSS framework that enables rapid UI development by providing pre-built utility classes for spacing, colors, typography, and layout. Instead of writing custom CSS, developers compose designs directly in HTML using classes like flex, p-4, text-blue-600, and rounded-lg. Tailwind's JIT compiler generates only the CSS classes actually used, resulting in small production bundles. For AI application frontends, Tailwind excels at building responsive dashboards, card-based layouts, and interactive forms without writing any custom CSS files."
    },
    {
        "title": "Claude API: Anthropic's Language Model",
        "content": "Claude is a family of large language models developed by Anthropic. The Claude API provides access to models like Claude Sonnet (optimized for quality) and Claude Haiku (optimized for speed and cost). The API uses a messages format with system prompts, user messages, and assistant responses. Claude excels at following complex instructions, generating structured output like JSON, and maintaining consistency across long conversations. For RAG applications, Claude Sonnet handles quality-sensitive generation while Claude Haiku is ideal for high-volume tasks like claim extraction and verification."
    },
    {
        "title": "Document Chunking Strategies for RAG",
        "content": "Document chunking is the process of splitting large documents into smaller pieces for embedding and retrieval. Effective chunking strategies maintain semantic coherence while keeping chunks within a target token range (typically 500-800 tokens). Key approaches include fixed-size chunking (simple but may cut mid-sentence), sentence-boundary chunking (respects sentence boundaries), and semantic chunking (groups related sentences together). Overlap between chunks (typically 10-15%) ensures that information at chunk boundaries is not lost. Metadata such as document title, chunk index, and source URL should be preserved with each chunk."
    },
    {
        "title": "Async Python for AI Applications",
        "content": "Asynchronous programming in Python using asyncio allows AI applications to handle multiple concurrent operations efficiently. This is particularly important for RAG pipelines where multiple steps (embedding, retrieval, generation, verification) can sometimes run in parallel. The async/await syntax in Python makes concurrent code readable and maintainable. asyncio.gather is used to run multiple coroutines concurrently, such as verifying multiple claims against different context chunks simultaneously. FastAPI's native async support means these patterns integrate seamlessly with web API endpoints."
    },
    {
        "title": "Pydantic for Data Validation in Python",
        "content": "Pydantic is a data validation library that uses Python type annotations to validate and serialize data. In AI applications, Pydantic models define the schema for API requests and responses, ensuring that data flowing through the system is correctly structured. Pydantic v2 introduces significant performance improvements with a Rust core. Key features include automatic type coercion, custom validators, JSON schema generation, and integration with FastAPI for request/response validation. For RAG systems, Pydantic models define schemas for personas, generation requests, claims, and citations."
    },
    {
        "title": "Citation Systems in AI-Generated Content",
        "content": "Citation systems in AI-generated content provide traceability from generated claims back to their source documents. The typical implementation involves three steps: (1) extract atomic factual claims from the generated text, (2) match each claim to the source chunk(s) that support it using embedding similarity or LLM judgment, and (3) insert inline numeric markers like [1], [2] at the claim locations and build a structured reference list. Citation coverage (the percentage of factual claims with source attribution) is a key quality metric. Good citation systems improve user trust and enable fact-checking."
    },
    {
        "title": "Building Evaluation Harnesses for AI Systems",
        "content": "An evaluation harness is a testing framework that systematically measures an AI system's performance against defined metrics. For RAG systems, key metrics include hallucination rate (percentage of unsupported claims), factual accuracy, citation coverage, audience alignment, and composite quality scores. A baseline comparison (running the same queries through a plain LLM without RAG) demonstrates the value of the retrieval and verification pipeline. Evaluation harnesses should run a fixed set of test topics (typically 20+) and output structured reports in CSV or JSON format for analysis."
    },
    {
        "title": "The Importance of Grounded Generation",
        "content": "Grounded generation refers to the practice of generating text that is explicitly based on provided evidence or context, rather than relying solely on a model's parametric knowledge. In RAG systems, grounding means including retrieved document chunks in the prompt and instructing the model to base its response only on that evidence. This dramatically reduces hallucinations because the model is constrained to information that has been verified and retrieved. Grounding instructions typically include phrases like 'base your response only on the provided context' and 'if the context does not contain relevant information, say so'."
    },
    {
        "title": "Embedding Models: Local vs. Cloud",
        "content": "Embedding models convert text into dense vector representations for similarity search. Local models like BAAI/bge-small-en-v1.5 run on the user's machine with no API costs but may be slower and less accurate than cloud alternatives. Cloud embedding services like Voyage AI (recommended by Anthropic), OpenAI's text-embedding-ada-002, and Cohere's embed models offer higher quality embeddings but require API keys and incur per-request costs. For academic and prototyping purposes, local models are preferred because they eliminate external dependencies and costs while providing sufficient quality for most RAG applications."
    },
    {
        "title": "Platform-Specific Content Constraints",
        "content": "Different publishing platforms have specific constraints that content must adhere to. Twitter/X limits tweets to 280 characters and threading requires numbered tweets. LinkedIn posts perform best at 150-300 words with 3-5 hashtags and a hook in the first line. Blog articles typically target 600-1200 words with H2/H3 heading structure. Product descriptions should be 80-150 words, benefit-led, and avoid first person. Newsletter emails need a subject line, preheader, 300-500 word body, and a single call-to-action. Automated constraint validation after generation ensures compliance."
    },
    {
        "title": "The Flesch-Kincaid Readability Formula",
        "content": "The Flesch-Kincaid readability tests measure how difficult a passage of English text is to understand. The Flesch-Kincaid Grade Level formula calculates the US school grade level needed to understand the text based on average sentence length and average syllables per word. The Flesch Reading Ease score ranges from 0 (very difficult) to 100 (very easy), with most standard content falling between 60-70. In the textstat Python library, these scores can be computed with simple function calls. For persona-aware content generation, the target grade level from the persona profile is compared with the actual grade level of the generated text."
    },
    {
        "title": "Error Handling in AI Pipelines",
        "content": "Robust error handling is critical in AI pipelines because multiple external services (LLM APIs, vector databases, embedding models) can fail independently. Key practices include: wrapping API calls in try/except blocks with meaningful error messages, implementing retry logic with exponential backoff for transient failures, validating LLM outputs (especially JSON parsing) with fallback behavior, and maintaining a degraded service mode where the pipeline can still function if non-critical steps fail. For example, if claim verification fails, the system should still return the generated content with a warning rather than failing entirely."
    },
    {
        "title": "Anthropic Claude's System Prompt Pattern",
        "content": "Claude's system prompt is a special message that sets the model's behavior, role, and constraints for an entire conversation. In RAG applications, the system prompt typically includes: the model's role (e.g., 'You are an expert content writer'), grounding instructions ('base your response only on the provided context'), persona constraints ('write at a grade 8 reading level in a conversational tone'), and output format requirements ('respond with ONLY a JSON object'). System prompts are processed once and cached, making them efficient for repeated calls with different user messages."
    },
    {
        "title": "Database Schema Design for Content Generation",
        "content": "A well-designed database schema for content generation systems includes tables for personas (audience profiles with tone and reading level preferences), documents (ingested source materials with metadata), document chunks (individual text segments with embedding references), generation requests (topics with persona and platform selections), generated content (draft and final text with quality metrics), claims (extracted factual assertions with verification status), and citations (mappings from claims to source documents). Foreign key relationships ensure data integrity and enable detailed analysis of generation quality over time."
    },
    {
        "title": "CORS Configuration for Full-Stack Applications",
        "content": "Cross-Origin Resource Sharing (CORS) is a security mechanism that controls which domains can make requests to your API. In development, where the frontend (typically on localhost:5173 with Vite) and backend (on localhost:8000 with FastAPI) run on different ports, CORS must be explicitly configured. FastAPI provides CORSMiddleware that accepts a list of allowed origins. For development, allowing localhost origins is sufficient. In production, CORS should be restricted to the actual frontend domain. Proper CORS configuration prevents browser security errors when the React frontend makes API calls to the FastAPI backend."
    },
    {
        "title": "Textstat Library for Readability Analysis",
        "content": "Textstat is a Python library that provides functions for calculating various readability metrics from text. Key functions include flesch_reading_ease (returns 0-100 score), flesch_kincaid_grade (returns US grade level), gunning_fog (another grade-level metric), and automated_readability_index. These metrics analyze sentence length, word length, and syllable count to estimate text difficulty. In content generation systems, textstat enables automated quality scoring by comparing the actual readability of generated text against target levels defined in audience personas. The library requires the nltk package for tokenization."
    },
    {
        "title": "Semantic Search vs. Keyword Search",
        "content": "Semantic search finds documents based on meaning rather than exact keyword matches. While keyword search (like SQL LIKE queries or Elasticsearch) looks for literal string matches, semantic search converts both the query and documents into vector embeddings and finds the most similar vectors. This means a search for 'machine learning' can match documents about 'artificial intelligence' or 'neural networks' even if those exact terms don't appear in the query. For RAG applications, semantic search dramatically improves retrieval quality because user queries often use different words than the source documents to describe the same concepts."
    },
]


def seed_corpus():
    """Ingest all demo articles into the database and vector store."""
    db = SessionLocal()
    
    data_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "corpus")
    os.makedirs(data_dir, exist_ok=True)
    
    total = len(DEMO_ARTICLES)
    print(f"Seeding {total} demo articles into the corpus...")
    
    for i, article in enumerate(DEMO_ARTICLES):
        title = article["title"]
        content = article["content"]
        filename = f"article_{i+1:02d}.txt"
        filepath = os.path.join(data_dir, filename)
        
        # Write to disk
        with open(filepath, "w") as f:
            f.write(f"# {title}\n\n{content}")
        
        # Check if already in DB
        existing = db.query(db_models.Document).filter(db_models.Document.title == title).first()
        if existing:
            print(f"  [{i+1}/{total}] Skipping '{title}' (already exists)")
            continue
        
        # Add to relational DB
        doc = db_models.Document(
            title=title,
            source_url_or_filename=filename,
            source_type="txt"
        )
        db.add(doc)
        db.flush()
        
        # Embed and add to vector store
        embedding = embedder.embed(content)
        chunk_id = f"doc_{doc.id}_chunk_0"
        vector_store.add_chunks(
            ids=[chunk_id],
            embeddings=[embedding],
            documents=[content],
            metadatas=[{
                "document_id": str(doc.id),
                "title": title,
                "source": filename,
                "chunk_index": 0,
            }]
        )
        
        # Save chunk to relational DB
        chunk = db_models.DocumentChunk(
            document_id=doc.id,
            content=content,
            vector_embedding_id=chunk_id,
            chunk_index=0,
        )
        db.add(chunk)
        
        print(f"  [{i+1}/{total}] Ingested: {title}")
    
    db.commit()
    db.close()
    print(f"\nDone! Seeded {total} articles into the corpus.")


if __name__ == "__main__":
    seed_corpus()
