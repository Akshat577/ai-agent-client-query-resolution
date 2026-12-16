from typing import Any, Dict, List, Optional, TypedDict


class AgentState(TypedDict):
    """LangGraph execution state passed between multi-agent nodes."""

    # Multi-turn conversation messages
    messages: List[Dict[str, Any]]

    # Client identifier & context
    client_id: str
    conversation_id: str

    # Routing and active state
    next_agent: Optional[str]
    detected_intent: Optional[str]
    reasoning: Optional[str]

    # Grounded RAG sources
    retrieved_docs: List[Dict[str, Any]]

    # Dynamic MCP tool outputs
    mcp_tool_outputs: List[Dict[str, Any]]

    # Grounding evaluation & verification
    grounded: bool
    confidence_score: float
    verification_notes: Optional[str]
    requires_escalation: bool

    # Final response
    final_response: Optional[str]
    sources_cited: List[Dict[str, Any]]
