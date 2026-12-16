import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health_check(client: AsyncClient):
    """Test /health returns healthy status and active MCP tools count."""
    response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["mcp_tools_available"] >= 4


@pytest.mark.asyncio
async def test_mcp_tools_endpoint(client: AsyncClient):
    """Test /api/v1/mcp/tools lists discovered MCP tools."""
    response = await client.get("/api/v1/mcp/tools")
    assert response.status_code == 200
    tools = response.json()
    assert len(tools) >= 4
    tool_names = [t["name"] for t in tools]
    assert "lookup_order_status" in tool_names
    assert "inspect_schema" in tool_names
    assert "execute_safe_query" in tool_names
    assert "create_support_ticket" in tool_names


@pytest.mark.asyncio
async def test_chat_knowledge_query(client: AsyncClient):
    """Test /api/v1/chat endpoint for knowledge-based query with source grounding."""
    payload = {
        "message": "What is the monthly SLA uptime commitment and breach credits?",
        "client_id": "test_client_001"
    }
    response = await client.post("/api/v1/chat", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["grounded"] is True
    assert data["confidence_score"] > 0.70
    assert len(data["sources_cited"]) > 0
    assert "SLA" in data["sources_cited"][0]["title"]
    assert "99.95%" in data["response"] or "uptime" in data["response"].lower()


@pytest.mark.asyncio
async def test_chat_action_order_lookup(client: AsyncClient):
    """Test /api/v1/chat endpoint for order status lookup via MCP tools."""
    payload = {
        "message": "Can you check the current delivery status for order ORD-2026-9812?",
        "client_id": "test_client_002"
    }
    response = await client.post("/api/v1/chat", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "ORD-2026-9812" in data["response"]
    assert any(t["tool"] == "lookup_order_status" for t in data["tools_executed"])


@pytest.mark.asyncio
async def test_metrics_endpoint(client: AsyncClient):
    """Test /api/v1/metrics returns resolution analytics and effort reduction."""
    response = await client.get("/api/v1/metrics")
    assert response.status_code == 200
    data = response.json()
    assert "manual_effort_reduction_pct" in data
    assert data["manual_effort_reduction_pct"] >= 0.0
