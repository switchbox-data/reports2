# How to write a Switchbox memo

This guide is for anyone at Switchbox who writes a memo: a briefing that gets colleagues up to speed on a rule, a
docket, a program, a state or a debate, or a proposal that asks someone to decide something. It explains what our memos
look like, the rules they follow, why each rule exists, and how to check your own draft before you send it.

Agents that write memos follow the same rules, in the `memo` skill
([`.claude/skills/memo/`](../../.claude/skills/memo/SKILL.md)). If you ask Claude for a memo, this is what it is
trying to produce, and this guide is what you review its draft against. For the history behind the rules (Bell Labs,
the CIA, Churchill, Amazon and others) and why we took some practices and left others, see the companion piece,
[`memo_writing_history.md`](memo_writing_history.md).

## The short version

1. Decide what kind of memo it is: **information** (help the reader understand) or **decision** (ask someone to
   choose).
2. Put the answer first: a **bottom line** of 150 words or fewer at the top, and an answer at the start of every
   section.
3. Build the body from **the reader's questions**, one section per question, each heading giving the question and its
   short answer.
4. **Source every fact** to a document you actually read, with a page number where there is one. Keep facts and our
   judgments visibly apart.
5. Say **how sure** we are, with a small fixed set of words, and say **what would change** the answer.
6. **Date** everything. Policy facts expire.
7. Write for **a smart colleague who doesn't know this topic**: define every term, explain every mechanism, give every
   number its scale. Find out what your readers already know, and pin down your **key terms** with strict
   definitions.
8. Run the **checklist** at the end of this guide before you send it.

The rest of this guide explains each step.

## 1. Two kinds of memo

Most of our memos are **information memos**. Someone asks "what's going on with the DOE water heater rule?" or "get
us caught up on California rate design," and the memo's job is to make the reader understand: what's true, what's
contested, what's uncertain and what to watch. It asks nothing of the reader except attention, and it stays neutral.

A **decision memo** asks a specific person to make a specific choice by a date: "Should we intervene in the Colorado
heat pump rate docket?" "Which of these two models should we build first?" It lays out the options fairly, then
recommends one, and ends with a place for the decider to write Approve, Disapprove or Discuss.

The terms come from government practice: the State Department distinguishes "information memos" from "action memos",
and the White House calls the second kind a "decision memo."

**Keep them apart.** If, while writing an information memo, you find that Switchbox has a choice to make, say so in the
Implications section and offer to write a decision memo. Do not slip a recommendation into the bottom line. Readers
trust an information memo because it isn't arguing for anything. A memo that quietly does both loses that trust, and
the decision it smuggles in never gets a fair look at the alternatives.

## 2. The shape of an information memo

Every information memo has the same frame. Only the body changes.

```text
Header                      title, type, "as of" date, author, status, what was asked
Bottom line                 at most 150 words
Background                  only if needed; short
One section per question    the body
What we don't know          and what to watch, with dates
Implications for Switchbox  our judgment, labeled as such
Sources                     annotated
How this memo was made      what was read, what couldn't be reached
Appendices                  detail a reader might look up but needn't read
```

### The header

```markdown
# DOE efficiency standard for residential water heaters

**Type:** Information memo\
**As of:** 2026-12-09\
**Prepared by:** Claude (draft) for JPV; **reviewed by:** Jane Doe\
**Status:** Final\
**Asked:** Is there a federal rule that will phase out electric resistance water heaters, and what do we need to know
about it?\
**Related:** none

**Abstract.** What DOE's 2024 water heater standard requires, when it takes effect, its legal status, analyses of its
market impact, related grid-connectivity standards, and the policy debate around it.
```

Why each field is there:

- **As of** tells a reader six months from now how stale the memo might be.
- **Status** (Draft, Final, Superseded by …) stops someone from relying on an old version.
- **Asked** keeps the memo honest about what it was meant to answer, and helps the next person decide if it answers
  their question.
- **Abstract** is for someone searching our memo archive: it says what the memo covers, not what it found. The bottom
  line says what it found.

