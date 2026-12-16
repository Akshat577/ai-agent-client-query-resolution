from typing import Any, Dict, List, Optional
from src.mcp.servers.internal_api_server import InternalAPIMCPServer
from src.mcp.servers.db_server import DatabaseMCPServer
from src.utils.logger import logger


class MCPClientRegistry:
    """Discovers, aggregates, and coordinates multiple MCP servers and tools."""

    def __init__(self):
        self._servers = {
            "internal_api": InternalAPIMCPServer(),
            "database": DatabaseMCPServer()
        }
        self._tool_to_server_map: Dict[str, Any] = {}
        self._cached_tool_definitions: List[Dict[str, Any]] = []
        self._discover_all_tools()

    def _discover_all_tools(self) -> None:
        """Query all registered MCP servers for available tools."""
        self._cached_tool_definitions = []
        self._tool_to_server_map = {}

        for server_name, server in self._servers.items():
            try:
                tools = server.list_tools()
                for tool in tools:
                    tname = tool["name"]
                    self._tool_to_server_map[tname] = server
                    self._cached_tool_definitions.append(tool)
                logger.info(f"[MCP-Registry] Discovered {len(tools)} tools from '{server_name}' server.")
            except Exception as e:
                logger.error(f"[MCP-Registry] Failed to discover tools from {server_name}: {e}")

    def list_available_tools(self) -> List[Dict[str, Any]]:
        """Return all discovered tool specifications across all MCP servers."""
        return self._cached_tool_definitions

    async def execute_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Route tool invocation to the originating MCP server."""
        server = self._tool_to_server_map.get(tool_name)
        if not server:
            raise KeyError(f"Tool '{tool_name}' is not registered on any connected MCP server.")

        logger.info(f"[MCP-Registry] Routing tool call '{tool_name}' to server '{server.server_name}'")
        return await server.execute_tool(tool_name, arguments)


# Global MCP Client Registry instance
mcp_registry = MCPClientRegistry()
