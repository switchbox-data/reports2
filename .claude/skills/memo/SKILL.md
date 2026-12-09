---
name: memo
description: >-
  Research and write an internal Switchbox memo. Two types: an information memo that gets staff caught up on a rule,
  law, docket, program, market, jurisdiction or policy debate, and a decision memo that asks someone to choose between
  options. Use when the user asks for a memo, a briefing, a research write-up, to "get caught up on" or "tell me about" a
  policy topic, gives a list of research questions about one, or asks "should we…" about an internal choice.
---

# Memos

A Switchbox memo is written for Switchbox staff: people who know energy policy and rates well, but not necessarily the
topic at hand. They read the memo to understand something (information memo) or to decide something (decision memo).
The memo has to stand on its own: a reader should never need to open a source to follow it.

This file holds the standards every memo meets and the workflow. Read the file for the memo type before drafting:

| File                                         | Read when                                                                 |
| -------------------------------------------- | ------------------------------------------------------------------------- |
| [`information-memo.md`](information-memo.md) | Writing an information memo (the default)                                 |
| [`decision-memo.md`](decision-memo.md)       | Writing a decision memo                                                   |
| [`research.md`](research.md)                 | Always, before researching: where to look and how to verify               |
| [`patterns.md`](patterns.md)                 | The material has a shape a table or timeline would show better than prose |
| [`voice.md`](voice.md)                       | Always, before drafting and again in review                               |

The same material for people is [`context/methods/memo_writing_guide.md`](../../../context/methods/memo_writing_guide.md).
Why each rule exists, and where it comes from, is in
[`context/methods/memo_writing_history.md`](../../../context/methods/memo_writing_history.md). A finished example is
[`context/memos/2026-12-09_doe_water_heater_standard.md`](../../../context/memos/2026-12-09_doe_water_heater_standard.md).

## Choose the type

| The request                                                                             | Type                                                                                      |
| --------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------- |
| "Tell me about…", "get us caught up on…", "what's happening with…", a list of questions | **Information memo.** Nothing is asked of the reader except to understand.                |
| "Should we…", "help us decide…", "which option…", "make the case for…"                  | **Decision memo.** Names the decision, the decider and the deadline; recommends.          |
| An information memo turns up a choice Switchbox has to make                             | Stay an information memo. Flag the decision under Implications and offer a decision memo. |

Do not slip a recommendation into an information memo's bottom line. Keeping the two types apart is what lets readers
trust an information memo to be neutral.

## Workflow

1. **Pin down the request.** Write down, in the user's words: the questions, who will read the memo, why they need it
   now (the user often says: "because it might interact with the water heater rule"), the type, and the size (below).
   - If the user gave questions, they are the memo's outline. Keep every one. A compound question ("why it has that
     effect, why it survived, and when it kicks in") may become several sections; that is not adding a section.
   - If a question is ambiguous and you are proceeding without checking, pick the most useful reading, state it in the
     section's first sentence, and note it in "How this memo was made".
   - If the user gave only a topic, draft the 4–8 questions the reader most needs answered, show them, and wait for a
     go-ahead, unless the user said to proceed without checking.
