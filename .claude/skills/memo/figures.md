# Figures

When and how to put an image or chart in a memo. Read [`SKILL.md`](SKILL.md) first.

## When a figure earns its place

Use one when the reader needs to see a shape that prose or a table would flatten: a trend over time, a distribution, a
tariff's hours across a day, a map, a diagram in a rule or filing, or a table in a source whose layout is itself the
evidence. Do not add a figure for decoration, or to repeat numbers the text already gives.

Every figure follows the same three steps in the text: a sentence before it saying what it shows, the figure, and a
sentence after (or the caption) saying what to take from it.

## Where figures live

A memo with figures gets a folder next to it, named like the memo:

```text
context/memos/2026-12-09_doe_water_heater_standard.md
context/memos/2026-12-09_doe_water_heater_standard/
    fig-1_doe_table_i2.png        a figure, numbered in the order it appears
    make_figures.py               only if we drew charts (see below)
    fig-2_shipments.csv           the data behind each chart we drew
```

In the memo:

```markdown
##### Figure 1: DOE's estimated consumer impacts of the adopted standards, by product class

![<The takeaway, in one sentence, for a reader who cannot see the image.>](2026-12-09_doe_water_heater_standard/fig-1_doe_table_i2.png)

Source: DOE final rule, 89 FR 37781, Table I.2.
```

- **PNG, not SVG.** Google Docs drops SVG images when it imports a Word file. Save charts at 200 dpi and about 6.5
  inches wide.
- **Under 600 KB** per file, the repo's limit. Crop tightly; the PDF script below reports the size.
- **Alt text is the takeaway**, not a description of the chart type.
- `just drive-create-doc` embeds the images when the memo becomes a Google Doc: image paths are resolved relative to
  the memo file.

## Three ways to get a figure

### 1. From a PDF: crop the page

Render the page whole at low resolution, look at it, then crop the region at full resolution:

```bash
uv run --no-project --with pypdfium2 --with pillow python -I .claude/skills/memo/scripts/pdf_figure.py \
    <file.pdf> <pdf page> /tmp/preview.png --dpi 60
uv run --no-project --with pypdfium2 --with pillow python -I .claude/skills/memo/scripts/pdf_figure.py \
    <file.pdf> <pdf page> context/memos/<memo>/fig-1_<slug>.png --crop LEFT,TOP,RIGHT,BOTTOM
```

The page is the page in the PDF file, counted from 1; the crop is fractions of the page from the top-left corner. Look
at the result and adjust until the figure's own title is in and the surrounding body text is out. Cite the printed page
in the Source line.

### 2. From a web page: screenshot the element

Use the Playwright browser tools (`browser_navigate`, then `browser_take_screenshot` of the specific element, not the
whole page) and save the PNG into the memo's folder. Note the URL and access date in the Source line, since web pages
change.

### 3. A chart we draw

When the memo needs a chart no source has (our own comparison, a series assembled from several sources), follow the
`chart-review` skill: decide the message, profile the data, pick the chart, draw it with Switchbox's plotnine theme
(`lib/plotnine`), then look at the image and run its checklist.

Keep it reproducible and next to the memo: a `make_figures.py` in the memo's folder that reads the data it charts
from a CSV saved beside it (or from S3, with the path in a comment) and writes the PNGs. Run it with
`uv run python context/memos/<memo>/make_figures.py`. The CSV also satisfies the house rule that the data behind every
chart stays available.

If the chart already exists in a report's analysis notebook, re-save it from the notebook's code (for plotnine,
`plot.save(path, dpi=200, width=6.5, height=…)`) rather than screenshotting the rendered report, and name the notebook
and commit in the Source line.

## Source and permission

- Every figure has a `Source:` line. A figure taken from a document names the document and page; a chart we drew names
  its data sources and says "Switchbox analysis".
- Do not alter a figure taken from a source beyond cropping. If you need to annotate or restyle it, redraw it as our own
  chart from the source's numbers.
- Charts, tables and diagrams from public documents are fine with attribution. Photos and other images need to be
  public domain, Creative Commons, or explicitly permitted (the `doc-style` skill's rule), which matters if a memo is
  ever shared outside Switchbox.
