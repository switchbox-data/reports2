# The making of the Switchbox memo

_Where our memo rules come from, what problem each one was invented to solve, and which ones we took or left._

Switchbox has two tools for writing memos: the [`memo` skill](../../.claude/skills/memo/SKILL.md) that agents follow,
and the [memo writing guide](memo_writing_guide.md) for people. Neither was made up from scratch. Almost every rule in
them was invented by someone else, decades ago, to fix a specific way that written briefings go wrong. This piece tells
those stories.

It is organized by problem, not by date, because each convention makes sense only next to the failure it was built to
prevent. Each section ends with what we took and what we left behind. If you have ever wondered why our memos open
with a 150-word bottom line, why they say "likely" and never "possibly", or why they carry an "as of" date, the answers
are here.

## 1. Nobody reads long memos

### Procter & Gamble: "Boil it down to something I can grasp"

Richard Deupree ran Procter & Gamble from 1930 to 1948, and he is remembered for refusing to read any memo longer than
a single typewritten page. His reasoning was about thinking, not reading time: "Part of my job is to train people to
break down an involved question into a series of simple matters. Then we can all act intelligently."[^deupree] A one-page limit
forces the writer to decide what matters before the reader has to. The P&G one-page memo became famous enough that
Peters and Waterman featured it in _In Search of Excellence_ in 1982.

The best-known P&G memo broke the rule. In 1931 Neil McElroy, a junior advertising manager on Camay soap, wrote three
pages proposing that each brand have one person responsible for its success. Deupree approved it, and brand
management, one of the most copied ideas in American business, began as a memo three times the house limit.[^mcelroy]

### Churchill: "short, crisp paragraphs"

On August 9, 1940, in the middle of the Battle of Britain, Winston Churchill sent his War Cabinet a one-page minute
titled "Brevity." Nearly all the papers he had to read, he wrote, were far too long, and energy was wasted looking for
the essential points. He asked for four things: main points in short, crisp paragraphs; complicated factors and
statistics moved to an appendix; sometimes just a list of headings, to be expanded in conversation; and an end to
"woolly phrases" like "consideration should be given to the possibility of carrying into effect," most of which could
be cut or replaced by a single word. He predicted that the result would look rough beside officialese, but that "the
discipline of setting out the real points concisely will prove an aid to clearer thinking."[^brevity]

Eleven years later, back in office, he sent the minute around again.[^brevity1951]

### The military: bottom line up front

The US Army's correspondence regulation (AR 25-50) puts the same idea into doctrine. Its standard for effective
writing is writing that can be understood in a single rapid reading.[^ar2550] It asks for the bottom line, the conclusion or
recommendation or reason for writing, in the first paragraph. "BLUF" has since spread from military staff work into
business and government writing generally.

### What we took, and what we left

**Took:** the bottom line, at most 150 words, at the top of every memo. Appendices for detail. Churchill's point that
brevity is a thinking discipline and not just a courtesy: our skill tells writers that if they can't write the bottom
line, they aren't done researching.

**Left:** the one-page limit on the whole memo. A docket with eight parties, or a literature on TOU adoption, doesn't
fit on a page without becoming a list of assertions. We cap the summary instead, and use three sizes for the body
(brief, standard, deep dive). The McElroy memo suggests Deupree would have understood.

## 2. Half-finished work handed upward

In January 1942 the US Army's Provost Marshal General's office circulated a memo defining "completed staff work." (The
attribution is disputed: it is usually credited to Colonel Archer Lerch, but versions also circulated in the Canadian
Army, and its exact origin is unclear.)[^cswwiki] It defined the idea as "the study of a problem, and presentation of its
solution, in such form that all that remains to be done on the part of the head of the staff division, or the
commander, is to indicate his approval or disapproval of the completed action."[^csw]

The problem it attacked was staff officers handing their chiefs half-finished problems: questions instead of answers,
long memos instead of decisions, the burden of finishing the thinking pushed upward. Its final test has outlived the
war: "If you were the chief, would you be willing to sign the paper you have prepared and stake your professional
reputation on its being right?"

### What we took, and what we left

**Took:** the test, adapted. Before delivering, a writer asks whether a colleague could act on the memo without opening
a single source, and whether they would put their name on every sentence. For decision memos the original doctrine
applies almost as written: the decider should only have to tick Approve, Disapprove or Discuss.

