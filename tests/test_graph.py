import pytest
from src.agents.graph import query_agent_graph
from src.agents.state import AgentState


@pytest.mark.asyncio
async def test_graph_retrieval_routing():
    """Verify supervisor routes SLA/policy queries to retrieval agent and critic."""
    state: AgentState = {
        "messages": [{"role": "user", "content": "Tell me about data encryption and ISO 27001 standards."}],
        "client_id": "test_cli",
        "conversation_id": "conv_graph_test_1",
        "next_agent": None,
        "detected_intent": None,
        "reasoning": None,
        "retrieved_docs": [],
        "mcp_tool_outputs": [],
        "grounded": True,
        "confidence_score": 1.0,
        "verification_notes": None,
        "requires_escalation": False,
        "final_response": None,
        "sources_cited": []
    }

    result = await query_agent_graph.ainvoke(state)
    assert result["next_agent"] == "retrieval_agent"
    assert result["grounded"] is True
    assert len(result["sources_cited"]) > 0


@pytest.mark.asyncio
async def test_graph_database_routing():
    """Verify supervisor routes database/sql queries to database agent and critic."""
    state: AgentState = {
        "messages": [{"role": "user", "content": "Run an SQL database query to inspect tables and count records."}],
        "client_id": "test_cli",
        "conversation_id": "conv_graph_test_2",
        "next_agent": None,
        "detected_intent": None,
        "reasoning": None,
        "retrieved_docs": [],
        "mcp_tool_outputs": [],
        "grounded": True,
        "confidence_score": 1.0,
        "verification_notes": None,
        "requires_escalation": False,
        "final_response": None,
        "sources_cited": []
    }

    result = await query_agent_graph.ainvoke(state)
    assert result["next_agent"] == "database_agent"
    assert len(result["mcp_tool_outputs"]) > 0
