"""Cost-of-service helpers for incremental revenue vs. marginal-cost analysis.

These compare each building's delivery revenue and delivery marginal-cost
allocation between two ``{scenario}_{stage}`` segments (typically
pre-retrofit ``*_precalc`` vs. post-retrofit ``*_calibrated``).  The
resulting ``delta_gap`` — incremental revenue minus incremental marginal
cost — says whether a heat pump conversion is a net contributor or a net
cost to the delivery system under the rate design in those segments.

Revenue is read from **master bills** (``load_master_bills``), where
``elec_delivery_bill`` (volumetric delivery) and ``elec_fixed_charge``
(customer charge) are separate columns.  Marginal cost is read from
**master BAT** (``bat_component_delta``), which stores CAIRO's
``economic_burden_delivery`` — purely load x MC, independent of tariff
calibration.  This decomposition lets callers choose whether to include the
fixed charge in the overpayment measure by selecting
``overpayment_volumetric`` or ``overpayment_volumetric_fc``.

They also join in each building's incremental grid electricity consumption
(``rate_case_funcs.load_billing_kwh_annual()``) so revenue/marginal-cost
changes can be related to the kWh actually driving them — important because
not every heating type gains load: electric-resistance homes typically see
*less* grid consumption after switching to a heat pump (a much more
efficient electric appliance replacing a much less efficient one), while
combustion-heated homes see more (new electric load replacing gas/oil/
propane).

Every function is parameterized by ``state``, ``utility``, ``batch``, and
segment names (never hardcoded to one utility) so the same code works
across reports.

Primary API
-----------
- ``incremental_cost_delta_with_gap`` — per-building incremental delivery
  revenue (decomposed), marginal cost, and the gap between them.
- ``incremental_cost_summary_by_heating_type`` — weighted summary of the
  above by baseline heating type.

Deprecated aliases (backward-compatible, emit ``DeprecationWarning``):
- ``bat_component_delta_with_gap``
- ``bat_component_summary_by_heating_type``
"""

from __future__ import annotations

import warnings
from typing import TYPE_CHECKING, cast

import polars as pl

if TYPE_CHECKING:
    import polars as pl


