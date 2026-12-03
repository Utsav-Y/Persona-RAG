import re
import math
from typing import List
from app.core.retrieval.embedder import embedder

def split_into_sentences(text: str) -> List[str]:
    """A simplistic sentence splitter using regex. In production, consider nltk or spacy."""
    text = re.sub(r'\s+', ' ', text)
    # Match sentences ending with ., !, or ?
    sentences = re.split(r'(?<=[.!?])\s+', text)
    return [s.strip() for s in sentences if s.strip()]

def cosine_similarity(v1: List[float], v2: List[float]) -> float:
    dot_product = sum(a * b for a, b in zip(v1, v2))
    magnitude_v1 = math.sqrt(sum(a * a for a in v1))
    magnitude_v2 = math.sqrt(sum(b * b for b in v2))
    if magnitude_v1 == 0 or magnitude_v2 == 0:
        return 0.0
    return dot_product / (magnitude_v1 * magnitude_v2)

def chunk_text(text: str, max_tokens: int = 600, overlap_tokens: int = 90) -> List[str]:
    """
    Chunk text semantically using sentence embeddings.
    Groups sentences together until a semantic shift (distance threshold) is reached
    or max_tokens limit is hit.
    """
    sentences = split_into_sentences(text)
    if len(sentences) <= 2:
        return [text] if text.strip() else []

    try:
        # Batch embed all sentences to compute cosine distance
        embeddings = embedder.embed_batch(sentences)
        distances = []
        for i in range(len(sentences) - 1):
            sim = cosine_similarity(embeddings[i], embeddings[i+1])
            distances.append(1.0 - sim)

        # Calculate semantic threshold based on distance distribution
        mean_dist = sum(distances) / len(distances)
        variance = sum((x - mean_dist) ** 2 for x in distances) / len(distances)
        std_dist = math.sqrt(variance)
        threshold = max(0.15, mean_dist + 1.1 * std_dist)
    except Exception as e:
        # Fallback to simple threshold if embedding fails
        distances = [0.5] * (len(sentences) - 1)
        threshold = 0.5

    chunks = []
    current_chunk = []
    current_length = 0
    overlap_length = 0

    for idx, sentence in enumerate(sentences):
        sentence_length = len(sentence.split())
        current_chunk.append(sentence)
        current_length += sentence_length

        should_split = False
        
        # Check if we should split before next sentence
        if idx < len(sentences) - 1:
            dist = distances[idx]
            # Split if distance > threshold and we have at least 80 words (semantic cluster)
            if dist > threshold and current_length >= 80:
                should_split = True

        # Hard limit to avoid overly large chunks
        if current_length >= max_tokens:
            should_split = True

        if should_split:
            chunks.append(" ".join(current_chunk))
            
            # Implement overlapping of sentences (approx overlap_tokens words)
            overlap_chunk = []
            overlap_length = 0
            for s in reversed(current_chunk):
                s_len = len(s.split())
                if overlap_length + s_len <= overlap_tokens:
                    overlap_chunk.insert(0, s)
                    overlap_length += s_len
                else:
                    break
            
            current_chunk = overlap_chunk
            current_length = overlap_length

    if current_chunk and current_length > overlap_length:
        chunks.append(" ".join(current_chunk))

    return chunks
