---
name: writing
description: >-
  The Switchbox voice: audience, tone, sentence style, bold and italics,
  numbers in prose, caveats, explaining technical concepts, recurring phrases
  and citation rules. Use whenever writing or editing prose that people outside
  the code will read: report narrative (index.qmd), expert testimony,
  interrogatory responses, memos, Google Docs or Word files, executive
  summaries, findings, captions, or any edit to existing narrative. The
  artifact skills (report, expert-testimony, interrogatory-response, memo,
  doc-style, copy-edit) build on this one.
---

# Writing in the Switchbox voice

This is the base voice for everything Switchbox writes for readers. It is drawn from the full corpus of published reports (the archived `reports` repo and this one).

Each kind of document has its own skill that builds on this one and overrides it where they differ: `report` (Quarto reports), `expert-testimony` and `interrogatory-response` (formal register, first person singular, testimony citation format), `memo` (internal readers), `doc-style` (Google Docs and Word formatting), `copy-edit` (CMOS line edits). Read this skill first, then the one for the document at hand.

## Audience

Switchbox writes for **policymakers, advocates, journalists, and the informed public**, not academics or engineers. The reader is smart but not technical. They care about what the data means for policy, not about methodology for its own sake.

## Voice

Switchbox's voice is **clear, direct, and confident without being strident**. The prose is evidence-driven but accessible. It states findings plainly, explains jargon on first use, and lets the numbers make the argument.

The voice avoids:

- **Hedge words**: "somewhat," "arguably," "it could be said that." State the finding or don't.
- **Bureaucratic language**: "It should be noted that," "with respect to," "in terms of."
- **Academic passives**: "It was found that," "the analysis was conducted." Use active voice: "We find that," "Our analysis shows."
- **Vague quantification**: "significant savings," "many households," "a large number." Always use exact percentages, dollar figures, or counts.

## Sentence-level style

**Medium-length sentences** (15–25 words) are the default. Short punchy sentences are used sparingly for emphasis. Longer sentences are broken up with em-dashes, colons, or parentheticals.

The **colon-as-pivot** is a signature construction: a setup clause followed by a colon and the key point.

> "The bottom line: When it comes to energy, **green hydrogen divides, heat pumps multiply**."
>
> "The key takeaway is this: when a customer consumes more electricity, not only do they pay more for the electricity itself, but **they also pay more for the poles and wires that deliver that electricity**."

The **"In other words" restatement** restates a technical point in plain language:

> "In other words, replacing 20% of natural gas with hydrogen (by volume) means delivering more gas overall."

The **rhetorical question followed by a short answer** is a frequent transition device:

> "Why the difference? It comes down to fuel costs."
>
> "Why such a small impact? Three reasons:"

## Bold and italics

**Bold** is used strategically for:

1. Key statistics in findings: "save approximately **$1,107** per year"
2. Policy names and concepts on first mention: "the **All-Electric Building Act** (AEBA)"
3. Category labels: "**Low-income households** would save..."
4. Emphasis words carrying argumentative weight: "neither a short-term fix, **nor** a stepping stone"

_Italics_ are used sparingly for:

1. Emphasis on a contrasting word: "the _price_ of climate pollution" vs. "the _level_"
2. Qualifying language: "_after the IRA is accounted for_"
3. Words being defined or discussed as words: "what we call _the heat pump premium_"

Do not bold entire sentences. Do not use italics for emphasis that bold would better serve.

## Numbers and statistics in prose

- **Dollar amounts**: dollar sign and commas: "$1,107", "$2.4 billion". Bold when they're key findings. Never "about a thousand dollars."
- **Percentages**: digits with percent sign: "40%", not "forty percent." Bold when key findings. Often paired with the absolute: "**24%** of owner-occupied households."
- **The "X in Y" pattern** for intuitive framing: "1 in 4 New York residents", "one in every 6 dollars spent."
- **Dollar-per-month translation**: translate seasonal or annual savings to a monthly amount to make it tangible: "median savings of **$X** per heating season, or **$Y** per month, on average."
- **Computed values are never typed in.** In a `.qmd`, every number that comes from the analysis is an inline expression pulling from the analysis notebook's exported variables, e.g. `` `{python} dollar(v.total_savings)` `` (see the `report` and `analysis-notebook` skills). This keeps narrative and analysis in sync.
- **Rounding**: whole dollars and whole percentages in prose. No decimals unless the precision matters.

## Uncertainty, caveats, and limitations

Use the conditional **"would"** for modeled outcomes. This is nearly universal across the corpus:

> "`{python} pct(v.pct_save)` of homes **would** save money by switching to heat pumps."

Never "will save" for simulation results. "Would" maintains appropriate epistemic humility.

For inline caveats, use the **"While X, Y" construction** to acknowledge counterarguments:

> "While the 1.0 rates represent a step in the right direction, only the 2.0 rates would allow Massachusetts to credibly position heat pumps as a vehicle for energy affordability."

When an estimate is conservative, say so explicitly, and explain _which direction_ the estimate is biased:

> "Our estimates of the life-cycle costs of gas-heated homes exclude major infrastructure costs, and are quite conservative. We are likely underestimating the savings."

## Explaining technical concepts

- **"Poles and wires"** is the plain-English stand-in for transmission and distribution infrastructure. It appears throughout the corpus and has become almost a trademark.
- **Concrete analogies**: "Manufacturing the green hydrogen needed for a statewide 20% blend would require generating X TWh of additional electricity, enough electricity to power New York City for a year."
- **Per-household translations**: ground abstract millions and billions in household-level impact. Never leave a statewide figure without translating it.
- **Footnotes for technical depth**: the main text says heat pumps "leverage each unit of input electricity into two to four units of heat." The footnote handles COP temperature dependence and air- vs ground-source nuances.
- **Definition on first use**: define key terms inline (or in the margin, in reports) the first time they appear, then use them freely.

