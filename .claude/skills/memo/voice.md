# Voice

How a memo should read. Part 1 is drawn from research on clear writing and applies to anyone's prose. Part 2 is
Switchbox's house rules for memos, including the failure modes we see in AI-drafted memos. The general Switchbox
voice in the `writing` skill (`.claude/skills/writing/SKILL.md`: number formatting, active voice, no vague quantification)
apply too; where they conflict with this file for an internal memo, this file wins.

## The reader

Write for a smart colleague from a neighboring field: someone at Switchbox who knows how utilities and rates work, but
has not followed this rule, docket, state or literature. They are reading to get oriented quickly and accurately. They
will not look anything up.

[`readers.md`](readers.md) and the reader check (workflow step 4 in `SKILL.md`) say more precisely what a given
audience knows. Use them to decide how much to explain, never to skip a definition.

## Part 1: What the research says

### The curse of knowledge (Pinker, _The Sense of Style_, 2014)

The main cause of unclear writing is that writers cannot remember not knowing what they know. They skip steps, use
their own shorthand and assume context the reader lacks. Research makes this worse: after reading twenty documents on a
topic, its vocabulary feels ordinary. Counter it deliberately:

- **Define terms of art at first use**, in plain words, even common ones in our field (TOU, rate case, intervener,
  docket, MCOS, URDB). One clause is usually enough: "an intervener (a party other than the utility that joins a rate
  case to argue its own position)".
- **Explain mechanisms, not just outcomes.** Not "the standard effectively bans resistance water heaters" but what the
  standard requires, what efficiency resistance models reach, and why only heat pump models meet the requirement.
- **Give one concrete example** for each abstraction: a real utility's rate, a real household's bill, a real filing.

### Classic style (Thomas and Turner, _Clear and Simple as the Truth_, 1994; Pinker)

Write as if pointing at something the reader can see: here is the rule, here is what it does. Present the world, not
your research process. "The commission approved the rate in March" — not "Our review of the docket revealed that the
commission had approved the rate."

### Characters and actions (Williams, _Style: Lessons in Clarity and Grace_)

Make the actor the grammatical subject and the action the verb. "DOE delayed the compliance date", not "A delay of the
compliance date was implemented." Turn nouns made from verbs back into verbs: "decide" not "make a decision", "analyze"
not "conduct an analysis of".

### Old before new (Gopen and Swan, "The Science of Scientific Writing", 1990)

Readers expect a sentence to start from something they already know and end on the new point. Put the familiar link to
the previous sentence first and the important new information last, where it gets the stress.

> The commission approved the new rate in March. **Two months later**, the utility **asked to change it again.**

The second sentence starts from the March approval (old) and ends on the request to change it (new).

### Plain language (Gowers, _Plain Words_, 1948; Orwell, 1946; the Federal Plain Language Guidelines)

Prefer the short familiar word, cut words that do no work, use the active voice, and write sentences that average 15
to 25 words. These are defaults, not laws: a precise technical term beats a vague plain one, but then it gets defined.

### Prose over bullets (Amazon's narrative memos; Tufte on the Columbia shuttle slides)

Bullets let a writer skip the connecting words (because, so, but, unless) that carry the reasoning, and let the reader
miss which point depends on which. Write reasoning as sentences and paragraphs. Use a list only for items that really
are parallel and independent.

## Part 2: Switchbox house rules for memos

These are our additions. Several target the habits of AI-drafted memos specifically.

1. **Assume less.** If you are unsure whether the reader knows a term, define it. Over-explaining costs a reader a
   second; under-explaining costs them the paragraph.
2. **No unexplained acronyms.** Spell out at first use with the acronym in parentheses. If an acronym appears only once
   or twice, do not introduce it at all.
3. **Numbers, with scale.** Replace "significant", "substantial", "many", "a growing number" with the number, and give
   it scale: a share, a comparison, a per-household figure. "$2.1 billion" means little; "$2.1 billion, about $90 per
   residential customer per year" means something.
4. **Say who.** Not "critics argue" or "some stakeholders believe" but the organization and, where it matters, the
   document.
5. **One idea per paragraph**, stated in its first sentence.
6. **No throat-clearing.** Start with the point. Cut openers that announce what is coming ("This section examines…",
   "It is worth noting that…"). Do not end a section by summarizing it.
7. **Hedge only by the ladder.** Uncertainty is stated with the terms and confidence levels in `SKILL.md`, once, where
   it applies. Do not scatter "may", "might", "potentially", "arguably" through sentences that are sourced facts.
8. **We, not passive.** Switchbox's judgments are "we think", "our read". The memo's facts are stated plainly.
9. **Headings say something.** "Most TOU rates have peaks too long to shift load" beats "TOU rate design quality".

### Words and habits to cut

The list applies to your own prose. Quotations, statutory terms ("significant conservation of energy") and names keep
their wording. These appear far more often in AI-drafted text than in good human writing, and almost always signal filler. Replace
them with the specific thing they stand in for, or delete them.

- **Filler phrases:** "it's important to note", "it is worth noting", "notably", "importantly", "in today's
  [anything]", "plays a crucial role", "a key consideration", "at the end of the day".
- **Vague abstractions:** "landscape", "ecosystem", "space", "framework" (unless it names a specific one),
  "stakeholders" (name them), "dynamics", "implications" in running text (say which; the section title is fine),
  "robust" (except in the evidence grid), "nuanced", "multifaceted", "complex" (say what makes it so).
- **Inflated verbs:** "delve", "navigate", "leverage", "underscore", "highlight" (as a verb of emphasis), "foster",
  "unlock", "drive" (when "cause" or "raise" is meant).
- **Rhetorical tics:** "not just X, but Y"; triplets of adjectives or clauses for rhythm; "X isn't merely… it's…";
  rhetorical questions as transitions; a colon or dash before every punchline.
- **Empty closers:** "Ultimately…", "In summary…", "Overall…", and closing paragraphs that restate the section.
- **Bolded phrase at the start of every bullet or paragraph.** Use a bold lead-in only for a real list of named items.

### Before and after

> **Before:** The landscape of time-of-use rates has evolved significantly, with many utilities now offering
> innovative rate designs that leverage AMI to unlock demand flexibility. Notably, stakeholders have raised important
> concerns about equity impacts.
>
> **After:** About one in four US utilities offered a residential time-of-use (TOU) rate in 2023, a rate that charges
> more per kilowatt-hour in the hours when the grid is most strained [citation]. Most are opt-in, and in most states
> fewer than 5% of households have chosen one [citation]. Consumer advocates such as the National Consumer Law Center
> argue that defaulting customers into TOU would raise bills for households that cannot shift their usage [citation].

(The numbers in the "after" example show the form, not verified facts. Do not reuse them.)
