---
name: report
description: >-
  Write, edit, build or publish a Switchbox report: a Quarto Manuscript project
  under reports/<project_code>/ with a narrative index.qmd fed by analysis
  notebooks. Covers report structure (introduction, executive summary,
  findings, scope and assumptions, data and methods, appendix), tone by report
  type, index.qmd mechanics (frontmatter, loading report variables, inline
  values, embedding figures and tables, column layout, callouts, margin
  notes), creating a new report, and rendering to Word (just draft), InDesign
  (just typeset) and GitHub Pages (just publish). Use for any work on a
  report's index.qmd or _quarto.yml. Not for testimony, interrogatory
  responses or memos, which have their own skills.
---

# Switchbox reports

**Read the `writing` skill first** (`.claude/skills/writing/SKILL.md`): it is the base voice. This skill adds what is specific to reports and overrides `writing` where they differ. For the analysis notebooks that feed a report, use the `analysis-notebook` skill; for charts, `chart-review`; to render and look at the result, `render-preview`.

## How a report is built

```text
reports/<project_code>/
├── index.qmd              # The publication narrative (what readers see)
├── notebooks/
│   └── analysis.qmd       # The data analysis (often several notebooks)
├── _quarto.yml            # type: manuscript; theme ../.style/switchbox.scss; render list
├── Justfile               # render, draft, typeset, publish, clean
├── cache/                 # Gitignored: report_variables.pkl, intermediates
└── docs/                  # Gitignored: rendered HTML/DOCX/ICML output
```

- `index.qmd` holds prose, embedded figures and tables, inline computed values, and margin citations. It loads pre-computed variables and embeds figures from the notebooks. It **never** loads raw data or runs heavy computation.
- Notebooks load data, compute statistics, make labeled figures, and export report variables to `cache/`. They hold no narrative conclusions.
- `_quarto.yml`'s `render` list must include every notebook the build needs. When adding or removing files under `reports/`, update it.

### The setup cell

Python reports load the notebook's pickled `report_vars` as a `SimpleNamespace` and format inline:

```python
import pickle
from pathlib import Path
from types import SimpleNamespace

v = SimpleNamespace(**pickle.loads(Path("cache/report_variables.pkl").read_bytes()))


def dollar(x, accuracy=0):
    return f"${x:,.{accuracy}f}"


def pct(x, accuracy=0):
    return f"{x * 100:,.{accuracy}f}%"
```

Inline: `` `{python} dollar(v.some_stat)` ``, `` `{python} pct(v.some_pct)` ``. When several notebooks export variables, load each pickle into its own namespace (ri_hp_rates uses `v`, `f` for `feeder_report_variables.pkl`, `c` for the cost-of-service one). Never type a computed number into the prose. Legacy R reports `load("cache/report_variables.RData")` and use `` `r var |> scales::dollar()` ``; follow whatever the report already does.

### Frontmatter

Every `index.qmd` uses this frontmatter (adapt title, authors, date, keywords):

```yaml
---
title: "Report Title"
subtitle: "Descriptive subtitle"
date: YYYY-MM-DD
author:
  - name: Author Name
    orcid: 0000-0000-0000-0000
    email: name@switch.box
    affiliations:
      - Switchbox

keywords: [keyword1, keyword2]

bibliography: ../references.yaml
csl: ../chicago-author-date-switchbox.csl
license: "CC BY-NC"

toc: true
notebook-links: false
reference-location: margin
fig-cap: true
fig-cap-location: margin
tbl-cap-location: margin

appendix-style: default
citation-location: document
citation:
  container-title: Switchbox

# Uncomment when PDF is ready:
#other-links:
#  - text: PDF
#    icon: file-earmark-pdf
#    href: switchbox_<project_code>.pdf
---
```

### Citations that open at the page