This header is borrowed from Bell Labs' technical memoranda, which carried an abstract and filing details on a cover
sheet so that decades of internal work stayed findable.

### The bottom line

The bottom line is the most important paragraph you write. Three to six sentences, at most 150 words, in prose. It
answers the main question, gives the one or two numbers or dates that matter most, and says how confident we are.

The test: **a reader who stops after the bottom line can describe the topic correctly in a meeting.**

> **Not a bottom line:** This memo examines the DOE water heater standard, including its history, requirements, market
> impacts, and the policy debate surrounding it.

That is a table of contents. It tells the reader what you looked at, not what you found.

> **A bottom line**, from our [water heater memo](../memos/2026-12-09_doe_water_heater_standard.md): The Department of Energy's (DOE) 2024 efficiency standard for residential water heaters will move most new electric tank water heaters from resistance heating to heat pumps. DOE published the rule on May 6, 2024, and it applies to water heaters manufactured on or after May 6, 2029. It sets an efficiency floor for electric tanks of 20 to 120 gallons that resistance heating cannot physically reach; small "lowboy" tanks of 35 gallons or less are spared. DOE projects heat pumps rising from 3% of electric tank sales to 61%. As of December 9, 2026 the rule is unchanged: it was published too early for the Congressional Review Act, the statute bars DOE from weakening a published standard, and the Trump DOE has not proposed to reopen it. We think it is likely (55–80%) to take effect on schedule; moderate confidence, because two bills in Congress would loosen that statutory bar.

That is 150 words. It leads with what the rule does, gives the two dates and the one number that matter,
explains the mechanism in a clause, answers "why did it survive" in three reasons, and ends with a calibrated judgment.
The request had called the rule "forthcoming"; the bottom line never says so, because the dates already do.

Write the bottom line **before** the body. If you can't, you don't yet know what you think, and more drafting won't
fix that; more research or more thinking will.

Where it comes from: the military's "BLUF" (bottom line up front), Churchill's 1940 "Brevity" minute, and the rule in
US intelligence analysis that the main message comes first. These traditions disagree about a lot, but all of them
agree on this.

### The body: one section per question

You usually start with a list of questions, from the person who asked or from yourself. **Those questions are the
outline.** Each becomes a section, in order unless another order reads better.

Sometimes there is just one big question: "Why are California's electricity prices so high?" Then the sections are
the parts of the answer: the causes, the mechanisms, the competing estimates, or the steps of the argument in the order
they build on each other. Each part gets an answer-first heading, and parts can have subsections. Add one sentence
after the bottom line that lays out the route ("The answer has three parts: …"), so the reader knows how the sections
connect.

Each section heading gives the question in a few words and then the short answer:

```markdown
## Is it true? Yes, but the rule is already final, and it spares small tanks

## Has anyone evaluated the market impact? DOE in detail; others only in pieces

## What are policy circles saying? Little about this rule; the fight is over EPCA itself
```

Someone who reads only the headings gets most of the memo. Then the **first sentence** of the section gives the full
answer, and the rest supports it: the evidence, how it works, who says so and who disagrees, and what we don't know.

This is the Pyramid Principle, from Barbara Minto at McKinsey in the 1970s: state the answer, then group the support
beneath it.

**Why not a standard set of sections** ("Background", "Key stakeholders", "Analysis")? Because the reader's questions
are a better guide to what they need than any template. A fixed set of sections invites filler for the sections that
don't fit and squeezes out the question that matters but has no slot.

**You can add a section nobody asked for**, if it answers a question the reader would ask next and the memo would
mislead without it: the rule is being challenged in court, the docket was merged with another, the program's money runs
out next year. Say in "How this memo was made" what you added and why, so the person who asked can push back.

**When the premise is wrong**, answer the question as it should have been asked, and don't argue with the request in
the memo. Tell the person who asked when you hand it over, and note their original wording in "How this memo was
made". The memo will be read long after the conversation that prompted it, by people who never saw the request, and
"your premise is wrong" at the top reads as a reply to someone who isn't in the room. The facts carry the correction:
"DOE published the rule on May 6, 2024" says it isn't forthcoming without saying anyone thought it was. If someone asks
"why did the rule survive the Trump administration?" and it didn't, the section is "What happened to the rule". The
exception is a mistake so common that readers will meet it elsewhere; then state it as a fact about the world ("often
described as forthcoming, the rule has been final since 2024").

### What we don't know, and what to watch

Two short parts:

- **Open questions:** what you couldn't establish, and why (not public, not decided yet, sources disagree, ran out of
  time).
