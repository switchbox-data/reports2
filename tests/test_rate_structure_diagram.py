"""Unit tests for the before-and-after rate diagram. No S3, no network.

The tariffs are synthetic and shaped like NJ PSE&G Rate Schedule RS: one period per month,
June-September in two blocks at 600 kWh, October-May at one rate. The module is written for
that shape (see its docstring); a tariff with more than two blocks is expected to fail.
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import polars as pl
import pytest
from matplotlib.colors import to_rgba
from matplotlib.patches import Rectangle

from lib.rates_analysis.rate_structure_diagram import plot_rate_change_diagram, season_block_rates

WINTER_MONTHS = [10, 11, 12, 1, 2, 3, 4, 5]
SUMMER_INDEX = {5, 6, 7, 8}  # June-September, zero-based

# $/kWh by month, January first. Winter delivery changes in May, the way a rider does.
DELIVERY_WINTER = {0: 0.10, 1: 0.10, 2: 0.10, 3: 0.10, 4: 0.12, 9: 0.12, 10: 0.12, 11: 0.12}
DELIVERY_SUMMER = (0.15, 0.16)
SUPPLY_WINTER = 0.08
SUPPLY_SUMMER = (0.12, 0.13)


def _tariff(winter_shift: float = 0.0, supply: bool = False, threshold: float = 600.0, blocks: bool = True) -> dict:
    """URDB-shaped tariff with one period per month. *winter_shift* moves every winter month's rate."""
    structure = []
    for index in range(12):
        if index in SUMMER_INDEX:
            r1, r2 = DELIVERY_SUMMER
            if supply:
                r1, r2 = r1 + SUPPLY_SUMMER[0], r2 + SUPPLY_SUMMER[1]
            if not blocks:
                r2 = r1
        else:
            r1 = r2 = DELIVERY_WINTER[index] + winter_shift + (SUPPLY_WINTER if supply else 0.0)
        structure.append([{"rate": r1, "max": threshold}, {"rate": r2}])
    schedule = [[index] * 24 for index in range(12)]
    return {"energyratestructure": structure, "energyweekdayschedule": schedule, "energyweekendschedule": schedule}


def _cents(rates: pl.DataFrame, component: str, season: str, block: int) -> float:
    return rates.filter((pl.col("component") == component) & (pl.col("season") == season) & (pl.col("block") == block))[
        "cents_per_kwh"
    ].item()


def test_season_block_rates_averages_months_and_splits_supply() -> None:
    rates = season_block_rates(_tariff(), _tariff(supply=True), WINTER_MONTHS)

    assert rates.height == 8
    assert rates["threshold_kwh"].unique().to_list() == [600.0]
    # Winter delivery: four months at 10 cents and four at 12 cents.
    assert _cents(rates, "delivery", "winter", 1) == pytest.approx(11.0)
    assert _cents(rates, "delivery", "winter", 2) == pytest.approx(_cents(rates, "delivery", "winter", 1))
    assert _cents(rates, "delivery", "summer", 1) == pytest.approx(15.0)
    assert _cents(rates, "delivery", "summer", 2) == pytest.approx(16.0)
    # Supply is the supply-plus-delivery tariff minus the delivery tariff.
    assert _cents(rates, "supply", "winter", 1) == pytest.approx(8.0)
    assert _cents(rates, "supply", "summer", 1) == pytest.approx(12.0)
    assert _cents(rates, "supply", "summer", 2) == pytest.approx(13.0)


def test_season_block_rates_rejects_two_thresholds() -> None:
    with pytest.raises(ValueError, match="one block threshold"):
        season_block_rates(_tariff(), _tariff(supply=True, threshold=700.0), WINTER_MONTHS)


def test_season_block_rates_needs_both_seasons() -> None:
    with pytest.raises(ValueError, match="winter_months"):
        season_block_rates(_tariff(), _tariff(supply=True), list(range(1, 13)))


def _draw(before: pl.DataFrame, after: pl.DataFrame) -> tuple[list[str], int]:
    """Text labels and number of filled bars in the diagram."""
    fig = plot_rate_change_diagram(
        before,
        after,
        fixed_charge_before=5.63,
        fixed_charge_after=5.63,
        before_title="Posted",
        after_title="Fair",
        summer_months="June–September",
        winter_months="October–May",
    )
    ax = fig.axes[0]
    texts = [t.get_text() for t in ax.texts]
    # Bars are filled rectangles; the "before" outline has a transparent face, and icons are narrow.
    bars = sum(
        1 for p in ax.patches if isinstance(p, Rectangle) and to_rgba(p.get_facecolor())[3] > 0 and p.get_width() > 20
    )
    plt.close(fig)
    return texts, bars


def test_diagram_marks_only_the_bar_that_changed() -> None:
    before = season_block_rates(_tariff(), _tariff(supply=True), WINTER_MONTHS)
    after = season_block_rates(_tariff(winter_shift=-0.05), _tariff(winter_shift=-0.05, supply=True), WINTER_MONTHS)

    texts, bars = _draw(before, after)

    # Per rate: two summer bars and one winter bar for supply and for delivery, and two fixed-charge bars.
    assert bars == 2 * (3 + 3 + 2)
    assert [t for t in texts if t.startswith(("−", "+"))] == ["−5.0¢/kWh"]
    assert texts.count("11.0¢/kWh") == 1  # winter delivery before
    assert texts.count("6.0¢/kWh") == 1  # winter delivery after
    assert texts.count("8.0¢/kWh") == 2  # winter supply, unchanged
    assert texts.count("First\n600 kWh") == 2


def test_diagram_draws_one_bar_per_season_without_blocks() -> None:
    before = season_block_rates(_tariff(blocks=False), _tariff(supply=True, blocks=False), WINTER_MONTHS)

    texts, bars = _draw(before, before)

    assert bars == 2 * (2 + 2 + 2)
    assert not [t for t in texts if "600 kWh" in t]
    assert not [t for t in texts if t.startswith(("−", "+"))]
