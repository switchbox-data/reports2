---
name: ctpura-documents
description: >-
  Finds and fetches Connecticut PURA (CT PUC) docket filings from the
  dpuc.state.ct.us Lotus Domino database (filing pages, interrogatories,
  responses, testimony), then hands them to ingest-source. Use when working
  with Connecticut PURA, CT PUC, DPUC, dockcurr.nsf, a CT docket number like
  26-05-10, Eversource/CL&P or UI rate case discovery, or
  context/sources/ct_hp_rates/.
---

# Connecticut PURA documents

Find and download Connecticut Public Utilities Regulatory Authority filings
for the `context/sources/ct_hp_rates/` corpus. This skill covers **fetching
only**. Every source then enters the library through the **`ingest-source`
skill** (card, approval, `just sources-ingest`, extract, validate), which owns
Zotero, the public copy, the short link, the front matter and the index rows.

## Before you start

1. Identify what you have: a **filing page URL** (`…?OpenDocument`), a direct
   **attachment URL** (`…/$FILE/<name>.pdf`), or just a **docket number**
   (`YY-MM-NN`, e.g. `26-05-10`).
2. Check for duplicates before downloading anything:
   `rg -n "<docket or set name>" context/README.md context/sources/ct_hp_rates/`,
   then `just sources-dedupe` on the PDF (see `ingest-source`). Earlier sets in
   the same docket give the naming and citation-key precedent.
3. Know where you are running. PURA refuses connections from the dev server,
   so on the server you read PURA in the browser and download through Claude
   in Chrome into Drive's `sources_inbox` (next section). PURA is the one site
   where the Positron Viewer does not help (below), so tell the user up front
   that these files need Claude in Chrome.

## PURA blocks the server: download through Chrome

PURA (`dpuc.state.ct.us`, which now redirects to `pura.ct.gov`) also rejects
the Positron Viewer: its firewall answers "Request Rejected" with a "BITS BOT
support ID", even on the laptop route and after clearing its cookie, while
Chrome on the same laptop loads it (tested 2026-12-14). So skip steps 3 and 4
of the ladder in
[browser-handoff.md](../discover-sources/browser-handoff.md) for PURA and go
straight to Claude in Chrome. Retest the Viewer after a Positron update.

PURA's site refuses connections from the dev server (AWS addresses), from
Cursor's web fetch, and, as of November 2026, from the Internet Archive's
Save Page Now (it answers 503). Neither the shell, `curl` nor
`fetch_pura_filing.py` can reach it from the server. Do not retry, try
other ports or protocols, set up proxies or tunnels, or ask the Internet
Archive to capture PURA pages: the user has decided against all of these.

What does work:

- **Reading, in the Cursor browser.** It runs on the user's laptop, which
  PURA accepts. Browse docket views, read filing pages and their attachment
  lists, and read PDFs there (for example by running pdf.js in the page with
  `Runtime.evaluate`) to decide what you need. The URL patterns in
  [reference.md](reference.md) work the same way in the browser.
- **Existing Internet Archive copies, from the shell.** Some PURA files were
  archived before the block. Check with
  `curl -s 'https://archive.org/wayback/available?url=<PURA URL>'`; if it
  returns a snapshot, download the original bytes with
  `curl -L -o <file> 'https://web.archive.org/web/<timestamp>id_/<PURA URL>'`
  and check the `%PDF` header. This is read-only and needs no approval.
- **Everything else, Claude in Chrome downloads.** It runs on the user's
  laptop, whose Chrome saves downloads into the synced shared-drive folder
  `sources_inbox`. In a Claude in Chrome tab on PURA, `fetch()` each `$FILE`
  URL with `credentials: 'include'` and save the blob under a name you choose
  (`<a download="<name>">`). Then run `just sources-pull-download "<name>"
  ~/.cache/switchbox_sources/inbox/<folder>/`, and check each file (`%PDF`
  header or a valid `.xlsx`, size over 1 KB) before going on. Full route:
  AGENTS.md, "Files only the browser can fetch". The Cursor browser cannot
  save files, so do not build zips or download links in it. If the Chrome
  tools are not connected, tell the user these files need Claude in Chrome
  and send the connection steps from browser-handoff.md.
- **If Chrome is not set up** (the tools are not connected, or the pull
  command times out and prints its setup steps), relay those steps. Then give
  one list with, for each file: a direct link (the `$FILE` URL), its size if
  you know it, and the inbox folder it goes in. Stop and wait until the user
  says the files are there.

Subagents cannot ask the user. A subagent that needs PURA files lists them
(link, folder, why) in its report and carries on with what it has; the parent
agent collects the lists and makes one request to the user.

## The `$FILE` pitfall

Attachment URLs contain `$FILE`, and docket views contain `$Form…View`. The
shell and `just` both expand `$FILE` to an empty string, which silently turns
the URL into a 404 or the wrong page. **Always single-quote PURA URLs**, and
escape `$` as `\$` (shell) or `$$` (just) when one must go inside double
quotes. When a `just` recipe mangles one, call the underlying CLI directly
(e.g. `uv run python -m lib.sources.cli dedupe …`).

## Decision tree