- **What to watch:** specific future events that would change the answer, each with a date and what it would change.

> **Weak:** Stakeholders should continue to monitor developments in the litigation.
>
> **Strong** (from the water heater memo): DOE's consumer "regulations review" proposal, planned for July 2026 and
> not yet published. If it names water heaters, the rule is in play and an anti-backsliding lawsuit would follow.

This comes from intelligence practice, where analysts are required to name the "indicators" that would change their
judgment. It turns a memo from a snapshot into something a reader can keep using.

### Implications for Switchbox

Our judgment about what this means for our work: which projects it touches, what we might analyze, who we might talk
to. It is labeled as judgment by its heading, kept short, and argued from the findings above. No new facts here.

### Sources and "How this memo was made"

**Sources** lists every document cited, primary documents first (laws, rules, orders, filings, data), then studies,
then commentary and news. Each entry ends with a sentence saying what it was used for and how much of it was read (in
full, in part, summary only).

**How this memo was made** is a short note for the reader deciding how far to trust the memo: who drafted it, what
kinds of sources were searched, what couldn't be reached (paywalls, sites that block downloads, documents not yet
public), which sections were added beyond the questions asked, and anything the author is unsure they got right. If
Claude drafted the memo, this is where it tells you which documents it actually read.

## 3. The rules, and why

### Source every fact to something you read

Every factual sentence needs a citation, or has to follow directly from a cited sentence near it. Cite the primary
document (the rule, the order, the filing, the tariff, the study) rather than an article about it, and give a page,
section or paragraph whenever the source has one. Never cite something you didn't open. If you only know a document
through someone else's summary, say so: "according to ACEEE's summary of the final rule."

Check every number and date against the primary document, even when a reputable secondary source gives it. While
researching the water heater memo, we found a market transformation report that cited the rule with the wrong Federal
Register page, and contractor websites that gave the wrong size cutoff for the small-tank exemption.

**How we cite.** Memos cite the way our testimony does, in footnotes:

```markdown
DOE expects heat pumps to rise from 3% to 61% of electric tank sales.[^4]

[^4]: U.S. Department of Energy, [_Energy Conservation Standards for Consumer Water Heaters_](https://pub.switch.box/<citekey>),
    final rule, 89 Fed. Reg. 37778, at 37898 (May 6, 2024) [@<citekey>].
```

Three things make this work:

