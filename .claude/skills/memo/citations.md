# Citations

Memos cite the way our testimony and reports do, for the same two reasons: every citation is a **check that nothing
was invented** (the cited passage can be found, word for word, in a document in our library), and a **link the reader
can follow** to see more. Read [`SKILL.md`](SKILL.md) first.

The form follows the testimony conventions in
[`../expert-testimony/citations.md`](../expert-testimony/citations.md): read its sections on pinpoints, reports and web
pages, statutes, signals, parentheticals, dates and links. A memo is less formal than a filing in two ways, listed
under "Where memos differ" below.

## The pipeline: ingest, extract, pinpoint, cite

1. **Ingest every source the memo cites** into the library with the `ingest-source` skill, once the research has
   settled which sources the memo rests on. Ingest gives each one a citation key, a public copy, a short link
   (`https://pub.switch.box/<citekey>`, or a `doi.org` link for papers) and a Markdown extract with page markers (and
   line markers for documents that print line numbers, such as testimony and transcripts).
   - **Batch it, at the evidence checkpoint.** Draft all the cards and present them with the evidence-by-question
     table (workflow step 6 in `SKILL.md`) for one approval, then ingest them in one run (the ingest skill's rules for
     several documents). Approval is the user's; never ingest without it.
   - **What to ingest:** every primary document, every study and dataset, and every web page whose content could
     change (ingest snapshots it to the Wayback Machine). News articles that only report what a primary source says
     are better replaced by that source.
   - **The memo's project.** Put each source in the memo's own project, named after the memo's file
     (`projects: [2026-12-09_doe_water_heater_standard]`, with `new_project: true` for the first): Zotero files it
     under `Memos > <memo>` and its extract goes in `context/sources/memos/<memo>/`.
   - **Already in the library?** `just sources-dedupe` finds it; reuse its key, and add the memo's project to it.
2. **Pinpoint from the extract, never by counting.** For each cited passage, run
   `just sources-cite <extract.md> "<a few exact words from the passage>"`. It prints the printed page and, where the
   document has them, the lines (`39:17-19 (PDF p. 42)`). Write `at 39:17–19`, or `at 37781` for a page. If the command
   cannot find the words, the passage is not in the document as you remember it: reread before citing. Then run
   `just sources-highlight <extract.md> --lines 39:17-19` (or `--quote "<words>"`) for the linked pinpoint to paste into
   the footnote.
3. **Cite in a footnote**, written out in full the first time, short form after, with the pinpoint linked to its
   highlight and the citation key at the end. The document's name links to its short link only when there is no
   pinpoint:

   ```markdown
   DOE expects heat pumps to rise from 3% to 61% of electric tank sales.[^4]

   [^4]: U.S. Department of Energy, _Energy Conservation Program: Energy Conservation Standards for Consumer Water
       Heaters_, final rule, 89 Fed. Reg. 37778, at [37898](https://pub.switch.box/<citekey>#p122/a2838700)
       (May 6, 2024) [@<citekey>].
   ```

   Later: `[^9]: DOE Final Rule at [37892](https://pub.switch.box/<citekey>#p116/a2838701) [@<citekey>].`
4. **Check the keys:** `just check-citekeys reports/references.yaml context/memos` confirms every key in the memos
   exists in the bibliography. Run `just sync-bib` after ingest so new keys are there.

The keys are for the tooling; `just drive-create-doc` removes them from the Google Doc, so every citation must read
completely without its key.

## Links to the passage

The link goes on the pinpoint: `sources-highlight` highlights the passage on DocumentCloud and prints the pinpoint as a
link that opens the document at that page with the passage marked. For a general reference to a page, use the page link
`sources-cite` prints. When highlighting refuses (a source not on DocumentCloud, a passage across a page break), use
the page link, or link the document's name to its short link when the source is not on DocumentCloud, and say in
"How this memo was made" which citations are not highlighted. Do not hand-build page URLs.

## When a source cannot be ingested yet

If the user has not approved ingest yet, or a source cannot be ingested (paywalled, blocked, too large), cite it in
full with its original URL and a pinpoint taken from the document itself, and add `[not yet in library]` at the end of
that source's first (full) footnote; short forms after it need no mark. Check each pinpoint by searching the
document's text for the cited words, since `sources-cite` needs a library extract. Say in "How this memo was made"
which sources are not in the library and how their pinpoints were checked. A memo marked Final has none, unless the user agreed
to an exception.

## Where memos differ from testimony

- **Signals and repeats.** Use _See_ and _See also_ when they help; `_Id._`, _supra_ and _infra_ are optional. A short
  form linked to its short link is always fine.
- **The Sources section stays.** Footnotes carry the citations; the annotated Sources list at the end says what each
  source was used for and how much of it was read, which testimony does not need.
- **Where the claim and the source are the same document** (a rule summarizing public comments), cite the document
  that states it, as `SKILL.md` and `information-memo.md` describe.