def incremental_cost_delta_with_gap(
    state: str,
    utility: str,
    batch: str,
    segment_before: str,
    segment_after: str,
    *,
    heating_type: str | None = None,
    marginal_cost_col: str = "economic_burden_delivery",
    kwh_col: str = "annual_kwh_grid",
) -> pl.DataFrame:
    """Per-building delta of delivery revenue, marginal cost, and grid kWh, plus the revenue/MC gap.

    Revenue comes from **master bills** (``elec_delivery_bill`` and
    ``elec_fixed_charge`` as separate columns), so the fixed-charge
    contribution to overpayment is always visible.  The composite
    ``annual_bill_delivery`` column (= ``elec_delivery_bill +
    elec_fixed_charge``) is included for backward compatibility and for
    ``incremental_cost_summary_by_heating_type()``, which uses it by
    default.

    Marginal cost comes from **master BAT** via
    ``bat_component_delta(components=[marginal_cost_col])``.

    Grid kWh come from ``load_billing_kwh_annual()``.

    Two named overpayment columns are always present:

    - ``overpayment_volumetric`` — excludes the fixed charge:
      ``delta_elec_delivery_bill - delta_{marginal_cost_col}``
    - ``overpayment_volumetric_fc`` — includes the fixed charge:
      ``delta_annual_bill_delivery - delta_{marginal_cost_col}``
      (identical to ``delta_gap``)

    When *heating_type* is set, filters to that ``heating_type_v2`` code
    (e.g. ``"natgas"``). Baseline heat-pump buildings are already dropped
    by ``bat_component_delta`` (``exclude_has_hp=True``). Pass
    ``heating_type=None`` (the default) to keep all non-HP heating types in
    one frame and facet/group downstream instead of re-fetching per type.
    """
    import polars as pl

    from lib.rates_analysis.rate_case_funcs import (
        bat_component_delta,
        load_billing_kwh_annual,
        load_master_bills,
    )

    # --- MC from master BAT (metadata comes along for the ride) ---------------
    mc_delta = bat_component_delta(
        state,
        batch,
        segment_before,
        segment_after,
        components=[marginal_cost_col],
        utility=utility,
    )

    # --- Revenue from master bills (decomposed) -------------------------------
    _bill_cols = ["bldg_id", "elec_delivery_bill", "elec_fixed_charge"]

    bills_before = cast(
        "pl.DataFrame",
        load_master_bills(state, batch, segment_before)
        .filter((pl.col("month") == "Annual") & (pl.col("sb.electric_utility") == utility))
        .select(_bill_cols)
        .collect(),
    )
    bills_after = cast(
        "pl.DataFrame",
        load_master_bills(state, batch, segment_after)
        .filter((pl.col("month") == "Annual") & (pl.col("sb.electric_utility") == utility))
        .select(_bill_cols)
        .collect(),
    )

    revenue = (
        bills_before.rename(
            {
                "elec_delivery_bill": "elec_delivery_bill_before",
                "elec_fixed_charge": "elec_fixed_charge_before",
            }
        )
        .join(
            bills_after.rename(
                {
                    "elec_delivery_bill": "elec_delivery_bill_after",
                    "elec_fixed_charge": "elec_fixed_charge_after",
                }
            ),
            on="bldg_id",
            how="inner",
            validate="1:1",
        )
        .with_columns(
            (pl.col("elec_delivery_bill_after") - pl.col("elec_delivery_bill_before")).alias(
                "delta_elec_delivery_bill"
            ),
            (pl.col("elec_fixed_charge_after") - pl.col("elec_fixed_charge_before")).alias("delta_elec_fixed_charge"),
            (pl.col("elec_delivery_bill_before") + pl.col("elec_fixed_charge_before")).alias(
                "annual_bill_delivery_before"
            ),
            (pl.col("elec_delivery_bill_after") + pl.col("elec_fixed_charge_after")).alias(
                "annual_bill_delivery_after"
            ),
        )
        .with_columns(
            (pl.col("annual_bill_delivery_after") - pl.col("annual_bill_delivery_before")).alias(
                "delta_annual_bill_delivery"
            ),
        )
    )

    # --- Join MC + revenue on bldg_id -----------------------------------------
    mc_col_delta = f"delta_{marginal_cost_col}"
    delta = mc_delta.join(revenue, on="bldg_id", how="inner", validate="1:1").with_columns(
        (pl.col("delta_annual_bill_delivery") - pl.col(mc_col_delta)).alias("delta_gap"),
        (pl.col("delta_elec_delivery_bill") - pl.col(mc_col_delta)).alias("overpayment_volumetric"),
        (pl.col("delta_annual_bill_delivery") - pl.col(mc_col_delta)).alias("overpayment_volumetric_fc"),
    )

    # --- kWh from billing export ----------------------------------------------
    kwh_before = cast(
        "pl.DataFrame",
        load_billing_kwh_annual(state, utility, batch, segment_before)
        .select("bldg_id", pl.col(kwh_col).alias(f"{kwh_col}_before"))
        .collect(),
    )
    kwh_after = cast(
        "pl.DataFrame",
        load_billing_kwh_annual(state, utility, batch, segment_after)
        .select("bldg_id", pl.col(kwh_col).alias(f"{kwh_col}_after"))
        .collect(),
    )
    delta = (
        delta.join(kwh_before, on="bldg_id", how="inner", validate="1:1")
        .join(kwh_after, on="bldg_id", how="inner", validate="1:1")
        .with_columns(
            (pl.col(f"{kwh_col}_after") - pl.col(f"{kwh_col}_before")).alias(f"delta_{kwh_col}"),
        )
    )

    if heating_type is not None:
        delta = delta.filter(pl.col("heating_type_v2") == heating_type)
    return delta


