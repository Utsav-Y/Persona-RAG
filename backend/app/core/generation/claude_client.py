import logging
from app.config import settings

# Attempt to import both SDKs
try:
    # pyrefly: ignore [missing-import]
    from anthropic import AsyncAnthropic
    HAS_ANTHROPIC = True
except ImportError:
    HAS_ANTHROPIC = False

try:
    from groq import AsyncGroq
    HAS_GROQ = True
except ImportError:
    HAS_GROQ = False

logger = logging.getLogger(__name__)

def semantic_truncate(text: str) -> str:
    """Truncates prose text at the last complete sentence to avoid truncated words/paragraphs."""
    if not text:
        return text
    text_stripped = text.strip()
    # Skip JSON or Markdown JSON block outputs
    if text_stripped.startswith('{') or text_stripped.startswith('[') or text_stripped.startswith('```json') or (text_stripped.startswith('```') and ('{' in text_stripped or '[' in text_stripped)):
        return text
        
    # If the text already ends with standard sentence endings, it is complete
    if text_stripped and text_stripped[-1] in ['.', '!', '?', '"', '\'', '`']:
        return text
        
    # Search for the last complete sentence ending
    last_punc = -1
    for char in ['.', '!', '?']:
        idx = text_stripped.rfind(char)
        if idx > last_punc:
            last_punc = idx
            
    if last_punc != -1:
        return text_stripped[:last_punc + 1].strip()
    return text

class ClaudeClient:
    """
    Unified client for LLM calls. Supporting transparent fallback/rotation
    of multiple Groq API keys, and falling back to Anthropic if configured.
    """
    def __init__(self):
        # Parse multiple Groq keys
        self.groq_keys = [k.strip() for k in settings.GROQ_API_KEYS.split(",") if k.strip()]
        self.current_groq_index = 0
        
        # Determine active provider
        if self.groq_keys and HAS_GROQ:
            self.provider = "groq"
            self.generation_model = settings.GROQ_GENERATION_MODEL
            if self.generation_model in ["llama-3.3-70b-versatile", "groq/compound"]:
                self.generation_model = "openai/gpt-oss-120b"
            self.fast_model = settings.GROQ_FAST_MODEL
            if self.fast_model in ["llama-3.1-8b-instant", "groq/compound-mini", "openai/gpt-oss-20b"]:
                self.fast_model = "openai/gpt-oss-120b"
            logger.info(f"Initialized LLM client with Groq provider. Found {len(self.groq_keys)} keys.")
        else:
            self.provider = "anthropic"
            self.generation_model = settings.ANTHROPIC_GENERATION_MODEL
            self.fast_model = settings.ANTHROPIC_FAST_MODEL
            if HAS_ANTHROPIC and settings.ANTHROPIC_API_KEY:
                self.anthropic_client = AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)
            else:
                self.anthropic_client = None
            logger.info("Initialized LLM client with Anthropic provider (fallback).")

    def _get_groq_client(self) -> "AsyncGroq":
        """Get the current active Groq client based on key rotation."""
        if not self.groq_keys:
            raise ValueError("No Groq API keys configured in GROQ_API_KEYS environment variable.")
        key = self.groq_keys[self.current_groq_index]
        return AsyncGroq(api_key=key, timeout=120.0)

    def _rotate_groq_key(self):
        """Rotate to the next available Groq API key."""
        if len(self.groq_keys) <= 1:
            return
        self.current_groq_index = (self.current_groq_index + 1) % len(self.groq_keys)
        logger.warning(f"Rotating Groq API Key. Moving to key index {self.current_groq_index}.")

    async def generate_text(self, prompt: str, system_prompt: str = "", model: str = None, max_tokens: int = 2048) -> str:
        """Wrapper for basic text generation with automatic key rotation and rate-limit wait for Groq."""
        import asyncio, re
        if self.provider == "groq":
            model_to_use = model if model else self.generation_model
            # Map Claude model names to Groq equivalents
            if "haiku" in str(model_to_use).lower() or "fast" in str(model_to_use).lower():
                model_to_use = self.fast_model
            elif "sonnet" in str(model_to_use).lower() or "generation" in str(model_to_use).lower():
                model_to_use = self.generation_model

            # Auto-map deprecated Groq model names (e.g. from environment variables)
            if model_to_use in ["llama-3.3-70b-versatile", "groq/compound"]:
                model_to_use = "openai/gpt-oss-120b"
            elif model_to_use in ["llama-3.1-8b-instant", "groq/compound-mini"]:
                model_to_use = "openai/gpt-oss-20b"

            n_keys = len(self.groq_keys)
            last_err = None
            # Try each key; if rate-limited or connection error, rotate key and retry with backoff
            for full_attempt in range(3):
                all_retryable = True
                for _ in range(n_keys):
                    try:
                        client = self._get_groq_client()
                        messages = []
                        if system_prompt:
                            messages.append({"role": "system", "content": system_prompt})
                        messages.append({"role": "user", "content": prompt})
                        response = await client.chat.completions.create(
                            model=model_to_use,
                            messages=messages,
                            max_tokens=max_tokens
                        )
                        return semantic_truncate(response.choices[0].message.content)
                    except Exception as e:
                        last_err = e
                        err_str = str(e).lower()
                        logger.error(f"Groq API error (key index {self.current_groq_index}): {e}")
                        if any(term in err_str for term in ["rate_limit", "429", "connection", "timeout", "connect", "network"]):
                            self._rotate_groq_key()
                            await asyncio.sleep(1.5)
                        else:
                            # Non-retryable error (e.g. invalid request format)
                            all_retryable = False
                            raise e

                if all_retryable:
                    wait_s = 5 * (full_attempt + 1)
                    logger.warning(f"Groq API connection/rate-limit hit on all keys. Waiting {wait_s}s before retry (attempt {full_attempt+1}/3)...")
                    await asyncio.sleep(wait_s)

            raise RuntimeError(f"Groq API connection error after retries: {last_err}")

        else:
            # Anthropic fallback
            if not HAS_ANTHROPIC:
                raise ImportError("Anthropic package is not installed.")
            if not self.anthropic_client:
                raise ValueError("Anthropic API key is not configured (ANTHROPIC_API_KEY). Please set either GROQ_API_KEYS or ANTHROPIC_API_KEY in your env/config.")
            model_to_use = model if model else self.generation_model
            response = await self.anthropic_client.messages.create(
                model=model_to_use,
                max_tokens=max_tokens,
                system=system_prompt,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            return semantic_truncate(response.content[0].text)
            
    async def fast_generate(self, prompt: str, system_prompt: str = "", max_tokens: int = 1024) -> str:
        """Wrapper specifically using the faster model for tasks like claim extraction"""
        return await self.generate_text(
            prompt=prompt, 
            system_prompt=system_prompt, 
            model=self.fast_model, 
            max_tokens=max_tokens
        )

# Singleton instance
claude_client = ClaudeClient()
