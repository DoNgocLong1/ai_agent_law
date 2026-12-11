"""MCP server: cho Claude Code hoặc IDE dùng các tool của dự án.

Chạy: uv run python mcp_server.py
"""
from mcp.server.mcpserver import MCPServer

from app.agent.tools import calc_severance as _calc
from app.agent.tools import search_docs as _search

mcp = MCPServer("ai-agent-law")


@mcp.tool()
def search_docs(query: str) -> list[dict]:
    """Tìm các điều luật lao động liên quan đến câu hỏi."""
    return _search.run(query)


@mcp.tool()
def calc_severance(
    total_months: int, avg_salary: float, unemployment_insurance_months: int = 0, paid_months: int = 0
) -> dict:
    """Tính trợ cấp thôi việc theo Điều 46 Bộ luật Lao động 2019."""
    return _calc.run(total_months, avg_salary, unemployment_insurance_months, paid_months)


if __name__ == "__main__":
    mcp.run()
