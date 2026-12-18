"""Excel workbook for the winter-peaking sensitivity (``winter_peak_sensitivity.qmd``).

Every distribution figure the surrebuttal's winter-peaking section cites is a
formula on the ``results`` sheet, computed from the hourly inputs on ``hourly``
and the constants on ``inputs``.

Sheets
------
README
    What the file is and what each column means.
inputs
    The cost multiplier and the direct testimony's figures the results build on.
hourly
    One row per hour: the average home's load before and after the heat pump,
    the Company's hourly marginal distribution cost and Connecticut system load
    (inputs), and the marginal costs moved to winter (formulas).
results
    One column per case, one row per figure.
"""

from __future__ import annotations

from dataclasses import dataclass

import polars as pl
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

FILE_NAME = "Exhibit_JPV-5_winter_peaking_sensitivity.xlsx"

HEADER_FONT = Font(bold=True)
TITLE_FONT = Font(bold=True, size=14)
INPUT_FILL = PatternFill("solid", fgColor="FFF2CC")
WRAP = Alignment(wrap_text=True, vertical="top")
FMT_TIMESTAMP = "yyyy-mm-dd hh:mm"
FMT_KWH = "0.0000"
FMT_MC = "0.000000"
FMT_MW = "#,##0.0"
FMT_DOLLAR = "$#,##0.00"
FMT_PCT = "0.0%"
FMT_RATE = "0.00000"
FMT_KW = "0.000"
HOURS = 8760
WINTER = "Nov-Mar"
HOURLY_COLUMNS = ("timestamp", "season", "kwh_before", "kwh_after", "mc_dist", "load_mw")

# results sheet: column of each case, row of each figure. The notebook and the
# testimony's footnotes refer to cells through these.
CASE_COLUMNS = {"today": "B", "winter": "C", "winter_x": "D", "own_x": "E"}
ROWS = {
    "multiplier": 2,
    "cost_kw_year": 3,
    "kw_before": 4,
    "kw_after": 5,
    "kw_added": 6,
    "inc": 7,
    "added_charges": 8,
    "overpay": 9,
    "overpay_share": 10,
    "overpay_removed": 11,
    "fair_dist_bill": 12,
    "winter_charge": 13,
    "winter_charge_share": 14,
    "below_cost_if_not_recalibrated": 15,
    "break_even_kw_year": 17,
    "break_even_multiple": 18,
    "check_moved_cost": 19,
}
# inputs sheet: row of each constant (value in column B).
INPUT_ROWS = {
    "cost_multiplier": 2,
    "added_dist_charges": 3,
    "dist_bill_before": 4,
    "dist_bill_after_rate_1": 5,
    "winter_kwh_after": 6,
    "rate_hp_winter_charge": 7,
    "rate_1_dist_charge": 8,
}


@dataclass
class Inputs:
    """The hourly frame and the direct testimony's figures the results build on."""

    hourly: pl.DataFrame
    n_bldg: int
    cost_multiplier: float
    added_dist_charges: float
    dist_bill_before: float
    dist_bill_after_rate_1: float
    winter_kwh_after: float
    rate_hp_winter_charge: float
    rate_1_dist_charge: float