Cite the printed page as usual (`[@key, p. 14]`, from `just sources-cite`). In the HTML report, the page number becomes a link that opens the source at that page, when the source is on DocumentCloud and its extract has page markers: `page_links.lua` (wired in every report's `_quarto.yml`) maps the printed page to the PDF page and links `https://pub.switch.box/<key>#document/p<N>`. Nothing changes in Word or InDesign. The render warns `page_links: no page link for ...` when it can't find the PDF page (no extract, or the page isn't in it); the citation still renders, just without the link. A new report's `_quarto.yml` needs the same `filters:` line. Details: "Page links" in `context/code/sources_user_guide.md`.

### Embedding figures and tables

Embed every chart and table from its notebook by label; never copy chart code into `index.qmd`:

```markdown
:::{.column-page-inset-right}
{{< embed notebooks/analysis.qmd#fig-energy-savings >}}
:::
```

Wrap every chart in `:::{.column-page-inset-right}` (or `:::{.column-page-inset}`) unless there's a reason not to. Tables embed the same way (`#tbl-...`); the notebook must display them with `lib.quarto.display_gt` and raw matplotlib figures with `display_figure` (see `analysis-notebook`). Cross-reference with `@fig-...` and `@tbl-...`.

Approximate column widths at a ~1440px desktop viewport: `column-body` ~700px, `column-body-outset-right` ~830px, `column-page-inset-right` and `column-page-inset` ~900px. A chart designed at `figure_size=(10.5, 4.5)` (756px) renders at native size in `column-page-inset-right`.

## Tone by report type

- **Rate/cost analysis** (hp_rates, aeba): reassuring, authoritative, practical. Household-oriented language. "What does this mean for your wallet?"
- **Policy analysis** (neny, npa, heat, lmi_discounts): analytical, measured, occasionally urgent. Heavy use of comparative frameworks.
- **Advocacy-adjacent** (gh2, blizzard, national_fuel): more narrative and argumentative. Stronger framing, direct rebuttals of industry claims. Still evidence-driven, never polemical.
- **Data briefings** (heat_regions, wny): more exploratory. Questions left open. Candid about limitations.

## Rhetorical structures by report type

- **Rate analysis reports** use **progressive revelation**: status quo (default rates) → modest reform (1.0 rates) → transformative reform (2.0 rates). Each tier is presented with the same metrics, so the reader can compare directly. By the time they reach 2.0, the inadequacy of 1.0 is self-evident.
- **Advocacy-adjacent reports** (GH2, AEBA grid) use **claim-rebuttal**: present the industry or political claim, note what the claimants failed to analyze, provide that missing analysis, show the claim is overblown. Measured but firm.
- **Policy analysis reports** use **problem-solution-evidence-scale**: establish the problem with a striking statistic, name the proposed solution, present evidence it works, quantify the scale of impact, identify what's needed.

## Report structure

Not every report has every section, but the order is fixed:

1. **Introduction**: context, problem statement, and the questions the report answers. Keep it short (1–3 paragraphs); a single framing sentence can do: "This memo examines the impact of switching to heat pumps on the energy bills of homes in Connecticut, under today's electric rates."
2. **Executive Summary**: bulleted key findings, each starting with a bold statistic or claim.
3. **Background** (when needed): a primer for the non-technical reader (supply vs. delivery rates, cross-subsidization, energy burden), with margin notes for definitions.
4. **Scope and Assumptions** (analytical reports): an extensive bulleted list of every modeling assumption, with bolded key terms.
5. **Findings**: the meat, organized by question or by scenario.
6. **Appendix**, in order: **Acknowledgments** (named individuals who gave input); **Data and Methods**; **Assumptions** (if not in the main text); **References** (`:::{#refs}:::`).

Technical details go in the appendix, not the main text.

### Executive summaries

1. **One framing sentence** that sets context, often referencing the law or policy.
2. **Bulleted findings**, each starting with a bold number or claim, followed by explanation.

> - **1 in 4** New York residents have a high energy burden: they pay more than **6%** of their annual income on electricity, natural gas, and delivered fossil fuels.
> - Only half of the $2.4 billion spent under NENY between 2020 and 2023 went to weatherization and heat pumps. A third went to unstrategic measures like lighting and gas efficiency.
> - AEBA will increase electricity use from buildings in winter, not summer. Virtually all new buildings already have air-conditioning.

Advocacy reports use punchier, more argumentative bullets. Analytical reports use more data-heavy bullets with sub-bullets for income or fuel breakdowns. Never a vague bullet like "Findings suggest that savings could be significant."

### Findings sections

Use **questions as section headers**:

> `## What happens to a home's energy bills after switching to heat pumps?`
>
> `## How does a home's income affect its energy bills after switching to heat pumps?`

Within a findings section, go **simple to complex**: start with one representative home (the median case), zoom out to the statewide distribution, then slice by dimensions (fuel type, building type, income).

**State the finding, then point to the figure.** Each subsection tells the reader what to look for _before_ the figure:

> "Gas-heated homes in Rhode Island pay a median annual energy bill — including both electricity and natural gas — of **`{python} dollar(v.pre_hp_total_bill_gas)`**. `{python} pct(v.pre_hp_gas_share_gas)` of the annual bill goes to gas, largely for heating the home, and the rest is electricity (@fig-stacked_bar_median_before_after_gas)."

Transitions between subsections are a one-sentence bridge:

> "We just examined the _median_ bill for an _individual_ home. But homes in Rhode Island are diverse — building size, shells and equipment vary widely — so the results we saw above may not be the same for all homes."

or a conversational pivot: "Let's examine each of these populations in turn, looking at the change in their _annual_ energy bills this time."

### Scope and Assumptions

Not optional for analytical reports: it establishes the analytical contract with the reader. Each assumption is a bullet with bolded key terms:

> - This memo focuses only on **cold-climate air-source heat pumps** (ccASHPs) retrofits; ground-source heat pumps (GSHPs) are out of scope.
> - We only model **HVAC replacements**, not full electrification. Homes are assumed to keep whatever appliances they already had before installing ccASHPs, including their existing hot water heater.
> - **Low-income households** are defined as those making less than 60% of the State Median Income (SMI). **Moderate-income households** are defined as those making between 60% and 100% of the SMI.

### Data and Methods

A **technical audit trail** detailed enough that a reviewer can reproduce the analysis, not a vague "methodology" section. For each major finding, describe what dataset was used (version, release, S3 path or URL), what transformations were applied, what assumptions were made and why, and what limitations apply. The exemplar is the ny_aeba_grid report, which walks through each finding with formulas and source citations.

### Caveats, definitions and asides

- Callout boxes (`.callout-note`, `.callout-important`, `.callout-warning`) for caveats the reader must not miss:

  ```markdown
  ::: {.callout-note}
  This report uses a very narrow definition of cost-effectiveness. We only compare
  the **up-front capital cost** of targeted electrification and LPP replacement,
  ignoring the latter's **down-the-road financial costs** and **externalized costs**.
  :::
  ```

- Margin definitions (`:::{.column-margin}`) for key terms that would interrupt the prose.
- Footnotes render in the margin (`reference-location: margin`); place each definition right after the paragraph that first uses it.

## Quarto syntax

Don't guess Quarto syntax from training data; look it up (Context7 or the docs):

| When you need to...                              | Consult                                                                                                                                                                                             |
| ------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Understand the Manuscript project type           | [Quarto Manuscripts](https://quarto.org/docs/manuscripts/)                                                                                                                                          |
| Embed output from notebooks                      | [Embedding from Other Documents](https://quarto.org/docs/authoring/notebook-embed.html)                                                                                                             |
| Control page layout (margin, page-inset columns) | [Article Layout](https://quarto.org/docs/authoring/article-layout.html)                                                                                                                             |
| Figures, callouts, cross-references              | [Figures](https://quarto.org/docs/authoring/figures.html), [Callouts](https://quarto.org/docs/authoring/callouts.html), [Cross References](https://quarto.org/docs/authoring/cross-references.html) |
| Front matter, citations, appendices              | [Front Matter](https://quarto.org/docs/authoring/front-matter.html), [Citations](https://quarto.org/docs/authoring/citations.html), [Appendices](https://quarto.org/docs/authoring/appendices.html) |
| Cell options                                     | [Jupyter](https://quarto.org/docs/reference/cells/cells-jupyter.html), [Knitr](https://quarto.org/docs/reference/cells/cells-knitr.html)                                                            |
| HTML format options                              | [HTML Options](https://quarto.org/docs/reference/formats/html.html)                                                                                                                                 |

Shared Quarto extensions (glossary shortcode, ICML filters) live in `lib/quarto_extensions/` and are referenced by relative path from `_quarto.yml`; never `quarto add` or create `_extensions/` in a report. See `context/code/quarto_extensions.md` and `context/code/icml_filters.md`.

## Creating, building and publishing

- **New report**: `just new-report` (repo root) scaffolds from the `switchbox-data/report_template` Quarto template. Name it `state_topic` (e.g. `ny_aeba_grid`, `ri_hp_rates`), reusing topic names across states.
- **HTML**: `just render` from the report directory. Rendering, previewing and the freeze cache are the `render-preview` skill.
- **Word for review**: `just draft` (or `just draft <file>.qmd`), implemented in `lib/just/draft.py`. It clears the freeze cache so notebooks re-execute with raster settings, sets `SWITCHBOX_GT_AS_IMAGE=1` for high-res GT tables and figures, and renders DOCX at 300 DPI. For non-article files in a Manuscript project it temporarily hides `_quarto.yml` so Quarto renders them standalone.
- **InDesign**: `just typeset` (or `just typeset <file>.qmd`), implemented in `lib/just/typeset.py`. Renders ICML, moves math SVGs to `docs/math/`, converts footnotes to sidenotes; GT tables arrive as native InDesign tables. Needs TinyTeX and ghostscript (present in the devcontainer and on EC2).
- **Diff**: `just diff [label]` compares the current render with the baseline `just render` snapshotted.
- **Publish** to GitHub Pages (`switchbox-data.github.io/reports2`), only when the user asks:
  1. `just render` then `just publish` from the report directory (copies to root `docs/`, inlines SVGs, prunes previews, `.qmd` and `.ipynb`).
  2. From the repo root, `git add -f docs/` (`docs/` is gitignored in report directories).
  3. Commit, push and merge to `main`; Pages deploys automatically.

## What not to do

- Do not put analysis code in `index.qmd` beyond loading report variables and defining formatters.
- Do not put narrative prose or policy conclusions in notebooks.
- Do not display GT tables or raw matplotlib figures directly in cells meant for `{{< embed >}}`; use `display_gt` / `display_figure`.
