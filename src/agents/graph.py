from typing import Any, Dict
from langgraph.graph import END, StateGraph
from src.agents.action_agent import ActionAgent
from src.agents.critic_agent import CriticAgent
from src.agents.database_agent import DatabaseAgent
from src.agents.retrieval_agent import RetrievalAgent
from src.agents.state import AgentState
from src.agents.supervisor import SupervisorAgent
from src.utils.logger import logger


def route_supervisor(state: AgentState) -> str:
    """Conditional router function mapping supervisor decision to specialist node."""
    next_agent = state.get("next_agent", "retrieval_agent")
    if next_agent not in ["database_agent", "action_agent", "retrieval_agent"]:
        next_agent = "retrieval_agent"
    logger.info(f"[GraphRouter] Directing workflow edge to '{next_agent}'")
    return next_agent


def build_agent_graph():
    """Build and compile the multi-agent StateGraph with conditional edges and verification."""
    workflow = StateGraph(AgentState)

    # Initialize agent instances
    supervisor = SupervisorAgent()
    retrieval_agent = RetrievalAgent()
    database_agent = DatabaseAgent()
    action_agent = ActionAgent()
    critic = CriticAgent()

    # Add agent nodes
    workflow.add_node("supervisor", supervisor.run)
    workflow.add_node("retrieval_agent", retrieval_agent.run)
    workflow.add_node("database_agent", database_agent.run)
    workflow.add_node("action_agent", action_agent.run)
    workflow.add_node("critic", critic.run)

    # Set entry point
    workflow.set_entry_point("supervisor")

    # Conditional branching from supervisor
    workflow.add_conditional_edges(
        "supervisor",
        route_supervisor,
        {
            "database_agent": "database_agent",
            "action_agent": "action_agent",
            "retrieval_agent": "retrieval_agent"
        }
    )

    # All specialist nodes route to the Grounding Critic for verification
    workflow.add_edge("database_agent", "critic")
    workflow.add_edge("action_agent", "critic")
    workflow.add_edge("retrieval_agent", "critic")

    # Critic terminates graph execution
    workflow.add_edge("critic", END)

    app = workflow.compile()
    logger.info("[Graph] Multi-agent StateGraph compiled successfully.")
    return app


# Pre-compiled application graph
query_agent_graph = build_agent_graph()