def _write_readme(wb: Workbook, inp: Inputs) -> None:
    ws = wb.active
    ws.title = "README"
    lines = [
        ("Winter-peaking sensitivity", True),
        ("Docket No. 26-05-10. Surrebuttal Testimony of Juan-Pablo Velez.", False),
        (
            "What the average fossil fuel-heated home's added heat pump load would cost the distribution system if "
            "all of the Company's marginal distribution cost moved from summer to winter, and if new capacity also "
            "cost several times as much. Sheet results has one column per case.",
            False,
        ),
        (
            f"Load: the sample-weighted average of {inp.n_bldg:,} ResStock buildings served by Eversource and heated "
            "with natural gas, fuel oil, or propane, before and after the heat pump retrofit. Same load, timestamps "
            "and marginal distribution costs as Ex. JPV-3.",
            False,
        ),
        ("Yellow cells are inputs; everything else is a formula.", False),
        ("", False),
        ("hourly", True),
        ("timestamp: Eastern Standard Time, hour beginning, 2025 calendar.", False),
        ("season: Nov-Mar or Apr-Oct, by the month of the timestamp.", False),
        ("kwh_before, kwh_after: the average home's grid kWh before and after the heat pump.", False),
        ("kwh_added: kwh_after - kwh_before.", False),
        ("mc_dist: the Company's hourly marginal distribution cost, $/kWh. Sums to its $/kW-year cost.", False),
        ("system_load_mw: 2025 hourly load in ISO New England's Connecticut load zone.", False),
        (
            "rank_system: among Nov-Mar hours, 1 for the hour of highest system_load_mw, 2 for the next, and so on.",
            False,
        ),
        ("mc_dist_winter: the rank_system-th largest value of mc_dist; zero outside Nov-Mar.", False),
        (
            "rank_own, mc_dist_winter_own: the same, ranking Nov-Mar hours by kwh_after (the assignment used in the "
            "response to CIEC-9(c)).",
            False,
        ),
        ("", False),
        ("results", True),
        (
            "Average kW in cost hours: the home's load, with each hour weighted by its share of the marginal cost.",
            False,
        ),
        (
            "Added distribution cost: the cost multiplier times the sum over hours of kwh_added times the hour's cost.",
            False,
        ),
    ]
    for row, (text, bold) in enumerate(lines, start=1):
        cell = ws.cell(row, 1, text)
        cell.alignment = WRAP
        if bold:
            cell.font = TITLE_FONT if row == 1 else HEADER_FONT
    ws.column_dimensions["A"].width = 120
    for row in (3, 4):
        ws.row_dimensions[row].height = 32


def _write_inputs(wb: Workbook, inp: Inputs) -> None:
    ws = wb.create_sheet("inputs")
    for col, header in enumerate(("Input", "Value", "Source"), start=1):
        ws.cell(1, col, header).font = HEADER_FONT
    rows = [
        (
            "cost_multiplier",
            "Cost multiplier for new distribution capacity",
            inp.cost_multiplier,
            "0",
            "Scenario assumption",
        ),
        (
            "added_dist_charges",
            "Added distribution charges under Rate 1, $/year",
            inp.added_dist_charges,
            FMT_DOLLAR,
            "Ex. JPV-4, sheet rate_hp, cell B5",
        ),
        (
            "dist_bill_before",
            "Distribution bill before the heat pump, $/year",
            inp.dist_bill_before,
            FMT_DOLLAR,
            "Ex. JPV-4, sheet rate_hp, cell B3",
        ),
        (
            "dist_bill_after_rate_1",
            "Distribution bill after the heat pump under Rate 1, $/year",
            inp.dist_bill_after_rate_1,
            FMT_DOLLAR,
            "Ex. JPV-4, sheet rate_hp, cell B4",
        ),
        (
            "winter_kwh_after",
            "Nov-Mar kWh after the heat pump",
            inp.winter_kwh_after,
            "#,##0.0",
            "Ex. JPV-4, sheet rate_hp, cell B11",
        ),
        (
            "rate_hp_winter_charge",
            "Rate HP winter distribution energy charge as proposed, $/kWh",
            inp.rate_hp_winter_charge,
            FMT_RATE,
            "Ex. JPV-4, sheet rate_hp, cell D20",
        ),
        (
            "rate_1_dist_charge",
            "Rate 1 distribution energy charge as proposed, $/kWh",
            inp.rate_1_dist_charge,
            FMT_RATE,
            "Ex. JPV-4, sheet rate_hp, cell B20",
        ),
    ]
    for key, label, value, fmt, source in rows:
        row = INPUT_ROWS[key]
        ws.cell(row, 1, label)
        cell = ws.cell(row, 2, float(value))
        cell.number_format = fmt
        cell.fill = INPUT_FILL
        ws.cell(row, 3, source)
    for col, width in zip("ABC", [62, 14, 36], strict=True):
        ws.column_dimensions[col].width = width