```
Have a filing page URL (…?OpenDocument)?
├─ YES → fetch_pura_filing.py filing '<url>' -o DIR [--merge FILE]
│
└─ NO → Have a $FILE attachment URL?
         ├─ YES → Replace the "/$FILE/<name>" tail with "?OpenDocument" to get
         │        the filing page, then use `filing` as above (you need its
         │        metadata anyway)
         │
         └─ NO → Have a docket number?
                  └─ fetch_pura_filing.py docket <YY-MM-NN> --match '<text>' [--expand]
                     → pick the filing's URL → `filing`
```

## Fetching

The helper uses only the standard library (plus `pypdf` for `--merge`). It
works only on a network PURA accepts, such as a laptop; on the dev server use
Claude in Chrome and `sources-pull-download` as above, then `--merge` the uploaded files with
`pypdf` if a set needs merging:

```bash
S=.claude/skills/ctpura-documents/scripts/fetch_pura_filing.py

# One filing: metadata as JSON (filer, law firm, company, dates, interrogatory
# range answered or issued, attachments)
uv run python $S filing 'https://www.dpuc.state.ct.us/dockcurr.nsf/All/<ID>?OpenDocument'

# Download its PDFs (checks %PDF header and > 1 KB), merged into one file
uv run python $S filing '<filing URL>' -o /tmp/<slug> --merge /tmp/<slug>/<name>.pdf

# Find filings in a docket (Electric view). --expand lists the responses filed
# under each interrogatory set ("Question(s) Answered …").
uv run python $S docket 26-05-10 --match 'Sierra Club to CL&P' --expand
```

Download to `/tmp/` and let `ingest-source` place the file: PDFs under
`context/sources/` are gitignored and live on the Zotero item.

The JSON metadata maps straight onto the details card:

| Filing page field                       | Card use                                              |
| --------------------------------------- | ----------------------------------------------------- |
| `company` / `official_filer`            | Author organization (responses: the company only)     |
| `filing_firm`                           | Counsel; goes in the index row, not the author list   |
| `date_filed` (or `date_issued`)         | Date                                                  |
| `interrogatories_answered` / first–last | Title range (e.g. "Responses to CLF-SC-024 to …-035") |
| `docket_number`, `docket_title`         | Title prefix `Docket 26-05-10: …`; index row          |
| filing page URL                         | `source_url`                                          |

## Conventions for PURA sources

- **One source per set.** Responses are grouped by the request set they
  answer ("Information requests and their responses" in
  `context/code/source_metadata_conventions.md`). A response filing usually has
  one PDF per question (`CLF-SC-024_Final.pdf`, …); merge them with `--merge`,
  in question order, into one item.
- **Discovery compilations.** Eversource also files periodic "Discovery
  Compilations" correspondence (e.g. "ALLCO Set 11, CLF-SC Set 3, OCC Set 24")
  whose attachments (`<Party> Set <n>_COMBINED.pdf`) repackage responses
  already filed. Use a compilation as the item's file when it reproduces the
  set's answers exactly; it saves merging. If it carries answers from another
  set (the CLF-SC Set 1 compilation also holds CLF-SC-021 to 023), cut it to
  this set's pages. Date the item by the original response filing, not the
  compilation, and say in `context` that the file is the compilation.
- **File names:** `pura_<docket without dashes>_<slug>`, e.g.
  `pura_260510_eversource_resp_clf_sc_set3.md`,
  `pura_260510_ciec_ir1_to_clf_sc.md`.
- **Titles and keys** follow `context/code/source_metadata_conventions.md`:
  `Docket 26-05-10: Responses to CLF-SC-024 to CLF-SC-035`, author
  "Eversource Connecticut" (short form CL&P). Repeat sets in a docket collide
  on the key and take `a`, `b`, … suffixes (`clp_Docket260510Responses_2026a`).
- **Page numbers restart in each response.** Eversource responses print
  "Page n of N" per question. In a merged PDF the extract markers record that
  automatically (`[PDF p. 5 | printed p. 2]`), and citations use the response
  plus page: "CL&P Response to CLF-SC-027 at 2". Use `citation_scheme: page`
  and put one `## CLF-SC-0nn` section per response in the extract, so
  `just sources-cite` finds quotes per response.
- **Interrogatories issued** pages (questions, not answers) are authored by
  the issuing party (e.g. CIEC); the filing firm (e.g. Couch White LLP) is
  counsel.

## Worked examples

| Filing                                                                                                                                                           | Kind                   | Result                                                  |
| ---------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------- | ------------------------------------------------------- |
| [CL&P responses CLF-SC-024 to 035](https://www.dpuc.state.ct.us/dockcurr.nsf/All/D0AF6A55310B9AC485258E9800474D25?OpenDocument), 10/21/2026                      | 12 PDFs, merged        | one source, 16 pages, `clp_Docket260510Responses_2026a` |
| [CIEC First Set to CLF-SC](https://www.dpuc.state.ct.us/DOCKCURR.NSF/5f3a36a996853741852588c600420c24/342fb8efd580d1b085258e9f00669a2b?OpenDocument), 10/29/2026 | Interrogatories issued | one source, `ciec_Docket260510First_2026`               |

## Additional resources

- [reference.md](reference.md): URL patterns, the docket views and how they
  expand, filing page layouts, and parsing notes.
- `scripts/fetch_pura_filing.py`: the tested helper above.
- `.claude/skills/ingest-source/SKILL.md`: everything after the download.