def incremental_cost_summary_by_heating_type(
    cost_delta: pl.DataFrame,
    *,
    revenue_col: str = "annual_bill_delivery",
    marginal_cost_col: str = "economic_burden_delivery",
    kwh_col: str = "annual_kwh_grid",
    group_col: str = "heating_type_v2",
    weight_col: str = "weight",
) -> pl.DataFrame:
    """Weighted revenue/marginal-cost/kWh summary by baseline heating type.

    Takes an ``incremental_cost_delta_with_gap()`` result (all heating types
    in one frame) and summarizes it one row per *group_col* value, plus a
    trailing "All non-HP" total row.

    Precondition: *cost_delta* must already have baseline heat-pump buildings
    excluded (e.g. via ``bat_component_delta(exclude_has_hp=True)``, the
    default that ``incremental_cost_delta_with_gap()`` goes through) — this
    function trusts that exclusion for the "All non-HP" label rather than
    re-deriving it, and raises ``ValueError`` if any ``has_hp`` row slips
    through.

    Percent change and `$`-per-incremental-kWh are both **weighted-sum
    ratios** (``sum(weight * x) / sum(weight * y)``), not averages of each
    building's own ratio. A per-building ratio blows up for any building
    whose denominator (e.g. ``delta_{kwh_col}``) is near zero, which is
    common near the population's own mean; the weighted-sum ratio is the
    correct way to ask "in aggregate, how many incremental dollars per
    incremental kWh" for a group.

    Returns columns: ``heating_type`` (ordered by
    ``rate_case_funcs.HEATING_ORDER`` when *group_col* is the default
    heating-type column, with the label-mapped ``rate_case_funcs.HEATING_TYPE_LABELS``
    names), ``n_weighted``, ``avg_kwh_before``, ``avg_kwh_delta``, and for
    both revenue and marginal cost: ``{prefix}_avg_before``,
    ``{prefix}_avg_delta``, ``{prefix}_pct_change``,
    ``{prefix}_dollars_per_incremental_kwh`` (``prefix`` is ``revenue`` or
    ``mc``).
    """
    import polars as pl

    from lib.rates_analysis.rate_case_funcs import HEATING_ORDER, HEATING_TYPE_LABELS

    if cost_delta["has_hp"].any():
        n_hp = cost_delta["has_hp"].sum()
        raise ValueError(
            f"incremental_cost_summary_by_heating_type() assumes has_hp buildings were already "
            f"excluded upstream (see bat_component_delta(exclude_has_hp=True)); got {n_hp} rows "
            f"with has_hp=True."
        )

    revenue_before_col = f"{revenue_col}_before"
    revenue_delta_col = f"delta_{revenue_col}"
    mc_before_col = f"{marginal_cost_col}_before"
    mc_delta_col = f"delta_{marginal_cost_col}"
    kwh_before_col = f"{kwh_col}_before"
    kwh_delta_col = f"delta_{kwh_col}"

    weight = pl.col(weight_col)
    agg_exprs = [
        weight.sum().alias("n_weighted"),
        (weight * pl.col(kwh_before_col)).sum().alias("wsum_kwh_before"),
        (weight * pl.col(kwh_delta_col)).sum().alias("wsum_kwh_delta"),
        (weight * pl.col(revenue_before_col)).sum().alias("wsum_revenue_before"),
        (weight * pl.col(revenue_delta_col)).sum().alias("wsum_revenue_delta"),
        (weight * pl.col(mc_before_col)).sum().alias("wsum_mc_before"),
        (weight * pl.col(mc_delta_col)).sum().alias("wsum_mc_delta"),
    ]

    by_group = cost_delta.group_by(group_col).agg(*agg_exprs).rename({group_col: "heating_type"})
    total_row = cost_delta.select(*agg_exprs).with_columns(pl.lit("All non-HP").alias("heating_type"))
    combined = pl.concat([by_group, total_row.select(by_group.columns)], how="vertical")

    combined = combined.with_columns(
        (pl.col("wsum_kwh_before") / pl.col("n_weighted")).alias("avg_kwh_before"),
        (pl.col("wsum_kwh_delta") / pl.col("n_weighted")).alias("avg_kwh_delta"),
        (pl.col("wsum_revenue_before") / pl.col("n_weighted")).alias("revenue_avg_before"),
        (pl.col("wsum_revenue_delta") / pl.col("n_weighted")).alias("revenue_avg_delta"),
        (pl.col("wsum_revenue_delta") / pl.col("wsum_revenue_before")).alias("revenue_pct_change"),
        (pl.col("wsum_revenue_delta") / pl.col("wsum_kwh_delta")).alias("revenue_dollars_per_incremental_kwh"),
        (pl.col("wsum_mc_before") / pl.col("n_weighted")).alias("mc_avg_before"),
        (pl.col("wsum_mc_delta") / pl.col("n_weighted")).alias("mc_avg_delta"),
        (pl.col("wsum_mc_delta") / pl.col("wsum_mc_before")).alias("mc_pct_change"),
        (pl.col("wsum_mc_delta") / pl.col("wsum_kwh_delta")).alias("mc_dollars_per_incremental_kwh"),
    ).select(
        "heating_type",
        "n_weighted",
        "avg_kwh_before",
        "avg_kwh_delta",
        "revenue_avg_before",
        "revenue_avg_delta",
        "revenue_pct_change",
        "revenue_dollars_per_incremental_kwh",
        "mc_avg_before",
        "mc_avg_delta",
        "mc_pct_change",
        "mc_dollars_per_incremental_kwh",
    )

    if group_col == "heating_type_v2":
        combined = combined.with_columns(
            pl.col("heating_type").replace_strict(HEATING_TYPE_LABELS, default=pl.col("heating_type"))
        )
        row_order = [*(h for h in HEATING_ORDER if h in combined["heating_type"].to_list()), "All non-HP"]
    else:
        non_total = combined.filter(pl.col("heating_type") != "All non-HP")
        row_order = [*non_total["heating_type"].to_list(), "All non-HP"]

    return combined.with_columns(pl.col("heating_type").cast(pl.Enum(row_order))).sort("heating_type")


