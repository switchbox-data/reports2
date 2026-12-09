# Research

Where to look, how to read, and how to check, for a memo. Read [`SKILL.md`](SKILL.md) first. Most of this file came
from what worked, and what went wrong, while researching the
[water heater memo](../../../context/memos/2026-12-09_doe_water_heater_standard.md).

## Before searching

1. **List the premises** in the request and the facts every answer depends on (the rule exists, it is final, it
   applies to X, it takes effect on Y). Each is a research task.
2. **Check our library:** `context/README.md` (memos, domain notes, source extracts), `context/sources/<project>/`,
   and `reports/references.yaml`. An extract we already hold is faster and already page-marked.
3. **Set up an inbox** following the `discover-sources` skill: download candidates into
   `~/.cache/switchbox_sources/inbox/<YYYY-MM-DD>_<topic>/` with its `PURPOSE.md` and `candidates.json`. Within a memo,
   the de-duplication run is optional, and the triage table and ingest hand-off wait until delivery: list the sources
   worth keeping in your final report rather than stopping mid-research to ask.

## Where to look

### Federal rules

- **The rule itself, from govinfo.gov** (the Federal Register PDF), not the agency's press release or the eCFR.
  Cite Federal Register pages ("89 FR 37834"): they are stable pinpoints.
- **Everything the agency has published since:** the Federal Register API, filtered by agency, term and date, e.g.
  `https://www.federalregister.gov/api/v1/documents.json?conditions[agencies][]=energy-department&conditions[term]=water+heater&conditions[publication_date][gte]=2025-01-20`.
  Read the titles and abstracts of every hit; open the ones that touch the rule.
- **What the agency plans:** the Unified Agenda on reginfo.gov (search by RIN; the XML files list every entry). Note
  which edition you read; a later one may exist.
- **The docket** on regulations.gov: comments, the technical support document, the economic analysis.
- **Repeal by Congress:** for rules near the end of an administration, check the Congressional Review Act lookback
  date (CRS publishes it) and whether a disapproval resolution was introduced or passed (congress.gov).

### Legislation

- **Federal bills:** congress.gov for text, status and actions; CRS reports (congress.gov, "CRS Products") for
  neutral analysis; committee websites for hearing records and posted drafts.
- **State bills and laws:** the legislature's own site for enacted text and status; the state administrative code for
  the agency rules that implement them.

### Courts

- **Petitions for review and lawsuits:** CourtListener (including RECAP for federal dockets), the court's own
  opinions page, and news coverage. Say which you searched; "no challenge found" from a web search alone is weaker
  than from a docket search.

### State regulatory proceedings

- The state skills fetch docket filings: `mdpuc-documents`, `njbpu-documents`, `orpuc-documents`, `ctpura-documents`.
  For other states, start at the commission's e-filing system and search by docket number.
- Read the utility's filing, staff's position, the interveners' testimony and the commission's order, not a summary of
  the case.

### Research and analysis

- National labs (Berkeley Lab, NREL), ACEEE, RAP, Brattle, RFF, state energy offices, market transformation groups
  (NEEA, CalMTA), and academic work through OSTI and Google Scholar.
- Industry data (AHRI shipments, EIA forms) for market size and trends.
- Advocacy and industry positions: their own comments and filings first, press statements second.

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
- **Paywalls and blocked sites.** Do not work around them. List what you could not reach, with its address.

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
