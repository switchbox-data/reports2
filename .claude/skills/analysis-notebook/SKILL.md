---
name: analysis-notebook
description: >-
  Write or edit a Quarto analysis notebook (reports/<project>/notebooks/*.qmd)
  in Switchbox's literate style: section arc, show data on import, one job per
  cell, prose between cells, sanity checks, report variables exported for the
  narrative (report_vars pickled to cache/), labeled figure and table cells
  that survive {{< embed >}} (display_gt, display_figure), and running chunks
  in a Positron session. Use when creating a notebook, adding analysis or
  figures to one, exporting a statistic for a report or testimony, or
  reviewing a notebook's readability.
---

# Analysis notebooks

Notebooks are the engine room behind reports and testimony. They are open-sourced alongside the report, so they must be readable by anyone who knows Python: **a reader should be able to follow the analysis without external documentation**: what data is loaded, what it looks like, what transformations are applied and why, and how each output connects to the narrative. A notebook is not a script with comments; it is a document that happens to execute.

Python and polars are the default. R is legacy: edit an existing R notebook in R, and use R for new work only when a package we need exists only in R.

Exemplars: [`reports/ri_hp_rates/notebooks/analysis.qmd`](../../../reports/ri_hp_rates/notebooks/analysis.qmd) (Python; feeds both the ri_hp_rates report and its expert testimony). For the prose style, also [tdr-model's analysis](https://github.com/switchbox-data/tdr-model/blob/main/notebooks/analysis.qmd) and [ny_heat's](https://github.com/switchbox-data/reports/blob/main/src/ny_heat/notebooks/analysis.qmd) (both in R; copy the prose, not the code).

## Developing: run chunks in a Positron session

If a Positron session is available, develop there through the `positron` MCP tools; it is faster than re-running scripts. Load the tools with ToolSearch, `list_sessions`, and if no session runs reports2's environment, start the `uv: reports2` runtime. `execute_code` with `os.chdir` to the repo root first so `lib` imports. Write the `.qmd`, run its chunks one at a time with `execute_code`, inspect objects with `evaluate_code`, and render once at the end (`render-preview`) as the clean top-to-bottom check. Without Positron, run a scratchpad script with `uv run python`.

## Top-level structure

1. **Introduction**: a short, reader-facing welcome: what this notebook contains, how it relates to the report, how to navigate it (e.g. "click Download Source above"), and any caveats up front. From ny_heat: "This notebook … contains all of the code used to produce the findings in our report, starting from raw data."
2. **Setup**: imports and top-level parameters (`STATE`, `BATCH`, cutoffs, years), each with a brief comment, grouped and shown. If the notebook can be rerun for another state or scenario by changing a few values, say which ones (ri_hp_rates: "To switch states, change these 5 values…"), or add a "How to run this for X" subsection.
3. **Import data**: load each dataset, explain it, show it. The most important section for readability.
4. **Data preparation**: filtering, joining, reweighting, tier assignment, one transformation per cell, each with prose on _what_ and _why_.
5. **Core analysis**: functions defined in one cell, called in later ones. Complex functions get prose above them.
6. **Visualization**: figure cells grouped by the story they tell, not by chart type.
7. **Export**: the final cell writes the report variables to `cache/`.

Reports often have several notebooks (ri_hp_rates has five). Each one belongs in `_quarto.yml`'s `render` list and exports its own pickle.

## Show the data on import

A policy, not a suggestion. When you load a dataset: load it, explain what it represents in prose, show a sample (`df.head()`, a small GT table, `df.glimpse()`), and if the schema isn't obvious, add a markdown table of the columns.

> "Each row in this table represents a housing unit. It could be a single-family home, or an apartment in a multi-family building. The ResStock data contains the following columns:"
>
> | Column            | Description                             |
> | ----------------- | --------------------------------------- |
> | `bldg_id`         | Unique identifier for each housing unit |
> | `assigned_income` | Annual household income (2024 dollars)  |

The same goes for intermediate datasets: after a complex join, **checkpoint** ("Let's take a look at where we stand."), show a few rows and walk through the new columns. Use inline values in the notebook's own prose too, so it stays parameterized: "whether they pay more than `` `{python} f"{BURDENED_CUTOFF:.0%}"` `` of their annual income on energy."

Explain encoding quirks where they bite. From ny_heat, on Census PUMS: "ACS uses low values of these columns to denote different reasons for zeros, not actual values, so we need to set them to zero." Without that, the code that zeroes them is mystifying.

## Cells and prose

- **One logical thing per cell.** Load in one cell, show in the next; never a cell that loads three datasets, joins, filters, summarizes and plots.
- **Prose between cells** is informal, conversational and directional, "we" and present tense, like pair programming: "First, we define a function to…", "Next, we read the ResStock data, excluding buildings with…", "Let's run a quick sanity check, ensuring that…". Every 2–3 cells need connecting text.
- **Introduce domain concepts where they first matter**, not in a glossary: a HEAP-tier table right before the tier-assignment code; several paragraphs on PUMAs before the PUMA join when the concept is central. Link out for the curious reader (data dictionaries, tutorials).
- **Signal what matters vs. boilerplate.** One line before imports; multiple paragraphs before the analytical core. Annotate each figure group with what it shows and which report section discusses it.
- **Define metrics before computing them**: list the exact columns you're about to aggregate, each with a one-line meaning, then the aggregation cell.
- **Repeat-and-slice with progressive shortening**: the first slice (e.g. by building type) gets the full count → aggregate → plot → table explanation; later slices get telegraphic transitions ("Now we do it for counties:", "Plot counts.").
- **Comments explain why, not what** (the prose handles what). Good: `# ACS uses low values to denote reasons for zeros, not dollar amounts`, `# Must be weighted for cost-per-kWh`. Bad: `# Read the data`.

## Verification

Put checks throughout, after loading, joining and reweighting, anywhere a silent error could propagate, and introduce them conversationally ("Let's run a quick sanity check, ensuring that each housing unit appears in only one row"):

```python
assert bldgs_elec["bldg_id"].is_unique, "duplicate buildings after join"
```

For reweighting, show a weighted-vs-target comparison table and label it.

## Caching expensive fetches

When a fetch is slow (Census API, large S3 scans), cache it and say so in prose:

```python
if path_cache.exists():
    raw = pl.read_parquet(path_cache)
else:
    raw = fetch_pums(...)
    raw.write_parquet(path_cache)
```

## Report variables

Statistics the narrative uses are exported, never retyped.

- **Capture each stat where it is computed**, in the same cell or the next, not in one block at the end: `report_vars["pct_natgas_save_default"] = save_w / total_w`. Initialize `report_vars: dict = {}` in Setup.
- **Export once, in the final cell**, the only cell that writes to disk:

  ```python
  import pickle

  Path("../cache/report_variables.pkl").write_bytes(pickle.dumps(report_vars))
  ```

  A second notebook writes its own file (`cache/feeder_report_variables.pkl`), and `index.qmd` loads each into its own namespace (see the `report` skill).
- Legacy R notebooks assign to the environment and end with `save(..., file = "cache/report_variables.RData")`.

## Figure and table cells

Every figure or table the narrative embeds gets a label and caption:

```python
#| label: fig-descriptive-name
#| fig-cap: "Human-readable caption that stands alone"
```

Tables use `#| label: tbl-...` and `#| tbl-cap:`. Making the chart itself is the `chart-review` skill (and its `plotting-code.md`).

Two Quarto Manuscript embed traps (full rationale in `context/code/quarto_manuscript_embed_bug.md`; the workarounds are mandatory):

- **Great Tables**: Manuscript mode truncates raw `text/html` outputs, so a GT displayed normally embeds as a stray `</div>`. End the cell with `lib.quarto.display_gt`:

  ```python
  from lib.quarto import display_gt

  display_gt(GT(df).fmt_currency(...))
  ```

  It is format-aware: HTML gets the decoded `<div>` (with GT's scoped styles), `just draft` gets a high-res PNG, and `just typeset` gets a native InDesign `<Table>` (via `lib.great_tables.icml`, carried in a placeholder SVG and unwrapped by `icml_gt.lua`).
- **Raw matplotlib**: a cell that displays a matplotlib `Figure` breaks the render (multi-MIME output). Prefer plotnine (its figures embed safely). When you must post-process in matplotlib, end with `lib.quarto.display_figure` (alias `display_svg`), never the inline `savefig`/`plt.close`/`display(SVG(...))` three-liner:

  ```python
  from lib.quarto import display_figure

  fig = my_plotnine_plot.draw()
  # ... matplotlib post-processing ...
  display_figure(fig)
  ```

  It emits SVG for HTML and ICML, 300-DPI PNG for DOCX, and closes the figure.

## What not to do

- A wall of code with no prose, or ten functions in one cell.
- Loading data without showing it.
- Relying on comments alone: if it needs more than a one-line comment, write prose above the cell.
- Policy conclusions in the notebook: say what the code does and what the data shows; interpretation belongs in the narrative.
- Paths that only work in one environment: use paths relative to the notebook, or environment variables.
- Skipping the export: if the narrative uses a value, the notebook must export it.
