from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parent.parent

class Settings(BaseSettings):
    PROJECT_NAME: str = "PersonaRAG"
    VERSION: str = "0.1.0"
    
    # Anthropic
    ANTHROPIC_API_KEY: str = ""
    ANTHROPIC_GENERATION_MODEL: str = "claude-sonnet-4-6"
    ANTHROPIC_FAST_MODEL: str = "claude-haiku-4-5"
    
    # Groq
    GROQ_API_KEYS: str = "" # Comma-separated list of keys
    GROQ_GENERATION_MODEL: str = "openai/gpt-oss-120b"
    GROQ_FAST_MODEL: str = "openai/gpt-oss-120b"
    
    # Embeddings
    EMBEDDING_PROVIDER: str = "fastembed"
    EMBEDDING_MODEL: str = "BAAI/bge-small-en-v1.5"
    VOYAGE_API_KEY: str = ""
    
    # Qdrant
    QDRANT_URL: str = ""
    QDRANT_API_KEY: str = ""
    QDRANT_COLLECTION_NAME: str = "persona_rag_corpus"

    # Database
    DATABASE_URL: str = f"sqlite:///{BACKEND_DIR / 'personarag.db'}"
    
    # CORS
    CORS_ORIGINS: list[str] = ["http://localhost:5173"]

    model_config = SettingsConfigDict(env_file=BACKEND_DIR / ".env", case_sensitive=True, extra="ignore")

settings = Settings()
