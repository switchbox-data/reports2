# Source metadata conventions (Zotero)

How items in the Switchbox Zotero group library are named and keyed. `reports/references.yaml` is a faithful mirror of the **Reports** and **Memos** collections (see "Bibliography" in `sources_architecture.md`), so anything wrong in a citation is fixed here, in Zotero, and regenerated with `just sync-bib`. Source ingest and any bulk library edit follow this document; the citation-key rule is implemented once, in `lib/sources/citekeys.py`.

## Storage

- **Organization author:** the full name as a single-field Zotero creator ("Massachusetts Department of Public Utilities").
- **Short form:** one line in Extra, `tex.shortauthor: MA DPU`. It renders in body citations ("MA DPU (2024)") and after the full name in the bibliography. Organizations that don't use one have no line.
- **Citation key:** one line in Extra, `Citation Key: madpu_Docket23150Order_2024`. Only items with this line reach `references.yaml`. Keys are assigned once (by the cleanup, or by ingest after the details card is approved) and never regenerated. Better BibTeX is not used; Zotero's native Citation Key field is left empty.
- **Publisher and institution:** full names, and only when they name a different organization from the author (the venue, the agency a filing went to, the lab that published a person's paper). A publisher that repeats the author is removed.
- **People:** two-field creators (last name, first name). A person stored as one field is split.

## Choosing the full name

- The **entity that issued the document**: the operating company that filed it, not its parent.
- Its **most recent name**, on every item regardless of publication date (NREL's 2018 reports and its 2026 CAIRO release are both "National Laboratory of the Rockies"). This applies to the same continuing organization under a new name; a document issued by a company later absorbed into a different company keeps its original issuer.
- A **subsidiary of a branded parent** is named **parent brand + territory** ("National Grid Upstate", "Eversource Connecticut") where the parent markets it that way; otherwise the company's own name, without "d/b/a". See the subsidiary table below.
- Drop a leading "The" and trailing "Inc.", "LLC", "Ltd." and "plc". Keep "Company" and "Corporation" when they are part of the name. Use "&" or "and" as the organization does.
- Correct typos and wrong names from the document or the organization's website, never from other spellings in the library.
- **Consultant reports:** the consultant that prepared the report is the author; the client (agency or utility) goes in publisher or institution ("Prepared by ICF for NYSERDA" gives author ICF, institution NYSERDA). An **auditor** is not an author: audited financial statements belong to the company that issued them.
- **Joint filings** (joint proposals, settlements, joint reports): the filing utilities are the authors, one creator each; the commission is only the venue.
- **Material covering several operating companies** gets one creator per operating company, even when it is branded with the parent's name.
- **Governments:** "State of New York", "State of Maryland" and so on for the state itself; "Office of the Governor of New York" (or Maryland) for documents explicitly from the governor.
- **Websites and programs** are authored by the organization that runs them (Energize Connecticut by Eversource Connecticut; cleanheat.ny.gov by NYSERDA). Sites with no named operator (Wikipedia, RapidTables) keep the site name as author.

## Choosing the short form (in priority order)

1. **The organization's own abbreviation**: its website, or the term the document defines ("Niagara Mohawk Power Corporation d/b/a National Grid ("NiMo" or the "Company")"). Record the evidence.
2. **Common usage** where it clearly serves readers better (ConEd).
3. **A state prefix** for generic agency abbreviations (DPU, PSC, PUC, DEP, DEC, DPS, BPU): "<state> <abbreviation>" with a space, as in MA DPU, NY PSC, RI PUC, MD PSC, NJ BPU, NY DEC. Distinctive names keep their own form (NYSERDA, NYISO, CT DEEP, ISO-NE). Bare "DPU", "PSC", "PUC", "DEC" and "DPS" are never valid. An agency's own state-bearing abbreviation beats the rule: RIPUC, PURA (Connecticut) and CPUC, not RI PUC, CT PURA or CA PUC. An agency whose name many states share also takes the state in its full name: "Pennsylvania Office of Consumer Advocate" (PA OCA).
4. **No short form** if the organization doesn't use one. Never invent one ("BGC" and "BUG" fail this test).
5. A short form may be a **short name** rather than an acronym ("Boston Gas", "Nantucket Electric", "Chicago").
6. **One short form, one full name.** `sync-bib`'s checks enforce this.

## Sub-units, several organizations, organizations with people

- **Sub-units:** use the most specific unit named as author. ICC Staff is not the ICC; NY DPS is not NY PSC; EIA is not DOE. Series, programs and websites ("Today in Energy", "Mass Save", "Mass.gov") are not organizations.
- **Organization plus named people** (a utility's testimony listing its witnesses): the item takes the organization's short form; the witnesses still appear in the bibliography. An item whose first author is a person has no short form.
- **Several organizations:** one creator per organization. The item's short form joins theirs Chicago-style ("NYSEG and RG&E"; "NYSERDA et al." for four or more).
- **Organizations plus people** (mostly testimony): normalize the organization's name and set no short form.
- **Testimony** names the witness as the person author and the party they testify for as `publisher`: the utility for a utility witness ("Baltimore Gas and Electric Company" for BGE's Jennifer A. Karas), the intervenor for an intervenor witness. A consultant testifying for a utility still gets the utility as publisher, not the consulting firm, so readers see whose case it is. The commission is not the publisher; the `Docket <number>:` title already places the document in its proceeding. Panel testimony lists every witness on the panel. Testimony filed jointly by two companies lists both in `publisher`, separated by a semicolon.
- **Switchbox's own testimony** (a Switchbox witness, such as Juan-Pablo Velez) puts Switchbox first in `publisher`, then every party the witness testified for, separated by semicolons: "Switchbox; Conservation Law Foundation; Sierra Club". Switchbox comes first so our testimony can be found in the library across dockets; the parties follow so readers still see whose case it is.
- **Combined multi-witness files** (a petition bundling a dozen witnesses' testimony, an omnibus exhibit file of every party's testimony) have the filing company, or whoever compiled the file, as the author; the key witnesses are named in the index row. A witness's separately filed testimony still names the witness.
- **Information-request responses** are authored by the company that answered; the person who prepared the response is named in the index row, not as a creator.
- **Known collisions:** MA DPU versus RI DPUC; NY PSC versus MD PSC; "MPSC" means Maryland here and Michigan elsewhere (use MD PSC).

## Subsidiaries

Separate legal companies stay separate, in the full name and the short form. The parent is the author only of its own documents (10-Ks, corporate sites, investor material). Joint filings by two companies get one creator per company. "(verify)" means the short form still needs evidence from a filing or the company's website.

| legal company                                                         | parent                         | full name                                           | short form       | key part                        |
| --------------------------------------------------------------------- | ------------------------------ | --------------------------------------------------- | ---------------- | ------------------------------- |
| Niagara Mohawk Power Corporation                                      | National Grid                  | National Grid Upstate                               | NiMo             | `nimo`                          |
| The Brooklyn Union Gas Company                                        | National Grid                  | National Grid New York                              | KEDNY            | `kedny`                         |
| KeySpan Gas East Corporation                                          | National Grid                  | National Grid Long Island                           | KEDLI            | `kedli`                         |
| Massachusetts Electric Company                                        | National Grid                  | National Grid Massachusetts Electric                | MECo             | `meco`                          |
| Nantucket Electric Company                                            | National Grid                  | National Grid Nantucket Electric                    | NanCo            | `nanco`                         |
| Boston Gas Company (incl. former Colonial Gas)                        | National Grid                  | National Grid Massachusetts Gas                     | Boston Gas       | `bostongas`                     |
| New England Power Company                                             | National Grid                  | New England Power                                   | NEP (verify)     | `nep`                           |
| The Narragansett Electric Company                                     | PPL (National Grid until 2022) | Rhode Island Energy                                 | RIE              | `rie`                           |
| National Grid USA, National Grid plc                                  |                                | National Grid                                       | (none)           | `nationalgrid`                  |
| The Connecticut Light and Power Company                               | Eversource                     | Eversource Connecticut                              | CL&P             | `clp`                           |
| Yankee Gas Services Company                                           | Eversource                     | Eversource Connecticut Gas                          | YGC              | `ygc`                           |
| NSTAR Electric Company                                                | Eversource                     | Eversource Massachusetts                            | NSTAR Electric   | `nstarelectric`                 |
| NSTAR Gas Company                                                     | Eversource                     | Eversource Eastern Massachusetts Gas                | NSTAR Gas        | `nstargas`                      |
| Eversource Gas Company of Massachusetts (formerly Columbia Gas of MA) | Eversource                     | Eversource Gas Company of Massachusetts             | EGMA             | `egma`                          |
| Eversource Energy                                                     |                                | Eversource                                          | (none)           | `eversource`                    |
| Consolidated Edison Company of New York                               | Consolidated Edison            | Consolidated Edison Company of New York             | ConEd            | `coned`                         |
| Orange and Rockland Utilities                                         | Consolidated Edison            | Orange and Rockland Utilities                       | O&R              | `or`                            |
| Consolidated Edison, Inc.                                             |                                | Consolidated Edison                                 | (none)           | `consolidatededison`            |
| New York State Electric & Gas Corporation                             | Avangrid                       | New York State Electric & Gas                       | NYSEG            | `nyseg`                         |
| Rochester Gas and Electric Corporation                                | Avangrid                       | Rochester Gas and Electric                          | RG&E             | `rge`                           |
| Central Maine Power Company                                           | Avangrid                       | Central Maine Power                                 | CMP              | `cmp`                           |
| The United Illuminating Company                                       | Avangrid                       | United Illuminating Company                         | UI               | `ui`                            |
| Connecticut Natural Gas Corporation                                   | Avangrid                       | Connecticut Natural Gas                             | CNG              | `cng`                           |
| The Southern Connecticut Gas Company                                  | Avangrid                       | Southern Connecticut Gas Company                    | SCG              | `scg`                           |
| The Berkshire Gas Company                                             | Avangrid                       | Berkshire Gas Company                               | BGC              | `bgc`                           |
| Avangrid, Inc.                                                        | Iberdrola                      | Avangrid                                            | (none)           | `avangrid`                      |
| Public Service Electric and Gas Company                               | PSEG                           | Public Service Electric and Gas Company             | PSE&G            | `pseg`                          |
| PSEG Long Island LLC                                                  | PSEG                           | PSEG Long Island                                    | PSEG LI (verify) | `psegli`                        |
| Public Service Enterprise Group                                       |                                | Public Service Enterprise Group                     | PSEG             | `pseg`                          |
| Baltimore Gas and Electric Company                                    | Exelon                         | Baltimore Gas and Electric Company                  | BG&E             | `bge`                           |
| Potomac Electric Power Company                                        | Exelon                         | Potomac Electric Power Company                      | PEPCO            | `pepco`                         |
| The Potomac Edison Company                                            | FirstEnergy                    | Potomac Edison Company                              | PE               | `pe`                            |
| Central Hudson Gas & Electric Corporation                             | Fortis                         | Central Hudson Gas & Electric                       | CHG&E            | `chge`                          |
| Northern Illinois Gas Company                                         | Southern Company Gas           | Northern Illinois Gas Company                       | NICOR            | `nicor`                         |
| The Peoples Gas Light and Coke Company                                | WEC Energy Group               | Peoples Gas Light and Coke Company                  | PGL              | `pgl`                           |
| North Shore Gas Company                                               | WEC Energy Group               | North Shore Gas Company                             | NSG              | `nsg`                           |
| Ameren Illinois Company                                               | Ameren                         | Ameren Illinois                                     | AIC              | `aic`                           |
| National Fuel Gas Distribution Corporation                            | National Fuel Gas Company      | National Fuel Gas Distribution Corporation          | NFGDC            | `nfgdc`                         |
| National Fuel Gas Company                                             |                                | National Fuel Gas Company                           | NFG              | `nfg`                           |
| Corning Natural Gas Corporation                                       | Corning Natural Gas Holding    | Corning Natural Gas Corporation                     | CNGC             | `cngc`                          |
| Liberty Utilities (St. Lawrence Gas) Corp.                            | Algonquin (Liberty)            | Liberty Utilities (St. Lawrence Gas)                | (none)           | `libertyutilitiesstlawrencegas` |
| Liberty Utilities (New England Natural Gas Company) Corp.             | Algonquin (Liberty)            | Liberty Utilities (New England Natural Gas Company) | NEGC             | `negc`                          |
| Fitchburg Gas and Electric Light Company                              | Unitil                         | Unitil Massachusetts                                | FG&E             | `fge`                           |
| Unitil Corporation                                                    |                                | Unitil                                              | (none)           | `unitil`                        |

## Renamed organizations

- **NREL** is now the **National Laboratory of the Rockies** (NLR).
- **The Narragansett Electric Company** (National Grid until 2022) is now **Rhode Island Energy** (RIE).
- **Columbia Gas of Massachusetts** is now **Eversource Gas Company of Massachusetts**.
- **Rocky Mountain Institute** is now **RMI**; **Gas Technology Institute** is now **GTI Energy**. **Gannett Fleming** is now **GFT** (treated as a rename).

Report prose is not changed when an organization is renamed; only citations change.

## Titles

- **Utility-commission proceeding documents** (testimony, exhibits, orders, petitions, applications, comments, briefs, data responses, joint proposals, compliance filings, staff reports, notices, workpapers) are titled **`Docket <number>: <title>`**: "Docket 22-E-0317: Direct Testimony of Revenue Requirements Panel", "Docket 25-08: Order on Seasonal Heat Pump Rates".
- The number is the commission's own, **without** "Case", "D.P.U.", "No." or the state: `22-E-0317` (NY), `25-08` (MA), `26-05-10` (CT), `4770` and `25-45-GE` (RI), `25-0084` (IL), `9648` (MD), `CI-23-117` (MN). The label is always "Docket", whatever the commission calls it.
- A document filed in **several dockets** uses the first one listed on the document.
- The rest of the title is the document's own title, in title case, with the docket reference removed from it ("(Case 23-G-0627)", "for 25-E-0072", "D.P.U. 25-08"). A note that followed the number moves to the end: "Docket CI-23-117: Order Establishing Framework … (Gas IRP)".
- An exhibit or information-request response with no title of its own gets one built from its label: "Docket 23-80: Response to DPU-Common 3-5", "Docket 25-55: Exhibit ES-HP-2, Heat Pump Rate Design Model".
- Tariff sheets, annual reports, SEC filings and other documents not filed in a proceeding keep their own titles. A tariff's own number ("R.I.P.U.C. No. 2096", "PSC No. 10") is not a docket.
- **No titles in ALL CAPS.** A title typed in capitals (as on many filings and tariff sheets) is written in title case: "Rate RSH (Residential Service Heating)", "Supplemental Filing of The Brooklyn Union Gas Company d/b/a National Grid NY …". Acronyms and codes stay in capitals (GAAP, FERC, PURA, NY, LIHEAP, RSH, R-3: a built-in list, organizations' short forms, and any word the library writes in capitals inside an otherwise lower-case title), as do brands written that way (ENERGY STAR), and a run of three or more words in capitals inside a mixed title is rewritten too, organization names keep their own spelling (KeySpan), "d/b/a" stays lower case, and short words (of, and, the, for, to, into) are lower case except first or after a colon.

## Citation keys

Format: `{author}_{title}_{year}{suffix}`, implemented in `lib/sources/citekeys.py` (`propose_key`, `assign_keys`).

- **Author part**, from the first creator (authors, then editors, then other types): an organization's short form, lowercased and stripped to `a-z0-9` (MA DPU gives `madpu`, ISO-NE `isone`, CL&P `clp`, O&R `or`); else its squashed full name (`bostongascompany`); for several organizations, the first one's part only; for a person, the family name, folded to ASCII with spaces, hyphens and apostrophes removed (Pérez-Arriaga gives `perezarriaga`). Every item needs a reviewed author; there is no anonymous fallback.
- **Title part:** Better BibTeX's `shorttitle(3,3)`: the first three words of the full title that aren't stop words, with "." and "&" removed between letters or digits, hyphens and apostrophes removed inside words, and each word's first letter uppercased ("Docket 23-150: Order" gives `Docket23150Order`).
- **Year part:** the 4-digit year of the item's date, or `nd` when no date can be found.
- **Collisions:** items with the same base key are ordered by date (missing dates last), then title, then Zotero item key, and take the base, then `a`, `b`, ..., `z`, `aa`. Once keys are locked, a new item takes the next free key; existing keys never shift.

The cleanup computed every key from scratch from the reviewed metadata, then locked it. After that, a key changes only by a deliberate edit of its `Citation Key:` line, with every citation of it updated in the same commit.

## Item types

Choose the Zotero item type by the kind of document. The library today (excluding attachments, notes and annotations) is mostly `document` (440), `report` (316), `journalArticle` (212), `webpage` (94), `newspaperArticle` (50) and `dataset` (30), with a few `blogPost`, `preprint`, `presentation`, `book` and `thesis`; ingest files new sources under the types in this table (`lib/sources/metadata.py`, `ITEM_TYPES`).

| Document class                                                                                                                    | Item type                                                    | Publisher field (card `publisher`)                    |
| --------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------ | ----------------------------------------------------- |
| Commission orders, testimony, exhibits, petitions, briefs, comments, data responses, compliance filings, tariffs, joint proposals | `document`                                                   | `publisher` (rarely needed)                           |
| Studies and consultant reports, marginal cost of service studies, agency and lab reports, annual reports                          | `report`                                                     | `institution`                                         |
| Workpaper workbooks (`.xlsx`, `.xlsm`) and data files that are sources                                                            | `dataset`                                                    | `repository`                                          |
| Journal articles                                                                                                                  | `journalArticle`                                             | `publisher` (journal in `container`)                  |
| Working papers, arXiv and SSRN preprints                                                                                          | `preprint`                                                   | `repository`                                          |
| Books; theses; conference papers; presentations                                                                                   | `book`; `thesis`; `conferencePaper`; `presentation`          | `publisher`; `university`; `publisher`; `meetingName` |
| Web pages, blog posts, news and magazine articles                                                                                 | `webpage`, `blogPost`, `newspaperArticle`, `magazineArticle` | `publisher` (site in `container`)                     |

Orders, testimony, exhibits and tariffs are `document` (not `report`) because they are items in a proceeding, not standalone publications. A study filed in a docket (an MCOS study attached to testimony) is still a `report`: the docket goes in its title and the `Docket:` Extra line. A workbook is `dataset` even when it is an exhibit of a filing; a workbook that is the only form of an exhibit is still a `dataset`.

## Information requests and their responses

Discovery comes in sets: a party serves a set of numbered questions (interrogatories, information requests, data requests), and the utility answers each one. How the answers reach the docket varies by commission. Connecticut PURA posts every answer as its own PDF; in Maryland, BGE filed each CCAN set as one document. Check the docket before assuming either. Whatever the filing format, the library keeps **one item per set**, not one per answer.

This rule was adopted in November 2026 for Connecticut Docket 26-05-10. Per-answer items already in the library from other dockets (the Massachusetts DPU responses, for example) stay as they are unless someone decides to merge them; apply the rule to new ingests.

- **Responses:** one item for each set of questions as the party served it, so the answers line up with the request document they answer. Choose the file in this order:
  1. The commission's own document for the set, when it has one.
  2. A compilation the utility filed later, for convenience (Eversource files `<Party> Set <n>_COMBINED.pdf` on the PURA docket), as long as it reproduces the answers exactly and covers that set. If a compilation spills into another set (Eversource's "CLF-SC Set 1" compilation also carries the second set's CLF-SC-021 to 023), keep only the pages for this set; the other set's answers belong to its own item.
  3. Otherwise, merge the per-answer PDFs from the response filing or filings, in question order.

  Title: `Docket <number>: Responses to <first label> to <last label>` ("Docket 26-05-10: Responses to CLF-SC-024 to CLF-SC-035", "Docket 9888: Response to CCAN Data Requests 1-1 to 1-11"). Author: the company that answered. Date: the filing date of the answers, not of a later compilation; when the item's file is a compilation, the front matter's `context` says so and gives both dates.
- **Requests:** one item for each set of questions, authored by the party or parties that served it, titled with the document's own heading ("Docket 26-05-10: Conservation Law Foundation and Sierra Club's Third Set of Interrogatories") and dated by its certificate of service.
- **Kept separate:** attachments filed as their own files (workbooks, and documents such as a planning guide attached to an answer), each its own item titled from its label ("Docket 26-05-10: Response to CLF-SC-023, Attachment 1, Distribution System Planning Guide"); and supplemental or revised answers filed later (PURA's `SP01`, `RV01`), each its own item.
- **Citations still name the answer.** Testimony and reports cite the individual answer by its number, and the page within it, as the commission does (`Eversource Response to Interrogatory OCC-25`, `Interrog. Resp. OCC-157, Att. 1` in PURA decisions); testimony follows `.claude/skills/expert-testimony/citations.md`. The set's citation key and short link carry the citation to the document. Each answer's pages restart at 1, so a page pinpoint is always given with the answer number.
- **Extracts** of a set put a heading at each answer (`## CLF-SC-024`) so an answer can be found and quoted on its own.

## Which date to use

The date on the card is the date the document **took its present form**, as printed on it:

- **Orders, decisions, notices:** the issue date, not the date the proceeding opened.
- **Testimony, exhibits, petitions, comments, data responses:** the filing date (or the document's own date if no filing date is printed).
- **Tariffs and compliance tariffs:** the effective date printed on the sheet, not the filing date.
- **Workbooks:** they print no date, so the filing date, or the date of the information-request response they are attached to.
- **Studies and reports:** the publication date; for a report with a revision, the date of the revision cited.
- **Papers:** the date of the published version (not the preprint's).
- **Web pages:** the page's own published or last-updated date, if printed; `access_date` records when it was captured. If none is printed, infer one from the page (a dated file it links to, a "last updated" in the markup, HTTP headers, the Wayback Machine's first capture) and say on the card how confident you are. If nothing supports an inference, use the access date. The snapshot shows the page as it was on that day, which is what a citation of a web page needs. Never leave `date` empty (the key would end in `nd`).

Use `YYYY-MM-DD` when the day is printed, else `YYYY-MM` or `YYYY`. Never take a date from a filename or the Zotero "added" time.

## Docket field

The docket number goes in the **title** for every proceeding document (`Docket 25-55: ...`; see Titles). Beyond the title:

- Every item type also stores it the same way, as a `Docket: <number>` line in Extra (the card's `docket` field fills it). Zotero has no docket field shared by `document`, `report` and `dataset`, and `reportNumber` would print the number a second time in the bibliography, so Extra is the one consistent, searchable place. `sync-bib` strips the line, so it never reaches `references.yaml`.
- The extract's front matter (`docket:`) and a workbook's stub repeat it for agents reading the repo.
- A card with `docket` set must have a title that starts `Docket <that number>:`; ingest refuses a card where they disagree.
- A document that doesn't print its docket number, or prints it incompletely, takes it from the commission's filing-system listing for that document; the card says so.

## Index rows and descriptions

The card's `index_row` becomes the source's row in `context/README.md`; `folder_row` fills the folder README's cells after the file name (its "What it is and why it is here" cell carries the same text as `index_row`).

Every source's index row answers three questions, in this order, in two or three sentences and at most 70 words (figures, page ranges and party lists go in the front matter's `contents`, not the row). A document rarely makes sense on its own: someone made it for a reason, for someone, often in answer to something else.

1. **Context: why it exists.** Who made it, for whom, and what prompted it: what it responds to or sets in motion.
   - A docket document: who filed it and what it answers, naming the sub-conversation (the IR set, the rebuttal round, the compliance step after an order) and the document it answers, by exhibit or IR number when there is one. "Eversource's answer to DOER's first information request (DOER-1-2), which asked for the rate model rerun with summer held at R-1 rates", not "Alternate run of the rate model".
   - A study or report: who commissioned it and why (a legislative mandate, a program evaluation, a utility's planning requirement).
   - A paper: the question it set out to answer and the debate it joins.
   - A dataset or web page: who publishes it, for what purpose.
2. **Contents: what is in it, broadly.** The sections, sheets, exhibits or tables that matter, and their scope.
3. **Why it's here: what we might use it for.** Infer this from what Switchbox does (heat pump rate design, cost allocation, bill impacts, rate case testimony) and from why the source was collected; for the 2026 heat pump rate docket collection, that is how other utilities actually designed their heat pump rates and identified or sized heat pump customers (see `hp_rate_docket_staging/BRIEF.md`). Say what question the document answers ("the only place the gas-therm-to-heat-pump-kWh conversion is shown with live formulas"), not that it is "relevant".
   - Context and contents can be read from the document and its record. Why it's here usually cannot: it is the intent of whoever wanted the source. When an agent found the source, that intent is recorded with the discovery run (`PURPOSE.md` and `why_relevant` in the inbox folder, or a research brief). When a person uploaded a file or saved it to Zotero, the agent proposes its best inference and asks the person to confirm or correct it before ingest.

The extract's front matter (or a workbook stub's) carries the same three answers as separate fields, so agents reading the file get them without the index: `context`, `contents` and `why_here`. The card sets them in `front_matter`.

**Zotero `abstractNote`:** ingest and `just sources-backfill-catalog` copy the same three answers into the item's Zotero **Abstract** (`abstractNote`) as labeled lines (`CONTEXT:`, `CONTENTS:`, `WHY HERE:`), with a blank line between sections. Items with no extract yet get `(pending catalog description)` on each line. When an item already had publisher text in Abstract (for example a journal article), that text moves under a trailing `Abstract:` section (after another blank line) and is preserved on reruns. `just sync-bib` does not copy abstract text into `reports/references.yaml` (cite-only bibliography).

Only state what the document and the record around it show. If what a document responds to cannot be found in what we have, say so ("responds to an IR set not in our collection") rather than guessing.

## Project placement

A **project** is a report folder (`reports/<project_code>/`), its Zotero collection (a subcollection of `Reports`, named the same, snake_case), and its source folder (`context/sources/<project_code>/`). The card lists the projects a source belongs to; ingest puts the item in each collection and the extract in the first project's folder. A source that serves no single report (a textbook, a cost-allocation manual, a general method paper) goes in the `general_reference` project: the `Reports > general_reference` collection and `context/sources/general_reference/` (one subfolder per multi-part work, like `bonbright_1960/`). If a report cites it, add that report's project too. A project that does not exist yet needs `new_project: true` and a person's confirmation, because it creates a collection and a folder. A **memo project** is named after the memo's file (`2026-12-09_doe_water_heater_standard`, for `context/memos/2026-12-09_doe_water_heater_standard.md`): its collection is a subcollection of the top-level `Memos` collection, which the first memo project creates, and its source folder is `context/sources/memos/<memo>/`. A source a memo cites goes in the memo's project, plus any report project it also serves. The top-level `Inbox` collection is not a project. Some existing subcollections are not snake_case; ingest only creates snake_case names and leaves the others alone. A **nested project** keeps a batch of supporting sources out of a project's main collection: name it `parent/child` (for example `ct_hp_rates/grid_data`), and ingest files the item in `Reports > ct_hp_rates > grid_data` and the extract under `context/sources/ct_hp_rates/grid_data/`. The parent project must exist; DocumentCloud and the public Drive copy use the parent's name.

## Workbooks

A workbook is a source with a file but usually no readable prose: the item type is `dataset` (or `document`/`report` if the card says so), the file is attached to the Zotero item, and a public copy is placed in Google Drive (never DocumentCloud). The title follows the proceeding-document rule (`Docket 25-55: Workpaper ES-HP-2, Rate Design Model`). The repo keeps the workbook only when it is under 600 KB (the hook's limit; the card's `workbook_in_repo` records the choice); the stub markdown beside it has the front matter and a few lines saying what each sheet holds. Agents read workbooks with polars or openpyxl.

## Web pages

Web pages change, so the record is a snapshot: ingest captures the page with a headless browser (a PDF attached to the Zotero item, plus the HTML converted to markdown for the extract), saves it to the Wayback Machine, and stores the live URL as the `url` link attachment. The item type is `webpage` (or `blogPost` / `newspaperArticle` / `magazineArticle`), the site name goes in `container`, the organization that runs the site is the author, `access_date` is the capture date, and the `date` is the page's own date, else an inferred date, else the access date (see "Which date to use"). The citation URL is the short link, which forwards to the Wayback snapshot, so readers see the page as we cited it even after it changes or disappears. Only when the site blocks the Wayback Machine does the short link forward to the live page.

A page a snapshot cannot reproduce (a dashboard whose charts are drawn by script from an embedded service, such as a Power BI report) gets `use_wayback: false` on its card. Ingest then skips the Wayback save and the short link forwards to the live page; the PDF capture is still attached to the Zotero item. The cost is link rot, which we accept for these pages.
