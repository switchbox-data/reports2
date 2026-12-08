---
name: google-drive
description: >-
  Read from and write to Google Drive: upload files (Word, Excel, PDF, CSV) to a Drive folder, turn a rendered .docx
  into a native Google Doc, write a new Google Doc from scratch (a proposal, memo or write-up from the conversation),
  replace a Doc or file while keeping its link, read a Google Doc or Sheet for context or prompts, download or export
  a Drive file, list a folder, and read or write Google Sheets. Use when the user says upload, put it on Drive, send or
  share it with partners, push it to the folder, "upload it" after a render, Google Doc, Google Sheet, spreadsheet,
  write this up as a doc, turn that into a proposal, regenerate or replace the doc, keep the same link, read this
  doc/sheet, use this doc as context, pull the sheet, download from Drive, export as docx or pdf, or pastes a
  drive.google.com / docs.google.com / spreadsheets URL or a Drive folder ID. Covers `just drive-upload`, `drive-get`,
  `drive-sheet`, `drive-create-doc`, `drive-ls`, `doc-edit`, `lib/data/gdrive.py` and `lib/data/gdoc.py`. Also edit or
  fix text in an existing Google Doc, change a number or phrase in the doc, add a paragraph under a heading, read a
  Doc's comments.
---

# Google Drive: read and write

Two modules do all of it: **`lib/data/gdrive.py`** (files, reading, uploading, converting) and **`lib/data/gdoc.py`**
(editing a Doc in place, reading comments). Scripts and notebooks call its functions; the terminal uses the
`just drive-*` recipes, which run the same code. It uses the Google login cached by `just google-login` (the same one the
Sheets helpers in `lib/data/gsheets.py` use). Never read the token file in `~/.config/gspread/` yourself and never write
a one-off script against the Drive API: use the module.

## Pick the right operation

Google-native files (Docs, Sheets, Slides) have **no bytes to download**. They are _exported_ (Google builds a file on
request). Ordinary files (`.docx`, `.xlsx`, `.pdf`, `.csv`) are _downloaded_ exactly as stored. That split drives
everything below.

| The user wants                                                             | Do this                          | Function / command                                                                                                               |
| -------------------------------------------------------------------------- | -------------------------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| Put a rendered file on Drive unchanged (a `.docx`, `.xlsx`, `.pdf`)        | upload as-is                     | `upload_file(path, folder)` / `just drive-upload <folder> <files…>`                                                              |
| Same, but as an editable **Google Doc / Sheet** people can comment in      | upload and convert               | `upload_file(path, folder, convert_to="doc"\|"sheet")` / `just drive-upload <folder> <file> --convert doc`                       |
| A **new Doc from the conversation** ("turn that into a proposal")          | write Markdown, convert          | write the text to a scratch `.md`, then `create_doc(path_md, folder)` / `just drive-create-doc <folder> <file.md>`               |
| **Regenerate** a Doc or file from the latest render, **keeping its link**  | re-render, then replace in place | `upload_file(..., on_exists="update")` / `--update` (add `--convert doc` for a Doc)                                              |
| Replace a file and **accept a new link**                                   | trash the old one                | `on_exists="trash"` / `--trash`                                                                                                  |
| **Read** a Doc for context                                                 | export as Markdown               | `read_text(ref)` / `just drive-get <url or id>`                                                                                  |
| **Read** a Sheet                                                           | polars DataFrame                 | `read_sheet(ref, tab=None, formulas=False)` / `just drive-sheet <ref> [--tab T] [--formulas]`                                    |
| **Save** a file locally (as stored, or exported as docx/pdf/xlsx/csv/pptx) | download or export               | `download(ref, path, format=None)` / `just drive-get <ref> --out PATH [--format docx]`                                           |
| See what is **in a folder**                                                | list                             | `list_folder(folder)` / `just drive-ls <folder>`                                                                                 |
| **Write cells or formulas** into a Google Sheet                            | the Sheets helpers               | `lib/data/gsheets.py`: `write_values_with_formulas`, `write_dataframe_with_formulas`, `xlsx_to_gsheet`, `apply_sheet_formatting` |
| **Fix a phrase or number** in an existing Doc people are working in        | targeted edit, revision-checked  | `gdoc.replace_text(ref, old, new, expect=1)` / `just doc-edit replace <doc> "old" "new"`                                         |
| **Add a paragraph** under a heading in an existing Doc                     | targeted edit                    | `gdoc.insert_after_heading(ref, "Heading", "text")` / `just doc-edit insert-after-heading <doc> "Heading" "text"`                |
| Make a Doc or Word file match **house style** (fonts, tables, captions)    | the `doc-style` skill            | `house_style.apply_house_style(ref)` / `just doc-style <doc> [--dry-run]`; `just doc-style-docx in.docx out.docx`                |
| See a Doc's **headings** (to pick an exact one)                            | outline                          | `gdoc.outline(ref)` / `just doc-edit outline <doc>`                                                                              |
| Read a Doc's **comments** (with quoted text and replies)                   | list threads                     | `gdoc.comments(ref)` / `just doc-edit comments <doc> [--open-only]`                                                              |
| Excel workpaper of testimony numbers, formulas intact                      | the calculation-workbook skill   | it calls `upload_file`                                                                                                           |