**Left:** the chain of command. Most of our memos inform rather than seek approval, and they are written for peers.

## 3. Where did we put that?

From the 1940s on, Bell Telephone Laboratories ran on Technical Memoranda. Each TM had a unique number encoding the
year, the department and a sequence; a cover sheet with the title, authors, date and a short abstract; and a
distribution list naming every part of the Labs that might care.[^noll] In 1966 the Labs automated the distribution list
with a system called MERCURY: authors tagged each memo with subject codes, readers registered their interests, and a
computer matched the two and printed the mailing labels.[^mercury] It was, in effect, a subscription service for internal
research, decades before the web.

The problem was institutional memory. Bell Labs employed thousands of researchers working on related problems across
decades, and the knowledge in their memos was useless if nobody could find it or knew it existed. Some of the most
important documents in computing, including early versions of the C reference manual, first circulated as TMs.[^cmanual]

### What we took, and what we left

**Took:** the header. Every Switchbox memo carries a title, type, "as of" date, author and reviewer, status (draft,
final, or superseded by a later memo), the question asked, related memos, and an abstract that describes what the memo
covers (not what it found). Memos are saved to [`context/memos/`](../memos/) and indexed in `context/README.md`, so the
archive is searchable by people and agents. An update says what changed since the last version and marks the old one
superseded.

**Left:** numbering and distribution lists. Dated filenames, git history and an index do the same job.

## 4. "What did you mean by 'serious possibility'?"

This is the longest section, because the intelligence community thought harder than anyone about a problem at the
center of policy research: how to tell a reader how sure you are.

### Sherman Kent and the Yugoslavia estimate

In March 1951 the CIA's new Board of National Estimates published NIE 29-51, on whether the Soviet bloc would invade
Yugoslavia that year. Its key judgment was that an attack "should be considered a serious possibility." A few days
later the chairman of the State Department's Policy Planning Staff asked Sherman Kent, a Yale historian and one of the
Board's leaders, what odds "serious possibility" meant. Kent said he personally had meant about 65 to 35 in favor of an attack. The official was
jolted: he and his colleagues had read it as much lower. Kent then asked the Board members who had agreed on the phrase
what they had meant. The low man was thinking of odds of about 20 to 80; the high man, 80 to 20.[^kent] They had agreed on the words without agreeing on
the judgment.

Kent spent years arguing that estimative words should be tied to numbers. In "Words of Estimative Probability"
(1964), he proposed a scale: "almost certain" for about 93%, "probable" for about 75%, "chances about even" for 50%,
"probably not" for about 30%, "almost certainly not" for about 7%. He called the analysts who resisted the "poets": they
thought numbers implied false precision. He called himself and his allies the "mathematicians," and said he meant the
label for the poets to sting. It took more than forty years, and an intelligence failure, for the mathematicians to
win.[^kentpoets]

### Iraq, and the standards that followed

The 2002 National Intelligence Estimate on Iraq's weapons of mass destruction was wrong, and the reviews afterward
found that its confident judgments had been stacked on assumptions that were never labeled as assumptions. Congress
responded in the Intelligence Reform and Terrorism Prevention Act of 2004, which required analytic standards. They
became Intelligence Community Directive 203, issued in 2007 and revised in 2015.[^icd203]

ICD 203 sets nine "analytic tradecraft standards." Analytic products must:

1. Properly describe the quality and credibility of underlying sources, data and methods.
2. Properly express and explain uncertainties associated with major judgments.
3. Properly distinguish between underlying information and analysts' assumptions and judgments.
4. Incorporate analysis of alternatives.
5. Demonstrate customer relevance and address implications.
6. Use clear and logical argumentation, with the main message up front.
7. Explain change to, or consistency of, analytic judgments.
8. Make accurate judgments and assessments.
9. Incorporate effective visual information where appropriate.

It also settled Kent's argument. Analysts must express likelihood with one of a fixed set of seven terms, from "almost
no chance" (1–5%) through "roughly even chance" (45–55%) to "almost certain" (95–99%).[^ladder] And they must keep likelihood
apart from confidence: how probable an event is, versus how solid the evidence and reasoning behind that estimate are.
The British equivalent, the Professional Head of Intelligence Assessment's "probability yardstick", goes one step
further and leaves deliberate gaps between its ranges, so that analysts don't waste time arguing whether something is
74% or 76%.

