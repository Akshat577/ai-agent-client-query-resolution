from src.agents.state import AgentState
from src.config import get_settings
from src.rag.retriever import GroundedRetriever
from src.utils.logger import logger
from src.utils.mock_llm import MockLLM

settings = get_settings()


class RetrievalAgent:
    """Specialist agent handling knowledge retrieval, policy QA, and technical documentation."""

    def __init__(self):
        self.retriever = GroundedRetriever()
        self.llm = MockLLM(model_name=settings.LLM_MODEL)

    async def run(self, state: AgentState) -> AgentState:
        """Query knowledge base, extract citations, and draft answer."""
        messages = state.get("messages", [])
        last_user_msg = ""
        for m in reversed(messages):
            if m.get("role") == "user":
                last_user_msg = m.get("content", "")
                break

        logger.info(f"[RetrievalAgent] Executing RAG pipeline for: '{last_user_msg}'")

        # 1. Retrieve grounded documents
        docs = await self.retriever.retrieve(last_user_msg, top_k=settings.RAG_TOP_K)
        state["retrieved_docs"] = docs

        # 2. Extract citations
        citations = []
        context_str = ""
        for d in docs:
            citations.append({
                "title": d["title"],
                "section": d["section"],
                "source_url": d["source_url"],
                "confidence": d["relevance_score"]
            })
            context_str += f"\n--- {d['title']} ({d['section']}) ---\n{d['content']}\n"

        state["sources_cited"] = citations

        # 3. Generate grounded response
        prompt = (
            f"You are the Knowledge Retrieval Agent. Answer the client question using ONLY the provided sources.\n"
            f"Always cite the source document name and section.\n\n"
            f"Context Documents:\n{context_str}\n\n"
            f"Client Query: {last_user_msg}"
        )

        res = await self.llm.ainvoke([{"role": "user", "content": prompt}])
        state["final_response"] = str(res)
        logger.info("[RetrievalAgent] Response drafted with grounded citations.")

        return state
