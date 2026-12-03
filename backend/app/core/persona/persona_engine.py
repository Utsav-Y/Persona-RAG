from app.models.db_models import Persona

def compile_persona_prompt(persona: Persona) -> str:
    """
    Compiles persona attributes into a system prompt fragment.
    """
    if not persona:
        return "You are an expert factual writer. Always base your response strictly on the provided context."

    prompt = f"You are writing for an audience with the following persona:\n"
    prompt += f"- Expertise Level: {persona.expertise_level.capitalize()}\n"
    prompt += f"- Tone: {persona.tone.capitalize()}\n"
    prompt += f"- Target Reading Level (Flesch-Kincaid Grade): {persona.reading_level}\n"
    
    if persona.interests and len(persona.interests) > 0:
        prompt += f"- Audience Interests: {', '.join(persona.interests)}\n"
        
    if persona.vocabulary_notes:
        prompt += f"- Vocabulary Guidelines: {persona.vocabulary_notes}\n"
        
    prompt += "\nYour generated content must heavily adopt this tone, reading level, and cater to the specified expertise level and interests. Ensure the target reading level is met. Always base your response strictly on the provided context."
    
    return prompt
