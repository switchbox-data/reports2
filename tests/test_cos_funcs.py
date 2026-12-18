"""Unit tests for lib.rates_analysis.cos_funcs."""

from __future__ import annotations

import polars as pl
import pytest

from lib.rates_analysis.cos_funcs import (
    bat_component_delta_with_gap,
    bat_component_summary_by_heating_type,
    compute_building_seasonal_mc,
    incremental_cost_delta_with_gap,
    incremental_cost_summary_by_heating_type,
)


def _delta_frame() -> pl.DataFrame:
    """Two equally weighted buildings: one natgas, one oil."""
    return pl.DataFrame(
        {
            "bldg_id": [1, 2],
            "weight": [2.0, 2.0],
            "has_hp": [False, False],
            "heating_type_v2": ["natgas", "delivered_fuels"],
            "annual_bill_delivery_before": [100.0, 200.0],
            "annual_bill_delivery_after": [150.0, 220.0],
            "delta_annual_bill_delivery": [50.0, 20.0],
            "economic_burden_delivery_before": [80.0, 180.0],
            "economic_burden_delivery_after": [110.0, 190.0],
            "delta_economic_burden_delivery": [30.0, 10.0],
        }
    )


def test_bat_component_delta_with_gap_filters_joins_kwh_and_adds_columns(monkeypatch: pytest.MonkeyPatch) -> None:
    captured: dict[str, object] = {}

    def _fake_delta(
        state: str,
        batch: str,
        segment_before: str,
        segment_after: str,
        *,
        components: list[str] | None = None,
        utility: str | None = None,
    ) -> pl.DataFrame:
        captured["state"] = state
        captured["batch"] = batch
        captured["segment_before"] = segment_before
        captured["segment_after"] = segment_after
        captured["components"] = components
        captured["utility"] = utility
        return _delta_frame()

    def _fake_load_kwh(state: str, utility: str, batch: str, segment: str) -> pl.LazyFrame:
        captured[f"kwh_call_{segment}"] = (state, utility, batch)
        if segment == "default_precalc":
            return pl.DataFrame({"bldg_id": [1, 2], "annual_kwh_grid": [500.0, 600.0]}).lazy()
        return pl.DataFrame({"bldg_id": [1, 2], "annual_kwh_grid": [800.0, 1000.0]}).lazy()

    monkeypatch.setattr("lib.rates_analysis.rate_case_funcs.bat_component_delta", _fake_delta)
    monkeypatch.setattr("lib.rates_analysis.rate_case_funcs.load_billing_kwh_annual", _fake_load_kwh)

    result = bat_component_delta_with_gap(
        "MD",
        "bge",
        "md_test",
        "default_precalc",
        "default_calibrated",
        heating_type="natgas",
    )
    assert captured["state"] == "MD"
    assert captured["utility"] == "bge"
    assert captured["components"] == ["annual_bill_delivery", "economic_burden_delivery"]
    assert result.height == 1
    assert result["heating_type_v2"][0] == "natgas"
    assert "delta_gap" in result.columns
    assert result["delta_gap"][0] == pytest.approx(20.0)  # 50 - 30
    # bldg 1: kwh 500 -> 800
    assert result["annual_kwh_grid_before"][0] == pytest.approx(500.0)
    assert result["annual_kwh_grid_after"][0] == pytest.approx(800.0)
    assert result["delta_annual_kwh_grid"][0] == pytest.approx(300.0)


def _delta_frame_with_kwh_by_group() -> pl.DataFrame:
    """Two natgas buildings (kWh rises after HP) and one resistance-heat building (kWh falls).

    Exercises the "sign flip" case: switching *off* electric resistance heat to a heat
    pump typically *reduces* grid consumption (a much more efficient appliance replacing
    a much less efficient one), the opposite of every combustion heating type.
    """
    return pl.DataFrame(
        {
            "bldg_id": [1, 2, 3],
            "weight": [2.0, 2.0, 2.0],
            "has_hp": [False, False, False],
            "heating_type_v2": ["natgas", "natgas", "electrical_resistance"],
            "annual_bill_delivery_before": [100.0, 200.0, 300.0],
            "delta_annual_bill_delivery": [50.0, 20.0, -50.0],
            "economic_burden_delivery_before": [80.0, 180.0, 250.0],
            "delta_economic_burden_delivery": [30.0, 10.0, -50.0],
            "annual_kwh_grid_before": [500.0, 600.0, 2000.0],
            "delta_annual_kwh_grid": [300.0, 400.0, -500.0],
        }
    )


