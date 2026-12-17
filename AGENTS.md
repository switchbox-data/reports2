# Agent guide: reports2

This file holds what is true for every task in this repo. Procedures for particular tasks live in skills (`.claude/skills/`); the harness lists them, and you read one in full when a request matches it.

## What this repo is, and what's at stake

[Switchbox](https://switch.box/) is a nonprofit think tank that produces rigorous, accessible data on U.S. state climate policy, much of it on fair electric rates for heat pumps. reports2 is where that research becomes writing. It produces four kinds of work, with different stakes:

- **Expert testimony and interrogatory responses**, filed in utility rate cases. They go into a legal record under oath; opposing parties and commissions scrutinize every number.
- **Published reports**: Quarto Manuscript projects under `reports/<project_code>/`, published to GitHub Pages, reviewed in Word, typeset in InDesign.
- **Memos** for staff and partners.
- **Exploratory notebooks**: analysis in progress.

Match your rigor to the stakes: a number in testimony needs a traceable source; a scratch notebook can be rough. The work rests on data in S3 (ResStock, Cambium, EIA, Census PUMS, utility tariffs) and on CAIRO rate simulations run in the companion repo [rate-design-platform](https://github.com/switchbox-data/rate-design-platform).

**Language: Python** (polars, plotnine, Great Tables). R is legacy: edit existing R notebooks in R, and use R for new work only when a package we need exists only in R. Old R notebooks, `lib/rates_analysis/*.R` and older extracts with `<!-- PDF page N -->` markers are patterns not to copy.

## Rules that always apply

1. **Every number and factual claim in work that leaves this repo is traceable** to a computed report variable, a cited source with a pinpoint, or a stated assumption. Never invent a figure, docket number, date, quote, name or citation; if you don't know, say so or leave a visible placeholder. Keep what a source says separate from what we infer from it, and report what the data shows even when it cuts against our argument. A wrong number in filed testimony is an error on the record, and an invented citation discredits the whole filing.
2. **Never type a computed value into prose.** Narrative numbers are inline expressions over exported report variables (`` `{python} dollar(v.total_savings)` ``), so they update when the data or the model is rerun.
3. **Analysis in notebooks, narrative in `index.qmd`.** Embed figures and tables with `{{< embed >}}`, never by copying chart code, so the published chart is the one the analysis produced.
4. **The voice core** (the full voice is the `writing` skill): "would", never "will", for modeled outcomes, because they are simulations; exact numbers, never "significant" or "many" without one; active voice for findings ("We find"); a sentence telling the reader what to look for before every figure; the finding first, the methodology in the appendix.
5. **Charts**: plotnine with `+ theme_switchbox()` and `SB_COLORS`; the only per-plot theme overrides are `figure_size` and `legend_position`, because the theme carries the house typography. Test a plot change on real data and look at the image before editing the notebook (the `chart-review` skill).
6. **Embeds**: end cells meant for `{{< embed >}}` with `lib.quarto.display_gt` (GT tables) or `display_figure` (raw matplotlib); displayed directly, they break the Manuscript render.
7. **Don't commit** data, `cache/` or a report's `docs/`. All data lives on S3.

## Confidential material

Some discovery responses and workpapers are filed under a protective order or marked confidential. Such material is **never** ingested into the source library, uploaded to Drive or DocumentCloud, committed, published, quoted in public work, or sent to an outside service: `ingest-source` makes public copies. If a file is marked confidential, or you can't tell, stop and ask the user before doing anything with it.

## Data traps

- **ResStock rows are sample buildings with a `weight` column.** Any statistic about homes, households or customers must be weighted (weighted sums, means and percentiles); an unweighted median is silently wrong.
- **CAIRO bill tables mix monthly rows with an `"Annual"` row** in the `month` column. Filter on `month` before summing, or you double-count.
- **CAIRO results belong to a pinned batch.** Notebooks fix `BATCH` and `RDP_REF` (the rate-design-platform version), e.g. in `md_hp_rates`'s `batch_config.yaml`. Never point work that feeds a filing at "the latest" run. Fetch helpers: `lib/rdp.py`, `lib/cairo.py`.
- **Hourly CAIRO kWh and marginal costs carry their clock in the `timestamp` dtype.** Batches from RDP-290 on, and `marginal_costs_v2/`, are zone-aware (`EST` for Eastern utilities); older batches are naive UTC and legacy `marginal_costs/` files are naive local time. Pass them to the `lib/rates_analysis` helpers as loaded (`load_delivery_mc_heatmap(..., source="marginal_costs_v2")` for new batches): never shift billing kWh by hand or convert it to `America/New_York` before joining it to marginal costs. (ISO and PJM system loads are a different case and do use `America/New_York`.)
- **What data exists on S3**, with paths and partition layouts (ResStock, Cambium, HUD AMI/SMI, PUMS, EIA), is catalogued in rate-design-platform's AGENTS.md. Paths follow `s3://data.sb/<org>/<dataset>/...`; read lazily with polars and collect late. Analysis must be reproducible from S3 alone.

## Filed work is frozen

Each filing is tagged in git (`git tag`: e.g. `ct_eversource_submission`, `md_bge_submission`, `md_bge_surrebuttal`). Filed numbers must stay reproducible from their tag. Before changing a notebook, figure or `lib/` module that feeds filed work, tell the user; the `testimony-provenance` skill links filed numbers to the code at their tag.

## Domain terms

Deeper background: `context/domain/` and `context/methods/`, and rate-design-platform's `context/`.

- **Bill Alignment Test (BAT)**: compares each customer's bill with the costs that customer causes (marginal costs plus a share of residual costs). A gap means a **cross-subsidy**; our recurring finding is that heat-pump customers overpay for delivery under default rates.
- **Marginal costs** have four components: energy, generation capacity and bulk transmission (from NREL **Cambium**), and sub-transmission and distribution (from utility marginal cost studies). The **residual** is the revenue requirement left after marginal-cost revenue.
- **MCOS vs. ECOS**: a marginal cost of service study (the cost of the next unit of capacity) vs. an embedded cost of service study (allocating existing costs). See `context/domain/traditional_vs_hourly_ecoss_and_mcos.md`.
- **Delivery vs. supply**: the utility's poles and wires vs. the energy itself; they are priced and regulated separately.
- **ResStock upgrade 00 vs. 02**: the existing building stock vs. the same buildings retrofitted with cold-climate air-source heat pumps with electric backup.
- **CAIRO**: NREL's rate simulation engine; it computes bills and the BAT. We run it in rate-design-platform.
- **TOU**: time-of-use rates. **LMI**: low- and moderate-income, defined against **SMI** (state median income), **AMI** (area median income) or **FPL** (federal poverty level), depending on the program.

## Systems the work runs through

| System                          | What lives there                                 | How agents use it                                                                                                        |
| ------------------------------- | ------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------ |
| S3 `s3://data.sb/`              | All data                                         | polars; `just aws` refreshes credentials                                                                                 |
| rate-design-platform            | CAIRO runs and outputs                           | `lib/rdp.py`, `lib/cairo.py`, pinned by `BATCH` and `RDP_REF`                                                            |
| Zotero                          | The source library                               | Only through `ingest-source`; never create or edit items any other way                                                   |
| DocumentCloud, `pub.switch.box` | Public copies and short links                    | Written by ingest; highlight notes by `sources-highlight`                                                                |
| Google Drive and Docs           | Review drafts, partner-facing files              | `just drive-*` recipes and `lib/data/gdrive.py` (the `google-drive` skill); not a generic Drive connector or ad hoc code |
| Linear (syncs to GitHub Issues) | Work tracking                                    | Linear MCP (the `linear-issue` skill)                                                                                    |
| GitHub Pages                    | Published reports                                | `just publish` (the `report` skill)                                                                                      |
| Positron                        | The team's editor, on the dev server or a laptop | Develop in a live session; see below                                                                                     |

**Positron.** Your global `~/.claude/CLAUDE.md` covers working in a Positron session in general (`just dev-login` on the dev server keeps it current). In this repo: start the `uv: reports2` runtime and `os.chdir` to the repo root so `lib` imports; preview with the SB Quarto extension or `just render`, never stock Quarto render or preview; files that only a browser can fetch go through the Positron Viewer (the ladder in `.claude/skills/discover-sources/browser-handoff.md`). Without Positron, use a scratchpad script with `uv run python`.

## How a report fits together

```text
reports/<project_code>/
├── index.qmd              # The narrative readers see
├── notebooks/*.qmd        # The analysis (one or several notebooks)
├── _quarto.yml            # type: manuscript; render list names every notebook
├── Justfile               # render, draft, typeset, publish, clean
├── cache/                 # Gitignored: report_variables.pkl, intermediates
└── docs/                  # Gitignored: rendered output
```

Notebooks compute statistics, record each in `report_vars` where it is computed, pickle them to `cache/`, and make labeled figures (`#| label: fig-...`). `index.qmd` loads the pickle into a `SimpleNamespace`, uses values inline, and embeds figures by label. When you add or remove a notebook, update `_quarto.yml`'s render list. Details: the `report` and `analysis-notebook` skills.

## Working in this repo

- **Tasks**: `just` is the interface (`just --list`). The root `Justfile` holds dev, sources, Drive, testimony and interrogatory recipes; each report's `Justfile` renders.
- **Dependencies**: `uv add <package>`, never `pip install`.
- **Shared code**: read [`lib/README.md`](lib/README.md) before writing a helper; it probably exists. When you add or change a module under `lib/`, update its row there.
- **Reference docs**: `context/` holds tooling notes, known bugs, methods and source extracts; [`context/README.md`](context/README.md) lists every file. Read `context/code/quarto_manuscript_embed_bug.md` before embedding anything that isn't a plotnine figure. When you add or remove a file under `context/`, update the index.
- **Quarto extensions**: never `quarto add` or create `_extensions/`; reference the Lua file under `lib/quarto_extensions/` from `_quarto.yml`.
- **New report**: `just new-report`, named `state_topic` (e.g. `ny_aeba_grid`).

## Definition of done

- `just check` (lint, format, type check, file-size and this file's size cap) and `just test` pass. Add or extend tests for new or changed behavior.
- After any change to a report, `just render` from its directory and look at the result (the `render-preview` skill).
- Report what you ran and what it printed, not just "it passes".
- Commits, PRs and Linear issues follow the `pull-request` and `linear-issue` skills.

## Sources and citations

- **Never edit `reports/references.yaml`**; `just sync-bib` regenerates it from Zotero. If a cited key is missing, tell the user so they can add the source.
- **Pinpoints come from `just sources-cite`**, never from guessing or counting (the rule is in the `writing` skill).
- **Source PDFs aren't committed**: `just fetch-source <citekey>` downloads one next to its extract. To find new sources, use `discover-sources`; it never writes to Zotero.
- **Files only a browser can fetch**: follow the ladder in `browser-handoff.md`, don't build proxies or workarounds, and check every result (a decoy page saved as `.pdf` is a failure). Tell the user only when they have to act (a "Verify you are human" box, a verification question, terms, a download form, a login) or a file needs Claude in Chrome. Never click a verification checkbox, answer a verification question, accept terms, enter personal details, pass a token into a page, or try to get past a CAPTCHA, login or paywall.
- **Pending sources**: a session-start hook adds a note when Zotero items are saved but not ingested. Mention it once, at a natural point, and offer the `ingest-source` skill; don't ingest without the user's say-so.

## Skills

Writing is layered: the `writing` skill is the base Switchbox voice, and each kind of document has a skill that builds on it and overrides it where they differ: `report`, `expert-testimony` (and `interrogatory-response`, which follows testimony), `memo`, `doc-style`, `copy-edit`.

Add a skill when a workflow is repeated, non-obvious and stable; put procedures in skills and reference material in `context/`. PUC document skills share one pattern: a jurisdiction-specific fetch, then `ingest-source`, with extraction in the `extract-pdf` skill.
