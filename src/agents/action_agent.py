from src.agents.state import AgentState
from src.config import get_settings
from src.mcp.client import mcp_registry
from src.utils.logger import logger
from src.utils.mock_llm import MockLLM

settings = get_settings()


class ActionAgent:
    """Specialist agent that invokes internal business APIs (orders, services, tickets) via MCP."""

    def __init__(self):
        self.llm = MockLLM(model_name=settings.LLM_MODEL)

    async def run(self, state: AgentState) -> AgentState:
        """Determine and invoke appropriate internal business action tool via MCP."""
        messages = state.get("messages", [])
        last_user_msg = ""
        for m in reversed(messages):
            if m.get("role") == "user":
                last_user_msg = m.get("content", "")
                break

        logger.info(f"[ActionAgent] Executing action for: '{last_user_msg}'")

        # 1. Ask LLM to determine tool call
        llm_res = await self.llm.ainvoke(
            [
                {"role": "system", "content": "You are the Action Agent. Select internal API tools (orders, tickets, health)."},
                {"role": "user", "content": last_user_msg}
            ]
        )

        tool_calls = getattr(llm_res, "tool_calls", [])
        mcp_outputs = []

        if tool_calls:
            for tc in tool_calls:
                tname = tc["name"]
                targs = tc["args"]
                try:
                    res = await mcp_registry.execute_tool(tname, targs)
                    mcp_outputs.append({"tool": tname, "args": targs, "result": res})
                except Exception as e:
                    logger.error(f"[ActionAgent] MCP action execution error: {e}")
                    mcp_outputs.append({"tool": tname, "error": str(e)})
        else:
            # Fallback tool
            res = await mcp_registry.execute_tool("check_service_health", {"service_name": "all"})
            mcp_outputs.append({"tool": "check_service_health", "result": res})

        state["mcp_tool_outputs"] = mcp_outputs

        # 2. Synthesize customer response based on tool results
        first_tool = mcp_outputs[0]
        tname = first_tool.get("tool")
        tdata = first_tool.get("result", {})

        if tname == "lookup_order_status":
            state["final_response"] = (
                f"### Order Tracking Information\n\n"
                f"- **Order Reference**: `{tdata.get('order_ref')}`\n"
                f"- **Current Status**: **{tdata.get('status')}**\n"
                f"- **Carrier**: {tdata.get('carrier')} (Tracking: `{tdata.get('tracking_number')}`)\n"
                f"- **Location**: {tdata.get('current_location')}\n"
                f"- **Estimated Delivery**: {tdata.get('estimated_delivery')}\n"
                f"- **Customs Clearance**: {'Cleared' if tdata.get('customs_cleared') else 'Pending'}\n\n"
                f"*(Source: Internal Logistics & Shipment Gateway via MCP)*"
            )
            state["sources_cited"] = [{
                "title": "Logistics Dispatch & ERP API",
                "section": "Order Tracking Service v2",
                "source_url": "https://internal.enterprise.org/api/v2/orders",
                "confidence": 0.99
            }]

        elif tname == "create_support_ticket":
            state["requires_escalation"] = True
            state["final_response"] = (
                f"### Support Ticket Created (Escalated)\n\n"
                f"- **Ticket ID**: `{tdata.get('ticket_id')}`\n"
                f"- **Subject**: {tdata.get('subject')}\n"
                f"- **Priority**: **{tdata.get('priority')}**\n"
                f"- **Assigned Team**: {tdata.get('assigned_team')}\n"
                f"- **Target Response Time**: Within {tdata.get('sla_response_hours')} hours\n\n"
                f"An engineer will contact you directly. All updates are logged in your client portal.\n\n"
                f"*(Source: Internal Customer Support Ticketing API via MCP)*"
            )
            state["sources_cited"] = [{
                "title": "Internal Support Ticketing System",
                "section": "Incident Provisioning Gateway",
                "source_url": "https://internal.enterprise.org/api/tickets",
                "confidence": 0.99
            }]

        else:
            state["final_response"] = (
                f"All internal core microservices are currently operational with nominal latencies.\n\n"
                f"*(Source: Internal Health Telemetry via MCP)*"
            )
            state["sources_cited"] = [{
                "title": "Internal Service Health Monitor",
                "section": "Telemetry Metrics",
                "source_url": "https://internal.enterprise.org/health",
                "confidence": 0.95
            }]

        return state