### Outside intelligence

The problem Kent found is not special to spies. In 2018 Andrew and Michael Mauboussin asked 1,700 people what
probability they attached to common phrases. The middle 90% of answers for "likely" ran from 55% to 90%. "Real
possibility" drew answers from 20% to 80%, which makes it almost meaningless.[^mauboussin]

Climate scientists reached a related solution independently. The IPCC's guidance to its authors (Mastrandrea and
others, 2010) separates two questions about any finding: how much **evidence** there is (limited, medium, robust) and
how much the experts **agree** (low, medium, high). The combination tells a reader something neither scale does alone.
"Robust evidence, low agreement" means lots of studies that point in different directions[^ipcc], which describes a good deal
of the energy policy literature.

### What we took, and what we left

**Took:** more from this tradition than from any other, because its failure modes are the ones that worry us most.
From ICD 203: the sourcing standard (every fact cited to a document the writer read), the separation of facts from
judgments, the seven-term likelihood ladder, confidence stated separately for key judgments, indicators that would
change a judgment (our "what to watch"), and explaining how judgments have changed (our "changed since the last memo").
From the IPCC: the evidence-and-agreement grid for summarizing research.

**Left:** numbers attached to every judgment, which suits a forecasting shop more than a policy briefing; we keep the
words and their defined ranges. The heavier structured techniques, such as Richards Heuer's Analysis of Competing
Hypotheses (from his 1999 _Psychology of Intelligence Analysis_), which are built for problems with deliberate
deception and are too heavy for a two-week memo.[^heuer] And formal source-reliability ratings: our sources are mostly public
documents whose provenance is clear.

## 5. Bullets hide the thinking

On February 1, 2003, the space shuttle Columbia broke up on reentry. During the mission, Boeing engineers had briefed
NASA on whether foam striking the wing could have done serious damage, using PowerPoint. The information designer
Edward Tufte later took apart one of their slides. Its title, "Review of Test Data Indicates Conservatism for Tile
Penetration", read as reassurance. The fact that mattered, that the foam that struck Columbia was hundreds of times
larger than anything in the test data, sat in small type at the fourth level of a bullet hierarchy. The accident
investigation board quoted Tufte's analysis and criticized NASA's reliance on slides in place of technical papers.[^tufte]

Tufte's argument was that bullet outlines break reasoning into fragments and drop the words that connect them:
because, unless, therefore, only if. A reader sees a list of claims and cannot tell which depends on which.

A year later, and for related reasons, Jeff Bezos banned PowerPoint from Amazon's senior team meetings. Meetings
instead begin with everyone reading a narrative memo of up to six pages in silence. In his 2017 letter to shareholders,
Bezos wrote that people underestimate what such a memo takes: "The great memos are written and re-written, shared with
colleagues who are asked to improve the work, set aside for a couple of days, and then edited again with a fresh mind.
They simply can't be done in a day or two." A good one, he wrote, might take a week or more.[^bezos2017]

### What we took, and what we left

**Took:** reasoning in prose. Lists only for items that really are parallel. Revision as an expected part of the work,
not a failure of the first draft.

**Left:** the six-page format, the silent reading ritual (though nothing stops a team from adopting it), Amazon's
"PR/FAQ" product memo, and its tradition of leaving authors' names off memos. We want the reverse: a named author and a
named reviewer who vouch for what is in it.

## 6. Where does the answer go?

Barbara Minto joined McKinsey in 1963, one of the firm's first women in a professional role, and was asked to teach
consultants to write. What she taught became _The Pyramid Principle_.[^minto] Its core rule is to start with the answer and
then group the supporting arguments beneath it, each group summarized by a single point, so a reader can stop at any
level and still have the gist. She paired it with a way of opening a document (Situation, Complication, Question,
Answer) and a rule for the groups: they should be "MECE", mutually exclusive and collectively exhaustive.

The problem she attacked was the consultant who writes in the order they did the work (we gathered data, then we
analyzed it, then we found…), making the client dig to the end for the point.

### What we took, and what we left