`ref` and `folder` accept a bare ID or any Drive, Docs or Sheets URL.

## Safety rules (follow every time)

1. **Uploads refuse by default.** If a file with that name is already in the folder, nothing is uploaded and the error
   lists what is there (URL, size, modified time) and whether it is the same content. Show the user that message. Never
   add `--update` or `--trash` on your own: they are the user's explicit choice. `--update` keeps the URL (anything
   already shared still works) but, for a Doc, **wipes comments and hand edits**; `--trash` makes a new URL.
2. **Private by default.** Add `--share` ("anyone with the link can view") only when the user says to share it publicly.
   Putting a file in a partner's folder does not need `--share`; the folder's permissions govern it.
3. **Dry-run first for anything that replaces.** `just drive-upload <folder> <files> --dry-run` shows `new file`,
   `already there, identical`, or `already there, DIFFERENT`, and changes nothing.
4. **Check the result.** An as-is upload prints `md5 verified`; a conversion prints `converted`. Report the printed URL.
5. **Ask for the destination** if the user did not give a folder. Never guess a folder ID. Report the Drive URL when done.
6. **Never print or log credentials**, and never read Drive through the claude.ai Google Drive connector for binary files
   (it cannot upload or download `.docx` / `.xlsx` / `.pdf` correctly). The connector is fine only for quick text reads
   when this module is unavailable.

## Reading

- **Google Doc** → Markdown by default (`read_text`). Other exports: `txt`, `html`, `docx`, `pdf`. Use this for context,
  prompts, and reading what a partner wrote. Footnotes, comments and tracked changes do not survive Markdown; export
  `docx` when layout matters.
- **Google Sheet** → `read_sheet` returns a polars DataFrame (first row is the header; empty cells are null; first tab by
  default, `tab="Name"` for another, `formulas=True` for formula text). `just drive-sheet` prints CSV. A Sheet's values
  are what the user sees; ask for formulas only when auditing a calculation.
- **Ordinary files on Drive** (`.xlsx`, `.csv`, text, PDF): `fetch` / `download` return the exact bytes. `read_sheet`
  also reads a Drive `.xlsx` or `.csv`. A PDF or `.docx` must be saved with `--out`, then read with the normal tools.
- **Folders:** `list_folder` shows each file's ID, type (`document`, `spreadsheet`, `file`), size and modified time.
- Exports are capped at about 10 MB. The result is always the _current_ version.

## Writing

- **Upload as-is** keeps the file exactly (a `.docx` stays Word). Right for filings and anything that must match the
  local file byte for byte. The name on Drive is the local file name.
- **Convert to a native Doc/Sheet** (`convert_to="doc"|"sheet"`; `--convert`) when people need to comment or edit in
  Google. The Drive name is the file stem (no extension). Conversion is never automatic. A converted Doc is not
  identical to the `.docx` (styles and headers can shift), so keep the `.docx` in `filing/` as the record.
- **New Doc from the conversation.** Write the content as clean Markdown (headings, lists, tables, `[^1]` footnotes) to a
  scratch file, then `create_doc`. It uses Quarto's bundled pandoc to make a `.docx` and converts it, in **Switchbox
  house style** by default (template fonts, house tables, numbered `##### Table 1:` titles, Source lines): follow the
  Markdown conventions in the `doc-style` skill. `--no-house-style` gives plain pandoc styles; `--reference-doc` swaps
  the Word styles. Write for the audience the user names, and put the audience line in your chat reply, not in the Doc.
- **Regenerating a report's Doc** (the common case): re-render the `.docx` (e.g. `just interrogatories-split`), then
  `just drive-upload <folder> <file> --convert doc --update`, but only after the dry run and the user's go-ahead,
  because it replaces the contents of a Doc people may have touched.
- **Sheets** are written through `lib/data/gsheets.py`, not this module's uploader. To publish an Excel workbook as a
  native Sheet use `xlsx_to_gsheet`; to keep it as `.xlsx` (formulas intact on download) use `upload_file`.

## Editing a Doc in place (`lib/data/gdoc.py`)

For small changes to a Doc people are also working in. Whole-Doc refreshes still use regenerate-and-replace (above).

- **Direct edits only.** The Docs API cannot make suggested edits, so a change is live and shows in version history under
  the signed-in account. Say so, and get the user's go-ahead, before editing a Doc a partner is reviewing.
- **Always `--dry-run` first**, then show the user the before-context it prints.
- **Replacements must match an expected count.** `replace_text` fails unless the text occurs exactly `expect` times
  (default 1) and lists every place it was found; use a longer phrase or pass `expect=N` (`--expect N`, `--any-count`)
  deliberately. It searches the body, tables and footnotes.
- **Revision-checked.** If anyone edits the Doc between reading and writing, Google rejects the edit and `DocChanged` is
  raised with nothing changed. Re-read and retry; never retry blindly.
