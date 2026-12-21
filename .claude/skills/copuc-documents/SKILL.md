---
name: copuc-documents
description: >-
  Finds and fetches Colorado Public Utilities Commission (Colorado PUC) E-Filings
  documents (advice letters, tariffs, testimony, hearing exhibits, executable
  workbook attachments, protests, settlements, statements of position, decisions)
  from dora.state.co.us/pls/efi, as a fetch step for the discover-sources skill.
  Use when discover-sources (or the user) needs documents from the Colorado PUC, a
  Colorado proceeding number like 26AL-0232E, 25A-0044EG or 23A-0392EG, a Colorado
  decision number like C25-0183 or R24-0685-I, Xcel Energy / Public Service
  Company of Colorado or Black Hills Colorado filings, or Trial Staff, UCA, WRA,
  SWEEP or Sierra Club testimony in Colorado.
---

# Colorado PUC documents

Find and download Colorado Public Utilities Commission filings and decisions. This skill is a **fetch subroutine of
`discover-sources`**: it downloads into the discovery run's scratch inbox and nothing else. A document it downloads is
only a _candidate_: `discover-sources` de-duplicates it, records it in `candidates.json` and puts it in the triage
table, and only approved candidates go on to `ingest-source`. Never write to Zotero, DocumentCloud, Drive or the repo
from here.

The E-Filings site (`https://www.dora.state.co.us/pls/efi/`) needs **no login, no browser and no workaround**: plain
HTTP with a browser-like User-Agent works from the dev server (checked 2026-12-21). The helper script uses only the
standard library. Page layouts, URL patterns and quirks are in [`reference.md`](reference.md).

## Before you start

1. You are normally here from step 2 or 3 of `discover-sources`, which has pinned down what the sources are for. Keep
   that purpose in view: a rate case holds 700 to 3,000 documents, and it decides which are worth downloading.
2. Identify what you have: a **proceeding number** (`26AL-0232E`), a **decision number** (`C25-0183`), a filing id
   (`G_835378`), a document id (`1069041`), or a topic only.
3. A topic with no proceeding number: web search finds it ("Colorado PUC Black Hills rate case proceeding number"), and
   the PUC's own pages list the big ones (`puc.colorado.gov/electric-rate-cases`). Never trust a search engine's
   summary of a filing. Download and read the PDF.

## How proceeding numbers read

`26AL-0232E` is year `26`, type `AL` (advice letter: a tariff filing, which is how rate cases start), sequence `0232`,
industry `E` (electric; `G` gas, `EG` both). `A` is an application (clean heat plans, resource plans, projects), `M`
a miscellaneous docket, `R` a rulemaking, `I` an investigation. Decision numbers start with `C` (Commission) or `R`
(recommended decision by an administrative law judge), then year and sequence; a trailing `-I` means interim
(procedural). The final decision in a rate case has no `-I`.

## Fetching

```bash
S=.claude/skills/copuc-documents/scripts/fetch_copuc.py

# Every document row in a proceeding: date, filing id or decision id, type, party, title.
# Big dockets take 30-60 s. --match is a regex on the title, --type on the document type,
# --party on the filing party, --since/--until are YYYY-MM-DD.
uv run python $S docket 26AL-0261E
uv run python $S docket 24AL-0275E --match "heat pump|electrif" --json
uv run python $S docket 24AL-0275E --type "Decision"
uv run python $S docket 24AL-0275E --type "Testimony" --since 2024-10-01 --until 2024-10-31

# The documents in one filing: doc id, type, title, original file name, size.
# Workbooks are the "Executable Attachment" rows (.xlsx).
uv run python $S filing G_835378

# One decision: number, mailed date, type, doc id.
uv run python $S decision 31746

# Rows expanded to documents with their doc ids (one request per filing, so filter first).
uv run python $S docs 26AL-0261E --match "Klingeman|DSK"

# Download by doc id into the discovery inbox. Files are named copuc_<docid>_<original name>.
uv run python $S fetch 1069041 1069044 -o ~/.cache/switchbox_sources/inbox/<YYYY-MM-DD>_<topic>/
```

`fetch` prints one JSON line per file with `looks_like` (`pdf`, `zip/xlsx`, `other`) and `ok`. Check them: a PDF that
does not start with `%PDF-` is a failure, not a file.

**Workbooks come back as PDF prints.** A filing lists its "Executable Attachment" with an `.xlsx` original name, but
the public site serves a PDF rendition of every sheet (checked 2026-12-21 on document 1069044: listed as `.xlsx`,
served as a 118-page `application/pdf`, on every endpoint tried). The values are there; the formulas and tab names
are not. Record such a file as a PDF print of the workbook, tell the user the native file is not public, and say who
could supply it (the filing party, or a party to the proceeding, who receive executables through the E-Filings
service list).

## Finding the documents that matter in a rate case

- **Rounds of testimony** are easiest to find by date. The utility's direct testimony carries the proceeding's open
  date; answer testimony (interveners and Trial Staff), rebuttal (utility) and cross-answer (interveners answering each
  other) follow the dates in the interim decision that sets the procedural schedule (`--type Decision`, look for
  "Establishing Procedural Schedule").
- **Hearing exhibit numbers** identify the party: the utility's start at 100, and each other party gets its own
  block, which differs from case to case (in 24AL-0275E Trial Staff had the 500s, Energy Outreach Colorado the 600s
  and Western Resource Advocates and Sierra Club the 1100s; in 26AL-0232E the UCA had the 300s, Trial Staff the 400s
  and Energy Outreach Colorado the 700s). Attachments carry the witness's initials (`DSK-2`).
- **Party names are unreliable.** Trial Staff files as "Colorado Public Utilities Commission". Coalitions file under
  their law firm, one member's name, or "Unknown" (Western Resource Advocates and Sierra Club in 24AL-0275E; even
  a utility's rebuttal can list as "Unknown"). Search titles, not only `--party`.
- **Not everything listed is public.** Highly confidential documents (rate design workbooks, load studies) appear
  in a filing with no document id. Hearing transcripts have no filing id: `docket --type Transcript` lists them as
  `doc:<id>` (fetch that id) or `no-public-file` (a confidential session). Say so in the triage table
  instead of dropping them silently.
- **The outcome** is the last non-interim Commission decision (`C25-0183`), then any decision on applications for
  rehearing, reargument or reconsideration ("RRR"), then the utility's compliance advice letter, which may sit in a
  **new** proceeding number. Always check for all three.
- **An advice letter nobody suspends** has no decision approving it: it takes effect by operation of law on its
  effective date, and the proceeding's status reads "Effective". Protests are in the listing as "Objection/Protest".
- **Positions** are stated most compactly in each party's Statement of Position (the post-hearing brief), and
  settlements appear as "Settlement Agreement" with testimony in support.

## Handing back to discover-sources

For each downloaded file record in `candidates.json`: `title` as printed, `issuer` (the filing party; for testimony
the party the witness testifies for), `date` (the Submitted date for a filing, the Mailed Date for a decision),
`docket` (the proceeding number), and `source_url`
`https://www.dora.state.co.us/pls/efi/efi.show_document?p_dms_document_id=<id>&p_session_id=`. Then run
`just sources-dedupe` on each, as `discover-sources` step 4 says.

For ingest, the commission's name is "Colorado Public Utilities Commission" with short form "CO PUC" (not "CPUC",
which is California's), and titles follow `Docket <proceeding number>: <title>`.