**Took:** answer-first everywhere, not just at the top. Each section of a Switchbox memo has a heading that states the
question and its short answer, and a first sentence that gives the full answer, so someone who reads only the headings
gets most of the memo. We also took a Minto-like idea for building the body: the reader's questions are the outline.

**Left:** the formal Situation-Complication-Question-Answer opening, which suits persuasion more than briefing, and
MECE as a hard rule. The questions people ask overlap, and a memo should answer them as asked.

## 7. Briefing people without taking sides

In 1914 Congress created a Legislative Reference Service inside the Library of Congress. Renamed the Congressional
Research Service in 1970, it briefs the staff of every member of Congress, of both parties, on whatever they are
working on. Its readers are smart, busy and not specialists, which describes Switchbox's own staff reading about a
topic outside their usual work. CRS has two disciplines that matter here. It writes in fixed sizes, from short
"Insights" on breaking issues to two-page "In Focus" explainers to full reports. And it is strictly neutral: contested
views are attributed to whoever holds them, the strongest version of each is presented, and CRS does not make
recommendations.

The Government Accountability Office opens every report with a one-page "Highlights" summary under three headings:
why GAO did the study, what it found, and what it recommends. And the State Department formalized the distinction
between two kinds of memo to a principal: an **information memo**, which needs no action, and an **action memo**, which
asks for a decision.[^crsgao]

### What we took, and what we left

**Took:** the split between information memos and decision memos, and the rule that keeps them apart: an information
memo stays neutral and flags any decision it turns up for a separate decision memo. Attribution of every contested
position, stated as its holder would state it. Fixed sizes.

**Left:** CRS's ban on drawing conclusions. Switchbox is a think tank with a point of view, and our staff need to know
what we make of a development. We keep that judgment in one labeled section, "Implications for Switchbox", argued from
the findings above it, so it can't leak into the parts that are meant to be neutral.

## 8. Prose that people can read

### The plain-language movement

In 1946 George Orwell's "Politics and the English Language" argued that vague, inflated prose was not just ugly but a
way of avoiding thought. Two years later the British Treasury, worried about the impenetrable writing of its own civil
service, commissioned Sir Ernest Gowers to write a guide. _Plain Words_ (1948) is still in print.[^gowers] In the United States,
Rudolf Flesch built readability formulas that scored text by sentence length and word length. The movement reached
law in the Plain Writing Act of 2010, which requires federal agencies to write clearly and produced the Federal Plain
Language Guidelines.[^plainact]

### Bell Labs automates the editor

Around 1980 Lorinda Cherry and the psycholinguist Nina Macdonald at Bell Labs built the Writer's Workbench, a set of
Unix programs that read a document and reported on it. STYLE measured readability, sentence length and sentence types.
DICTION flagged wordy phrases and misused words. Other tools caught split infinitives, doubled words and spelling. By
1983 it had 29 utilities, and its readability checks were used to edit the Unix manuals themselves. It was perhaps the
first grammar checker in wide use, and the first serious attempt to turn a style guide into something a machine could
enforce.[^wwb]

### What the research added

Later work explained why prose goes wrong. Joseph Williams' _Style: Lessons in Clarity and Grace_ showed that
sentences read clearly when their grammatical subjects are the actors and their verbs are the actions. George Gopen
and Judith Swan's "The Science of Scientific Writing" (1990) showed that readers expect a sentence to begin with
familiar information and end on the new, stressed point. And Steven Pinker's _The Sense of Style_ (2014) named the
deepest problem: the **curse of knowledge**, the inability of experts to remember what it was like not to know what
they know. Pinker's remedy draws on Francis-Noël Thomas and Mark Turner's "classic style": write as if pointing at
something the reader can see.[^prose]

### What we took, and what we left

