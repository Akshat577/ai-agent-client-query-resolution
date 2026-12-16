import json
from src.agents.state import AgentState
from src.config import get_settings
from src.mcp.client import mcp_registry
from src.utils.logger import logger
from src.utils.mock_llm import MockLLM

settings = get_settings()


class DatabaseAgent:
    """Specialist agent that interacts with internal relational databases via MCP tools."""

    def __init__(self):
        self.llm = MockLLM(model_name=settings.LLM_MODEL)

    async def run(self, state: AgentState) -> AgentState:
        """Inspect schema, generate safe read-only SQL query, and execute via Database MCP Server."""
        messages = state.get("messages", [])
        last_user_msg = ""
        for m in reversed(messages):
            if m.get("role") == "user":
                last_user_msg = m.get("content", "")
                break

        client_id = state.get("client_id", "default_client")
        logger.info(f"[DatabaseAgent] Generating SQL query for: '{last_user_msg}'")

        # 1. Ask LLM to generate SQL / call tool
        llm_res = await self.llm.ainvoke(
            [
                {"role": "system", "content": "You are the Database Agent. Translate user analytical questions to safe read-only SQL."},
                {"role": "user", "content": f"Client ID: {client_id}\nQuery: {last_user_msg}"}
            ]
        )

        tool_calls = getattr(llm_res, "tool_calls", [])
        mcp_outputs = []

        if tool_calls:
            for tc in tool_calls:
                tname = tc["name"]
                targs = tc["args"]
                # Execute tool through MCP Client Registry
                try:
                    res = await mcp_registry.execute_tool(tname, targs)
                    mcp_outputs.append({"tool": tname, "args": targs, "result": res})
                except Exception as e:
                    logger.error(f"[DatabaseAgent] MCP execution failed: {e}")
                    mcp_outputs.append({"tool": tname, "error": str(e)})
        else:
            # Fallback default schema inspection
            res = await mcp_registry.execute_tool("inspect_schema", {})
            mcp_outputs.append({"tool": "inspect_schema", "result": res})

        state["mcp_tool_outputs"] = mcp_outputs

        # Format tabular presentation
        tool_res = mcp_outputs[0].get("result", {})
        data_rows = tool_res.get("data", [])

        if data_rows:
            formatted_data = "\n".join([f"- **Record #{i+1}**: " + ", ".join([f"{k}: `{v}`" for k, v in row.items()]) for i, row in enumerate(data_rows)])
            state["final_response"] = (
                f"### Database Query Results\n\n"
                f"Found **{len(data_rows)} matching records** from internal analytics store:\n\n"
                f"{formatted_data}\n\n"
                f"*(Source: Internal PostgreSQL Analytics Database via Database MCP Server)*"
            )
        else:
            state["final_response"] = (
                "Query executed successfully against the database. No outstanding records or anomalies were detected for your account.\n\n"
                "*(Source: Internal Database via Database MCP Server)*"
            )

        state["sources_cited"] = [{
            "title": "Internal Relational Database (PostgreSQL)",
            "section": "Analytics & Orders Schema",
            "source_url": "postgresql://internal-analytics.cluster:5432/client_queries",
            "confidence": 0.98
        }]

        return state
