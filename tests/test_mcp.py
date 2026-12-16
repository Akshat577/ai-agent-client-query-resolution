import pytest
from src.mcp.client import mcp_registry


@pytest.mark.asyncio
async def test_mcp_discovery():
    """Verify tool discovery across all connected MCP servers."""
    tools = mcp_registry.list_available_tools()
    tool_names = [t["name"] for t in tools]
    assert "get_client_profile" in tool_names
    assert "lookup_order_status" in tool_names
    assert "check_service_health" in tool_names
    assert "create_support_ticket" in tool_names
    assert "inspect_schema" in tool_names
    assert "execute_safe_query" in tool_names


@pytest.mark.asyncio
async def test_mcp_execute_order_tool():
    """Verify order lookup tool execution via MCP registry."""
    res = await mcp_registry.execute_tool("lookup_order_status", {"order_ref": "ORD-2026-9812"})
    assert res["order_ref"] == "ORD-2026-9812"
    assert res["status"] == "IN_TRANSIT"
    assert "carrier" in res


@pytest.mark.asyncio
async def test_mcp_safe_sql_guardrails():
    """Verify safe SQL execution blocks destructive statements."""
    with pytest.raises(PermissionError):
        await mcp_registry.execute_tool("execute_safe_query", {"sql_query": "DELETE FROM orders WHERE id=1;"})

    with pytest.raises(PermissionError):
        await mcp_registry.execute_tool("execute_safe_query", {"sql_query": "DROP TABLE tickets;"})

    valid_res = await mcp_registry.execute_tool("execute_safe_query", {"sql_query": "SELECT * FROM orders LIMIT 3"})
    assert valid_res["row_count"] > 0
