import json
from typing import Any, Callable, Dict, List
from src.mcp.client import mcp_registry
from src.utils.logger import logger


class DynamicMCPTool:
    """A callable tool instance wrapping a discovered MCP server tool."""

    def __init__(self, name: str, description: str, input_schema: Dict[str, Any]):
        self.name = name
        self.description = description
        self.input_schema = input_schema

    async def ainvoke(self, tool_input: Any) -> str:
        """Execute the tool through the MCP client registry."""
        if isinstance(tool_input, str):
            try:
                tool_input = json.loads(tool_input)
            except Exception:
                tool_input = {"query": tool_input}

        logger.info(f"[DynamicMCPTool] ainvoke called on '{self.name}' with input: {tool_input}")
        result = await mcp_registry.execute_tool(self.name, tool_input)
        return json.dumps(result, indent=2)

    def __call__(self, *args, **kwargs):
        raise NotImplementedError("DynamicMCPTool must be called via async ainvoke.")


def convert_mcp_tools_to_langchain() -> List[DynamicMCPTool]:
    """Convert all discovered MCP tools into LangChain-compatible dynamic tools."""
    mcp_tools = mcp_registry.list_available_tools()
    adapted_tools = []
    for t in mcp_tools:
        adapter = DynamicMCPTool(
            name=t["name"],
            description=t["description"],
            input_schema=t.get("inputSchema", {})
        )
        adapted_tools.append(adapter)

    logger.info(f"[ToolAdapter] Adapted {len(adapted_tools)} MCP tools for LangGraph agents.")
    return adapted_tools
