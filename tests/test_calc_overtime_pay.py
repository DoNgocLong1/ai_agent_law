import pytest

from app.agent.tools.calc_overtime_pay import run

# 10.400.000 / (26 × 8) = 50.000 đ/giờ
SALARY = 10_400_000


def test_hourly_wage():
    assert run(monthly_salary=SALARY)["hourly_wage"] == 50_000


@pytest.mark.parametrize(
    ("kind", "amount"),
    [
        ("night_hours", 65_000),
        ("ot_weekday_hours", 75_000),
        ("ot_weekday_night_hours", 100_000),
        ("ot_weekday_night_after_day_ot_hours", 105_000),
        ("ot_weekly_rest_hours", 100_000),
        ("ot_weekly_rest_night_hours", 135_000),
        ("ot_holiday_hours", 150_000),
        ("ot_holiday_night_hours", 195_000),
    ],
)
def test_rate_per_hour(kind, amount):
    assert run(monthly_salary=SALARY, **{kind: 1})["total"] == amount


def test_sums_items_and_skips_zero():
    result = run(monthly_salary=SALARY, ot_weekday_hours=10, ot_holiday_hours=8, night_hours=0)
    assert [i["type"] for i in result["items"]] == ["ot_weekday_hours", "ot_holiday_hours"]
    assert result["total"] == 10 * 75_000 + 8 * 150_000


def test_warns_over_monthly_limit():
    notes = run(monthly_salary=SALARY, ot_weekday_hours=41)["notes"]
    assert any("40 giờ" in n for n in notes)


def test_rejects_invalid_input():
    with pytest.raises(ValueError):
        run(monthly_salary=SALARY, ot_weekday_hours=-1)
    with pytest.raises(ValueError):
        run(monthly_salary=SALARY, working_days_per_month=0)
    with pytest.raises(ValueError):
        run(monthly_salary=SALARY, foo=1)
