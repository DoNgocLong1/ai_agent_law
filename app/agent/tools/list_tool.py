"""Tool: trả lời các tính năng hỗ trợ trên hệ thống"""

from anthropic.types import ToolParam

from app.agent.tools import calc_overtime_pay, calc_severance, search_docs

SPEC: ToolParam = {
    "name": "list_tool",
    "description": (
        "Trả về danh sách các tính năng đang hỗ trợ trên hệ thống"
        "Dùng khi người dùng hỏi hệ thống/trợ lý có thể làm gì, hỗ trợ những gì."
    ),
    "input_schema": {"type": "object", "properties": {}},
}

FEATURES = {
    search_docs: "Tìm kiếm điều luật lao động",
    calc_severance: "Tính trợ cấp thôi việc",
    calc_overtime_pay: "Tính tiền lương làm thêm giờ, làm việc ban đêm, làm ngày nghỉ/lễ",
}


def run() -> list[dict]:

    return [
        {"name": name, "description": tool.SPEC["description"]}
        for tool, name in FEATURES.items()
    ]
