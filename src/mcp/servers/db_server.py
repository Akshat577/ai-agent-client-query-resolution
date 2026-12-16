import re
from typing import Any, Dict, List
from src.utils.logger import logger


class DatabaseMCPServer:
    """Database MCP Server providing secure, schema-aware, read-only SQL execution."""

    def __init__(self):
        self.server_name = "internal-db-mcp"
        self.server_version = "1.0.0"

    def list_tools(self) -> List[Dict[str, Any]]:
        """Return MCP-compliant database query tools."""
        return [
            {
                "name": "inspect_schema",
                "description": "Inspect database schemas, list available relational tables, column definitions, and primary keys.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "table_name": {
                            "type": "string",
                            "description": "Optional specific table to inspect. If empty, lists all schema tables."
                        }
                    }
                }
            },
            {
                "name": "execute_safe_query",
                "description": "Execute a strictly read-only SQL query against internal analytics and client tables (mutations forbidden).",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "sql_query": {
                            "type": "string",
                            "description": "A read-only SELECT query (e.g. 'SELECT count(*) FROM orders WHERE client_id = 101')"
                        }
                    },
                    "required": ["sql_query"]
                }
            }
        ]

    async def execute_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Execute database tool with strict security validation."""
        logger.info(f"[MCP-DB] Executing tool '{tool_name}' with args: {arguments}")

        if tool_name == "inspect_schema":
            table = arguments.get("table_name")
            schema_meta = {
                "orders": {
                    "columns": ["order_id VARCHAR", "client_id VARCHAR", "status VARCHAR", "amount NUMERIC", "created_at TIMESTAMP"],
                    "description": "Client hardware and software license orders"
                },
                "tickets": {
                    "columns": ["ticket_id VARCHAR", "client_id VARCHAR", "priority VARCHAR", "subject TEXT", "status VARCHAR"],
                    "description": "Internal customer support tickets"
                },
                "service_metrics": {
                    "columns": ["metric_date DATE", "uptime_percentage NUMERIC", "avg_latency_ms INT", "incidents_count INT"],
                    "description": "Daily infrastructure availability and SLA metrics"
                }
            }
            if table and table in schema_meta:
                return {"table": table, "definition": schema_meta[table]}
            return {"available_tables": list(schema_meta.keys()), "schemas": schema_meta}

        elif tool_name == "execute_safe_query":
            query = arguments.get("sql_query", "").strip()

            # Security guardrails: reject destructive keywords
            forbidden = ["INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "TRUNCATE", "EXEC", "--", ";"]
            normalized_query = query.upper()
            for kw in forbidden:
                if re.search(r"\b" + re.escape(kw) + r"\b", normalized_query):
                    raise PermissionError(f"Security violation: Query contains disallowed keyword '{kw}'. Only SELECT allowed.")

            if not normalized_query.startswith("SELECT"):
                raise PermissionError("Security violation: Only SELECT queries are permitted.")

            # Simulated tabular results based on query intent
            if "ORDERS" in normalized_query:
                rows = [
                    {"order_id": "ORD-2026-9812", "status": "IN_TRANSIT", "amount": 14200.00, "created_at": "2026-10-25 14:10:00"},
                    {"order_id": "ORD-2026-9401", "status": "DELIVERED", "amount": 8900.00, "created_at": "2026-09-12 11:25:00"},
                    {"order_id": "ORD-2026-8812", "status": "DELIVERED", "amount": 24500.00, "created_at": "2026-08-01 09:00:00"}
                ]
            elif "TICKETS" in normalized_query:
                rows = [
                    {"ticket_id": "TCK-4019", "priority": "MEDIUM", "subject": "API webhook retries configuration", "status": "RESOLVED"},
                    {"ticket_id": "TCK-5102", "priority": "LOW", "subject": "Billing invoice copy request", "status": "RESOLVED"}
                ]
            elif "SERVICE_METRICS" in normalized_query or "UPTIME" in normalized_query:
                rows = [
                    {"metric_date": "2026-10-25", "uptime_percentage": 99.98, "avg_latency_ms": 18, "incidents_count": 0},
                    {"metric_date": "2026-10-26", "uptime_percentage": 100.0, "avg_latency_ms": 16, "incidents_count": 0},
                    {"metric_date": "2026-10-27", "uptime_percentage": 99.96, "avg_latency_ms": 19, "incidents_count": 0}
                ]
            else:
                rows = [{"result": "Query executed successfully", "rows_matched": 1}]

            return {
                "sql": query,
                "row_count": len(rows),
                "columns": list(rows[0].keys()) if rows else [],
                "data": rows
            }

        else:
            raise ValueError(f"Unknown tool '{tool_name}' on DatabaseMCPServer")
