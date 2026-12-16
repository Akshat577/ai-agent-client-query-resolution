import json
import re
from typing import Any, List, Optional
from pydantic import BaseModel
from src.utils.logger import logger


class MockLLMResponse:
    """Mock LLM response object compatible with LangChain BaseMessage / AIMessage."""
    def __init__(self, content: str, tool_calls: Optional[List[dict]] = None):
        self.content = content
        self.tool_calls = tool_calls or []

    def __str__(self):
        return self.content


class MockLLM:
    """Deterministic, domain-aware LLM simulator for offline testing & demos."""

    def __init__(self, model_name: str = "mock-gpt-4o"):
        self.model_name = model_name

    async def ainvoke(self, messages: Any, **kwargs) -> MockLLMResponse:
        """Process messages and generate context-aware grounded answers or tool calls."""
        # Extract last user message
        user_query = ""
        system_prompt = ""
        context = ""

        if isinstance(messages, list):
            for m in messages:
                if isinstance(m, dict):
                    role = m.get("role", m.get("type", "unknown"))
                    content = m.get("content", str(m))
                else:
                    role = getattr(m, "type", getattr(m, "role", "unknown"))
                    content = getattr(m, "content", str(m))

                if role in ("system", "SystemMessage"):
                    system_prompt += content + "\n"
                elif role in ("user", "HumanMessage"):
                    user_query = content
                elif role in ("tool", "ToolMessage", "function"):
                    context += f"\nTool output: {content}"
        else:
            user_query = str(messages)


        logger.info(f"[MockLLM] Simulating response for query: {user_query[:80]}...")

        lower_query = user_query.lower()

        # 1. Routing / Supervisor prompt
        if "supervisor" in system_prompt.lower() or "router" in system_prompt.lower():
            if any(k in lower_query for k in ["order", "status", "shipment", "delivery", "track"]):
                return MockLLMResponse(content='{"next_agent": "action_agent", "intent": "order_lookup", "reasoning": "User is inquiring about order fulfillment status."}')
            elif any(k in lower_query for k in ["database", "count", "metrics", "records", "sql", "table", "volume"]):
                return MockLLMResponse(content='{"next_agent": "database_agent", "intent": "sql_query", "reasoning": "User is requesting statistical database information."}')
            elif any(k in lower_query for k in ["ticket", "escalat", "human", "agent", "support rep", "urgent"]):
                return MockLLMResponse(content='{"next_agent": "action_agent", "intent": "create_ticket", "reasoning": "User requires escalation or ticket creation."}')
            else:
                return MockLLMResponse(content='{"next_agent": "retrieval_agent", "intent": "knowledge_retrieval", "reasoning": "User is asking a policy, SLA, or technical documentation question."}')

        # 2. Database Agent query generation
        if "database" in system_prompt.lower() or "sql" in system_prompt.lower():
            if "order" in lower_query:
                query = "SELECT order_id, status, amount, created_at FROM orders WHERE client_id = :client_id ORDER BY created_at DESC LIMIT 5;"
            elif "ticket" in lower_query:
                query = "SELECT ticket_id, priority, subject, status FROM tickets WHERE client_id = :client_id;"
            else:
                query = "SELECT table_name FROM information_schema.tables WHERE table_schema = 'public';"
            return MockLLMResponse(
                content=f"Generated safe read-only SQL: {query}",
                tool_calls=[{"name": "execute_safe_query", "args": {"sql_query": query}}]
            )

        # 3. Action Agent execution
        if "action" in system_prompt.lower():
            if "ticket" in lower_query or "escalat" in lower_query:
                return MockLLMResponse(
                    content="Escalating issue to support tier.",
                    tool_calls=[{
                        "name": "create_support_ticket",
                        "args": {
                            "subject": f"Automated Query Escalation: {user_query[:50]}",
                            "priority": "HIGH" if "urgent" in lower_query else "MEDIUM",
                            "details": user_query
                        }
                    }]
                )
            else:
                return MockLLMResponse(
                    content="Querying internal business API.",
                    tool_calls=[{
                        "name": "lookup_order_status",
                        "args": {"order_ref": "ORD-2026-9812"}
                    }]
                )

        # 4. Grounding Critic
        if "critic" in system_prompt.lower():
            return MockLLMResponse(
                content='{"grounded": true, "confidence_score": 0.94, "verification": "Answer is strictly supported by retrieved source text and internal API records."}'
            )

        # 5. Default grounded response synthesizer
        # Check context for tool outputs
        if "ORD-2026-9812" in context or "orders" in context.lower():
            ans = (
                "Based on the internal system records for Order **#ORD-2026-9812**:\n"
                "- **Status**: Dispatched (In Transit via BlueDart Express)\n"
                "- **Expected Delivery**: October 30, 2026 by 18:00 IST\n"
                "- **Current Hub**: Hyderabad Central Distribution Center\n\n"
                "*(Source: Internal Logistics API v2 - Order Management Service)*"
            )
        elif "ticket" in context.lower():
            ans = (
                "Support Ticket **#TCK-55421** has been automatically created and routed to the Tier-2 Technical Operations team.\n"
                "- **Priority**: High\n"
                "- **SLA First Response**: Within 2 business hours\n\n"
                "You will receive email notifications and updates directly on your dashboard.\n\n"
                "*(Source: Internal Customer Support Ticketing API)*"
            )
        else:
            ans = (
                "According to the **Enterprise SLA & Support Policy (Section 4.2)**:\n\n"
                "1. **Guaranteed Uptime**: 99.95% monthly uptime SLA with 10% credit penalties for threshold breaches.\n"
                "2. **P1 Critical Incidents**: Response time within 15 minutes; 24/7 on-call engineer engagement.\n"
                "3. **P2/P3 Standard Inquiries**: Initial resolution within 4 business hours.\n"
                "4. **Scheduled Maintenance**: Announced at least 72 hours in advance during weekend off-peak hours.\n\n"
                "*(Source: Enterprise Support Agreement v3.4 - Section 4: Service Level Commitments)*"
            )

        return MockLLMResponse(content=ans)