- **The source is in our library.** Ingesting it (the `ingest-source` skill, or ask Claude to ingest a memo's sources)
  gives it a citation key, a public copy, and a short link at `pub.switch.box` that the document's name links to. A
  reader clicks the name and is in the document.
- **The pinpoint is looked up, not remembered.** `just sources-cite <extract> "<a few words>"` finds the words in the
  library's copy and prints the page, and the lines for testimony and transcripts (`at 39:17–19`). If it can't find
  the words, the passage isn't in the document the way you remember it.
- **The key is checked.** `just check-citekeys reports/references.yaml context/memos` confirms every key exists. The
  Google Doc version drops the keys, so the footnote has to read completely without them.

Today the short link opens the whole document and the pinpoint says which page to turn to. Once our public copies are
on DocumentCloud, citations will be able to link to the page itself. The full conventions (testimony, orders, tariffs,
statutes, reports, web pages) are in the testimony skill's
[`citations.md`](../../.claude/skills/expert-testimony/citations.md); memos follow them a little less formally.

**Why:** a memo gets forwarded, quoted and reused. An unsourced claim can't be checked, and a claim sourced to a
document the author never read is worse, because it looks checked. This is the first of the US intelligence
community's analytic standards (ICD 203): describe the quality and credibility of your sources. It matters even more
now that drafts are often written by AI, which can produce a confident sentence and a plausible-looking citation that
don't match.

### Keep facts and judgments apart

State sourced facts plainly. Mark our judgments as ours: "We read this as…", "Our assessment is…", "We think…", and
give the reasoning.

> **Blurred:** The rule survived because the administration only cares about gas appliances, and it roughly doubles
> what buyers pay.
>
> **Separated** (from the water heater memo): For 20–55 gallon tanks, a compliant heat pump costs $1,855 installed
> against $902 for a resistance tank, and first-year operating cost falls from $340 to $171; 35% of buyers come out
> behind (89 FR 37892). … Our assessment of why the rule survived: the administration's fights are over the rules
> requiring condensing gas furnaces and commercial gas water heaters, which have an organized opponent in the gas
> industry. … Moderate confidence: this is inferred from what DOE has and has not done, not from anything DOE has
> said.

The first version mixes a sourced number with a guess about motive, and a reader can't tell which is which. The second
gives the numbers with their page, then labels the motive as our inference and says why we're only moderately sure.

**Why:** the reader needs to know which sentences they can repeat as fact and which are our reading. This is another
ICD 203 standard, written after the 2002 Iraq weapons estimate, where judgments built on judgments came to read as
established fact.

### Say how sure we are, with fixed words

When you predict something (will the rule take effect on time, will the commission approve the settlement), use one of
these terms and no others:

| Term                | Means about |
| ------------------- | ----------- |
| almost no chance    | 1–5%        |
| very unlikely       | 5–20%       |
| unlikely            | 20–45%      |
| roughly even chance | 45–55%      |
| likely              | 55–80%      |
| very likely         | 80–95%      |
| almost certain      | 95–99%      |

For your key judgments, also say how **confident** we are (high, moderate or low) and why, in a clause: "moderate
confidence: the rule text is clear, but the litigation is unresolved." Likelihood is how probable the event is;
confidence is how solid the evidence and reasoning behind that estimate are. You can think something is likely and
still have low confidence in that estimate.

When you summarize a body of research, rate two things separately: how much **evidence** there is (limited, medium,
robust) and how much researchers **agree** (low, medium, high). "Lots of studies, conflicting answers" (robust
evidence, low agreement) is a common and useful finding.

**Why:** words like "possible", "likely" and "may" mean very different things to different readers. In 1951 CIA
analysts agreed that a Soviet attack on Yugoslavia was a "serious possibility"; asked afterward, the people who had
signed off on the phrase meant odds anywhere from about 20% to 80%. A 2018 survey of 1,700 people found that "likely"
meant anything from 55% to 90%. A fixed ladder makes the words mean the same thing to every reader. The ladder above is
the one US intelligence analysts are required to use; the evidence-and-agreement scale is the one the IPCC uses for
climate science.

**Don't over-hedge either.** A fact you've sourced doesn't need "appears to" or "may". Hedging every sentence makes the
real uncertainties impossible to find. And "I found no evidence of X" is not the same as "X doesn't exist": say what
you searched.

### Date everything

Every claim about status says when it was true: "As of December 2026, no court has ruled on…". The header's "as of" date
covers the memo as a whole; individual dates cover the facts that move. When you research, chase every status fact to
the present: search for later delays, court rulings, repeals, amendments and new filings.

**Why:** rules get delayed, dockets move, programs run out of money. Without dates, a memo that was right in March is
quietly wrong in June, and nobody can tell.

### Define your key terms strictly

Every memo rests on a few terms: "heat pump rate", "opt-out", "low-income", "cost shift", "a good TOU design". In
utility regulation these are often used loosely. Two reports can both say "TOU adoption" and be counting different
things, and a debate can go in circles because each side means something different by "cost shift".

So for the one to five terms your answers depend on:

1. **Use a citable definition if there is one** (a statute, rule, tariff, order, standards body or authoritative
   dataset), quote it, and cite it. If several compete, say which one you're using and why.
2. **If there isn't one, make your own**, label it as ours, and justify it: what the people using the term seem to
   mean, judging from how the sources use it, and why that's the useful line to draw. When the justification would
   interrupt the paragraph, put it in a footnote.
3. **Use the term only in that sense**, and flag sources that use it differently.

An illustrative example, as it would look in the memo's Markdown:

```markdown
In this memo, a TOU rate is **opt-out** when customers are placed on it unless they choose another rate, and stay on
it once any bill-protection period ends.[^1]

[^1]: Utilities and commissions also call these "default" rates, and some use "opt-out" for programs that enroll
    customers only temporarily. We count only permanent placement, because that is the version that would put most
    customers on TOU.
```

**Why:** a memo that never pins down its central term can't be checked, and a reader can't tell whether two numbers in
it measure the same thing. Statutes and contracts open with a definitions section for the same reason.

### Represent every side fairly

Attribute positions to whoever holds them: "the National Rural Electric Cooperative Association argued", "the
Office of Consumer Counsel argues", not "critics argue". State each position as its best advocate would. Quote short and exactly. But don't invent balance: if the
evidence mostly points one way, say so, and say why.

**Why:** our staff will meet these people and read their filings. A memo that caricatures a position leaves them
unprepared for the real argument. The Congressional Research Service, which briefs congressional staff of both parties
on contested policy, has built a long reputation on exactly this discipline.

### Completed staff work

Before you send, ask two questions:

1. Could a colleague act on this memo, or explain the topic to a partner, **without opening a single source**?
2. Would you put your name on every sentence?

If not, it isn't done. The phrase comes from a US Army staff doctrine from the Second World War: do the work so
completely that your boss only has to approve or disapprove.

## 4. Decision memos

A decision memo uses all the rules above, with a different frame:

```text
Header               plus: Decision needed, Decider, Decide by (and what happens if nobody decides)
Bottom line          the recommendation and the ask
Background           only what the decision needs
Criteria             what a good choice has to do, written before any option
Options              2–4, always including "do nothing"
Comparison           one table: options against criteria
Recommendation       which option, why, and what we give up
Risks and reversibility
What would make us revisit
Next steps if approved
Decision             ☐ Approve  ☐ Disapprove  ☐ Discuss
```

Four rules keep a decision memo honest:

1. **Write the criteria before the options.** Otherwise it's too easy to pick the answer first and choose criteria
   that favor it.
2. **Always include the status quo.** Doing nothing is a choice with its own costs; leaving it out hides them.
3. **Describe every option in its strongest form**, the way its best advocate would. If a colleague prefers an option,
   ask them to read your description of it.
4. **Say what we give up.** The recommendation section names the best argument for the best option we didn't choose.

A useful test: cover the Recommendation section and read only the options. If you can tell which one the author
prefers, the options aren't fair yet.

Also say whether the decision is easy to reverse. Amazon calls easy-to-reverse decisions "two-way doors" (try it, back
out if it fails) and hard ones "one-way doors" (a public filing, a hire, a contract). A one-way door deserves more
evidence and a more careful options section; a two-way door can be decided quickly.

## 5. Voice

### Who you're writing for

A smart colleague from a neighboring field: someone at Switchbox who knows utilities and rates, but hasn't followed
this rule, docket, state or literature. They're reading to get oriented, and they won't look anything up.

**Find out what they know.** For a memo on unfamiliar ground, Claude asks the person who requested it one question:
which of a few telling terms the readers would know without explanation, and which of the memo's central claims they
would accept without evidence. Pick the terms and claims that do the most work: someone who knows "anti-backsliding"
has followed federal appliance standards before. The answers decide how much to explain and where to spend evidence.
They are saved as reader profiles in the skill's [`readers.md`](../../.claude/skills/memo/readers.md), so the same
question isn't asked twice. You can do the same thing by hand: ask, or think through, what your readers know before
you write. The answers set depth, not whether to define: terms still get defined, because the memo will outlive its
first readers.

The biggest risk is what the psychologist Steven Pinker calls **the curse of knowledge**: once you know something, it is
very hard to remember what it was like not to know it. After reading twenty documents on a topic, its jargon feels
ordinary to you. It isn't to your reader.

### The rules

- **Define every term of art at first use**, in plain words, even ones that are common in our field: "an intervener (a
  party other than the utility that joins a rate case to argue its own position)". Spell out every acronym the first
  time; if it appears only once or twice, don't introduce it at all.