- **Plain text only.** New text takes the surrounding formatting. For bold, tables, or restructuring, regenerate the Doc.
- `insert_after_heading` needs the exact heading text, occurring once (`outline` lists them).

## Not built (say so instead of improvising)

- **Replying to or resolving Doc comments** (reading them works), **sharing with specific people**, listing or changing permissions,
  renaming, moving or deleting files, and writing **Slides**.
- Chunked/streamed download of very large files (everything is read into memory).
- Verified live on 2026-12-02 (scratch folder in the user's My Drive, then trashed): `create_doc`, `convert_to="doc"` and
  `"sheet"`, `on_exists` fail/update/trash, `read_text`, `read_sheet` (values, formulas, other tabs), exports,
  `replace_text` (count guard, dry run, real edit), `insert_after_heading`, stale-revision rejection and `comments`.
  Not exercised live: `--share`, comments that exist, and Docs over about 10 MB.
- Doc **headings** only exist where the Doc has heading styles. A Doc converted from a `.docx` keeps them if the Word file
  used real Heading styles; `outline` is empty for one that did not (the RRU response Docs have none), and
  `insert_after_heading` then cannot find its target. Use `replace_text` there.
- Reading a Drive `.xlsx` returns the values Excel last saved; a file written by openpyxl has no computed values yet
  (formula cells read as empty). Convert it with `convert_to="sheet"`, or read the native Sheet, to get computed values.

## Trigger words

Use this skill when the request contains any of these, alone or in context.

- **Upload / send:** upload, upload it, put it on Drive, push to Drive, send it to the partners, share with partners,
  drop it in the folder, the Drive folder, partner folder, attachment link, hosting a workbook, public link.
- **Docs:** Google Doc, a doc, gdoc, write a doc, create a doc, write this up, turn that into a proposal, draft a memo,
  one-pager, write-up, proposal, "put this in a Google Doc", editable version, so they can comment.
- **Regenerate / replace:** regenerate the doc, re-render and replace, update the doc, refresh the Drive copy, overwrite,
  keep the same link, same URL, don't break the link, trash the old one, new version.
- **Sheets:** Google Sheet, sheet, spreadsheet, tab, pull the sheet, read the sheet, what's in this sheet, the numbers
  in the sheet, write to a sheet, formulas, workpaper on Drive.
- **Reading for context:** read this doc, use this doc as context, here's the doc, look at this link, read the
  partner's draft, the doc for the prompt, scrum / scram prompts, docs I wrote, pull in the doc, summarize this Drive
  file.
- **Editing a Doc:** edit the doc, fix the doc, change a number in the doc, replace this phrase, correct the figure in
  the Google Doc, add a paragraph under, insert under the heading, update one section, tweak the wording in the doc,
  comments on the doc, what did they comment, partner comments.
- **Download / export:** download from Drive, save a local copy, export as Word, export as PDF, get it as docx or xlsx.
- **Browse:** what's in the folder, list the folder, is it already there, did that upload, which version is up.
- **Links and IDs:** any `drive.google.com`, `docs.google.com/document`, `docs.google.com/spreadsheets` URL, "folders/…",
  a 33-character Drive ID.
- **Speech-to-text variants** (the user dictates): "upload Excel XS" or "upload X L S X" means uploading an `.xlsx`
  (the old `upload_xlsx` helper is now `upload_file`); "Google Drive upload flow" and "Wispr Flow" in this context
  mean this skill; "a doc" can mean a Google Doc; "the Drive" means the Switchbox shared drive.

## When the intent is ambiguous

| User says                                        | Likely meaning                                                       | Check first                                          |
| ------------------------------------------------ | -------------------------------------------------------------------- | ---------------------------------------------------- |
| "Upload it" right after a `just` render          | upload the rendered files as-is                                      | the folder (ask if unknown); run `--dry-run`         |
| "Put it in a Google Doc" for a rendered report   | upload with `--convert doc`                                          | whether to keep the `.docx` too (yes by default)     |
| "Write this up as a doc" after a long discussion | new Doc from the conversation (`create_doc`)                         | folder, title, audience                              |
| "Update the doc"                                 | `--update` on an existing Doc                                        | that the user accepts losing hand edits and comments |
| "Share it"                                       | `--share` (anyone with the link) or just put it in the shared folder | which one they mean                                  |
| "Read this" with a link                          | export and read; do not edit                                         | nothing                                              |

## Related

- `lib/data/gdrive.py` (this module's API), `lib/data/gsheets.py` (Sheets and the login), `lib/README.md`.
- `.claude/skills/calculation-workbook/` (Excel workpapers), `.claude/skills/interrogatory-response/` (filing `.docx`
  files named `<prefix>_<label> Response.docx`; CT filings go to Drive as Word or as converted Docs, never overwritten
  without being asked), `.claude/skills/ingest-source/` (public copies for the source library use `ingest._public_drive_copy`).
- First-time or expired login: `just google-login` (opens a browser; on a headless machine run it on a laptop and copy the token).
  `GoogleLoginRequired` means exactly that.
