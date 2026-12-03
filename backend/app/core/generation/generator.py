from app.core.generation.claude_client import claude_client
from app.core.generation.prompt_templates import build_rag_prompt
from app.core.persona.persona_engine import compile_persona_prompt
from app.models.db_models import Persona

async def generate_grounded_draft(topic: str, context_chunks: list[dict], persona: dict = None) -> str:
    """
    Generates a draft using the retrieved context.
    """
    if persona:
        # Convert dict to object for the engine if it's passed as a dict
        if isinstance(persona, dict):
            p_obj = Persona(**persona)
            system_prompt = compile_persona_prompt(p_obj)
        else:
            system_prompt = compile_persona_prompt(persona)
    else:
        system_prompt = "You are an expert factual writer. Always base your response strictly on the provided context."
    
    prompt = build_rag_prompt(topic, context_chunks)
    
    draft = await claude_client.generate_text(prompt=prompt, system_prompt=system_prompt)
    return draft