# ---------------------------------------------------------------------------
# Deprecated aliases (backward-compatible)
# ---------------------------------------------------------------------------


def bat_component_delta_with_gap(
    state: str,
    utility: str,
    batch: str,
    segment_before: str,
    segment_after: str,
    *,
    heating_type: str | None = None,
    revenue_col: str = "annual_bill_delivery",
    marginal_cost_col: str = "economic_burden_delivery",
    kwh_col: str = "annual_kwh_grid",
) -> pl.DataFrame:
    """Deprecated: use ``incremental_cost_delta_with_gap`` instead.

    Frozen to the old BAT-only code path so that callers (e.g. MD notebooks)
    using this alias are unaffected by the master-bills decomposition added
    to ``incremental_cost_delta_with_gap``.
    """
    warnings.warn(
        "bat_component_delta_with_gap is deprecated; use incremental_cost_delta_with_gap instead.",
        DeprecationWarning,
        stacklevel=2,
    )
    import polars as pl

    from lib.rates_analysis.rate_case_funcs import bat_component_delta, load_billing_kwh_annual

    delta = bat_component_delta(
        state,
        batch,
        segment_before,
        segment_after,
        components=[revenue_col, marginal_cost_col],
        utility=utility,
    ).with_columns(
        (pl.col(f"delta_{revenue_col}") - pl.col(f"delta_{marginal_cost_col}")).alias("delta_gap"),
    )

    kwh_before = cast(
        "pl.DataFrame",
        load_billing_kwh_annual(state, utility, batch, segment_before)
        .select("bldg_id", pl.col(kwh_col).alias(f"{kwh_col}_before"))
        .collect(),
    )
    kwh_after = cast(
        "pl.DataFrame",
        load_billing_kwh_annual(state, utility, batch, segment_after)
        .select("bldg_id", pl.col(kwh_col).alias(f"{kwh_col}_after"))
        .collect(),
    )
    delta = (
        delta.join(kwh_before, on="bldg_id", how="inner", validate="1:1")
        .join(kwh_after, on="bldg_id", how="inner", validate="1:1")
        .with_columns(
            (pl.col(f"{kwh_col}_after") - pl.col(f"{kwh_col}_before")).alias(f"delta_{kwh_col}"),
        )
    )

    if heating_type is not None:
        delta = delta.filter(pl.col("heating_type_v2") == heating_type)
    return delta


