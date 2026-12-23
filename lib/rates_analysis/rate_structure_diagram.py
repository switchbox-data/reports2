"""Before-and-after diagram of a residential electric rate: supply, delivery and fixed charge by season.

Two steps. ``season_block_rates`` reduces a month-by-month URDB tariff pair (delivery, and
delivery plus supply) to one supply rate and one delivery rate per season and usage block.
``plot_rate_change_diagram`` draws two such tables side by side, with an outline on every
bar that changed showing where it stood before.

Written for NJ PSE&G Rate Schedule RS, whose June-September rates step up above 600 kWh a
month. A season whose two blocks carry the same rate is drawn as one bar, so a tariff with
no blocks draws too, but more than two blocks is not supported.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import TYPE_CHECKING, Any

import polars as pl

from lib.plotnine import SB_COLORS, theme_switchbox
from lib.rates_analysis.block_rates import month_block_rates
from lib.rates_analysis.rate_case_funcs import MONTH_ORDER

if TYPE_CHECKING:
    from matplotlib.axes import Axes
    from matplotlib.figure import Figure

SEASONS = ("summer", "winter")
COMPONENTS = ("supply", "delivery")

# Rates closer than this (¢/kWh) are the same rate: one bar for two blocks, no "before" outline.
_SAME_RATE_CENTS = 1e-6


def season_block_rates(
    delivery: Mapping[str, Any],
    delivery_plus_supply: Mapping[str, Any],
    winter_months: Sequence[int],
) -> pl.DataFrame:
    """Supply and delivery rate (¢/kWh) per season and usage block, averaged over the season's months.

    *delivery* and *delivery_plus_supply* are URDB tariffs for the same schedule; supply is
    their difference, month by month. *winter_months* are month numbers (1-12); every other
    month is summer. The season rate is the simple mean of its months' rates, so a rider
    that changes mid-season is spread over the season. A month with one block repeats its
    rate on block 2. The two tariffs must share one block threshold.

    Returns one row per component, season and block: ``component`` (``supply``/``delivery``),
    ``season`` (``summer``/``winter``), ``block`` (1 or 2), ``cents_per_kwh``, and
    ``threshold_kwh`` (the kWh a month where block 2 starts; null when no month has blocks).
    """
    winter = {MONTH_ORDER[m - 1] for m in winter_months}
    if not winter or len(winter) == 12:
        raise ValueError("winter_months must leave at least one summer month and one winter month")
    monthly = month_block_rates(delivery).join(
        month_block_rates(delivery_plus_supply), on="month", suffix="_total", validate="1:1"
    )
    thresholds = {
        t for col in ("threshold_kwh", "threshold_kwh_total") for t in monthly[col].drop_nulls().unique().to_list()
    }
    if len(thresholds) > 1:
        raise ValueError(f"expected one block threshold across both tariffs, got {sorted(thresholds)}")
    return (
        monthly.with_columns(
            pl.col("r2").fill_null(pl.col("r1")),
            pl.col("r2_total").fill_null(pl.col("r1_total")),
            pl.when(pl.col("month").is_in(sorted(winter)))
            .then(pl.lit("winter"))
            .otherwise(pl.lit("summer"))
            .alias("season"),
        )
        .select(
            "season",
            (pl.col("r1") * 100).alias("delivery_1"),
            (pl.col("r2") * 100).alias("delivery_2"),
            ((pl.col("r1_total") - pl.col("r1")) * 100).alias("supply_1"),
            ((pl.col("r2_total") - pl.col("r2")) * 100).alias("supply_2"),
        )
        .group_by("season")
        .mean()
        .unpivot(index="season", variable_name="key", value_name="cents_per_kwh")
        .select(
            pl.col("key").str.split("_").list.get(0).alias("component"),
            "season",
            pl.col("key").str.split("_").list.get(1).cast(pl.Int64).alias("block"),
            "cents_per_kwh",
            pl.lit(next(iter(thresholds), None), dtype=pl.Float64).alias("threshold_kwh"),
        )
        .sort("component", "season", "block")
    )


def _rate(rates: pl.DataFrame, component: str, season: str, block: int) -> float:
    return float(
        rates.filter((pl.col("component") == component) & (pl.col("season") == season) & (pl.col("block") == block))[
            "cents_per_kwh"
        ].item()
    )


def _season_has_blocks(tables: Sequence[pl.DataFrame], season: str) -> bool:
    """True when any component's two blocks differ in *season*, in any of *tables*."""
    return any(
        abs(_rate(t, component, season, 1) - _rate(t, component, season, 2)) > _SAME_RATE_CENTS
        for t in tables
        for component in COMPONENTS
    )


# --- Icons: plain shapes, so the figure needs no image files ---------------------------------


def _icon_bolt(ax: Axes, x: float, y: float, color: str) -> None:
    from matplotlib.patches import Polygon

    points = [(4, 19), (-9, -3), (-1, -3), (-5, -19), (9, 4), (1, 4)]
    ax.add_patch(Polygon([(x + px, y + py) for px, py in points], closed=True, fc=color, ec="none"))


