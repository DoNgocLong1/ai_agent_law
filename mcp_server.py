"""MCP server: cho Claude Code hoặc IDE dùng các tool của dự án.

Chạy: uv run python mcp_server.py
"""
from mcp.server.mcpserver import MCPServer

from app.agent.tools import calc_overtime_pay as _overtime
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


@mcp.tool()
def calc_overtime_pay(
    monthly_salary: float,
    working_days_per_month: float = 26,
    hours_per_day: float = 8,
    night_hours: float = 0,
    ot_weekday_hours: float = 0,
    ot_weekday_night_hours: float = 0,
    ot_weekday_night_after_day_ot_hours: float = 0,
    ot_weekly_rest_hours: float = 0,
    ot_weekly_rest_night_hours: float = 0,
    ot_holiday_hours: float = 0,
    ot_holiday_night_hours: float = 0,
) -> dict:
    """Tính tiền lương làm thêm giờ, làm đêm, làm ngày nghỉ/lễ theo Điều 98 BLLĐ 2019 và NĐ 145/2020."""
    return _overtime.run(**locals())


if __name__ == "__main__":
    mcp.run()