def _write_hourly(wb: Workbook, inp: Inputs) -> None:
    ws = wb.create_sheet("hourly")
    headers = [
        "timestamp",
        "season",
        "kwh_before",
        "kwh_after",
        "kwh_added",
        "mc_dist",
        "system_load_mw",
        "rank_system",
        "mc_dist_winter",
        "rank_own",
        "mc_dist_winter_own",
    ]
    for col, header in enumerate(headers, start=1):
        ws.cell(1, col, header).font = HEADER_FONT
    last = inp.hourly.height + 1
    rng = {c: f"${c}$2:${c}${last}" for c in "BDFG"}
    for row, (ts, season, before, after, mc_dist, load_mw) in enumerate(
        inp.hourly.select(HOURLY_COLUMNS).iter_rows(), start=2
    ):
        ws.cell(row, 1, ts).number_format = FMT_TIMESTAMP
        ws.cell(row, 2, season)
        for col, value, fmt in (
            (3, before, FMT_KWH),
            (4, after, FMT_KWH),
            (6, mc_dist, FMT_MC),
            (7, load_mw, FMT_MW),
        ):
            cell = ws.cell(row, col, float(value))
            cell.number_format = fmt
            cell.fill = INPUT_FILL
        ws.cell(row, 5, f"=D{row}-C{row}").number_format = FMT_KWH
        ws.cell(row, 8, f'=IF(B{row}="{WINTER}",COUNTIFS({rng["B"]},"{WINTER}",{rng["G"]},">"&G{row})+1,"")')
        ws.cell(row, 9, f'=IF(H{row}="",0,LARGE({rng["F"]},H{row}))').number_format = FMT_MC
        ws.cell(row, 10, f'=IF(B{row}="{WINTER}",COUNTIFS({rng["B"]},"{WINTER}",{rng["D"]},">"&D{row})+1,"")')
        ws.cell(row, 11, f'=IF(J{row}="",0,LARGE({rng["F"]},J{row}))').number_format = FMT_MC
    ws.freeze_panes = "A2"
    for col, width in zip("ABCDEFGHIJK", [18, 9, 11, 11, 11, 11, 15, 12, 15, 10, 19], strict=True):
        ws.column_dimensions[col].width = width