def test_bat_component_summary_by_heating_type_weighted_sum_ratio() -> None:
    tbl = bat_component_summary_by_heating_type(_delta_frame_with_kwh_by_group())

    assert tbl["heating_type"].to_list() == ["Natural gas", "Electric resistance", "All non-HP"]

    natgas = tbl.filter(pl.col("heating_type") == "Natural gas")
    assert natgas["n_weighted"][0] == pytest.approx(4.0)
    assert natgas["avg_kwh_before"][0] == pytest.approx(550.0)
    assert natgas["avg_kwh_delta"][0] == pytest.approx(350.0)
    assert natgas["revenue_avg_before"][0] == pytest.approx(150.0)
    assert natgas["revenue_avg_delta"][0] == pytest.approx(35.0)
    assert natgas["revenue_pct_change"][0] == pytest.approx(140.0 / 600.0)
    assert natgas["revenue_dollars_per_incremental_kwh"][0] == pytest.approx(140.0 / 1400.0)
    assert natgas["mc_avg_before"][0] == pytest.approx(130.0)
    assert natgas["mc_avg_delta"][0] == pytest.approx(20.0)
    assert natgas["mc_pct_change"][0] == pytest.approx(80.0 / 520.0)
    assert natgas["mc_dollars_per_incremental_kwh"][0] == pytest.approx(80.0 / 1400.0)

    resistance = tbl.filter(pl.col("heating_type") == "Electric resistance")
    # Sign flip: kWh delta is negative (grid draw falls), but $/incremental-kWh is still
    # positive because both the revenue and marginal-cost deltas are also negative --
    # dollars fall right alongside kWh for this group.
    assert resistance["avg_kwh_delta"][0] == pytest.approx(-500.0)
    assert resistance["revenue_dollars_per_incremental_kwh"][0] == pytest.approx(0.1)
    assert resistance["mc_dollars_per_incremental_kwh"][0] == pytest.approx(0.1)

    total = tbl.filter(pl.col("heating_type") == "All non-HP")
    assert total["n_weighted"][0] == pytest.approx(6.0)
    assert total["avg_kwh_delta"][0] == pytest.approx(400.0 / 6.0)
    assert total["revenue_dollars_per_incremental_kwh"][0] == pytest.approx(40.0 / 400.0)
    # Sign flip at the aggregate level: mixing the resistance-heat building's negative
    # deltas into the population total flips the aggregate $/incremental-kWh negative,
    # even though every individual group's ratio was positive -- exactly the kind of
    # aggregation pitfall the by-heating-type breakdown exists to surface.
    assert total["mc_dollars_per_incremental_kwh"][0] == pytest.approx(-20.0 / 400.0)


def test_bat_component_summary_by_heating_type_rejects_has_hp_rows() -> None:
    """The "All non-HP" total row is only accurate if has_hp buildings were already
    excluded upstream (bat_component_delta(exclude_has_hp=True)) -- this function
    can't re-derive that itself, so it must raise rather than silently mislabel the
    total when a caller passes it a frame that still has has_hp=True buildings."""
    bat_delta = _delta_frame_with_kwh_by_group().with_columns(pl.Series("has_hp", [False, True, False]))

    with pytest.raises(ValueError, match="has_hp"):
        bat_component_summary_by_heating_type(bat_delta)


# ---------------------------------------------------------------------------
# Tests for the new primary names (same logic, verifies the rename works)
# ---------------------------------------------------------------------------


