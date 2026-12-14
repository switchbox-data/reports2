# Research

Where to look, how to read, and how to check, for a memo. Read [`SKILL.md`](SKILL.md) first. Most of this file came
from what worked, and what went wrong, while researching the
[water heater memo](../../../context/memos/2026-12-09_doe_water_heater_standard.md).

## Before searching

1. **List the premises** in the request and the facts every answer depends on (the rule exists, it is final, it
   applies to X, it takes effect on Y). Each is a research task.
2. **Check our library:** `context/README.md` (memos, domain notes, source extracts), `context/sources/<project>/`,
   and `reports/references.yaml`. An extract we already hold is faster and already page-marked.
3. **Run the `discover-sources` skill's steps 1–4** (pin down the request, search, download to the inbox with its
   `PURPOSE.md` and `candidates.json`, and check every candidate against the library with `just sources-dedupe`). Its
   step 5 triage table and step 6 hand-off become the memo's evidence checkpoint (workflow step 6 in `SKILL.md`),
   which shows the same information arranged by question. Keep searching and downloading as the research turns up new
   leads; every candidate goes through the same inbox and check.

## Where to look

Search with the `discover-sources` skill: its [`where-to-look.md`](../discover-sources/where-to-look.md) covers federal
rules, legislation, courts, state proceedings and research by kind, and its steps download, record and check each
candidate against the library. Beyond that, for a memo:

- **Federal Register pages are the pinpoint** for a federal rule ("89 FR 37834"); download the rule from govinfo.gov.
- **"No challenge found"** from a web search alone is weaker than from a docket search. Say which you did.

## How to read

- **Download and extract** long documents rather than reading them through a fetch tool: save the PDF to the inbox
  and extract its text (`uv run --no-project --with pypdf python -I <your script> <pdf>`, with the script outside the
  inbox). Search the text for the numbers and passages you need, and record the printed page. Final pinpoints come
  from the library extract after ingest ([`citations.md`](citations.md)); this is for finding things.
- **Summarizing fetch tools.** Some web tools (WebFetch among them) return a model-written summary of a page, not its
  text. A page read that way counts as "summary" in your source log. Never quote from it, and do not rely on a number
  from it alone: for any figure or quotation the memo uses, get the page text itself (download it, or open it in a
  browser) or find the figure in another source you read directly. Mark such sources "read through a summarizing
  tool" in Sources.
- **Long primary documents.** For a 169-page rule or a 500-page technical support document, read the summary and every
  section you cite, and record which. Go to the underlying analysis (technical support document, workpapers) when the
  memo's answer depends on the assumptions behind a number, not just the number.
- **Blocked sites.** A site that blocks the server is usually reachable through the Positron Viewer: follow the ladder
  in [`browser-handoff.md`](../discover-sources/browser-handoff.md) without asking, and tell the user only when they
  have to act (a verification checkbox, a login) or a file needs Claude in Chrome.
- **Paywalls.** Do not work around them. List what you could not reach, with its address, and say what the user would
  need (their own login in the Viewer, or a library copy).

## How to check

- **Every number and date against the primary document.** Secondary sources often get them wrong. In the water heater
  research, a market transformation report cited the rule with the wrong Federal Register page and date, and
  contractor sites gave the wrong size cutoff for the small-tank exemption.
- **Search summaries conflate related things.** A search engine's answer may merge two rules, two dockets or two bills
  with similar names (the consumer water heater rule and the separate gas tankless rule, for instance). Confirm each
  fact in the document it belongs to.
- **Status to the present.** For every fact about a rule, docket, bill or program, search for anything dated after
  your source: delays, stays, repeals, amendments, court rulings, new filings, enforcement policies.
- **Absence claims.** "DOE has not proposed to reopen the rule" is a finding only if you say what you searched (all DOE
  Federal Register documents since January 20, 2025 matching "water heater") and what you could not (a later regulatory
  agenda).
- **Disagreement.** For each claim that matters, look for who disputes it: opposing comments in the docket, the other
  parties' testimony, critics in the literature.

## The source log

Keep it as you go, one line per source:

```text
title | issuer | date (or "accessed YYYY-MM-DD") | URL | used for | read: full / part (which) / summary / summarizing tool
```

It becomes the Sources section and the "How this memo was made" note, and it is what a reviewer checks first.
