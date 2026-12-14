# Plotting code

How to get plotting **code** right in reports2. `SKILL.md` gets the **chart** right; this file gets the code to draw it.

LLMs are systematically bad at plotting code, plotnine especially: they guess API signatures from training data, change things without testing, and spiral through broken iterations. Follow these rules strictly.

## The cardinal rule: look it up, then test it

1. **Never guess at a plotting API.** Before writing or changing plot code, look up the exact signatures with Context7 (plotnine, matplotlib, Great Tables) or the docs. Parameter names, types and defaults change across versions.
2. **Test every change on the real data and look at the image** before editing the `.qmd`.
3. **Never make several untested changes at once.** Title position, label positions and axis limits: test each, or test them together, before touching the notebook.

This applies to "small" changes like a font size or a label nudge. Plotting parameters interact in non-obvious ways; only the rendered output tells you whether it worked.

## Where to test

- **A Positron session, if one is available**: it is faster. Load the `positron` MCP tools with ToolSearch, `list_sessions`, start the `uv: reports2` runtime if none runs it, and `execute_code` with `os.chdir` to the repo root so `lib` imports. Show a plotnine figure in the Plots pane with `p.draw(show=True)`; `get_plot` can lag one figure behind, so call it again if it shows the previous one. The pane draws at its own size, not `figure_size`: check final sizing with `p.save(...)` and Read the file.
- **Otherwise**: a script in the scratchpad, `uv run python` it, `p.save(...)` a PNG and Read it.

## Theme and colors

Every Python plot ends with `+ theme_switchbox()`:

```python
from lib.plotnine import theme_switchbox, SB_COLORS

(ggplot(df, aes("x", "y")) + geom_col(fill=SB_COLORS["sky"]) + theme_switchbox() + theme(figure_size=(10.5, 4.5)))
```

Importing `theme_switchbox` also sets matplotlib to write SVG text as text (`svg.fonttype = "none"`) and registers the brand fonts (committed in `reports/.style/fonts/`), so no per-notebook `rcParams` are needed.

The theme implements a **three-tier text hierarchy**. Do not override font sizes, families or colors with ad-hoc `+ theme(element_text(size=...))`. The only per-plot `theme()` settings are `figure_size` and, occasionally, `legend_position`.

| Tier              | Elements                                        | Font           | Size | Color   |
| ----------------- | ----------------------------------------------- | -------------- | ---- | ------- |
| 1, Title          | `plot_title`                                    | GT Planar Bold | 15pt | black   |
| 2, Labeling       | subtitle, axis titles, strip text, legend title | GT Planar      | 13pt | #333333 |
| 3, Data reference | axis tick labels, legend text                   | IBM Plex Sans  | 11pt | #4D4D4D |

Data-layer text (`geom_text`, `annotate("text")`) uses 11pt IBM Plex Sans: in-bar labels 11pt white bold, side annotations 11pt bold, totals above bars 11pt #333333 bold.

`SB_COLORS` keys: `sky` (#68bed8), `carrot` (#fc9706), `midnight` (#023047), `saffron` (#ffc729), `pistachio` (#a0af12), `black`, `white`, `midnight_text`, `pistachio_text`. The design guide's §7 covers the palette's limits and existing color maps to reuse.

Legacy R notebooks source `lib/ggplot/switchbox_theme.R` (by a path relative to the notebook) and define the same five hex colors; don't build custom ggplot2 themes.

## plotnine pitfalls

These are real mistakes that waste time.

- **Pass polars DataFrames directly** to `ggplot()` and `geom_*()`; don't `.to_pandas()`. For categorical order, use a `pl.Enum` dtype, not `pd.Categorical`.
- **`figure_size` belongs in `theme()`**, not in a theme function: `+ theme_switchbox() + theme(figure_size=(14, 6))`. `theme_minimal(figure_size=...)` is a `TypeError`.
- **`element_text(margin=...)` takes a dict with `"units"`**: `element_text(margin={"b": -10, "units": "pt"})`. A tuple raises `AttributeError`.
- **`coord_flip()` swaps everything**:
  - In `annotate("text", x=..., y=...)`, `x` is the vertical position and `y` the horizontal.
  - The first Enum level appears at the **bottom**, the last at the **top**. To put "All non-HP" on top, make it the **last** level.
  - `scale_x_discrete(expand=...)` pads top and bottom; `scale_y_continuous(expand=...)` pads left and right.
  - Categorical positions are integers from 1 (bottom) to n (top). Above the top bar is `x = n + offset`; at the left edge of bars is `y = 0` with `ha="left"`.
- **`limits=` clips silently and hardcodes the range.** Prefer `expand=`: `scale_y_continuous(expand=(0, 0, 0.15, 0))` adds 15% headroom proportionally, so labels just past 100% always fit. Reserve fixed ranges for real needs, and then use `coord_cartesian(xlim=...)`, which doesn't drop data.
- **Stacked `geom_col()` draws the first Enum level on top** and the last at the bottom. For A at the bottom and D on top, define `pl.Enum(["D", "C", "B", "A"])`. `scale_fill_manual` maps colors by name, so reordering doesn't change colors.
- **In-bar labels with `position_stack(vjust=0.5)`**: filter out small segments first, or their labels overlap:

  ```python
  +geom_text(
      df.filter(pl.col("pct") >= 3),
      aes(label="pct"),
      position=position_stack(vjust=0.5),
  )
  ```

## SVG pipeline

Python reports render plotnine charts as inline SVGs with text as text: sharp at any zoom, styleable with CSS, small in the repo.

1. `_quarto.yml` sets `fig-format: svg` (no `fig-dpi`).
2. `theme_switchbox` sets `svg.fonttype = "none"` on import.
3. `just render` (`lib/just/render.py`) runs `inline_svgs.py` after Quarto to inline the SVGs and set fixed display widths; `just publish` (`lib/just/publish.py`) runs it again on the published copy and prunes intermediates.

No per-notebook configuration beyond the import.

## Sizing

Matplotlib lays out in inches at 72 points per inch, and the pipeline sets the SVG's display width to its viewBox width, so **1 matplotlib point = 1 CSS pixel** at the designed size, with `max-width: 100%` preventing overflow:

```
figure_width_inches = desired_display_width_px / 72
```

`figure_size=(10.5, 4.5)` → 756px wide, and a 13pt axis title renders at exactly 13px. `figure_size` is the only sizing knob: it sets display width, aspect ratio and visual density. Background: `context/code/plotnine_sizing_in_quarto.md`.

1. Default to `figure_size=(10.5, 4.5)`, which fits `column-page-inset-right` (~900px) at native size.
2. Adjust height for content, e.g. `(10.5, 2.25 * n_facets)` for facets.
3. Go wider than 10.5" only when the chart truly needs it: wider charts scale down in the container, shrinking fonts below their designed sizes.

## General principles

- **Labels above bars, not beside them**, for NYT-style horizontal bar charts: row labels above each bar at `y=0` with `ha="left"`, so bars span the full width.
- **Test a new chart type on synthetic data first.** Real data adds missing values and outliers that make layout bugs harder to isolate.
- **When something doesn't render as expected, don't keep tweaking numbers.** Re-read the docs for the function, write a minimal test isolating the issue, form a hypothesis, test it, then apply the fix.
- **Weighted histograms**: compute weighted percentiles (1st–99th) for axis limits, use `coord_cartesian(xlim=...)` rather than `scale_x_continuous(limits=...)` so no data drops, and place quadrant labels at the midpoint of each segment.
