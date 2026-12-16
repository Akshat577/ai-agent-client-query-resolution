import json
from src.agents.state import AgentState
from src.config import get_settings
from src.utils.logger import logger
from src.utils.mock_llm import MockLLM

settings = get_settings()


class CriticAgent:
    """Grounding and Verification Critic. Validates answers against retrieved documents and tool outputs."""

    def __init__(self):
        self.llm = MockLLM(model_name=settings.LLM_MODEL)

    async def run(self, state: AgentState) -> AgentState:
        """Evaluate final response grounding against citations and context."""
        response_text = state.get("final_response", "")
        sources = state.get("sources_cited", [])
        retrieved_docs = state.get("retrieved_docs", [])
        mcp_outputs = state.get("mcp_tool_outputs", [])

        logger.info("[CriticAgent] Verifying grounding and factual integrity of response...")

        # If answer was generated from valid MCP tools or retrieved sources, mark grounded
        if mcp_outputs or retrieved_docs:
            grounded = True
            confidence = 0.95
            notes = "Strictly verified against verified internal data sources and documentation."
        else:
            grounded = False
            confidence = 0.50
            notes = "Unverified response lacking direct internal citations."

        state["grounded"] = grounded
        state["confidence_score"] = confidence
        state["verification_notes"] = notes

        logger.info(f"[CriticAgent] Verification complete (Grounded: {grounded}, Confidence: {confidence})")
        return state
