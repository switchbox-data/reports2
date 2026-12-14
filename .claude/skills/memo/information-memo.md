# Information memo

An information memo tells the reader what is true, what is contested, what is uncertain and what to watch. It asks
nothing of them except to understand. Read [`SKILL.md`](SKILL.md) first; this file covers the structure.

## Spine

```text
Header                      (SKILL.md, "The header")
Bottom line                 at most 150 words
Background                  only if the sections below need it; at most ~300 words
One section per question    answer-first; this is the body
What we don't know          and what to watch, with dates
Implications for Switchbox  our judgment, labeled as such
Changed since the last memo only when updating an earlier memo
Sources                     annotated
How this memo was made      what was read, what was added, what could not be reached
Appendices                  detail, long tables, full timelines, quoted rule text
```

The spine is fixed. What goes in the body is not: it comes from the questions.

## Bottom line

Three to six sentences, at most 150 words. It answers the main question directly, gives the one or two numbers or
dates that matter most, and says how confident we are in the key judgment. If the premise of the request was wrong,
the bottom line simply states the facts; it does not say "the premise is wrong" (workflow step 2 in `SKILL.md`).

Write it as prose, not bullets. A reader who stops after the bottom line should be able to describe the topic
correctly in a meeting.

> **Bad:** This memo examines the DOE water heater standard, including its history, requirements, market impacts, and
> the policy debate surrounding it.
>
> That is an abstract, not a bottom line. It tells the reader what the memo is about, not what it found.

## Background

Include it only when the sections that follow would not make sense without it: a definition the whole memo relies on,
how the process works (how a federal efficiency standard is set, how a rate case runs), or the two or three events that
led here. Keep it short and specific to what the body needs. If background grows past ~300 words, most of it belongs in
an appendix or in the section that uses it.

## The body: one section per question

### Building sections from the questions

Requests come in two shapes, and both work the same way: the sections are the parts of the answer.

- **Several questions**, independent or building on each other. Each question becomes a section.
- **One big question** ("Why are California's rates so high?", "What does the literature say about the cost impact of
  data centers?"). Break the answer into the parts a reader needs to follow it, the way the Pyramid Principle groups
  support under a conclusion: the causes, the mechanisms, the competing estimates, or the steps of the argument in the
  order they build. Each part becomes a section with an answer-first heading, and a section may have `###`
  subsections when its part has parts. After the bottom line, add one sentence that lays out the route ("The answer
  has three parts: …") so the reader knows how the sections connect. A long answer to one question is usually a Deep
  dive.

The rules below apply to both shapes.

- Each question the user asked becomes one `##` section. Keep their wording recognizable so they can find their
  answer.
- The heading gives the question in a few words and then the short answer, as in the water heater memo:
  `## Is it true? Yes, but the rule is already final, and it spares small tanks` or
  `## Has anyone evaluated the market impact? DOE in detail; others only in pieces`.
  Scanning the headings alone should give a reader most of the bottom line.
- The section's first sentence gives the full answer. The rest is the support: evidence, mechanism, dates, who says so,
  and what is uncertain about it.
- Order: the user's order, unless a different order makes the memo easier to follow (for example, "what does the rule
  require" before "when does it kick in"). Questions that overlap can share a section; say so in the heading.
- If the premise of a question turned out false, answer the question that survives rather than dropping it, and
  phrase the heading as that question. Asked "why did the rule survive the Trump administration?" about a rule that
  was repealed, the section is "What happened to the rule", and it explains the repeal.
- If a question is ambiguous, open its section with the reading you chose: "'What policy idea?' is ambiguous; we read
  it as the policies the rule sets up or that people propose alongside it."
- Positions that a primary document summarizes, such as public comments described in a final rule, can be cited to
  that document ("NRECA argued… (89 FR 37799)"). Say once, in "How this memo was made" or a table's note, that the
  positions come from the agency's summary of the comments.

### Adding a section the user did not ask for

Add one only when it answers a question the reader would ask next and the memo would mislead without it: the rule is
being litigated, the docket was consolidated with another, the program's funding runs out next year. Do not add
sections because memos usually have them ("History", "Overview", "Key stakeholders").

For each added section, write one line in "How this memo was made" saying what it covers and why it was needed. The
user can then tell you to drop it.

### Inside a section

- Prose for reasoning. A list only for parallel items (the five requirements of a statute, the parties to a docket).
- Explain mechanisms. From the water heater memo: "A resistance element turns each kilowatt-hour into at most one
  kilowatt-hour of heat, so resistance tanks have 'a maximum UEF of 1.00' (89 FR 37834)." That one sentence explains
  why a floor of 2.30 means heat pumps, which "the standard effectively requires heat pumps" would not.
- Use a pattern from [`patterns.md`](patterns.md) when the material has that shape: a timeline for sequence, a
  positions table when parties disagree, an evidence-and-agreement grid for a literature.
- Define each key term (standard 10 in `SKILL.md`) where it first matters. Footnotes (`[^1]`) are for the
  justification of a definition we chose and other asides that would break the paragraph; citations stay inline.
- Quote the primary text when exact wording matters (statutory language, an order's directive, a rule's applicability
  clause). Keep quotes short and cite them to the page.

## What we don't know, and what to watch

Two short parts.

**Open questions:** the things we could not establish, and why: not public, not yet decided, sources disagree, or we
did not get to it. One or two sentences each.

**What to watch:** concrete events that would change the answer, each with a date or a time frame and what it would
change. "If DOE grants the industry petition for an extension (decision expected by mid-2027), the compliance date moves
to…" Do not list events without saying why they matter.

## Implications for Switchbox

Our judgment about what the findings mean for Switchbox's work: which projects it touches, what we might analyze,
whom we might talk to. Label it as judgment (the section title does that), keep it short, and reason from the
findings above. Do not introduce new facts about the topic here; facts about Switchbox's own work (what our models can
do, which states we cover, a project underway) are fine without a citation.

If the findings point to a choice Switchbox has to make, name the choice in one sentence and offer a decision memo. Do
not make the recommendation here.

## Changed since the last memo

Only when this memo updates an earlier one. List what changed (a new filing, a court ruling, a corrected fact) and
which judgments moved and why. Set the earlier memo's status to "Superseded by <this memo's path>".

## Sources

The footnotes carry the citations ([`citations.md`](citations.md)). This list is the reader's map of the evidence:
what each source is, what it was used for, and how much of it was read. Group by kind, primary first: laws and rules, regulatory filings and orders, data, studies and reports, commentary and
news. One entry per source:

```markdown
- DOE, [_Energy Conservation Program: Energy Conservation Standards for Consumer Water Heaters_](https://pub.switch.box/<citekey>),
  final rule, 89 Fed. Reg. 37778 (May 6, 2024) [@<citekey>]. The rule itself; efficiency levels, compliance dates and
  DOE's impact analysis. Read in part: summary and sections II–V.
```

The last sentence of each entry says what it was used for and how much of it you read (in full, in part, summary only).

## How this memo was made

A short paragraph or list for the reader who wants to know how far to trust the memo:

- Who drafted it (person or agent) and when.
- The kinds of sources searched, and anything that could not be reached (paywalls, sites that block downloads,
  documents not yet public).
- Sections added beyond the questions asked, with one line each on why.
- Anything you are unsure you got right, so a reviewer knows where to look.

## Appendices

Anything a reader might want to look up but does not need to read: full timelines, long comparison tables, the text of
the rule's key provisions, data tables. Label them A, B, C and refer to each from the body at least once.
