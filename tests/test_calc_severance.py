import pytest

from app.agent.tools.calc_severance import counted_years, run


@pytest.mark.parametrize(
    ("months", "years"),
    [(12, 1.0), (13, 1.5), (18, 1.5), (19, 2.0), (24, 2.0)],
)
def test_counted_years_rounds_remainder(months, years):
    assert counted_years(months) == years


def test_not_eligible_under_12_months():
    assert run(total_months=11, avg_salary=10_000_000)["eligible"] is False


def test_subtracts_unemployment_insurance():
    # 5 năm làm việc, 3 năm đóng BHTN -> tính 2 năm -> 1 tháng lương
    result = run(total_months=60, unemployment_insurance_months=36, avg_salary=10_000_000)
    assert result == {"eligible": True, "years": 2.0, "amount": 10_000_000, "reason": ""}


def test_rejects_negative():
    with pytest.raises(ValueError):
        run(total_months=-1, avg_salary=1)
