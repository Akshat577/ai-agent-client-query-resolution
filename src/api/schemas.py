from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """Client chat query request."""
    message: str = Field(..., description="User query text", min_length=1)
    conversation_id: Optional[str] = Field(None, description="Existing conversation session ID. If omitted, a new session is created.")
    client_id: str = Field("client_default", description="Client identifier")


class SourceCitation(BaseModel):
    """Source-grounded citation metadata."""
    title: str
    section: Optional[str] = None
    source_url: Optional[str] = None
    confidence: float = 1.0


class MCPToolExecution(BaseModel):
    """Record of an MCP tool invoked during agent execution."""
    tool: str
    args: Optional[Dict[str, Any]] = None
    result: Optional[Any] = None
    error: Optional[str] = None


class ChatResponse(BaseModel):
    """Automated query resolution response."""
    conversation_id: str
    client_id: str
    response: str
    detected_intent: Optional[str] = None
    assigned_agent: Optional[str] = None
    grounded: bool = True
    confidence_score: float = 1.0
    verification_notes: Optional[str] = None
    requires_escalation: bool = False
    sources_cited: List[SourceCitation] = []
    tools_executed: List[MCPToolExecution] = []
    latency_ms: int = 0


class MessageSummary(BaseModel):
    """Summary of a single conversation turn."""
    id: str
    role: str
    content: str
    sources: List[Dict[str, Any]] = []
    created_at: datetime


class ConversationDetail(BaseModel):
    """Detailed conversation history."""
    id: str
    client_id: str
    title: Optional[str] = None
    status: str
    messages: List[MessageSummary] = []
    created_at: datetime


class MCPToolInfo(BaseModel):
    """Discovered MCP tool metadata."""
    name: str
    description: str
    inputSchema: Dict[str, Any]


class FeedbackRequest(BaseModel):
    """Client feedback submission."""
    conversation_id: str
    score: int = Field(..., ge=1, le=5, description="1 to 5 rating score")
    comments: Optional[str] = None


class MetricsResponse(BaseModel):
    """Resolution efficiency and manual effort reduction metrics."""
    total_queries: int
    automated_resolutions: int
    escalated_to_human: int
    manual_effort_reduction_pct: float
    avg_resolution_time_ms: float
    active_mcp_tools_count: int