- **Explain the mechanism, not just the outcome.** Not "the rule effectively bans resistance water heaters" but what the
  rule requires, how efficient resistance models are, and why only heat pump models meet the requirement.
- **Give numbers scale.** Not "significant costs" but "$2.1 billion, about $90 per residential customer per year."
- **Say who.** Not "stakeholders" or "critics", but the organization.
- **Make the actor the subject and the action the verb.** "DOE delayed the compliance date", not "a delay of the
  compliance date was implemented."
- **Write reasoning as prose.** Bullets let you skip the "because", "so" and "unless" that carry an argument. Use lists
  only for items that really are parallel.
- **Start with the point.** Cut "This section examines…" and "It is worth noting that…". Don't end sections by
  summarizing them.
- **Headings say something.** "Most TOU peaks are too long to shift load" beats "TOU rate design."

### Words to cut

These words and habits almost always stand in for something more specific. They are also the signature of
machine-written prose, so when reviewing a draft from Claude, look for them first.

- "It's important to note", "notably", "importantly", "plays a crucial role", "a key consideration"
- "Landscape", "ecosystem", "space", "dynamics", "stakeholders", "nuanced", "multifaceted", "robust"
- "Delve", "navigate", "leverage", "underscore", "foster", "unlock"
- "Not just X, but Y"; lists of three adjectives for rhythm; rhetorical questions as transitions
- Closing paragraphs that start "Ultimately", "In summary" or "Overall"

