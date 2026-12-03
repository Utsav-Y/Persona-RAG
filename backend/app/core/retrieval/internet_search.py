import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)


def search_internet(query: str, limit: int = 5) -> List[Dict[str, Any]]:
    """
    Searches the web using the `ddgs` library (DuckDuckGo Search).
    Returns results formatted like vector store search outputs for pipeline compatibility.
    """
    try:
        from ddgs import DDGS

        raw_results = DDGS().text(query, max_results=limit)

        if not raw_results:
            logger.warning(f"Internet search returned 0 results for: {query}")
            return []

        results = []
        for idx, r in enumerate(raw_results):
            title = r.get("title", "Web Result")
            body = r.get("body", "")
            href = r.get("href", "https://duckduckgo.com")

            results.append({
                "id": f"web_{idx}",
                "document": body,
                "metadata": {
                    "source": href,
                    "title": title,
                    "chunk_index": 0,
                },
                "distance": 0.0,
            })

        logger.info(f"Internet search returned {len(results)} results for: {query}")
        return results

    except Exception as e:
        logger.error(f"Error executing internet search: {e}")
        return []
