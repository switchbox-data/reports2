# Agent guide: reports2

This file orients AI agents in this repo. It holds what applies to every task; procedures for particular tasks live in skills (see **Skills** below).

## What this repo is

**reports2** is [Switchbox's](https://switch.box/) report repository. Switchbox is a nonprofit think tank that produces rigorous, accessible data on U.S. state climate policy for advocates, policymakers, and the public.

Each report is a [Quarto Manuscript](https://quarto.org/docs/manuscripts/) project that combines a **policy narrative** (`index.qmd`) with **reproducible data analysis** (`notebooks/*.qmd`). Reports are published as static HTML via GitHub Pages, reviewed as Word documents, and typeset as PDFs via InDesign. The repo also holds expert testimony, interrogatory responses and memos for regulatory proceedings, and the Switchbox source library (Zotero, extracts under `context/sources/`).

The main inputs are data on S3 (`s3://data.sb/`): NREL ResStock building simulations, Cambium marginal costs, EIA energy data, Census PUMS, and utility tariffs. The companion repo [rate-design-platform](https://github.com/switchbox-data/rate-design-platform) runs the CAIRO rate simulations whose outputs many reports analyze; see its AGENTS.md for simulation-side conventions.

**Language: Python** (polars, plotnine, Great Tables). R is legacy: edit existing R notebooks in R, and use R for new work only when a package we need exists only in R.

## Layout

| Path                                                  | Purpose                                                                                                                                                  |
| ----------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `reports/`                                            | One Quarto Manuscript project per subdirectory (`reports/<project_code>/`).                                                                              |
| `reports/.style/`                                     | Shared SCSS theme (`switchbox.scss`), HTML includes, and brand fonts used by all reports. Don't override them per report.                                |
| `reports/references.yaml`                             | Shared bibliography, generated from Zotero. Never edit by hand.                                                                                          |
| `lib/`                                                | Shared Python package (installed by `just install`; `from lib.x import y`) plus legacy R helpers. [`lib/README.md`](lib/README.md) indexes every module. |
| `lib/plotnine/`, `lib/great_tables/`, `lib/quarto.py` | House chart theme and `SB_COLORS`; GT theme and ICML tables; `display_gt` / `display_figure` for embeds.                                                 |
| `lib/just/`                                           | Render, draft, typeset, publish, testimony and interrogatory pipelines behind the `just` recipes.                                                        |
| `lib/quarto_extensions/`                              | Shared Quarto shortcodes and filters, referenced by relative path from `_quarto.yml`.                                                                    |
| `lib/sources/`                                        | Source library: ingest, Zotero, bibliography sync, citation pinpoints.                                                                                   |
| `context/`                                            | Reference docs for agents; see **Reference context**.                                                                                                    |
| `docs/`                                               | Published HTML served at `switchbox-data.github.io/reports2`.                                                                                            |
| `tests/`                                              | Pytest suite.                                                                                                                                            |
| `tools/sb-quarto/`                                    | The SB Quarto preview extension for Positron.                                                                                                            |
| `.claude/skills/`                                     | Agent skills. `.claude/hooks/` and `.claude/settings.json`: the session-start hook.                                                                      |
| `.cursor/commands/`                                   | PDF-extraction prompts (`extract-pdf-to-markdown.md`, `validate-pdf-to-markdown-extraction.md`) that skills reference.                                   |
| `Justfile`, `pyproject.toml`, `DESCRIPTION`           | Root tasks; Python deps (uv); legacy R deps (pak).                                                                                                       |

## Reference context

`context/` holds working knowledge so agents don't re-discover known bugs or decisions. The full list of files and when to use each is [`context/README.md`](context/README.md); when you add or remove a file under `context/`, update it.

- **`context/code/`**: how our tooling works and its pitfalls (rendering pipelines, sizing, Quarto embed workarounds, the source library). Read `context/code/quarto_manuscript_embed_bug.md` before embedding anything that isn't a plotnine figure.
- **`context/sources/`**: extracts of source documents, one index row each in `context/README.md`.
- **`context/methods/`, `context/domain/`, `context/memos/`**: methodology, domain background, internal memos.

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

1. Notebooks load data from S3, compute statistics, and record each one in `report_vars` where it is computed; the last cell pickles it to `cache/`.
2. Notebooks make labeled figures and tables (`#| label: fig-...`, `tbl-...`).
3. `index.qmd` loads the pickle into a `SimpleNamespace` and uses values inline (`` `{python} dollar(v.total_savings)` ``), never typed in.
4. `index.qmd` embeds figures by label: `{{< embed notebooks/analysis.qmd#fig-energy-savings >}}`.

Analysis never goes in `index.qmd`; narrative never goes in notebooks. Details: the `report` and `analysis-notebook` skills.

## Working with data

All data lives on S3 (`s3://data.sb/`, region `us-west-2`); never commit data files. Read lazily and collect late:

```python
import polars as pl

lf = pl.scan_parquet("s3://data.sb/eia/heating_oil_prices/*.parquet")
df = lf.filter(pl.col("state") == "RI").group_by("year").agg(pl.col("price").mean()).collect()
```

- S3 layout: `s3://data.sb/<org>/<dataset>/<filename_YYYYMMDD.parquet>`, lowercase with underscores, always a dataset directory, Parquet preferred; the date is the download date.
- `data/` and `cache/` are gitignored scratch. The analysis must be reproducible from S3 alone; never reference a local-only file in committed code without a step that creates it.
- Do EDA and develop notebook code in a Positron session through the `positron` MCP tools when one is available (start the `uv: reports2` runtime and `os.chdir` to the repo root so `lib` imports); otherwise a scratchpad script with `uv run python`.

## Working in this repo

- **Tasks**: `just` is the interface. The root `Justfile` holds dev, sources, Drive, testimony and interrogatory recipes; each report's `Justfile` renders.
- **Dependencies**: Python with `uv add <package>` (never `pip install`); legacy R via `DESCRIPTION` Imports, then `just install`.
- **New report**: `just new-report`; name it `state_topic` (e.g. `ny_aeba_grid`), reusing topic names across states.
- **Rendering**: `just render` from the report directory (snapshots a baseline, inlines SVGs, output in gitignored `docs/`). Never stock `quarto render` / `quarto preview`. Previewing, checking output and the freeze-cache trap are the `render-preview` skill; Word, InDesign and publishing are the `report` skill; `just testimony` and `just interrogatories` are their skills.
- **Quarto extensions**: never `quarto add` or create `_extensions/` in a report; reference the Lua file under `lib/quarto_extensions/` from `_quarto.yml` (see `context/code/quarto_extensions.md`).
- **Shared code**: read [`lib/README.md`](lib/README.md) before writing a helper; it probably exists. When you add or change a module under `lib/`, update its row there.
- **Compute contexts**: Mac laptops, and devcontainers via DevPod (local Docker or EC2 in `us-west-2`). Context affects S3 latency. Refresh AWS credentials with `just aws`.
- **Library docs**: before writing code against a library (plotnine, polars, Great Tables, Quarto), look it up with Context7; don't trust training data for APIs or Quarto syntax.

## Definition of done

- `just check`: lock validation and pre-commit (ruff, ruff-format, ty, whitespace, YAML/JSON/TOML, files over 600 KB, merge markers, this file's size cap).
- `just test`: pytest. Add or extend tests for new or changed behavior.
- `just render` after any change to a report, and look at the result.
- Commits, PRs and Linear issues follow the `pull-request` and `linear-issue` skills (PR titles start with `[project_code]`).

## Sources and citations

- **Zotero is written only through `ingest-source`** (`just sources-ingest <card.yaml>`). Never create or edit Zotero items, DocumentCloud documents or the `pub` repo any other way. To find candidate sources, use `discover-sources` (it never writes to Zotero).
- **Never edit `reports/references.yaml`**; it is regenerated by `just sync-bib` (internals: `context/code/sources_architecture.md`). If a cited key is missing, tell the user so they can add the source; don't add, remove or change entries yourself.
- **Pinpoints come from `just sources-cite`**, never from guessing or counting (the `writing` skill has the rule).
- **Source PDFs aren't committed**: `just fetch-source <citekey>` downloads one next to its extract. Every file under `context/sources/` has one row in `context/README.md`; ingest writes it, so add or fix the row yourself only when you move a source file by hand.
- **Files only a browser can fetch**: don't build your own proxies or workarounds; follow the ladder in `.claude/skills/discover-sources/browser-handoff.md`, and check every result (a decoy page saved as `.pdf` is a failure). Tell the user only when they have to act (a "Verify you are human" box, a verification question, terms, a download form, a login) or a file needs Claude in Chrome: say which site and what to do, as soon as you hit it. Never click a verification checkbox, answer a verification question, accept terms, enter personal details, pass a token into a page, or try to get past a CAPTCHA, login or paywall.
- **Pending sources**: a session-start hook (`.claude/hooks/sources-pending.sh`) adds a note when Zotero items are saved but not ingested. Mention it to the user once, at a natural point, and offer the `ingest-source` skill; don't start ingesting without their say-so.

## Rules that always apply

1. **Never hardcode a computed value in prose.** Numbers in narrative come from inline expressions over exported report variables.
2. **Analysis in notebooks, narrative in `index.qmd`.** Embed figures with `{{< embed >}}`; never copy chart code into `index.qmd`.
3. **The voice core** (the full voice is the `writing` skill): "would", never "will", for modeled outcomes; exact numbers, never "significant" or "many" without one; active voice for findings ("We find"); a sentence telling the reader what to look for before every figure; the finding first, the methodology in the appendix; no academic prose.
4. **Charts**: plotnine with `+ theme_switchbox()` and `SB_COLORS`; the only per-plot theme overrides are `figure_size` and `legend_position`. Test plot changes on real data and look at the image before editing a notebook (the `chart-review` skill).
5. **Embeds**: display GT tables with `lib.quarto.display_gt` and raw matplotlib figures with `display_figure` in cells meant for `{{< embed >}}`.
6. **Don't commit** `data/`, `cache/` or a report's `docs/`.
7. When adding or removing files under `reports/`, update `_quarto.yml`'s render list.
8. Use a skill when the task matches its description, and read its `SKILL.md` in full before starting.

## Skills

Skills live in `.claude/skills/<name>/SKILL.md` (frontmatter plus instructions, optional supporting files beside it). The harness lists their names and descriptions; when a task matches one, read it in full rather than rediscovering its URLs, commands or pitfalls.

Writing is layered. The `writing` skill is the base Switchbox voice. Each kind of document has a skill that builds on it and overrides it where they differ: `report`, `expert-testimony` (and `interrogatory-response`, which follows testimony), `memo`, `doc-style` (Docs and Word), `copy-edit`.

Add a skill when a workflow is repeated, non-obvious (multiple steps, jurisdiction-specific URLs, known pitfalls) and stable enough to document. Put procedures in skills and reference material in `context/`; never put a skill under `context/`. PUC document skills follow one pattern: a jurisdiction-specific fetch, then `ingest-source`, with the extraction quality bar in `.cursor/commands/extract-pdf-to-markdown.md`; add one per jurisdiction when fetch paths differ materially.

## Quick reference

| Command                | Where      | What it does                                  |
| ---------------------- | ---------- | --------------------------------------------- |
| `just install`         | Root       | Set up the dev environment                    |
| `just check`           | Root       | Lint, format, typecheck, size checks          |
| `just test`            | Root       | Run pytest                                    |
| `just new-report`      | Root       | Create a report from the template             |
| `just aws`             | Root       | Refresh AWS SSO credentials                   |
| `just sources-pending` | Root       | List Zotero items waiting for ingest          |
| `just render`          | Report dir | Render HTML (baseline snapshot, SVG inlining) |
| `just draft`           | Report dir | Render DOCX for review                        |
| `just typeset`         | Report dir | Render ICML for InDesign                      |
| `just publish`         | Report dir | Copy to root `docs/` for GitHub Pages         |
| `just diff`            | Report dir | Diff the render against the baseline          |
| `just clean`           | Either     | Remove generated files and caches             |