def _write_results(wb: Workbook, inp: Inputs) -> None:
    ws = wb.create_sheet("results")
    last = inp.hourly.height + 1

    def col(c: str) -> str:
        return f"hourly!${c}$2:${c}${last}"

    def inp_cell(key: str) -> str:
        return f"inputs!$B${INPUT_ROWS[key]}"

    multiplier_text = f"{inp.cost_multiplier:g}x"
    cases = {
        "today": ("Today (as filed)", "F", "1"),
        "winter": ("All cost in winter", "I", "1"),
        "winter_x": (f"All cost in winter, cost {multiplier_text}", "I", f"={inp_cell('cost_multiplier')}"),
        "own_x": (f"CIEC-9(c) assignment, cost {multiplier_text}", "K", f"={inp_cell('cost_multiplier')}"),
    }
    labels = {
        "multiplier": ("Cost multiplier", "0"),
        "cost_kw_year": ("Marginal distribution cost, $/kW-year", FMT_DOLLAR),
        "kw_before": ("Average kW in cost hours, before the heat pump", FMT_KW),
        "kw_after": ("Average kW in cost hours, after the heat pump", FMT_KW),
        "kw_added": ("Average kW in cost hours, added", FMT_KW),
        "inc": ("Added distribution cost, $/year", FMT_DOLLAR),
        "added_charges": ("Added distribution charges under Rate 1, $/year", FMT_DOLLAR),
        "overpay": ("Overpayment, $/year", FMT_DOLLAR),
        "overpay_share": ("Overpayment as a share of added charges", FMT_PCT),
        "overpay_removed": ("Share of today's overpayment removed", FMT_PCT),
        "fair_dist_bill": ("Cost-based distribution bill, $/year", FMT_DOLLAR),
        "winter_charge": ("Rate HP winter distribution energy charge, $/kWh", FMT_RATE),
        "winter_charge_share": ("Winter charge as a share of the Rate 1 charge", FMT_PCT),
        "below_cost_if_not_recalibrated": (
            "Paid below the cost-based bill if Rate HP were not recalibrated, $/year",
            FMT_DOLLAR,
        ),
        "break_even_kw_year": ("Break-even cost, all in winter, $/kW-year", FMT_DOLLAR),
        "break_even_multiple": ("Break-even cost as a multiple of today's", "0.0"),
        "check_moved_cost": ("Check: moved cost sums to today's $/kW-year", FMT_DOLLAR),
    }
    ws.cell(1, 1, "Distribution only").font = HEADER_FONT
    for key, (label, _) in labels.items():
        ws.cell(ROWS[key], 1, label)

    r = ROWS
    b = CASE_COLUMNS["today"]
    for case, (title, cost_col, multiplier) in cases.items():
        c = CASE_COLUMNS[case]
        header = ws.cell(1, ord(c) - 64, title)
        header.font = HEADER_FONT
        header.alignment = WRAP
        cost = col(cost_col)
        formulas = {
            "multiplier": multiplier if multiplier.startswith("=") else f"={multiplier}",
            "cost_kw_year": f"={c}{r['multiplier']}*SUM({col('F')})",
            "kw_before": f"=SUMPRODUCT({col('C')},{cost})/SUM({cost})",
            "kw_after": f"=SUMPRODUCT({col('D')},{cost})/SUM({cost})",
            "kw_added": f"=SUMPRODUCT({col('E')},{cost})/SUM({cost})",
            "inc": f"={c}{r['multiplier']}*SUMPRODUCT({col('E')},{cost})",
            "added_charges": f"={inp_cell('added_dist_charges')}",
            "overpay": f"={c}{r['added_charges']}-{c}{r['inc']}",
            "overpay_share": f"={c}{r['overpay']}/{c}{r['added_charges']}",
            "overpay_removed": f"=1-{c}{r['overpay']}/${b}${r['overpay']}",
            "fair_dist_bill": f"={inp_cell('dist_bill_before')}+{c}{r['inc']}",
            "winter_charge": (
                f"={inp_cell('rate_hp_winter_charge')}+({c}{r['inc']}-${b}${r['inc']})/{inp_cell('winter_kwh_after')}"
            ),
            "winter_charge_share": f"={c}{r['winter_charge']}/{inp_cell('rate_1_dist_charge')}",
            "below_cost_if_not_recalibrated": f"={c}{r['fair_dist_bill']}-${b}${r['fair_dist_bill']}",
        }
        for key, formula in formulas.items():
            ws.cell(r[key], ord(c) - 64, formula).number_format = labels[key][1]

    w = CASE_COLUMNS["winter"]
    ws.cell(
        r["break_even_kw_year"], 2, f"={inp_cell('added_dist_charges')}/{w}{r['kw_added']}"
    ).number_format = FMT_DOLLAR
    ws.cell(r["break_even_multiple"], 2, f"={b}{r['break_even_kw_year']}/{b}{r['cost_kw_year']}").number_format = "0.0"
    ws.cell(r["check_moved_cost"], 2, f"=SUM({col('F')})").number_format = FMT_DOLLAR
    ws.cell(r["check_moved_cost"], 3, f"=SUM({col('I')})").number_format = FMT_DOLLAR
    ws.cell(r["check_moved_cost"], 5, f"=SUM({col('K')})").number_format = FMT_DOLLAR

    ws.freeze_panes = "B2"
    ws.row_dimensions[1].height = 32
    ws.column_dimensions["A"].width = 66
    for c in CASE_COLUMNS.values():
        ws.column_dimensions[c].width = 22


def cell_ref(case: str, figure: str) -> str:
    """Cell on the results sheet holding ``figure`` for ``case``, e.g. ``D7``."""
    return f"{CASE_COLUMNS[case]}{ROWS[figure]}"


def build_workbook(inp: Inputs) -> Workbook:
    missing = set(HOURLY_COLUMNS) - set(inp.hourly.columns)
    if missing:
        raise ValueError(f"hourly frame is missing columns {sorted(missing)}")
    if inp.hourly.height != HOURS:
        raise ValueError(f"expected {HOURS} hours, got {inp.hourly.height}")
    if not inp.hourly["timestamp"].is_sorted():
        raise ValueError("hourly frame must be sorted by timestamp, the row order of Ex. JPV-3")
    wb = Workbook()
    _write_readme(wb, inp)
    _write_inputs(wb, inp)
    _write_hourly(wb, inp)
    _write_results(wb, inp)
    return wb