2. **Check the premise.** Requests carry assumptions ("a forthcoming rule from the Biden administration", "Colorado
   requires heat pump rates"). Verify each one first. If one is wrong or out of date, that is the memo's first finding.
3. **Check what we already have.** Search `context/` (the README index, `context/memos/`, `context/sources/`) and
   `reports/references.yaml` for the topic. Earlier memos and extracts save time and keep us consistent; if an earlier
   memo exists, this one updates it (see "Changed since the last memo" in the type file).
4. **Research**, following [`research.md`](research.md): where to look for federal rules, legislation, courts, state
   dockets and literature; how to handle pages you could only read through a summarizing tool; and how to verify.
   The short version:
   - **Primary documents first:** the rule, statute, order, filing, tariff or study itself, not an article about it.
   - **Read what you cite.** If you know a document only through someone else's summary, cite it that way ("according
     to ACEEE's summary of the final rule").
   - **Verify every number and date against the primary document.** Secondary sources often get them wrong.
   - **Chase every status claim to the present.** Search for anything later: delays, stays, court rulings,
     rescissions, amendments, new filings. Policy facts expire.
   - **Keep a source log** as you go. It becomes the Sources section and the "How this memo was made" note.
   - **Look for disagreement on purpose.** For every claim that matters, search for who disputes it.
5. **Write the bottom line first**, before the body. If you cannot write it, you are not done researching.
6. **Draft** the body by the type file, using [`patterns.md`](patterns.md) where the material calls for one.
7. **Review** against the checklist at the end of this file. Fix, then review again.
8. **Deliver.**
   - Save the memo as Markdown to `context/memos/<YYYY-MM-DD>_<short_slug>.md` (the date is the "as of" date) and add
     its row to `context/README.md` under `memos/`. If you were told not to edit other files, give the row in your
     report instead.
   - If the user wants a Google Doc, follow the `doc-style` skill (`just drive-create-doc`).
   - List the primary sources worth keeping and offer to ingest them with the `ingest-source` skill. Do not ingest
     without approval.
   - In chat, give the bottom line, the path, and anything you could not reach or verify.

## Sizes

Pick the smallest size that answers the questions. When the user does not say, use Standard.

| Size      | Body prose        | Use for                                                    |
| --------- | ----------------- | ---------------------------------------------------------- |
| Brief     | up to 800 words   | One narrow question, a quick status check, an update       |
| Standard  | 1,500–3,000 words | Most requests: a rule, a docket, a program, a primer       |
| Deep dive | 3,000–6,000 words | A landscape or literature survey; several linked questions |

"Body prose" counts the words in the sections between the bottom line and Sources, excluding tables. The header,
bottom line, tables, Sources, "How this memo was made" and appendices do not count. A request with more than five
questions may run up to a quarter over its size, or move up to the next one.

The bottom line is at most 150 words at every size. When length and completeness pull against each other, keep the
answers and the explanations of terms and mechanisms in the body, and move supporting detail (timelines, positions,
long tables, secondary evidence) to appendices. Do not cut definitions to save words.

## Standards for every memo

These come mostly from US intelligence analytic standards (ICD 203), plain-language research, and the briefing practice
of the Congressional Research Service and GAO. The history file explains each.

1. **Answer first.** The bottom line opens the memo. Each section opens with its answer. Method, caveats and detail come
   after the point they support.
2. **Every factual claim has a source you opened.** Cite with a link and a pinpoint (page, section, paragraph, docket
   page) wherever the source has one. Prefer the primary document. Never cite a document you did not open; never
   reconstruct a citation from memory.
3. **Facts and judgments look different.** State sourced facts plainly, with their citation. Mark judgments as ours
   ("We read this as…", "Our assessment:", "We think…") and give the reasoning. Judgments about what Switchbox should
   make of it go in the Implications section.
4. **Uncertainty is calibrated, not sprinkled.**
   - For predictions (will the rule take effect, will the commission approve, will the next administration enforce
     it), use one term from this ladder and no others. Predictions that turn on a future actor's discretion still get
     a term; say whose decision it is.

     | Term                | Probability |
     | ------------------- | ----------- |
     | almost no chance    | 1–5%        |
     | very unlikely       | 5–20%       |
     | unlikely            | 20–45%      |
     | roughly even chance | 45–55%      |
     | likely              | 55–80%      |
     | very likely         | 80–95%      |
     | almost certain      | 95–99%      |

   - For each key judgment, say how confident we are (high, moderate, low) and why, in one clause: "moderate
     confidence: the rule text is clear, but the litigation is unresolved." In the bottom line, do this only for the
     main judgment.
   - Statements about where evidence or opinion stands ("most studies find…", "the weight of evidence favors…") are
     not predictions and do not need a ladder term; they need the studies cited.
   - When summarizing a body of research, rate the evidence (limited, medium, robust) and the agreement among
     researchers (low, medium, high) separately: "Robust evidence, low agreement."
   - Do not hedge sourced facts. "The commission approved the settlement on <date>," with a citation to the order, needs no "appears to".
   - "I found no evidence of X" is not "X does not exist." Say what you searched.
5. **Everything is dated.** The header carries an "as of" date. Every claim about status says when it was true ("As of
   December 2026, no court has…"). Name the date of each source in the Sources section; for an undated web page, give
   the date you accessed it.
6. **Say what would change the answer.** For anything still in motion, list what to watch and when: the next filing
   deadline, the compliance date, the court calendar, the next rate case.
7. **Report every side in its strongest form.** Attribute positions to who holds them ("the utility argues…", "the
   consumer advocate argues…"). State each as its best advocate would. Quote sparingly and exactly. Do not invent a "both sides" balance
   the evidence does not support; say where the weight of evidence lies.
8. **Completed staff work.** Before delivering, ask: could a staff member act on this memo, or explain the topic to a
   partner, without opening a single source? Would you put your name on every sentence?
9. **Written for a smart reader new to the topic.** Follow [`voice.md`](voice.md); for memos it takes precedence over
   the general conventions in `AGENTS.md`. Define every term of art and acronym, explain mechanisms ("why the rule has
   that effect"), and use concrete numbers.

## The header

Every memo starts with this block:

```markdown
# <Topic, as a reader would search for it>

**Type:** Information memo | Decision memo\
**As of:** YYYY-MM-DD\
**Prepared by:** <author>; **reviewed by:** <name, or "not yet reviewed">\
**Status:** Draft | Final | Superseded by <path>\
**Asked:** <the request, in the asker's words, or a one-sentence paraphrase if it was long>\
**Related:** <earlier memos, reports or context files, or "none">

**Abstract.** <Two or three sentences a person searching the archive would read to decide whether this memo is the one
they want. Topic and scope, not the findings.>
```

A memo drafted by an agent says so: `**Prepared by:** Claude (draft) for <requester's name>`. For **Asked**, quote
the request if it is a sentence or two; for a longer one, quote the premise and paraphrase the questions. The abstract describes; the
bottom line concludes. They are different on purpose.

## Review checklist

Run this before delivering. It is the memo's equivalent of a test suite.

**Structure**

- [ ] The header is complete, with an "as of" date and status.
- [ ] The bottom line is 150 words or fewer and answers the main question. A reader who stops there has the gist.
- [ ] Every question the user asked has a section, in their order unless a different order reads better, and each
      section's first sentence answers it.
- [ ] Any section the user did not ask for is named in "How this memo was made" with one line on why it was added.
- [ ] Detail the reader does not need is in an appendix.

**Sourcing and judgment**

- [ ] Every factual sentence is cited, or follows directly from a cited sentence near it.
- [ ] Every cited document was opened; secondhand knowledge, and pages read only through a summarizing tool, are
      labeled as such. No quotation comes from a summary.
- [ ] Every number and date was checked against the primary document.
- [ ] Every status claim has a date, and you searched for later developments.
- [ ] Judgments are marked as ours and give their reasoning; none hides in a sentence that reads like fact.
- [ ] Predictions use the likelihood ladder; key judgments state a confidence level.
- [ ] Each contested position is attributed and stated in its strongest form.
- [ ] "What to watch" names concrete events with dates.

**Reader**

- [ ] Every acronym and term of art is defined at first use (an acronym used once is spelled out instead).
- [ ] Each mechanism is explained, not just named.
- [ ] Every "large", "significant" or "many" is replaced by a number, or by a comparison that gives it scale
      (quotations and statutory terms excepted).
- [ ] Bullets are used only for lists of parallel items; reasoning is in prose.
- [ ] None of the phrases in [`voice.md`](voice.md) "Words and habits to cut" appear, outside quotations and the
      memo's fixed section titles.

**Honesty**

- [ ] "How this memo was made" lists what was read in full, what was read in part, and what could not be reached.
- [ ] Nothing in the memo claims more certainty than the sources support, and nothing hedges what they establish.
