import json
from src.agents.state import AgentState
from src.config import get_settings
from src.utils.logger import logger
from src.utils.mock_llm import MockLLM

settings = get_settings()


class SupervisorAgent:
    """Supervisor agent that classifies client queries and routes to specialist agents."""

    def __init__(self):
        self.llm = MockLLM(model_name=settings.LLM_MODEL)

    async def run(self, state: AgentState) -> AgentState:
        """Analyze user query and determine next agent route."""
        messages = state.get("messages", [])
        last_user_msg = ""
        for m in reversed(messages):
            if m.get("role") == "user":
                last_user_msg = m.get("content", "")
                break

        logger.info(f"[SupervisorAgent] Analyzing query: '{last_user_msg}'")

        system_instruction = (
            "You are the Supervisor Agent in an automated client query resolution engine.\n"
            "Classify user intent into one of the following:\n"
            "- 'database_agent': Queries requiring SQL metrics, counts, data analysis.\n"
            "- 'action_agent': Queries requiring order tracking, live service health check, or ticket escalation.\n"
            "- 'retrieval_agent': Questions about SLAs, policies, API rate limits, billing rules, or technical docs.\n"
            "Output JSON with keys: next_agent, intent, reasoning."
        )

        res = await self.llm.ainvoke(
            [{"role": "system", "content": system_instruction}, {"role": "user", "content": last_user_msg}]
        )

        try:
            parsed = json.loads(str(res))
            next_agent = parsed.get("next_agent", "retrieval_agent")
            intent = parsed.get("intent", "general_inquiry")
            reasoning = parsed.get("reasoning", "")
        except Exception:
            next_agent = "retrieval_agent"
            intent = "general_inquiry"
            reasoning = "Defaulted to knowledge retrieval."

        logger.info(f"[SupervisorAgent] Routing to '{next_agent}' (Intent: {intent})")

        state["next_agent"] = next_agent
        state["detected_intent"] = intent
        state["reasoning"] = reasoning
        return state
