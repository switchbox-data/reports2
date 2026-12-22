# Where to look

Where to search for each kind of source, used by step 2 of [`SKILL.md`](SKILL.md). Prefer the primary document over
anything written about it. Most of this came from researching the DOE water heater memo
(`context/memos/2026-12-09_doe_water_heater_standard.md`); add to it as other searches teach us more.

## Federal rules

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

## Legislation

- **Federal bills:** congress.gov for text, status and actions; CRS reports (congress.gov, "CRS Products") for
  neutral analysis; committee websites for hearing records and posted drafts.
- **State bills and laws:** the legislature's own site for enacted text and status; the state administrative code for
  the agency rules that implement them.

## Courts

- **Petitions for review and lawsuits:** CourtListener (including RECAP for federal dockets), the court's own
  opinions page, and news coverage. Say which you searched; "no challenge found" from a web search alone is weaker
  than from a docket search.

## State regulatory proceedings

- The state skills fetch docket filings: `mdpuc-documents`, `njbpu-documents`, `orpuc-documents`, `ctpura-documents`,
  `copuc-documents`.
  For other states, start at the commission's e-filing system and search by docket number.
- Read the utility's filing, staff's position, the interveners' testimony and the commission's order, not a summary of
  the case.

## Research and analysis

- National labs (Berkeley Lab, NREL), ACEEE, RAP, Brattle, RFF, state energy offices, market transformation groups
  (NEEA, CalMTA), and academic work through OSTI and Google Scholar.
- Industry data (AHRI shipments, EIA forms) for market size and trends.
- Advocacy and industry positions: their own comments and filings first, press statements second.