def _icon_plug(ax: Axes, x: float, y: float, color: str) -> None:
    from matplotlib.patches import FancyBboxPatch, Rectangle

    for prong_x in (-6.5, 3.5):
        ax.add_patch(Rectangle((x + prong_x, y + 8), 3, 10, fc=color, ec="none"))
    ax.add_patch(FancyBboxPatch((x - 9, y - 8), 18, 16, boxstyle="round,pad=0,rounding_size=5", fc=color, ec="none"))
    ax.add_patch(Rectangle((x - 1.5, y - 19), 3, 11, fc=color, ec="none"))


def _icon_dollar(ax: Axes, x: float, y: float, color: str) -> None:
    ax.text(x, y, "$", ha="center", va="center", fontsize=30, fontweight="bold", color=color, family="GT Planar")


def _icon_sun(ax: Axes, x: float, y: float, color: str) -> None:
    import math

    from matplotlib.patches import Circle

    ax.add_patch(Circle((x, y), 5, fc=color, ec="none"))
    for i in range(8):
        dx, dy = math.cos(i * math.pi / 4), math.sin(i * math.pi / 4)
        ax.plot(
            [x + 7.5 * dx, x + 10.5 * dx], [y + 7.5 * dy, y + 10.5 * dy], color=color, lw=1.8, solid_capstyle="round"
        )


def _icon_snowflake(ax: Axes, x: float, y: float, color: str) -> None:
    import math

    for i in range(3):
        angle = math.pi / 2 + i * math.pi / 3
        dx, dy = math.cos(angle), math.sin(angle)
        ax.plot([x - 10 * dx, x + 10 * dx], [y - 10 * dy, y + 10 * dy], color=color, lw=1.8, solid_capstyle="round")
        for sign in (-1, 1):
            # Two short branches near the tip of each arm.
            bx, by = x + sign * 6 * dx, y + sign * 6 * dy
            for turn in (-1, 1):
                tip = angle + turn * math.pi / 4
                ax.plot(
                    [bx, bx + sign * 3.5 * math.cos(tip)],
                    [by, by + sign * 3.5 * math.sin(tip)],
                    color=color,
                    lw=1.5,
                    solid_capstyle="round",
                )


# --- The diagram ----------------------------------------------------------------------------


