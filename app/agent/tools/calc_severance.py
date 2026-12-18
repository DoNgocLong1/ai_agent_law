"""Tool: tính trợ cấp thôi việc theo Điều 46 BLLĐ 2019 và Điều 8 NĐ 145/2020.

- Mỗi năm làm việc được nửa tháng tiền lương.
- Thời gian tính = tổng thời gian làm việc thực tế - thời gian đóng BHTN - thời gian đã được trả trợ cấp.
- Tháng lẻ: <= 6 tháng tính 1/2 năm, > 6 tháng tính 1 năm.
- Lương tính = lương bình quân 6 tháng liền kề theo hợp đồng trước khi nghỉ.
"""

from anthropic.types import ToolParam

SPEC: ToolParam = {
    "name": "calc_severance",
    "description": "Tính trợ cấp thôi việc (Điều 46 Bộ luật Lao động 2019).",
    "input_schema": {
        "type": "object",
        "properties": {
            "total_months": {
                "type": "integer",
                "description": "Tổng số tháng làm việc thực tế cho người sử dụng lao động",
            },
            "unemployment_insurance_months": {
                "type": "integer",
                "description": "Số tháng đã đóng bảo hiểm thất nghiệp",
            },
            "paid_months": {
                "type": "integer",
                "description": "Số tháng đã được chi trả trợ cấp thôi việc/mất việc trước đó",
            },
            "avg_salary": {
                "type": "number",
                "description": "Lương bình quân 6 tháng liền kề (VNĐ)",
            },
        },
        "required": ["total_months", "avg_salary"],
    },
}


def counted_years(months: int) -> float:
    years, rest = divmod(months, 12)
    if rest == 0:
        return float(years)
    return years + (0.5 if rest <= 6 else 1.0)


def run(
    total_months: int,
    avg_salary: float,
    unemployment_insurance_months: int = 0,
    paid_months: int = 0,
) -> dict:
    if (
        min(total_months, unemployment_insurance_months, paid_months) < 0
        or avg_salary < 0
    ):
        raise ValueError("Số tháng và tiền lương không được âm")
    if total_months < 12:
        return {
            "eligible": False,
            "years": 0.0,
            "amount": 0.0,
            "reason": "Chưa làm việc thường xuyên đủ 12 tháng",
        }

    months = max(total_months - unemployment_insurance_months - paid_months, 0)
    years = counted_years(months)
    return {
        "eligible": True,
        "years": years,
        "amount": round(years * avg_salary / 2),
        "reason": "",
    }