def test_incremental_cost_delta_with_gap_matches_old_name(monkeypatch: pytest.MonkeyPatch) -> None:
    """The new primary name reads revenue from master bills and MC from BAT."""

    def _fake_delta(
        state: str,
        batch: str,
        segment_before: str,
        segment_after: str,
        *,
        components: list[str] | None = None,
        utility: str | None = None,
    ) -> pl.DataFrame:
        return _delta_frame()

    def _fake_load_kwh(state: str, utility: str, batch: str, segment: str) -> pl.LazyFrame:
        if segment == "default_precalc":
            return pl.DataFrame({"bldg_id": [1, 2], "annual_kwh_grid": [500.0, 600.0]}).lazy()
        return pl.DataFrame({"bldg_id": [1, 2], "annual_kwh_grid": [800.0, 1000.0]}).lazy()

    def _fake_load_master_bills(state: str, batch: str, segment: str) -> pl.LazyFrame:
        if "precalc" in segment:
            return pl.DataFrame(
                {
                    "bldg_id": [1, 2],
                    "month": ["Annual", "Annual"],
                    "sb.electric_utility": ["bge", "bge"],
                    "elec_delivery_bill": [90.0, 190.0],
                    "elec_fixed_charge": [10.0, 10.0],
                }
            ).lazy()
        return pl.DataFrame(
            {
                "bldg_id": [1, 2],
                "month": ["Annual", "Annual"],
                "sb.electric_utility": ["bge", "bge"],
                "elec_delivery_bill": [140.0, 210.0],
                "elec_fixed_charge": [10.0, 10.0],
            }
        ).lazy()

    monkeypatch.setattr("lib.rates_analysis.rate_case_funcs.bat_component_delta", _fake_delta)
    monkeypatch.setattr("lib.rates_analysis.rate_case_funcs.load_billing_kwh_annual", _fake_load_kwh)
    monkeypatch.setattr("lib.rates_analysis.rate_case_funcs.load_master_bills", _fake_load_master_bills)

    result = incremental_cost_delta_with_gap(
        "MD",
        "bge",
        "md_test",
        "default_precalc",
        "default_calibrated",
    )
    assert result.height == 2
    # delta_gap = delta_annual_bill_delivery - delta_economic_burden_delivery
    # annual_bill_delivery = elec_delivery_bill + elec_fixed_charge
    # bldg 1: (140+10) - (90+10) = 50; MC delta = 30; gap = 20
    # bldg 2: (210+10) - (190+10) = 20; MC delta = 10; gap = 10
    assert "delta_gap" in result.columns
    assert result.filter(pl.col("bldg_id") == 1)["delta_gap"][0] == pytest.approx(20.0)
    assert result.filter(pl.col("bldg_id") == 2)["delta_gap"][0] == pytest.approx(10.0)

    # New decomposed columns
    assert "elec_delivery_bill_before" in result.columns
    assert "elec_fixed_charge_before" in result.columns
    assert "overpayment_volumetric" in result.columns
    assert "overpayment_volumetric_fc" in result.columns

    # overpayment_volumetric = delta_elec_delivery_bill - delta_MC
    # bldg 1: (140 - 90) - 30 = 20; bldg 2: (210 - 190) - 10 = 10
    assert result.filter(pl.col("bldg_id") == 1)["overpayment_volumetric"][0] == pytest.approx(20.0)
    assert result.filter(pl.col("bldg_id") == 2)["overpayment_volumetric"][0] == pytest.approx(10.0)

    # overpayment_volumetric_fc == delta_gap (by construction)
    assert result.filter(pl.col("bldg_id") == 1)["overpayment_volumetric_fc"][0] == pytest.approx(20.0)
    assert result.filter(pl.col("bldg_id") == 2)["overpayment_volumetric_fc"][0] == pytest.approx(10.0)


def test_incremental_cost_summary_by_heating_type_matches_old_name() -> None:
    """The new primary name produces the same result as the deprecated alias."""
    tbl = incremental_cost_summary_by_heating_type(_delta_frame_with_kwh_by_group())
    assert tbl["heating_type"].to_list() == ["Natural gas", "Electric resistance", "All non-HP"]
    natgas = tbl.filter(pl.col("heating_type") == "Natural gas")
    assert natgas["revenue_avg_delta"][0] == pytest.approx(35.0)


