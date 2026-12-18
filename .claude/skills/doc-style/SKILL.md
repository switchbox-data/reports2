---
name: doc-style
description: >-
  Write and format documents in Switchbox house style (the "Switchbox Document Template" style guide: Lora body, IBM
  Plex Sans headings, house tables, numbered table and figure titles, Source lines, link and accent colors), as a
  Google Doc or a Word file. Use whenever writing a new Google Doc or .docx for people (memo, proposal, explainer,
  one-pager, data request, write-up), and when the user asks to make an existing Google Doc or Word file follow house
  style, match the template, use our fonts, fix the formatting, clean up the tables, or "make it look like a Switchbox
  doc". Covers `just doc-style`, `doc-style-docx`, `doc-style-build`, `lib/data/house_style.py` and the house
  reference doc. Not for filed testimony or interrogatory responses, which keep their own formats.
---

# Switchbox house style for Docs and Word files

The house look lives in **Switchbox Document Template**
([Admin shared drive](https://docs.google.com/document/d/1tjOHIEB3MeW_i8UIaFwtfoHa0xeiG3c4wY25ummq-wM/edit)), the Doc
behind New › Google Doc › From a template. It has three layers, and the tools handle the first two:

1. **Named styles** (Normal text, Title, Subtitle, Heading 1–6). Read live from the template.
2. **Formatting a named style cannot hold**: tables, caption leads, Source lines, links, footnote numbers, list spacing.
   Specified in `lib/data/house_style.py`.
3. **Writing rules** (below). Yours to follow when you write and to check when you review. The voice itself (tone,
   numbers, caveats, citations) is the `writing` skill; read it first.

Uses the Google login of the `google-drive` skill (`just google-login`). Read that skill for Drive safety rules
(private by default, refuse to overwrite, dry runs).

## Which case are you in?

| The task                                              | Do this                                                                                                                                                               |
| ----------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| New **Google Doc** written from the conversation      | Markdown per the conventions below, then `just drive-create-doc <folder> <file.md>`. House style is applied for you.                                                  |
| New **Word file** (stays Word, may never be on Drive) | `quarto pandoc -f markdown -t docx --reference-doc lib/just/templates/switchbox_doc.docx --lua-filter lib/just/templates/filters/switchbox_doc.lua -o out.docx in.md` |
| Existing **Google Doc** to bring into house style     | Comments check, `just doc-style <doc> --dry-run`, go-ahead, `just doc-style <doc>`, then the writing-rules review.                                                    |
| Existing **Word file** to bring into house style      | `just doc-style-docx <in.docx> <out.docx>` (drafts only; see below), then the writing-rules review.                                                                   |
| The template changed                                  | `just doc-style-build`, check the diff of `lib/just/templates/switchbox_doc.docx`, commit it.                                                                         |
| Testimony or interrogatory responses                  | Not this skill: `expert-testimony` and `interrogatory-response` have their own filing formats.                                                                        |

Why new Google Docs go through Markdown → .docx → Drive import rather than being built through the Docs API: pandoc and
Google's own importer already handle headings, lists, tables and footnotes, and the formatting pass afterwards leaves the
Doc indistinguishable from one made natively. One Markdown source then serves both outputs.

## Markdown conventions (so the tools can find each element)

- **Callouts** (an info box for definitions, a key caveat or a side note) are a one-column grid table: the header cell
  is the title, the body cell holds paragraphs and lists (footnotes work inside it). Keep them rare: one or two a
  document.

  ```
  +--------------------------------------------------------------+
  | Three legal terms worth keeping straight                     |
  +==============================================================+
  | * **Confidential treatment** means ...                       |
  | * **Blanket protection** means ...                           |
  +--------------------------------------------------------------+
  ```
- **Table and figure titles** are Heading 5 and start with a number: `##### Table 1: Peak load by feeder` directly
  above the table, `##### Figure 2: Winter headroom` above the image. The "Table 1:" lead turns CARROT. A caption without
  a number (photos, or a doc with no cross-references) is a plain `##### Caption`.
- **Source line** directly after each data table or figure: `Source: Eversource response to SC-2-14.` It becomes IBM
  Plex Sans 9, grey. Illustrative numbers say so here (`Source: Illustrative values, not utility data.`).
- **Row labels** in a table's first column are bold (`**Summer rating**`); number columns are right-aligned (`---:`).
- **Column widths.** In a table with any line over 72 characters, the dashes under each header set the column's
  relative width, so size them on purpose. The Google pass widens columns where a word would break, but it keeps any
  widths that already fit.
- **Notes to the reader or missing data** go in [square brackets], never in italics or highlight.
- Headings: `#` for the document title (Heading 1), `##` sections, `###` subsections. Use `####` only if needed; never
  use `#####` for anything but table and figure titles.
- **Page breaks.** A section that should start on a new page gets this raw block directly above its heading. It
  survives the .docx build and Google's import as a real page break:

  ````markdown
  ```{=openxml}
  <w:p><w:r><w:br w:type="page"/></w:r></w:p>
  ```
  ````

## Writing rules (from the template's style guide)

- Italics only to emphasize a few words within a sentence; never a whole title or paragraph.
- No ALL CAPS text; capitalization is a style decision made at layout.
- A bold lead-in for a list item or paragraph ends in a colon or period: **Current headroom:** … or **Current headroom.** …
- Graphics need permission: data charts and tables with attribution are fine; photos and other images must be public
  domain, Creative Commons, or explicitly permitted, with the required credit.
- Keep the data behind every table and chart available (a Google Sheet or Excel file), so it can be remade in the
  report style later.
- Links are written as normal Markdown links; the tools color them.
- A section that should start on a new page gets a page break directly above its heading (in the Doc: Insert › Break ›
  Page break, or Ctrl+Enter), never empty lines or empty headings. Blank lines push a heading to the next page only
  while everything above it stays exactly the same length, so any later edit leaves the heading halfway down a page
  under a block of white space.

## What the tools do

`lib/data/house_style.py`, `apply_house_style(ref, dry_run=False, lists=True)`. One revision-checked batch,
formatting only (no text changes, so comments and suggestions survive), plus bullet color by a Word round trip when
that is safe (below). It is idempotent: a second run reports "ALREADY IN HOUSE STYLE".

| Element               | House style                                                                                                                                                                                                                                                                                                                                                                           |
| --------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Named styles          | Copied from the template (`updateNamedStyle`): body Lora 11 on 120% line spacing, 12 pt after; headings IBM Plex Sans.                                                                                                                                                                                                                                                                |
| One-off fonts in text | Cleared, so the named style shows (table cells, Source lines and caption leads excepted).                                                                                                                                                                                                                                                                                             |
| Tables                | IBM Plex Sans 9; header row Plex Medium with a 2.25 pt black rule above and 0.5 pt black rule below; 0.5 pt grey (#999999) rules between rows; no vertical rules; 2.88 pt cell padding; single-spaced cells; bold row labels kept.                                                                                                                                                    |
| Column widths         | Only where a word would break: longest word per column plus padding, the rest shared by how much text each column holds.                                                                                                                                                                                                                                                              |
| Table/figure titles   | Heading 5 (grey, bold Plex, **10 pt**: the house overrides the template's 11); the "Table N:" / "Figure N:" lead CARROT (#FC9706).                                                                                                                                                                                                                                                    |
| Source lines          | IBM Plex Sans 8, #999999.                                                                                                                                                                                                                                                                                                                                                             |
| Links                 | MIDNIGHT lighter (#0B6082), underlined.                                                                                                                                                                                                                                                                                                                                               |
| Footnote numbers      | CARROT, IBM Plex Sans SemiBold. Footnote text IBM Plex Sans 8 pt, grey #999999 as in Source lines, links SKY and not underlined (the web reports' margin-note style), single-spaced, 4 pt between notes. The number at the head of each footnote matches the body's (CARROT, Plex SemiBold): Google draws it in the style of the note's first character, so that character is styled. |
| Lists                 | 6 pt between items, 12 pt after the last. Bullets and numbers SKY (#68BED8): set in the .docx before import for new Docs; for an existing Doc, by the Word round trip below.                                                                                                                                                                                                          |
| Callouts              | A one-column table is a callout (the template's Note box): title row #C0D9EA, bold Plex; body #F2F7FA, body text as usual; 1 pt SKY frame; 5 pt padding; full width; rows never split across pages; 12 pt above the text after it. No icon.                                                                                                                                           |
| House footer          | Only the footer's three-cell table with the logo in its first cell: title IBM Plex Sans SemiBold, page number Plex Medium, as in the template (Word can only carry them as bold and regular). The pass does not add a footer.                                                                                                                                                         |

The Word side (`lib/just/templates/switchbox_doc.docx`, built by `build_switchbox_doc.py`, plus
`filters/switchbox_doc.lua` for caption leads and Source lines) carries the same styles, plus the house footer. It is
the template's footer: under a 0.5 pt grey rule (#B7B7B7), a three-cell table holds the Sky "conjoined" logo, the
document title (grey Plex 9) and the page number (grey Plex 9, right-aligned), centered against each other. A table,
because an image in a line of text sits on the baseline and the text would line up with the logo's bottom edge. The
template leaves page 1 without a footer because its first page carries the large stacked logo; a Doc made from
Markdown has no such logo, so its footer runs on every page. In the reference doc the title cell reads
`[Document Title / Date]`; `just drive-create-doc` replaces it with the Markdown's YAML `title:` or first `#` heading
before the import (`fill_footer_title`), and the formatting pass then sets the footer's weights. Tested through
Google's import: the rule, logo, column widths, centering and live page numbers all survive. Word users need Lora and IBM
Plex Sans installed (free from Google Fonts); Word shows weights of 600+ as bold. Google gets a copy of the .docx with a
plain table style (`plain_tables_for_google`), because Google hides an imported Word table style from the API, and
with SKY list markers (`color_list_markers`), because the Docs API cannot change list formatting but Google keeps a
marker color it imports.

## Bullet color on an existing Doc (automatic)

The Docs API cannot change list formatting, but Google keeps a marker color it imports from Word. So when a Doc has
lists that are not SKY, `just doc-style` exports it to .docx, colors the markers, and imports the file back into the
**same** Doc (same ID and link), then runs the formatting pass. Before replacing anything it imports a throwaway copy
and requires the text to match exactly, and the Doc must not have changed meanwhile. The dry run lists it as
`list markers (Word round trip)`.

A re-import replaces the Doc's contents, so it is skipped, with a `NOTE` line saying why, when the Doc has comments
(open or resolved), suggested edits, more than one tab, or people, date or smart chips or equations. Then the bullets
stay as they are: tell the user to color them by hand, or regenerate the Doc from Markdown. `--no-lists` skips the
round trip. Don't stop and ask about bullet color: run `just doc-style` and report any `NOTE`. Revision history keeps
the version before the round trip.

## Bringing an existing Doc into house style

1. **Comments and reviewers.** `just doc-edit comments <doc>`. The formatting pass keeps comments, but it is a direct
   edit under the signed-in account: if a partner is reviewing the Doc, say so and get the go-ahead.
2. **Dry run.** `just doc-style <doc> --dry-run` prints what would change by kind (named styles, tables, links, ...).
   Show it to the user.
3. **Apply.** `just doc-style <doc>`; then run the dry run again and expect "ALREADY IN HOUSE STYLE".
4. **Writing rules review.** Read the Doc (`just drive-get <doc>`) and list where it breaks the writing rules or the
   conventions: unnumbered table titles, missing Source lines, whole italic paragraphs, ALL CAPS, Heading 5 used for
   anything else, notes not in brackets. Fix text with `just doc-edit replace` / `insert-after-heading` (dry run first).
   A table title that is not Heading 5 needs its paragraph style changed by hand, or the Doc regenerated from Markdown.
   A run of empty paragraphs or empty headings above a heading is the author's way of starting a new page: never
   delete it on your own. Ask, then replace the run with one page break: delete the empty paragraphs, send the Docs
   API's `insertPageBreak` into the empty paragraph just above the heading, and delete the extra empty paragraph it
   leaves between the break and the heading. Then check in a PDF export (`just drive-get <doc> --format pdf --out ...`)
   that the heading sits at the top of a page.
5. For a Doc that you generated and nobody has touched (check comments), regenerating from fixed Markdown with
   `just drive-create-doc <folder> <file.md> --update` is simpler and keeps the link.

**Word files** (`just doc-style-docx in.docx out.docx`) go through a temporary Google Doc (uploaded to My Drive, styled,
exported, trashed). Tracked changes, comments and Word-only features do not survive: use it for drafts, never for a
document that is filed or under review in Word. For a .docx we render ourselves, render it again with the reference doc.

## Not automated (say so, do it by hand in the Doc)

- **Bullet and number color on a Doc with comments, suggestions, several tabs or chips**: the round trip above would
  lose them, so it is skipped; color the lists by hand.
- **Quote blocks, image placeholders and the callout icon**: copy them from the template Doc.
- **Page vs pageless** is left as the Doc has it.
- **The house footer on an existing Doc.** The Docs API cannot insert page-number fields or set tab stops, and an
  image needs a public link: insert the logo (`lib/just/templates/switchbox_logo_conjoined_sky.png`, 72 pt wide)
  from a temporary link-shared Drive copy that you trash afterwards. Columns of 84, 358.5 and 25.5 pt; every cell
  middle-aligned, 4 pt padding on top, no other padding, and a 0.5 pt #B7B7B7 top border; paragraphs single-spaced
  with no space above or below. Then run `just doc-style` for the fonts.
  - A Doc made from the template already has its two-cell footer (`Switchbox • title` | page number): insert a
    column on the left with `insertTableColumn`, put the logo in it, and delete `Switchbox •` from the title.
  - Any other Doc: insert a 1×3 table in the footer with the API, the logo in the first cell and the title in the
    second. The user then cuts the existing page number into the third cell. Set that cell back to right alignment
    after the paste, because pasting brings the old paragraph's alignment along. Shrink the empty paragraphs Google
    keeps around the table to 1 pt.
    A Doc without comments or suggestions can instead be regenerated from Markdown.
- **Page breaks**: the formatting pass neither adds nor removes them. Replacing blank-line spacers with page breaks is
  part of the writing-rules review above.
- Cross-references to tables and figures are plain text; keep the numbers right when tables move.