**Took:** the reader definition, "a smart colleague from a neighboring field", which is the antidote to the curse of
knowledge. Rules to define every term and explain every mechanism. Actors as subjects, old before new. And the Writer's
Workbench idea that style rules should be checkable: our review checklist is mechanical on purpose, and our list of
words to cut is a modern DICTION. It targets the filler that AI drafts produce ("landscape", "delve", "it's important
to note", "not just X but Y"), which is today's version of the officialese Gowers and Churchill fought.

**Left:** readability scores as targets. They measure word and sentence length, not clarity: an undefined
three-letter acronym scores as easy reading.

## 9. Deciding well

Decision memos have their own lineage. The State Department's action memo ends with lines for the principal to mark
approve or disapprove. Eugene Bardach's _A Practical Guide for Policy Analysis_, the standard text in public policy
schools, teaches analysts to define the problem, construct alternatives, choose criteria, project outcomes and
confront the tradeoffs.[^bardach] Software engineers write Architecture Decision Records (a format Michael Nygard proposed in
2011) that record the context, the decision and its consequences, so that later teams know why a choice was made.[^nygard] And
in his 2015 shareholder letter, Bezos distinguished "one-way door" decisions, which are hard to reverse and deserve
care, from "two-way door" decisions, which can be made quickly and undone if they go wrong.[^bezos2015]

The problem all of these attack is the decision made on a lopsided presentation: the preferred option described in
detail, the alternatives as straw men, and the cost of doing nothing left out.

### What we took, and what we left

**Took:** the decision block (Approve, Disapprove, Discuss). Criteria written before options, so the options are
judged by standards set in advance. The status quo always as an option. Each option in its strongest form. A plain
statement of what we give up. Reversibility, to decide how much care a choice deserves. From the decision record, the
idea that a decision memo is also the record of why we chose.

**Left:** Bardach's full method, which is built for analysis delivered to an outside client. Our decision memos are
mostly internal and much shorter.

## 10. The problem none of them faced

Every tradition above assumed a human author: someone who knew which documents they had read, which claims they had
checked, and which parts of their draft were guesses. Our first drafts are now often written by an AI. That author is
fast and fluent and never tires, but it can produce a confident sentence with a plausible citation that does not
support it, report a rule's status as of whenever its training data ends, accept a false premise in the question it
was given, and fill space with vague, inflated phrasing.

This is close to the problem ICD 203 was written for: prose whose confidence outruns its evidence. That is why the
intelligence standards are the backbone of our skill. On top of them we added rules no historical tradition needed:

- **Read what you cite.** Never cite a document you didn't open; label secondhand knowledge as such.
- **Check the premise** of the request before answering it.
- **Chase every status claim to the present**, and date it.
- **Keep a source log**, and publish it in a "How this memo was made" section that says what was read in full, what in
  part, and what couldn't be reached.
- **Words to cut**: a list of the habits of machine-written prose.
- **Cite from the library.** Every source a memo cites is ingested into our source library, and every page and line
  number is looked up in the library's copy of the document by a command that has to find the quoted words. A
  citation the tool can't match is a citation to recheck. It is the same practice our testimony follows, and it
  doubles as the check that nothing was invented.

The first test of the skill, a memo on DOE's water heater standard, added one more. Some of an agent's web tools hand
it a model-written summary of a page rather than the page itself, so the agent can "read" a source without seeing a
word of it. The skill now treats such a page as a summary: it is labeled in the memo, nothing is quoted from it, and no
number rests on it alone. The test also confirmed why the premise check matters: the request described a
"forthcoming" rule that had in fact been final for two and a half years. The first draft opened by saying so ("The
premise is right with one correction"), and reading it settled where a correction belongs. A memo is an archive
document, read long after the conversation that prompted it; an opening that argues with the request will age badly.
The memo now answers the question as it should have been asked, and the correction goes to the requester when the memo
is delivered, with their original wording recorded in "How this memo was made".

Two more came from the people who will use the memos. First, **strict definitions for key terms**. Utility
regulation is full of words everyone uses and nobody defines ("cost shift", "opt-out", "heat pump rate"), so a memo
pins down the few terms its answers rest on. It quotes a citable definition where one exists, and otherwise states our
own and says why, the way statutes and contracts open with a definitions section. Second, **asking about the reader**.
Instead of guessing what the audience knows, the agent asks the requester a few telling questions (would your readers
know this term, would they accept this claim) and saves the answers as a reader profile. It is the curse of knowledge
handled by asking, not by guessing.

The same rules make human-written memos better too. They are just more urgent now.

## Things we looked at and did not take

- **Toyota's A3 report**, a one-sheet format for problem-solving (background, current condition, goal, root cause,
  countermeasures, follow-up). It is built for fixing a process, not for briefing someone on a policy.
- **Axios "Smart Brevity"**, with its bolded "Why it matters" lead-ins and short bullets. Readable for news, but it
  pushes toward the fragmented, bullet-heavy style that hides reasoning, the opposite of section 5.
- **Amazon's PR/FAQ**, a mock press release and FAQ for a product that doesn't exist yet. Built for product decisions.
- **Engineering design documents and RFCs** (IETF RFCs since 1969, Google design docs). We took their status field and
  the habit of recording alternatives considered; the rest is specific to software.

## Summary

| Tradition                        | Problem it solved                                         | What we took                                                           | What we left                                 |
| -------------------------------- | --------------------------------------------------------- | ---------------------------------------------------------------------- | -------------------------------------------- |
| P&G one-page memo (1930s)        | Memos too long to act on                                  | A hard cap on the bottom line                                          | The one-page cap on the whole memo           |
| Churchill, "Brevity" (1940)      | Ministers drowning in paper                               | Short paragraphs, appendices, no woolly phrases                        | —                                            |
| Military BLUF, AR 25-50          | Point buried at the end                                   | Bottom line first                                                      | —                                            |
| Completed staff work (1942)      | Half-finished work pushed upward                          | The "could you act on it, would you sign it" test                      | The chain of command                         |
| Bell Labs TMs (1940s on)         | Institutional memory                                      | Header, abstract, status, archive                                      | Numbering, distribution lists                |
| Kent, ICD 203 (1964, 2007)       | Vague words for uncertainty; judgments passed off as fact | Sourcing, fact vs. judgment, likelihood ladder, confidence, indicators | Numbers everywhere, ACH, source ratings      |
| IPCC calibrated language (2010)  | Summarizing contested science                             | Evidence-and-agreement grid                                            | —                                            |
| Tufte, Amazon (2003, 2004)       | Bullets hiding reasoning                                  | Prose for reasoning, revision                                          | Six pages, silent reading, anonymous authors |
| Minto, Pyramid Principle         | Answer buried under method                                | Answer-first headings, questions as outline                            | SCQA opening, strict MECE                    |
| CRS, GAO, State Dept.            | Briefing generalists on contested issues                  | Neutrality, attribution, sizes, info vs. decision memos                | CRS's ban on conclusions                     |
| Gowers, Orwell, Williams, Pinker | Prose readers can't follow                                | Reader definition, voice rules                                         | Readability formulas as targets              |
| Writer's Workbench (~1980)       | Style rules nobody checks                                 | A mechanical checklist, words to cut                                   | —                                            |
| Bardach, ADRs, one-way doors     | Lopsided decisions                                        | Criteria first, status quo, reversibility, decision block              | The full eightfold method                    |

[^deupree]: [Richard Redwood Deupree](https://en.wikipedia.org/wiki/Richard_Redwood_Deupree), Wikipedia. The quotation is widely repeated in accounts of P&G's memo culture; we have not found its original printed source.

[^mcelroy]: Harvard Business School Working Knowledge, ["American Business, 1920–2000: How It Worked — P&G: Changing the Face of Consumer Marketing"](https://hbswk.hbs.edu/archive/american-business-1920-2000-how-it-worked-pg-changing-the-face-of-consumer-marketing).

[^brevity]: Winston Churchill, "Brevity," War Cabinet memorandum, Aug. 9, 1940 (Churchill Archives Centre). Transcription at [Open Culture](https://www.openculture.com/2020/08/winston-churchill-praises-the-virtue-of-brevity-in-memos-to-his-staff.html).

[^brevity1951]: Churchill's second "Brevity" note (Nov. 1951) reproduced the 1940 minute overleaf; see the [Open Culture](https://www.openculture.com/2020/08/winston-churchill-praises-the-virtue-of-brevity-in-memos-to-his-staff.html) transcription and accompanying sources.

[^ar2550]: US Army, AR 25-50, _Preparing and Managing Correspondence_.

[^csw]: "The Doctrine of Completed Staff Work," [GovLeaders.org](https://govleaders.org/completed-staff-work.php).

[^cswwiki]: [Completed staff work](https://en.wikipedia.org/wiki/Completed_staff_work), Wikipedia, which also records the competing attributions.

[^noll]: A. Michael Noll, [_Memories: A Personal History of Bell Telephone Laboratories_](https://worrydream.com/refs/Noll_2015_-_Memories,_A_Personal_History_of_Bell_Telephone_Laboratories.pdf). For a surviving cover sheet, see Condon, Kernighan and Thompson's [1980 TM, reconstructed](https://www.cs.princeton.edu/~bwk/202/summer.reconstructed.pdf).

[^mercury]: Bernard D. Holbrook and W. Stanley Brown, [_A History of Computing Research at Bell Laboratories (1937–1975)_](https://archive.computerhistory.org/resources/access/text/2022/08/102804421-05-01-acc.pdf), Computing Science Technical Report 99.

[^cmanual]: Dennis Ritchie's [home page](http://cm.bell-labs.co/who/dmr/) has a scan of the January 1974 C manual as a Bell Labs Technical Memorandum.

[^kent]: Sherman Kent, ["Words of Estimative Probability"](https://www.cia.gov/resources/csi/static/Words-of-Estimative-Probability.pdf), _Studies in Intelligence_ (1964), which tells the NIE 29-51 story and gives the Board members' odds.

[^kentpoets]: Kent, ["Words of Estimative Probability"](https://www.cia.gov/resources/csi/static/Words-of-Estimative-Probability.pdf), section "The Aesthetic Opposition."

[^icd203]: Office of the Director of National Intelligence, [ICD 203, _Analytic Standards_](https://www.odni.gov/files/documents/ICD/ICD-203.pdf) (2015). The nine standards are quoted from section D.6.

[^ladder]: The directive's likelihood table is an image; a text copy is on the [Internet Archive](https://archive.org/download/6217544-ICD-203-Analytic-Standards/6217544-ICD-203-Analytic-Standards_text.pdf).

[^mauboussin]: Andrew Mauboussin and Michael J. Mauboussin, ["If You Say Something Is 'Likely,' How Likely Do People Think It Is?"](https://hbr.org/2018/07/if-you-say-something-is-likely-how-likely-do-people-think-it-is), _Harvard Business Review_, July 3, 2018.

[^ipcc]: Michael D. Mastrandrea and others, _Guidance Note for Lead Authors of the IPCC Fifth Assessment Report on Consistent Treatment of Uncertainties_ (IPCC, 2010).

[^heuer]: Richards J. Heuer Jr., _Psychology of Intelligence Analysis_ (CIA Center for the Study of Intelligence, 1999).

[^tufte]: Edward Tufte, _The Cognitive Style of PowerPoint_ (2003); Columbia Accident Investigation Board, _Report_, vol. 1 (2003).

[^bezos2017]: Jeff Bezos, [2017 letter to Amazon shareholders](https://s2.q4cdn.com/299287126/files/doc_financials/annual/Amazon_Shareholder_Letter.pdf) (published April 2018), section "Six-Page Narratives."

[^minto]: Barbara Minto, _The Pyramid Principle: Logic in Writing and Thinking_.

[^crsgao]: On CRS product types, see the Congressional Research Service's descriptions on congress.gov; on State Department memo types, the _Foreign Affairs Handbook_, 5 FAH-1 (correspondence).

[^gowers]: George Orwell, "Politics and the English Language" (1946); Ernest Gowers, _Plain Words_ (1948).

[^plainact]: Plain Writing Act of 2010 and the Federal Plain Language Guidelines.

[^wwb]: Lorinda Cherry, ["Computer Aids for Writers"](https://dl.acm.org/doi/pdf/10.1145/800209.806455) (ACM, 1981); [Writer's Workbench](https://en.wikipedia.org/wiki/Writer's_Workbench), Wikipedia.

[^prose]: Joseph M. Williams, _Style: Lessons in Clarity and Grace_; George D. Gopen and Judith A. Swan, "The Science of Scientific Writing," _American Scientist_ 78 (1990); Steven Pinker, _The Sense of Style_ (2014); Francis-Noël Thomas and Mark Turner, _Clear and Simple as the Truth_ (1994).

[^nygard]: Michael Nygard, "Documenting Architecture Decisions" (2011).

[^bezos2015]: Jeff Bezos, [2015 letter to Amazon shareholders](https://www.sec.gov/Archives/edgar/data/1018724/000119312516530910/d168744dex991.htm), filed with the SEC as Exhibit 99.1 (April 2016).

[^bardach]: Eugene Bardach, _A Practical Guide for Policy Analysis: The Eightfold Path to More Effective Problem Solving_.
