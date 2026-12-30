"""Tool: tính tiền lương làm thêm giờ, làm việc ban đêm, làm ngày nghỉ/lễ.

Căn cứ Điều 98 BLLĐ 2019 và Điều 55, 56, 57 NĐ 145/2020 (mức tối thiểu):
- Tiền lương giờ = lương tháng / (số ngày làm việc bình thường × số giờ/ngày).
- Làm thêm giờ: ngày thường 150%, ngày nghỉ hằng tuần 200%, ngày lễ/tết/nghỉ có hưởng lương 300%.
- Làm việc ban đêm (22h-6h, Điều 106): thêm 30% → 130%.
- Làm thêm giờ ban đêm = mức làm thêm + 30% + 20% × tiền lương giờ ban ngày của ngày đó:
  ngày thường 200% (210% nếu đã làm thêm ban ngày), nghỉ hằng tuần 270%, lễ/tết 390%.
"""

from anthropic.types import ToolParam

# (tên tham số, mô tả, hệ số)
RATES: list[tuple[str, str, float]] = [
    ("night_hours", "Làm việc ban đêm trong giờ bình thường", 1.3),
    ("ot_weekday_hours", "Làm thêm giờ ngày thường", 1.5),
    ("ot_weekday_night_hours", "Làm thêm giờ ban đêm ngày thường", 2.0),
    (
        "ot_weekday_night_after_day_ot_hours",
        "Làm thêm giờ ban đêm ngày thường (đã làm thêm ban ngày)",
        2.1,
    ),
    ("ot_weekly_rest_hours", "Làm thêm giờ ngày nghỉ hằng tuần", 2.0),
    ("ot_weekly_rest_night_hours", "Làm thêm giờ ban đêm ngày nghỉ hằng tuần", 2.7),
    ("ot_holiday_hours", "Làm thêm giờ ngày lễ, tết, nghỉ có hưởng lương", 3.0),
    ("ot_holiday_night_hours", "Làm thêm giờ ban đêm ngày lễ, tết, nghỉ có hưởng lương", 3.9),
]

MONTHLY_OT_LIMIT = 40  # Điều 107 BLLĐ 2019

SPEC: ToolParam = {
    "name": "calc_overtime_pay",
    "description": (
        "Tính tiền lương làm thêm giờ, làm việc ban đêm (22h-6h), làm ngày nghỉ hằng tuần "
        "và ngày lễ/tết theo Điều 98 BLLĐ 2019 và Điều 55-57 NĐ 145/2020. "
        "Kết quả là mức tối thiểu theo luật."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "monthly_salary": {
                "type": "number",
                "description": "Tiền lương thực trả 1 tháng theo hợp đồng (VNĐ)",
            },
            "working_days_per_month": {
                "type": "number",
                "description": "Số ngày làm việc bình thường trong tháng (mặc định 26)",
            },
            "hours_per_day": {
                "type": "number",
                "description": "Số giờ làm việc bình thường mỗi ngày (mặc định 8)",
            },
            **{
                name: {"type": "number", "description": f"Số giờ: {label} ({rate:.0%})"}
                for name, label, rate in RATES
            },
        },
        "required": ["monthly_salary"],
    },
}


def run(
    monthly_salary: float,
    working_days_per_month: float = 26,
    hours_per_day: float = 8,
    **hours: float,
) -> dict:
    unknown = set(hours) - {name for name, _, _ in RATES}
    if unknown:
        raise ValueError(f"Tham số không hợp lệ: {', '.join(sorted(unknown))}")
    if monthly_salary < 0 or any(h < 0 for h in hours.values()):
        raise ValueError("Tiền lương và số giờ không được âm")
    if working_days_per_month <= 0 or hours_per_day <= 0:
        raise ValueError("Số ngày và số giờ làm việc bình thường phải lớn hơn 0")

    hourly_wage = monthly_salary / (working_days_per_month * hours_per_day)
    items = [
        {
            "type": name,
            "label": label,
            "hours": hours[name],
            "rate": rate,
            "amount": round(hours[name] * hourly_wage * rate),
        }
        for name, label, rate in RATES
        if hours.get(name)
    ]

    notes = ["Đây là mức tối thiểu; hợp đồng/thỏa ước có thể quy định cao hơn."]
    ot_hours = sum(i["hours"] for i in items if i["type"] != "night_hours")
    if ot_hours > MONTHLY_OT_LIMIT:
        notes.append(
            f"Tổng {ot_hours:g} giờ làm thêm vượt giới hạn {MONTHLY_OT_LIMIT} giờ/tháng (Điều 107 BLLĐ 2019)."
        )
    if hours.get("ot_holiday_hours") or hours.get("ot_holiday_night_hours"):
        notes.append(
            "Người hưởng lương ngày còn được trả thêm tiền lương của ngày lễ, tết (Điều 98.1.c)."
        )

    return {
        "hourly_wage": round(hourly_wage),
        "items": items,
        "total": sum(i["amount"] for i in items),
        "notes": notes,
    }