def bat_component_summary_by_heating_type(
    bat_delta: pl.DataFrame,
    *,
    revenue_col: str = "annual_bill_delivery",
    marginal_cost_col: str = "economic_burden_delivery",
    kwh_col: str = "annual_kwh_grid",
    group_col: str = "heating_type_v2",
    weight_col: str = "weight",
) -> pl.DataFrame:
    """Deprecated: use ``incremental_cost_summary_by_heating_type`` instead."""
    warnings.warn(
        "bat_component_summary_by_heating_type is deprecated; use incremental_cost_summary_by_heating_type instead.",
        DeprecationWarning,
        stacklevel=2,
    )
    return incremental_cost_summary_by_heating_type(
        bat_delta,
        revenue_col=revenue_col,
        marginal_cost_col=marginal_cost_col,
        kwh_col=kwh_col,
        group_col=group_col,
        weight_col=weight_col,
    )


def compute_building_seasonal_mc(
    kwh_8760: pl.LazyFrame,
    mc_8760: pl.DataFrame,
    winter_months: list[int],
    *,
    utc_offset_hours: int | None = None,
) -> pl.DataFrame:
    """Per-building seasonal + annual delivery MC from hourly load * hourly MC.

    Naive (legacy) inputs: *kwh_8760* is shifted by *utc_offset_hours*
    (``None`` means ``-5``, CAIRO's naive UTC to EST). Zone-aware inputs
    (RDP-290 batches with ``marginal_costs_v2``): *kwh_8760* is converted to
    *mc_8760*'s zone, and seasons are its months. See
    :func:`lib.rates_analysis.rate_case_funcs._align_load_to_mc`.

    Pre-filters to hours with non-zero MC (peak hours) before joining, since
    off-peak hours contribute zero to the sum. Returns a DataFrame with one row
    per building per season (``"winter"``, ``"summer"``, ``"annual"``).

    Columns: ``bldg_id``, ``season``, ``mc_delivery``.
    """
    mc_nonzero = mc_8760.filter((pl.col("mc_bulk_tx") > 0) | (pl.col("mc_dist_sub_tx") > 0)).select(
        "timestamp", "mc_bulk_tx", "mc_dist_sub_tx"
    )

    peak_timestamps = mc_nonzero["timestamp"]
    n_peak = len(peak_timestamps)

    from lib.rates_analysis.rate_case_funcs import _align_load_to_mc

    kwh_local = _align_load_to_mc(kwh_8760, mc_8760, utc_offset_hours)
    kwh_peak = cast(
        "pl.DataFrame",
        kwh_local.join(mc_nonzero.lazy().select("timestamp"), on="timestamp").collect(),
    )

    joined = kwh_peak.join(mc_nonzero, on="timestamp")

    mc_by_bldg = joined.with_columns(
        ((pl.col("grid_cons_kwh") * (pl.col("mc_bulk_tx") + pl.col("mc_dist_sub_tx"))).alias("mc_delivery")),
        pl.when(pl.col("timestamp").dt.month().is_in(pl.lit(pl.Series(winter_months))))
        .then(pl.lit("winter"))
        .otherwise(pl.lit("summer"))
        .alias("season"),
    )

    seasonal = mc_by_bldg.group_by("bldg_id", "season").agg(pl.col("mc_delivery").sum())
    annual = (
        mc_by_bldg.group_by("bldg_id")
        .agg(pl.col("mc_delivery").sum())
        .with_columns(pl.lit("annual").alias("season"))
        .select("bldg_id", "season", "mc_delivery")
    )

    result = pl.concat([seasonal, annual])

    # Ensure all buildings have rows for both winter and summer (zero if no MC
    # hours in that season, e.g. winter for a summer-peaking utility).
    all_bldgs = result.select("bldg_id").unique()
    all_seasons = pl.DataFrame({"season": ["winter", "summer", "annual"]})
    full_grid = all_bldgs.join(all_seasons, how="cross")
    result = full_grid.join(result, on=["bldg_id", "season"], how="left").with_columns(
        pl.col("mc_delivery").fill_null(0.0)
    )

    print(f"  Peak hours: {n_peak} of 8760 ({n_peak / 8760 * 100:.1f}%)")
    print(f"  Joined rows: {joined.height:,} (buildings * peak hours)")
    seasons_with_mc = seasonal["season"].unique().to_list()
    print(f"  Seasons with non-zero MC: {sorted(seasons_with_mc) if seasons_with_mc else 'none'}")
    return result