def plot_rate_change_diagram(
    before: pl.DataFrame,
    after: pl.DataFrame,
    *,
    fixed_charge_before: float,
    fixed_charge_after: float,
    before_title: str,
    after_title: str,
    summer_months: str,
    winter_months: str,
) -> Figure:
    """Draw a rate before and after a redesign: supply, delivery and fixed charge, by season.

    *before* and *after* are ``season_block_rates()`` tables. Supply and delivery bars share
    one ¢/kWh scale that starts at zero, so their heights compare across rows, seasons and
    the two rates. The fixed-charge bar is $/month and is not on that scale. A season whose
    blocks differ gets one bar per block. A bar in *after* that differs from *before* gets a
    dashed outline at its old height and a label with the change.

    *summer_months* and *winter_months* are the text under each season name (for example
    ``"June–September"``). Returns a matplotlib figure; show it with
    ``lib.quarto.display_figure``.
    """
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyArrowPatch, Rectangle

    theme_switchbox()  # registers the brand fonts and keeps SVG text as text

    thresholds = {t for table in (before, after) for t in table["threshold_kwh"].drop_nulls().unique().to_list()}
    n_bars = {season: 2 if _season_has_blocks((before, after), season) else 1 for season in SEASONS}
    if 2 in n_bars.values() and len(thresholds) != 1:
        raise ValueError(f"expected one block threshold shared by both rates, got {sorted(thresholds)}")
    threshold = next(iter(thresholds), None)

    # One unit is one point (and one CSS pixel at the designed size): see plotting-code.md, "Sizing".
    width, height = 756.0, 484.0
    bar_w, bar_gap, season_gap = 80.0, 6.0, 20.0
    group_w = sum(n * bar_w + (n - 1) * bar_gap for n in n_bars.values()) + season_gap
    x_after = width - 8 - group_w
    x_before = x_after - 64 - group_w
    px_per_cent = 100.0 / max(before["cents_per_kwh"].to_list() + after["cents_per_kwh"].to_list())
    fixed_bar_h = 26.0
    baseline = {"supply": 252.0, "delivery": 96.0, "fixed": 18.0}
    color = {"supply": SB_COLORS["carrot"], "delivery": SB_COLORS["sky"], "fixed": SB_COLORS["midnight"]}
    text_label, text_data, rule = "#333333", "#4D4D4D", "#BFBFBF"

    fig, ax = plt.subplots(figsize=(width / 72, height / 72))
    fig.subplots_adjust(left=0, right=1, bottom=0, top=1)
    ax.set_xlim(0, width)
    ax.set_ylim(0, height)
    ax.axis("off")

    def season_span(x_group: float, season: str) -> tuple[float, float]:
        """Left edge and width of *season*'s bars within the group starting at *x_group*."""
        summer_w = n_bars["summer"] * bar_w + (n_bars["summer"] - 1) * bar_gap
        if season == "summer":
            return x_group, summer_w
        return x_group + summer_w + season_gap, n_bars["winter"] * bar_w + (n_bars["winter"] - 1) * bar_gap

    def value_label(x: float, y: float, text: str) -> None:
        ax.text(
            x,
            y + 5,
            text,
            ha="center",
            va="bottom",
            fontsize=11,
            fontweight="bold",
            color=text_label,
            family="IBM Plex Sans",
        )

    # Row labels and icons.
    rows = [
        ("supply", "Electric\nsupply", _icon_bolt, 40.0),
        ("delivery", "Electric\ndelivery", _icon_plug, 44.0),
        ("fixed", "Fixed\ncharge", _icon_dollar, fixed_bar_h / 2 + 6),
    ]
    for key, label, icon, dy in rows:
        icon(ax, 24, baseline[key] + dy, color[key])
        ax.text(
            50,
            baseline[key] + dy,
            label,
            ha="left",
            va="center",
            fontsize=15,
            fontweight="bold",
            color=text_label,
            family="GT Planar",
            linespacing=1.15,
        )

    for x_group, table, fixed_charge, title, is_after in [
        (x_before, before, fixed_charge_before, before_title, False),
        (x_after, after, fixed_charge_after, after_title, True),
    ]:
        ax.text(
            x_group + group_w / 2,
            height - 6,
            title,
            ha="center",
            va="top",
            fontsize=13,
            fontweight="bold",
            color=text_label,
            family="GT Planar",
        )
        ax.plot([x_group, x_group + group_w], [height - 28, height - 28], color=rule, lw=0.8)

        for season in SEASONS:
            x_season, season_w = season_span(x_group, season)
            x_mid = x_season + season_w / 2

            # Season header: icon, name, months, and the block each bar bills.
            icon_season = _icon_sun if season == "summer" else _icon_snowflake
            icon_color = SB_COLORS["saffron"] if season == "summer" else SB_COLORS["sky"]
            icon_season(ax, x_mid, height - 46, icon_color)
            ax.text(
                x_mid,
                height - 68,
                season.capitalize(),
                ha="center",
                va="center",
                fontsize=13,
                color=text_label,
                family="GT Planar",
            )
            ax.text(
                x_mid,
                height - 84,
                summer_months if season == "summer" else winter_months,
                ha="center",
                va="center",
                fontsize=10,
                color=text_data,
                family="IBM Plex Sans",
            )

            for block in range(1, n_bars[season] + 1):
                x_bar = x_season + (block - 1) * (bar_w + bar_gap)
                if n_bars[season] == 2:
                    ax.text(
                        x_bar + bar_w / 2,
                        height - 108,
                        f"{'First' if block == 1 else 'Above'}\n{threshold:,.0f} kWh",
                        ha="center",
                        va="center",
                        fontsize=10,
                        color=text_data,
                        family="IBM Plex Sans",
                        linespacing=1.2,
                    )
                for component in COMPONENTS:
                    cents = _rate(table, component, season, block)
                    y0, bar_h = baseline[component], cents * px_per_cent
                    ax.add_patch(Rectangle((x_bar, y0), bar_w, bar_h, fc=color[component], ec="none"))
                    value_label(x_bar + bar_w / 2, y0 + bar_h, f"{cents:.1f}¢/kWh")
                    cents_before = _rate(before, component, season, block)
                    if is_after and abs(cents - cents_before) > _SAME_RATE_CENTS:
                        # Where this bar stood before, and by how much it moved.
                        old_h = cents_before * px_per_cent
                        ax.add_patch(
                            Rectangle((x_bar, y0), bar_w, old_h, fc="none", ec=text_data, lw=1.0, ls=(0, (3, 2)))
                        )
                        change = cents - cents_before
                        ax.text(
                            x_bar + bar_w / 2,
                            y0 + max(old_h, bar_h) + (5 if old_h > bar_h else 22),
                            f"{'+' if change > 0 else '−'}{abs(change):.1f}¢/kWh",
                            ha="center",
                            va="bottom",
                            fontsize=11,
                            fontweight="bold",
                            color=SB_COLORS["midnight_text"],
                            family="IBM Plex Sans",
                        )

            # The fixed charge is the same in every block, so one bar spans the season.
            ax.add_patch(Rectangle((x_season, baseline["fixed"]), season_w, fixed_bar_h, fc=color["fixed"], ec="none"))
            value_label(x_mid, baseline["fixed"] + fixed_bar_h, f"${fixed_charge:,.2f}/month")

        # Rule between the seasons.
        x_rule = season_span(x_group, "winter")[0] - season_gap / 2
        ax.plot([x_rule, x_rule], [baseline["fixed"], height - 36], color=rule, lw=0.8)

    # Arrows from the rate before to the rate after, one per row.
    for key, _label, _icon, dy in rows:
        ax.add_patch(
            FancyArrowPatch(
                (x_before + group_w + 12, baseline[key] + dy),
                (x_after - 12, baseline[key] + dy),
                arrowstyle="-|>",
                mutation_scale=11,
                color=SB_COLORS["gray"],
                lw=1.4,
            )
        )

    return fig