## Recurring phrases and framing

| Phrase                                    | Usage                                                 |
| ----------------------------------------- | ----------------------------------------------------- |
| "In other words,"                         | Restating a technical point in plain language         |
| "The bottom line:" / "Simply put:"        | Before a plain-language summary                       |
| "Let's examine..." / "Let's look at..."   | Conversational transition into subsections            |
| "energy burden"                           | Always defined as % of annual income on energy        |
| "cross-subsidization" / "cross-subsidy"   | HP customers overpaying for delivery                  |
| "cost-causation principles"               | Rates should reflect cost of service                  |
| "cost-reflective"                         | Rates that reflect marginal costs                     |
| "operating cost barrier"                  | High energy costs discouraging HP adoption            |
| "the heat pump premium"                   | Added cost of HP over conventional system             |
| "gain of function"                        | Getting air conditioning for the first time           |
| "conservative" (describing estimates)     | Always means "biased toward understating the finding" |
| "would save" / "would see bill increases" | Conditional for modeled outcomes                      |

## Citations

- Cite with `@citation_key` inline. The shared bibliography is `reports/references.yaml`, generated from Zotero. **Never edit it.** If a key you need is missing, tell the user so they can add the source (the `ingest-source` skill); do not add, remove or change entries yourself.
- Key format: `{author}_{ShortTitle}_{year}`, e.g. `@nyiso_GoldBook2025_2025`. The rule is in `context/code/source_metadata_conventions.md`.
- **Pinpoint every citation** to a specific passage (a quote, a number, a finding) with the page, and for testimony and transcripts the lines. Get every pinpoint from `just sources-cite <extract.md> "<quoted words>"`, which reads the extract's page and line markers and prints e.g. `14:5-7 (PDF p. 17)`, plus a page link when the source is on DocumentCloud. Never guess or count, and never write a pinpoint (or a section or exhibit-sheet reference in place of a page) without running `sources-cite`. If the extract has no markers (`sources-cite` says so), repair it from its Zotero PDF first, whatever its length, looking up a missing `citekey` in `reports/references.yaml` before giving up ("Adding markers to an older extract" in the `extract-pdf` skill (`.claude/skills/extract-pdf/SKILL.md`)), then carry on.
- **Link the pinpoint to the passage.** For a specific fact, number or quote (the default), run `just sources-highlight <extract.md> --lines 14:5-7` (or `--quote "<words>"`), which highlights the passage on DocumentCloud and prints the linked pinpoint to paste into the footnote. For a general reference to a page or section, use the page link `sources-cite` prints. A passage across a page break takes the whole range (`--lines 19:4-20:2`): every page gets a note, and the printed link goes to the first. When `sources-highlight` refuses because its box does not match the cited lines, rerun it with `--quote`. When it refuses otherwise (a source not on DocumentCloud, a quote it can't match), use the page link and say so to the user.
- **The citation form depends on the document:** testimony and interrogatory responses write pinpoints as the paralegal does (`Karas Direct at 14:5–7`, never "PDF p."), see `.claude/skills/expert-testimony/citations.md`; memos follow `.claude/skills/memo/citations.md`; reports use footnotes, see the `report` skill.
- **Footnotes** (`[^label]`) carry tangential context, secondary sources, and technical qualifications. They carry substantive information but never essential arguments. **Place the footnote definition (`[^label]: ...`) immediately after the paragraph where it is first invoked**, not grouped at the end of the section, so it stays visible near its reference when editing the source.
- Do not use `{.aside}` for source citations or notes. Use footnotes; in reports they render in the margin via `reference-location: margin`.

## Habits to avoid in AI-drafted prose

Drafts written with an AI model pick up a few habits that make prose harder to read. These rules apply on top of the voice above and don't change it. The colon pivot ("The bottom line: …") and our established plain-English figures ("poles and wires") stay.

- **Mannered prose.** This means metaphor or flourish in place of a direct statement, such as "a dial worth turning" for "a parameter worth varying," or "load-bearing" for "important." The reader has to decode the figure before getting the point, and the figure brings connotations nobody chose. Say what you mean, and use the literal phrase when one is available.
- **Stacked compression.** Three moves make a clause hard to absorb: turning a concept into a metaphor, freezing a verb into a noun phrase, and packing several such phrases next to each other. Keep verbs as verbs, use at most one figure per sentence, and rewrite any clause that makes the reader decode two packed phrases at once as a plain spoken sentence.
- **Made-up terms.** Don't use labels coined while doing the work, such as a nickname for a method, a scenario or a group of households. Name the thing in words the reader already knows. If a new term is worth keeping, define it on first use the way our reports define _the heat pump premium_.

## What not to do

- Do not write academic prose. No "This paper examines" or "The authors find." Switchbox is not a journal.
- Do not bury the lede. The finding comes first; the methodology justification comes second (or goes in an appendix).
- Do not use passive voice for findings. "We find that X", not "It was found that X."
- Do not editorialize beyond what the data supports. Let the numbers make the argument.
- Do not use "significant" without a number attached (and not in the statistical sense unless you ran a test).
- Do not leave figures unexplained. Every chart needs a sentence before it telling the reader what to look for.
- Do not hardcode any computed number in narrative text.