def test_deprecated_aliases_emit_warning(monkeypatch: pytest.MonkeyPatch) -> None:
    """Deprecated aliases still work but emit DeprecationWarning."""

    def _fake_delta(
        state: str,
        batch: str,
        segment_before: str,
        segment_after: str,
        *,
        components: list[str] | None = None,
        utility: str | None = None,
    ) -> pl.DataFrame:
        return _delta_frame()

    def _fake_load_kwh(state: str, utility: str, batch: str, segment: str) -> pl.LazyFrame:
        if segment == "default_precalc":
            return pl.DataFrame({"bldg_id": [1, 2], "annual_kwh_grid": [500.0, 600.0]}).lazy()
        return pl.DataFrame({"bldg_id": [1, 2], "annual_kwh_grid": [800.0, 1000.0]}).lazy()

    monkeypatch.setattr("lib.rates_analysis.rate_case_funcs.bat_component_delta", _fake_delta)
    monkeypatch.setattr("lib.rates_analysis.rate_case_funcs.load_billing_kwh_annual", _fake_load_kwh)

    with pytest.warns(DeprecationWarning, match="incremental_cost_delta_with_gap"):
        bat_component_delta_with_gap("MD", "bge", "md_test", "default_precalc", "default_calibrated")

    with pytest.warns(DeprecationWarning, match="incremental_cost_summary_by_heating_type"):
        bat_component_summary_by_heating_type(_delta_frame_with_kwh_by_group())


# ---------------------------------------------------------------------------
# compute_building_seasonal_mc: legacy naive vs. zone-aware (RDP-290) inputs
# ---------------------------------------------------------------------------


def _seasonal_inputs(*, tz_aware: bool) -> tuple[pl.LazyFrame, pl.DataFrame]:
    """Two buildings' hourly kWh (naive UTC or EST-aware) and calendar-2025 EST MCs.

    MC is nonzero at a few hours that straddle month and season boundaries.
    """
    from datetime import datetime

    est = pl.datetime_range(datetime(2025, 1, 1), datetime(2025, 12, 31, 23), "1h", eager=True)
    idx = pl.Series(range(8760))
    mc = pl.DataFrame(
        {
            "timestamp": est,
            "mc_bulk_tx": idx.is_in([743, 744, 2159, 2160, 6551, 8759]).cast(pl.Float64) * 0.4,
            "mc_dist_sub_tx": (idx % 211 == 0).cast(pl.Float64) * 0.02,
        }
    )
    kwh = pl.concat(
        [
            pl.DataFrame({"bldg_id": b, "timestamp": est, "grid_cons_kwh": (idx % 24 + 1).cast(pl.Float64) * b})
            for b in (1, 2)
        ]
    )
    if tz_aware:
        mc = mc.with_columns(pl.col("timestamp").dt.replace_time_zone("EST"))
        kwh = kwh.with_columns(pl.col("timestamp").dt.replace_time_zone("EST"))
    else:
        kwh = kwh.with_columns(pl.col("timestamp") + pl.duration(hours=5))  # naive UTC
    return kwh.lazy(), mc


def test_compute_building_seasonal_mc_zone_aware_matches_legacy() -> None:
    winter = [1, 2, 3, 12]
    legacy = compute_building_seasonal_mc(*_seasonal_inputs(tz_aware=False), winter)
    aware = compute_building_seasonal_mc(*_seasonal_inputs(tz_aware=True), winter)
    key = ["bldg_id", "season"]
    assert aware.sort(key).equals(legacy.sort(key))
    assert legacy.filter(pl.col("season") == "winter")["mc_delivery"].sum() > 0


def test_compute_building_seasonal_mc_rejects_mixed_inputs() -> None:
    kwh, _ = _seasonal_inputs(tz_aware=True)
    _, mc = _seasonal_inputs(tz_aware=False)
    with pytest.raises(TypeError, match="Can't join"):
        compute_building_seasonal_mc(kwh, mc, [1, 2, 12])
