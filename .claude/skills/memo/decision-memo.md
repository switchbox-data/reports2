# Decision memo

A decision memo asks a named person to make a named choice by a date. It lays out the options fairly and then
recommends one. Read [`SKILL.md`](SKILL.md) first; every standard there still applies. This file covers what changes.

## What is different from an information memo

|                    | Information memo                           | Decision memo                             |
| ------------------ | ------------------------------------------ | ----------------------------------------- |
| Asks of the reader | Understanding                              | A decision, by a date                     |
| Stance             | Neutral; our judgment kept to Implications | Fair to every option, then recommends one |
| Body organized by  | The questions asked                        | Criteria, then options                    |
| Ends with          | What to watch                              | Approve / Disapprove / Discuss            |

## Spine

```text
Header               plus: Decision needed, Decider, Decide by
Bottom line          the recommendation and the ask; at most 150 words
Background           only what the decision needs
Criteria             what a good choice has to do, stated before any option
Options              2–4, always including the status quo
Comparison           one table: options against criteria
Recommendation       which option, why, and what it costs us
Risks and reversibility
What would make us revisit
Next steps if approved
Decision             Approve / Disapprove / Discuss
Sources              and How this memo was made
Appendices
```

## Header additions

Add three lines to the standard header, right after **Type**:

```markdown
**Decision needed:** <one sentence, phrased so "approve" has a clear meaning>\
**Decider:** <name or role>\
**Decide by:** <date, and what happens if no decision is made by then>
```

"What happens if no decision is made" is usually the status quo option. Saying so makes the cost of delay visible.

## Bottom line

The recommendation in the first sentence, the ask in the second ("Approve X so that we can Y by Z"), then the main
reason and the main cost. At most 150 words.

## Criteria before options

List what a good choice must do, before describing any option: fits the budget, can be done by the deadline, keeps a
partner relationship, produces analysis we can publish. If some criteria matter more than others, say which.

Writing the criteria first is the main guard against working backwards from a preferred answer. Do not add a criterion
after you see which option it favors. If you discover a criterion late, add it and re-score every option.

## Options

- **Two to four options**, one of which is always the status quo or "do nothing". If the status quo is not viable, say
  why in its own entry rather than leaving it out.
- **Each option in its strongest form.** Write it as its best advocate would. If someone on the team prefers it, ask
  them (or read what they wrote) before describing it.
- For each: what it is, in two or three sentences; how it does on each criterion; what it costs (money, staff time,
  relationships); its main risk; and whether it can be undone.
- Options are mutually exclusive. If two can be combined, the combination is its own option.

## Comparison

One table, options as rows and criteria as columns, with a short phrase in each cell ("$40k, within budget"; "misses
the March filing date"). Avoid scores and color codes that hide the reasoning.

## Recommendation

Which option, and why, in terms of the criteria. Then, in its own paragraph, **what we give up by choosing it**: the
strongest point for the best option not chosen. If people on the team disagree with the recommendation, say so and
state their view fairly; name them only with their agreement.

## Risks and reversibility

Name the main things that could go wrong with the recommended option and how we would notice. Say whether the
decision is easy to reverse (a two-way door: try it, back out if it fails) or hard (a one-way door: a public filing, a
hire, a contract). A hard-to-reverse decision needs more evidence and a more careful options section; an easy one can
be made quickly.

## What would make us revisit

The signposts, with dates: "If the commission rejects the settlement, or if the second grant does not come through by
June, revisit this."

## Next steps if approved

Who does what by when. Two to five lines.

## Decision

End with the decision block, for the decider to fill in:

```markdown
**Decision:** ☐ Approve ☐ Disapprove ☐ Discuss\
**Decided by:** ______ **Date:** ______\
**Notes:**
```

## Sources for internal decisions

Internal decisions often rest on internal material: Linear issues, meeting notes (Granola), Slack threads, budgets, our
own analysis outputs. Cite these like any other source, with a link and a date, and quote them exactly. Do not
attribute a view to a colleague from memory or inference; cite where they said it, or leave it out.

## Honesty rules

- Criteria come before options, and no criterion is added to favor an option.
- Every option is described in its strongest form; none is a straw man.
- The status quo is always an option.
- The options section reads the same whichever option is recommended. Test: could a reader who skipped the
  Recommendation section tell from the options which one you prefer? If so, rewrite the options.
- When you do not know the team's preferences or constraints, ask. Do not invent them.
