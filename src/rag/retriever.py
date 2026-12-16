import re
from typing import Any, Dict, List
from src.rag.knowledge_store import KNOWLEDGE_DOCUMENTS
from src.utils.logger import logger


class GroundedRetriever:
    """Retrieves relevant internal knowledge documents with source-grounded citations."""

    def __init__(self, documents: List[Dict[str, str]] = None):
        self.documents = documents or KNOWLEDGE_DOCUMENTS

    def _calculate_keyword_score(self, query: str, doc_text: str) -> float:
        """Calculate normalized BM25-like keyword relevance score."""
        tokens = re.findall(r"\w+", query.lower())
        if not tokens:
            return 0.0

        matches = sum(1 for t in tokens if t in doc_text.lower())
        return min(1.0, round(matches / max(len(tokens), 1), 3) + 0.15)

    async def retrieve(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """Retrieve top-k relevant knowledge chunks with source citations."""
        logger.info(f"[Retriever] Retrieving grounded sources for query: '{query}'")

        scored_docs = []
        for doc in self.documents:
            full_text = f"{doc['title']} {doc['section']} {doc['content']}"
            score = self._calculate_keyword_score(query, full_text)
            if score > 0.1:
                scored_docs.append({
                    "id": doc["id"],
                    "title": doc["title"],
                    "section": doc["section"],
                    "source_url": doc["source_url"],
                    "content": doc["content"],
                    "relevance_score": score
                })

        # Sort by relevance
        scored_docs.sort(key=lambda d: d["relevance_score"], reverse=True)

        # Fallback to top SLA docs if no direct match found
        if not scored_docs and self.documents:
            scored_docs = [{
                "id": self.documents[0]["id"],
                "title": self.documents[0]["title"],
                "section": self.documents[0]["section"],
                "source_url": self.documents[0]["source_url"],
                "content": self.documents[0]["content"],
                "relevance_score": 0.50
            }]

        results = scored_docs[:top_k]
        logger.info(f"[Retriever] Found {len(results)} grounded source documents.")
        return results