### Before and after

> **Before:** The landscape of time-of-use rates has evolved significantly, with many utilities now offering
> innovative rate designs that leverage AMI to unlock demand flexibility. Notably, stakeholders have raised important
> concerns about equity impacts.
>
> **After:** About one in four US utilities offered a residential time-of-use (TOU) rate in 2023: a rate that charges
> more per kilowatt-hour in the hours when the grid is most strained. Most are opt-in, and in most states fewer than 5%
> of households have chosen one. Consumer advocates such as the National Consumer Law Center argue that defaulting
> customers into TOU would raise bills for households that can't shift their usage.

(The numbers in the "after" version are there to show the form; they aren't verified.)

The "after" version is longer, and better. Every sentence carries a fact a reader can use, every term is defined, and
every claim has an owner.

## 6. Figures

Some memos are better with a picture: a trend, a distribution, a tariff's hours across the day, a diagram from a rule,
or a table in a source whose layout is itself the evidence. Use one when the reader needs to see a shape; don't add one
for decoration.

There are three ways to get a figure, and the skill's [`figures.md`](../../.claude/skills/memo/figures.md) has the
commands:

- **Crop it from a PDF.** A small script renders a page, or a region of it, to a PNG. The water heater memo's Figure 1
  is DOE's own summary table, cropped from the Federal Register.
- **Screenshot it from a web page**, element by element, with the browser tools.
- **Draw it ourselves** with the `chart-review` skill and Switchbox's plotnine theme, from a small script and a CSV
  that sit next to the memo, so anyone can re-run it.

Figures live in a folder next to the memo, named like it, and are PNGs (Google Docs can't import SVG from Word files)
under 600 KB. Each one gets a numbered title, alt text that states the takeaway, and a `Source:` line. Introduce it in
the text before, and say what to take from it after. When the memo becomes a Google Doc, `just drive-create-doc`
carries the images across.

## 7. How long

| Size      | Body            | For                                                        |
| --------- | --------------- | ---------------------------------------------------------- |
| Brief     | up to 800 words | one narrow question, a status update                       |
| Standard  | 1,500–3,000     | most memos: a rule, a docket, a program, a state primer    |
| Deep dive | 3,000–6,000     | a landscape or literature survey; several linked questions |

The bottom line is at most 150 words whatever the size. Anything a reader might want to look up but doesn't need to
read goes in an appendix.

## 8. Process

1. **Write down the questions** before you research. If you were only given a topic, draft the 4–8 questions the
   reader most needs answered and check them with whoever asked.
2. **Check the premise.** "The forthcoming Biden rule" may be final, delayed or repealed. Check before building on it,
   and if it's wrong, write the memo to the corrected question (see "When the premise is wrong" above).
3. **Look at what we already have**: earlier memos in [`context/memos/`](../memos/), extracts in `context/sources/`,
   and the index in [`context/README.md`](../README.md).
4. **Research primary documents first**, keep a source log as you go (title, date, link, what you used it for, how
   much you read), and look on purpose for who disagrees with each important claim. The `discover-sources` skill
   knows where to search and checks what's already in our library.
5. **Review the evidence before you write.** For each question, list the sources your answer will rest on, and note
   the gaps: what you couldn't find, and which answers rest on one source. This is the moment to notice you're missing
   the commission's order, while it's still cheap to go get it. Then ingest the sources you'll cite.
6. **Write the bottom line**, then the body.
7. **Run the checklist** below. Better still, ask someone who doesn't know the topic to read the bottom line and tell
   you what it says.
8. **Save it** to `context/memos/<YYYY-MM-DD>_<topic>.md` and add a line to `context/README.md`, so it becomes part of
   the archive. If people will read it as a Google Doc, the `doc-style` skill makes one in house style.

### Working with Claude on a memo

You can ask Claude to "write a memo on…" or give it a list of questions. It will follow the `memo` skill: check the
premise, skim the material, ask you one question about what your readers know (unless it already has a profile for
them), and research. Then it stops once, before drafting, to show you the evidence: for each question, the sources
the answer will rest on, what's already in our library, what it couldn't find, and the library records it proposes to
add. Redirect it there if it's missing something, and approve the records. It then drafts, runs the checklist, and
tells you what it couldn't reach. If you tell it to go ahead without checking, it skips both pauses and shows you
the evidence with the draft. Review its draft the way you would a
new colleague's:

- Check two or three citations against the source, especially for numbers and dates.
- Look for sources marked "read through a summarizing tool". Some of Claude's web tools return a summary of a page
  rather than its text; the skill tells it to label those and not to quote from them, but treat any number that rests
  on one alone as unverified.
- Read "How this memo was made": what did it read in full, and what didn't it get to?
- Look for judgments phrased as facts, and for the words in the list above.
- You are the reviewer of record: put your name in the header only after you've done this.

## 9. Checklist

Run this before sending. It takes ten minutes and catches most problems.

**Structure**

- [ ] The header is complete, with an "as of" date and a status.
- [ ] The bottom line is 150 words or fewer, in prose, and answers the main question.
- [ ] Every question asked has a section whose heading and first sentence answer it.
- [ ] Sections nobody asked for are explained in "How this memo was made".
- [ ] Detail the reader doesn't need is in an appendix.

**Sources and judgment**

- [ ] Every factual sentence is cited, or follows from a cited sentence near it.
- [ ] Every cited document was actually read; secondhand knowledge is labeled.
- [ ] Every cited source is in the library, every pinpoint came from `just sources-cite`, and the key check passes.
- [ ] Every status claim has a date, and you searched for anything later.
- [ ] Judgments are marked as ours and give their reasoning.
- [ ] Predictions use the likelihood words; key judgments say how confident we are.
- [ ] Each contested position is attributed and stated fairly.
- [ ] "What to watch" names specific events with dates.

**Reader**

- [ ] Every term of art and acronym is defined at first use.
- [ ] Each key term has a strict definition, cited or labeled as ours and justified, and is used only in that sense.
- [ ] Each figure is introduced, has a numbered title, a takeaway in its alt text and a Source line.
- [ ] Mechanisms are explained, not just named.
- [ ] Every "significant", "large" or "many" has become a number with scale.
- [ ] Reasoning is in prose; lists are only for parallel items.
- [ ] None of the words to cut appear.

**Decision memos only**

- [ ] Decision, decider and deadline are in the header.
- [ ] Criteria come before options; the status quo is an option.
- [ ] Each option is in its strongest form; the options don't give away the recommendation.
- [ ] The recommendation says what we give up and whether the decision can be reversed.
