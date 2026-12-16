import asyncio
import json
from src.agents.graph import query_agent_graph
from src.agents.state import AgentState
from src.db.session import init_db
from src.mcp.client import mcp_registry


async def run_demo():
    print("=" * 80)
    print("  AI Agent for Automated Client Query Resolution - Live Terminal Demo")
    print("=" * 80)

    # Initialize DB & pre-flight
    await init_db()
    tools = mcp_registry.list_available_tools()
    print(f"\n[+] Connected to MCP Servers. Discovered {len(tools)} tools:")
    for t in tools:
        print(f"    - {t['name']}: {t['description'][:65]}...")

    queries = [
        ("What is your guaranteed monthly uptime SLA, and what credits apply for breaches?", "Knowledge RAG Query"),
        ("Can you check the current shipment tracking status for Order #ORD-2026-9812?", "Action Tool Lookup via MCP"),
        ("Query our internal database for the latest orders placed by client CLI-8841", "Database SQL Agent via MCP"),
        ("Our production API gateway has been failing for 30 minutes! Please escalate immediately!", "Urgent Escalation & Ticket Creation")
    ]

    for i, (q, desc) in enumerate(queries, 1):
        print(f"\n{'='*30} [Demo {i}: {desc}] {'='*30}")
        print(f"\n[User Query]: {q}")

        initial_state: AgentState = {
            "messages": [{"role": "user", "content": q}],
            "client_id": "CLI-8841",
            "conversation_id": f"demo-session-{i}",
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

        final_state = await query_agent_graph.ainvoke(initial_state)

        print(f"\n[Supervisor Route]: {final_state.get('next_agent')} (Intent: {final_state.get('detected_intent')})")
        if final_state.get("mcp_tool_outputs"):
            print(f"[MCP Tools Invoked]: {[t['tool'] for t in final_state['mcp_tool_outputs']]}")
        print(f"[Grounding Verification]: Grounded={final_state.get('grounded')}, Confidence={final_state.get('confidence_score')}")
        print("\n[AI Agent Response]:")
        print(final_state.get("final_response"))
        if final_state.get("sources_cited"):
            print("\n[Sources Cited]:")
            for s in final_state["sources_cited"]:
                print(f"  * {s['title']} - {s.get('section', '')} (URL: {s.get('source_url', '')})")

    print("\n" + "=" * 80)
    print("  Demo Complete! All 4 query pathways successfully orchestrated.")
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(run_demo())
