---
source_file: NYISO-MMU-CMSR-Presentation-05-22-25.pdf
citekey: potomaceconomics_MMUAnalysisCapacity_2025
zotero_item: "2SHINWNV"
public_url: https://www.documentcloud.org/documents/29050807-mmu-analysis-of-capacity-market-structure/
short_url: https://pub.switch.box/potomaceconomics_MMUAnalysisCapacity_2025
source_url: https://www.potomaceconomics.com/wp-content/uploads/2025/05/NYISO-MMU-CMSR-Presentation-05-22-25.pdf
md5: "181a67a3015b64f11a7263699695f2ec"
validated: 2026-12-23
docket: none printed
filing_date: 2025-05-22
filer: Potomac Economics (NYISO Market Monitoring Unit)
document_type: presentation (slide deck)
pages_total: 63
extraction_scope: full
citation_scheme: page
context: Presentation by Joe Coscia of Potomac Economics, NYISO's Market Monitoring Unit, May 22, 2025, to stakeholders in NYISO's Capacity Market Structure Review, which is weighing alternatives to Net CONE-based uniform prices.
contents: Modeling framework (retire when NPV of revenues minus going-forward costs is negative); base-case assumptions (2025 Gold Book load, CHPE in 2026, existing steam going-forward costs of $50/kW-yr in A-F, $55 in G-I, $120 NYC, $80 LI; PDF p. 22); cases by technology scenario and reference point; capacity prices, retirements and entry by period.
why_here: Used to check the GridRates/GenX model's costs for keeping existing plants. Contains the market monitor's going-forward costs by zone and its retirement logic, so it can set retirement assumptions in any New York model and explain why capacity prices fall with surplus and how sunk capital is treated.
---

# MMU Analysis of Capacity Market Structure

**Source**: NYISO-MMU-CMSR-Presentation-05-22-25.pdf
**Pages**: 63 (slides)
**Date**: May 22, 2025
**Author(s)**: Presented by Joe Coscia, NYISO Market Monitoring Unit, Potomac Economics
**Author affiliations**: NYISO Market Monitoring Unit, Potomac Economics. Contact given on slide 50: [jcoscia@potomaceconomics.com](mailto:jcoscia@potomaceconomics.com)

_Extractor notes (not source text):_

- _Each slide is one PDF page; the slide number printed in the corner of each slide equals the PDF page number. Every slide carries the footer "© 2025 Potomac Economics" and the Potomac Economics logo; these are omitted from the transcription._
- _Charts are vector graphics without data labels except where noted. Values given in chart descriptions as "~~" are read by eye from the rendered slide and are approximate; values printed on the slide are given without "~~"._
- _The text is transcribed verbatim; no typographical corrections were made. Apparent source errors are marked inline with `[sic]`._
- _Abbreviations used in the deck and not spelled out there (extractor glosses): ICAP/UCAP = installed/unforced capacity; IRM/LCR = installation reserve margin / locational capacity requirement; CAF = capacity accreditation factor; ELCC = effective load-carrying capability; GFC = going-forward cost; Net CONE = net cost of new entry; DEFR = dispatchable emission-free resource; ESR4 = 4-hour energy storage resource; GT = gas turbine; SCR = special case resource (demand response); RE = renewable energy; TO = transmission owner; NYPA = New York Power Authority; DCR = demand curve reset; PPTN = public policy transmission need; CHPE = Champlain Hudson Power Express; CPNY = Clean Path NY; OSW/LBW/UPV = offshore wind / land-based wind / utility-scale PV; RMR = reliability-must-run; UDR = unforced deliverability rights; EAS = energy and ancillary services; ROS = rest of state; A-F, GHI, NYC (Zone J), LI (Zone K) are NYISO load-zone groupings; NYCA = New York Control Area._

---

[PDF p. 1 | printed p. 1]

**MMU Analysis of Capacity Market Structure**

Presented by:
Joe Coscia
NYISO Market Monitoring Unit
Potomac Economics

May 22, 2025

[PDF p. 2 | printed p. 2]

### Introduction

- NYISO's ongoing Capacity Market Structure Review seeks to examine the current market structure and explore alternatives
- Stakeholders have highlighted concerns with uniform capacity prices with reference points based on the Net CONE
- The MMU performed quantitative analysis of alternative approaches for determining capacity prices (e.g., a bifurcated market or reference point based on going-forward costs)
  - This presentation presents our methodology, assumptions and initial results
  - We plan to return to a future meeting with additional cases or refinements based on stakeholder feedback

[PDF p. 3 | printed p. 3]

### Stakeholder Concerns with Uniform Pricing

- Our goal is to explore stakeholder concerns related to the market's role in cost-effectively meeting reliability requirements:
  - Is there still value in a market designed to attract new entry, when in practice new investment is driven by state contracts?
  - Do uniform Net CONE-based demand curves result in excessive rents to existing resources at consumers' expense?
  - Would a capacity market that is bifurcated or designed only to 'retain' improve market efficiency and/or consumer costs?
- Our analysis is not designed to consider approaches in which the capacity market is the primary means of procuring state policy resources

[PDF p. 4 | printed p. 4]

### Outline of Presentation

- **Modeling Framework**
- **Base Case Assumptions**
- **Initial Results**
  - Detailed case walkthrough
  - Comparative summary of cases
- **Observations and next steps**

---

[PDF p. 5 | printed p. 5]

## Modeling Framework

[PDF p. 6 | printed p. 6]

### Overview of Modeling Approach

- 20-year simulation of capacity market outcomes (2026-2045)
- Calculate zonal surplus, prices and settlements in each year using spot market demand curves
- Assume significant new entry of renewables and storage driven by state contracts
- In each year, economic decisions of existing and new supply are made based on current and expected future capacity prices
  - The incentives for these decisions are affected by the choice of market structure and reference point values in each case

[PDF p. 7 | printed p. 7]

### Quantitative Modeling Framework

[DIAGRAM DESCRIPTION: Quantitative Modeling Framework]

A flowchart of boxes connected by arrows, showing one simulated year and the feedback loops between years.

- Top left: **Existing Supply and Firm/Contracted Additions** (blue box) feeds down into **ICAP Supply**.
- **ICAP Supply** has arrows to **Accreditation Curves** (to its right) and to **UCAP Supply** (below Accreditation Curves). **Accreditation Curves** also feeds down into **UCAP Supply**, and diagonally into **UCAP Demand Curves**.
- Top right: **Demand Curve Inputs** (Load forecast, IRM/LCR, ICAP reference points) feeds down into **UCAP Demand Curves**.
- **UCAP Supply** and **UCAP Demand Curves** both feed into the green box **Spot Market** ("Determines surplus, prices and settlements").
- **Spot Market** feeds into the pink box **Economic Decisions** ("Retirements, new entry, exports, imports, firm fuel").
- **Economic Decisions** has an arrow back up to **ICAP Supply** (the supply decisions change next year's supply) and an arrow left to the pink box **Reliability Decisions** ("Triggered if violation of requirement expected after economic decisions").
- **Reliability Decisions** has an arrow back up to **ICAP Supply**.

The diagram conveys that the spot market clears each year from accredited (UCAP) supply and the demand curves, the resulting prices drive suppliers' economic decisions, and a reliability backstop adds or retains resources only if a requirement violation is still expected after those decisions; both decision types loop back into ICAP supply.

[→ See original PDF page 7 for visual rendering]

[PDF p. 8 | printed p. 8]

### Economic Retirement Decisions

- Generators retire if the NPV of expected revenues minus going-forward costs (GFCs) is negative
  - May temporarily accept losses due to expected future profits
- GFCs represent average revenues needed to maintain the unit in good repair, including periodic capex
  - Retirement amounts may represent a combination of economic retirement and performance degradation with low revenues
- In practice, GFCs may include only limited capex in most years and periodic major costs driven by equipment failures or end of life

[PDF p. 9 | printed p. 9]

### Economic New Investment Decisions

- Economic new entry occurs when expected future revenues exceed the potential project's levelized net cost of new entry (Net CONE)
  - Economic entrants are modeled with merchant cost of capital required to justify entry despite market risk
- Features of forward-looking decision model:
  - Price expectations formed based on outlook for next decade (simulate future prices based on information available)
  - Imperfect foresight (future load conditions may differ from expectation, future economic entry and retirements are unknown)
  - Lag occurs between decision and entry due to development lead time (2 years for battery, 3 years for GT/DEFR)

[PDF p. 10 | printed p. 10]

### External Market Transactions

- Modeled external interfaces include: ISO-NE, PJM, IESO, Quebec, Linden VFT, Neptune, Cross Sound Cable, CHPE
- External area prices represented by a base price assumption in each year/season and demand curve slope
- Capacity imports/exports occur until external area and NYISO prices converge or interface import/export limits are reached
- Imports under long term contracts modeled as fixed
- PJM import quantities must transact annually, other markets may vary seasonally

[PDF p. 11 | printed p. 11]

### Firm Fuel Decisions

- NYISO MC approved modifications to accredit fossil generators based on winter firm fuel status in April 2025
  - NYSRC intends to model winter fuel availability in upcoming IRM studies, likely causing non-firm CAFs to decline over time
- Gas-only generators modeled as annually deciding firm gas transportation quantity based on revenues from increased UCAP
  - Firm CAF assumed to be 100% in all seasons; non-firm CAF assumed to be 100% summer and 0% winter
  - Cost of firm gas transportation modeled as an upward-sloping supply curve

[PDF p. 12 | printed p. 12]

### Reliability Decisions

- Each year after determining economic entry and retirement decisions, look ahead to identify reliability needs in coming years
  - Reliability need is indicated by expected shortfall of UCAP Supply relative to UCAP Requirement
- Identify the lowest-cost new build candidate that can address the need, and trigger a build considering the solution's lead time
  - If a new solution cannot be built in time to address the need, any existing unit seeking to retire economically is retained under contract
- Resources under reliability contracts receive contract payments for the difference between their capacity revenues and CONE or GFC
  - Contracted revenue is reflected in cost of capital when estimating CONE

[PDF p. 13 | printed p. 13]

### Market Design Assumptions

- The simulated timeframe includes major anticipated system changes, including the Long Island PPTN projects and the transition to a winter-peaking system
- We assume the following to produce sensible results as these changes take place:
  - Implementation of seasonal requirements and accreditation, based on draft proposals from NYISO's _Winter Reliability Capacity Enhancements_ project
  - Conversion of the G-J Locality to a G-K Locality following completion of the Long Island PPTN

[PDF p. 14 | printed p. 14]

### Limitations of Analysis

- A key advantage of uniform pricing is to incentivize beneficial actions when prices indicate scarcity
  - Planners may have limited information or control over decisions by dispersed suppliers and consumers
- Examples of decisions not included in our model framework:
  - Changes in demand response program participation
  - End user behavior and equipment choices (managed EV charging, heat pump technology, smart heating/cooling, etc)
  - Upgrades and DMNC improvements of existing units
  - Prevention of forced outages
  - Amount, design, and BTM supply of large loads

---

[PDF p. 15 | printed p. 15]

## Cases

[PDF p. 16 | printed p. 16]

### Technology Scenarios

- Cases have the following features:
  - **Technology Scenario**
  - **Market Structure**
  - **Reference Point Basis**
  - **Scenario Assumptions**
- The analysis compares outcomes for a set of Cases combining alternative Technology Scenario, Market Structure and Reference Point Basis for a common set of assumptions

[PDF p. 17 | printed p. 17]

### Technology Scenarios

- **Zero by 2040**: all existing fossil units must retire by 2040, DEFR peaking technology assumed to be commercially available
- **DEFR Delayed 1**: existing fossil units may remain in service for resource adequacy, only zero-emissions built for additional RA needs
- **DEFR Delayed 2**: existing fossil and new GT units may be built or remain in service for resource adequacy
- These scenarios are designed to examine how alternative market designs could perform under a range of techno-economic conditions, **not** to endorse or predict any policy decisions

[PDF p. 18 | printed p. 18]

### Market Structure and Reference Point Scenarios

- **Market Structure: Uniform vs. Bifurcated**
  - Uniform: a single set of demand curves and reference points for each zone (status quo)
  - Bifurcated: a separate demand curve with the same UCAP requirements and a lower reference point is used for settlements of resources that exist before the 2029-2033 DCR
- **Reference Point Basis Scenarios**
  - Current Approach: Set reference points every 4 years based on lowest-cost feasible option (battery w/ growing duration → DEFR)
  - Going-Forward Cost (upper end of existing units by zone)
  - Gas Turbine with 20-year amortization

[PDF p. 19 | printed p. 19]

### Illustration of Market Structure and Reference Points

[DIAGRAM DESCRIPTION: Illustration of Market Structure and Reference Points]

Three side-by-side stylized supply-demand diagrams, each with vertical axis "$/kW-month" and horizontal axis "MW UCAP", no numeric scale. A vertical dashed line in each marks the quantity of UCAP supply (the same quantity in all three).

1. **Uniform Price based on Net CONE** (left): a single steep, high blue downward-sloping demand curve. A horizontal dashed line from where the supply line crosses the curve sets one clearing price for all resources.
2. **Uniform Price based on GFC** (middle): a single lower, flatter pink demand curve (lower reference point, same zero-crossing quantity). The clearing price, again uniform for all resources, is lower than in the left panel.
3. **Bifurcated Price** (right): both curves on one chart, the blue (Net CONE-based) curve above the pink (GFC-based) curve, meeting at the same zero-price quantity. The supply line crosses the blue curve at **P<sub>new</sub>** (paid to new resources) and the pink curve at the lower **P<sub>existing</sub>** (paid to existing resources).

The illustration shows that a GFC reference point lowers the price paid to everyone, while bifurcation pays new resources the Net CONE-based price and existing resources the lower GFC-based price at the same quantity.

[→ See original PDF page 19 for visual rendering]

[PDF p. 20 | printed p. 20]

### Summary of Proposed Cases

| Technology Scenario                    | Market Structure | Reference Point Basis             |
| -------------------------------------- | ---------------- | --------------------------------- |
| Zero by 2040                           | Uniform          | Lowest cost allowable build       |
| Zero by 2040                           | Uniform          | GFC                               |
| Zero by 2040                           | Uniform          | 20-Year GT                        |
| Zero by 2040                           | Bifurcated       | Lowest cost allowable build / GFC |
| DEFR Delayed 1 (no new fossil)         | Uniform          | Lowest cost allowable build       |
| DEFR Delayed 1 (no new fossil)         | Uniform          | GFC                               |
| DEFR Delayed 1 (no new fossil)         | Uniform          | 20-Year GT                        |
| DEFR Delayed 1 (no new fossil)         | Bifurcated       | Lowest cost allowable build / GFC |
| DEFR Delayed 2 (new GT allowed for RA) | Uniform          | Lowest cost allowable build       |
| DEFR Delayed 2 (new GT allowed for RA) | Uniform          | GFC                               |
| DEFR Delayed 2 (new GT allowed for RA) | Uniform          | 20-Year GT                        |
| DEFR Delayed 2 (new GT allowed for RA) | Bifurcated       | Lowest cost allowable build / GFC |

**All cases use the current demand curve reference points based on a 2-hour battery before 2029**

---

[PDF p. 21 | printed p. 21]

## Initial Base Case Modeling Assumptions

[PDF p. 22 | printed p. 22]

### Overview of Base Case Assumptions

- **Load Forecast**: 2025 Gold Book Baseline
  - 37 GW summer and 44 GW winter peak by 2045
- **Firm Additions/Retirements**: CHPE (2026), LI PPTN (2030), CPNY (2031), NYPA peaker retirements (~400 MW) (2031)
- **Existing Steam Turbine GFCs ($/kW-yr)**: $50 A-F, $55 GHI, $120 NYC, $80 LI
- **External Markets**:
  - transition from recent price levels to Net CONE values by 2035
  - Maximum import/export amounts respect NYCA external ICAP rights and neighboring market limitations

[PDF p. 23 | printed p. 23]

### Annual Reference Values (UCAP) – NYCA ($2025)

[DIAGRAM DESCRIPTION: Annual Reference Values (UCAP) – NYCA ($2025)]

Line chart. Horizontal axis: years 2026 to 2045. Vertical axis: "$/kW-year UCAP", 0 to 300.0 in steps of 50. Five series:

- **DEFR** (dark navy, solid): flat at ~257 in every year.
- **GT** (green, solid): flat at ~123 in every year.
- **GFC** (purple, solid): ~60 in 2026-2030, rising slowly to ~70 by 2045.
- **ESR4 (only contracted buildout)** (magenta, solid): ~131 (2026), ~125 (2027), ~122 (2028), ~120 (2029), ~118 (2030), then rising to ~125 (2031), ~133 (2032), ~142 (2033), flat ~143 in 2034-2035, then declining steadily to ~123 around 2039-2040 (crossing the GT line) and ~99 in 2045.
- **ESR4 (10,000 MW by 2045)** (light blue, dashed): identical to the contracted-only ESR4 line through 2033 (~142), then rising instead: ~158 (2035), ~171 (2038), ~183 (2040), ~198 (2042), ~237 (2045).

The chart shows that the 4-hour battery reference value falls over time if only contracted storage is built, but rises toward the DEFR value if 10,000 MW of storage is built by 2045 (because more storage lowers battery accreditation, raising the UCAP cost); the GFC-based reference value is roughly half the GT value.

[→ See original PDF page 23 for visual rendering]

**GFC-based reference value assumed to include 10% adder over actual GFC**

[PDF p. 24 | printed p. 24]

### Annual Reference Values (UCAP) – NYC ($2025)

[DIAGRAM DESCRIPTION: Annual Reference Values (UCAP) – NYC ($2025)]

Line chart, same layout and series as slide 23, for New York City. Horizontal axis: 2026 to 2045. Vertical axis: "$/kW-year UCAP", 0 to 400.0 in steps of 50.

- **DEFR** (dark navy): flat at ~354.
- **GT** (green): flat at ~218.
- **GFC** (purple): ~138 in 2026-2030, rising slowly to ~160 by 2045.
- **ESR4 (only contracted buildout)** (magenta): ~294 (2026), ~285 (2027-2030), rising to ~300 (2031), ~316 (2032), ~335 (2033), ~330 (2035), then declining steadily to ~258 in 2045.
- **ESR4 (10,000 MW by 2045)** (light blue dashed): same as above through 2033 (~335), then rising: ~350 (2034), ~365 (2035), ~378 (2036), ~392 (2037), passing the top of the axis (400) around 2038; values after that are off the chart.

[→ See original PDF page 24 for visual rendering]

**GFC-based reference value assumed to include 10% adder over actual GFC**

[PDF p. 25 | printed p. 25]

### State Contracted Resources in Base Case

- Entry of state-contracted renewable and zero-emissions capacity to meet 70% of load by 2033 and equivalent of 100% of load by 2040
  - Pattern of new additions based on existing contracts, recent state contracting trends and NYISO Outlook study
- 9 GW offshore wind by 2035
- 6 GW battery storage by 2033
  - Modeled incremental supply-side storage net of ~1,300 MW BTM storage from Gold Book by 2033
  - Includes NYPSC requirements for 600 MW 8-hour storage and minimum 30% in NYC

[PDF p. 26 | printed p. 26]

### Net Supply Before Economic Decisions (Winter)

[DIAGRAM DESCRIPTION: Net Supply Before Economic Decisions (Winter)]

Stacked column chart with a line. Horizontal axis: years 2026 to 2045 (labels every two years). Vertical axis: "MW UCAP", 0 to 50,000 in steps of 5,000. Legend: Existing (magenta bars), Contracts (light blue bars stacked on top), UCAP Requirement (black line).

- **Existing** UCAP is flat at ~29,300 MW in every year.
- **Existing + Contracts** (total bar height) grows from ~29,400 (2026) and ~29,800 (2027) to ~31,400 (2028), ~32,800 (2030), ~34,900 (2032), ~36,200 (2034), ~37,500 (2036), ~39,300 (2038), ~41,100 (2040), ~41,700 (2042), ~42,200 (2044) and ~42,500 (2045).
- **UCAP Requirement** rises from ~27,700 (2026) to ~28,900 (2030), ~31,000 (2034), ~33,200 (2036), ~36,000 (2038), ~39,200 (2040), ~42,000 (2042), ~44,600 (2044) and ~45,800 (2045).

Supply exceeds the requirement by several thousand MW through the 2030s; the requirement line catches up with total supply around 2041-2042 and exceeds it thereafter.

[→ See original PDF page 26 for visual rendering]

- UCAP supply _before_ economic retirement/entry and non-firm imports/exports
  - Supply and requirements are shown here in terms of total ELCC
- State-contracted resources drive large surpluses in next decade
- Load growth outstrips UCAP supply from state-contracted resources in long term

[PDF p. 27 | printed p. 27]

### UCAP Surplus Before Economic Decisions

[DIAGRAM DESCRIPTION: UCAP Surplus Before Economic Decisions]

Line chart. Horizontal axis: 2026 to 2045. Vertical axis: "MW UCAP", (4,000) to 6,000 in steps of 1,000, with a black zero line. Three series:

- **NYCA** (navy): ~2,250 (2026), ~2,400 (2027), ~3,550 (2028), ~4,300 (2029), ~4,700 (2030), ~4,900 (2031), ~5,450 (2032), peak ~5,900 (2033), then falling: ~5,150 (2034), ~4,600 (2035), ~4,250 (2036), ~3,750 (2037), ~3,150 (2038), ~2,550 (2039), ~1,850 (2040), ~800 (2041), about zero to slightly negative in 2042, ~(1,400) (2043), ~(2,350) (2044), ~(3,250) (2045).
- **NYC** (magenta): ~830 (2026), ~880 (2027), ~1,100 (2028), ~1,400 (2030), ~1,800 (2031), ~2,000 (2032), ~2,200 (2033-2036), then falling: ~1,650 (2037), ~1,300 (2038), ~550 (2040), about zero in 2042, ~(750) (2045).
- **LI** (green): ~370 (2026-2027), ~670 (2028-2029), jumping to ~2,750 in 2030 (LI PPTN), ~2,800-2,900 through about 2040, easing to ~2,500 by 2045.

[→ See original PDF page 27 for visual rendering]

- UCAP surplus _before_ economic retirement/entry and non-firm imports/exports
- Entry of new transmission (CHPE, LI PPTN, CPNY) affects near-term downstate surplus
- Includes Neptune and Linden VFT (treated as economic decisions in model)

---

[PDF p. 28 | printed p. 28]

## Results – Detailed Analysis

[PDF p. 29 | printed p. 29]

### Detailed Results – Baseline DEFR Delay 1 Case

- The following slides present detailed outputs from cases using the **DEFR Delayed 1** technology scenario and baseline load forecast
  - This technology scenario does not allow any new fossil capacity
- The purpose of these detailed results is to provide intuition for the drivers of summary results
- Labeling of cases:
  - Uni SQ: uniform price, lowest cost allowable technology as ref. point
  - Uni GT: uniform price, GT w/ 20-year amortization as ref. point
  - Uni GFC: uniform price, existing unit GFC as ref. point
  - Bifurc: bifurcated with demand curves based on status quo approach for new and GFC for existing

[PDF p. 30 | printed p. 30]

### Metrics to Consider

- **Consumer payments**
  - "Net consumer payment": Total capacity market payment net of settlements to state-contracted units and units owned by NYPA and TOs
  - Differences in payment to existing clean resources (hydro, SCRs, wind) and projects built by merchant investment since 2003 capacity market inception
- **Reliability**
  - Surplus relative to minimum reserve margin requirements
- **Investment Costs**
  - Costs of new existing units [sic], new additions, imports and firm fuel in each case (e.g. economic efficiency)

[PDF p. 31 | printed p. 31]

### Economic and Reliability Supply Changes, Statewide

[DIAGRAM DESCRIPTION: Economic and Reliability Supply Changes, Statewide]

Stacked column chart (positive and negative stacks). Vertical axis: "MW ICAP", (10,000) to 20,000 in steps of 5,000. Horizontal axis: four case groups (Uni SQ, Uni GT, Uni GFC, Bifurc), each with columns for 2030, 2035, 2040 and 2045. Legend: Retirement (black), Firm Gas (dark purple), GT/DEFR (magenta), ESR4 (green), Net Externals (light blue). Values are cumulative as of each year (approximate):

| Case    | Year | Retirement | Firm Gas | GT/DEFR | ESR4   | Net Externals | Top of positive stack |
| ------- | ---- | ---------- | -------- | ------- | ------ | ------------- | --------------------- |
| Uni SQ  | 2030 | ~(2,500)   | 0        | 0       | 0      | ~+300         | ~300                  |
| Uni SQ  | 2035 | ~(3,300)   | ~2,000   | 0       | 0      | ~+600         | ~2,600                |
| Uni SQ  | 2040 | ~(3,300)   | ~3,000   | 0       | 0      | ~+600         | ~3,600                |
| Uni SQ  | 2045 | ~(3,300)   | ~4,000   | 0       | ~1,000 | ~+3,000       | ~8,000                |
| Uni GT  | 2030 | ~(2,500)   | 0        | 0       | 0      | ~+400         | ~400                  |
| Uni GT  | 2035 | ~(3,400)   | ~1,900   | 0       | 0      | ~+100         | ~2,000                |
| Uni GT  | 2040 | ~(3,400)   | ~2,900   | 0       | 0      | ~+600         | ~3,500                |
| Uni GT  | 2045 | ~(3,400)   | ~4,000   | 0       | ~1,300 | ~+3,300       | ~8,600                |
| Uni GFC | 2030 | ~(4,200)   | 0        | 0       | 0      | ~+300         | ~300                  |
| Uni GFC | 2035 | ~(6,000)   | ~300     | 0       | ~7,000 | ~(1,000)      | ~7,300                |
| Uni GFC | 2040 | ~(8,300)   | ~1,200   | ~2,900  | ~7,100 | ~(700)        | ~11,200               |
| Uni GFC | 2045 | ~(8,600)   | ~1,700   | ~7,900  | ~7,400 | ~(700)        | ~17,000               |
| Bifurc  | 2030 | ~(4,700)   | 0        | 0       | 0      | ~+1,500       | ~1,500                |
| Bifurc  | 2035 | ~(6,300)   | 0        | 0       | ~2,100 | ~+1,300       | ~3,400                |
| Bifurc  | 2040 | ~(7,000)   | ~800     | ~1,100  | ~5,600 | ~+1,400       | ~8,900                |
| Bifurc  | 2045 | ~(7,200)   | ~1,700   | ~5,100  | ~6,400 | ~+1,300       | ~14,500               |

Callouts printed on the chart (bold):

- (above the Uni GFC columns) "Large amounts of new additions needed in GFC and Bifurc cases due to early retirements and lower net imports and firm fuel"
- (above the Uni GT columns) "In SQ and GT cases, rising prices attract firm fuel and net imports to defer need for new builds"
- (below the bars, center) "Increased retirements in GFC and Bifurc cases due to reduced payments to existing resources"

[→ See original PDF page 31 for visual rendering]

**Totals are cumulative as of each year. These amounts are incremental to firm (state contracted) supply additions**

[PDF p. 32 | printed p. 32]

### Economic and Reliability Supply Changes, NYC

[DIAGRAM DESCRIPTION: Economic and Reliability Supply Changes, NYC]

Stacked column chart, same layout as slide 31 for New York City. Vertical axis: "MW ICAP", (4,000) to 4,000 in steps of 1,000. Legend: GT/DEFR (magenta), ESR4 (green), Retirement (black), Firm Gas (dark purple), Net Externals (light blue). Cumulative values (approximate):

| Case    | Year | Retirement | GT/DEFR | ESR4   | Firm Gas | Net Externals | Top of positive stack |
| ------- | ---- | ---------- | ------- | ------ | -------- | ------------- | --------------------- |
| Uni SQ  | 2030 | ~(500)     | 0       | 0      | 0        | ~300          | ~300                  |
| Uni SQ  | 2035 | ~(1,250)   | 0       | 0      | 0        | ~300          | ~300                  |
| Uni SQ  | 2040 | ~(1,250)   | 0       | 0      | ~200     | ~800          | ~1,000                |
| Uni SQ  | 2045 | ~(1,250)   | 0       | ~1,000 | ~300     | ~800          | ~2,100                |
| Uni GT  | 2030 | ~(500)     | 0       | 0      | 0        | ~300          | ~300                  |
| Uni GT  | 2035 | ~(1,400)   | 0       | 0      | 0        | ~300          | ~300                  |
| Uni GT  | 2040 | ~(1,400)   | 0       | 0      | ~150     | ~800          | ~950                  |
| Uni GT  | 2045 | ~(1,400)   | 0       | ~300   | ~300     | ~800          | ~1,400                |
| Uni GFC | 2030 | ~(800)     | 0       | 0      | 0        | ~300          | ~300                  |
| Uni GFC | 2035 | ~(1,800)   | 0       | 0      | 0        | ~300          | ~300                  |
| Uni GFC | 2040 | ~(3,050)   | ~1,700  | 0      | ~100     | ~800          | ~2,600                |
| Uni GFC | 2045 | ~(3,350)   | ~2,500  | 0      | ~300     | ~800          | ~3,600                |
| Bifurc  | 2030 | ~(800)     | 0       | 0      | 0        | ~800          | ~800                  |
| Bifurc  | 2035 | ~(1,800)   | 0       | 0      | 0        | ~800          | ~800                  |
| Bifurc  | 2040 | ~(1,800)   | ~300    | 0      | ~170     | ~800          | ~1,300                |
| Bifurc  | 2045 | ~(1,800)   | ~900    | 0      | ~300     | ~800          | ~2,000                |

In NYC, the GFC case retires roughly 3,000-3,400 MW by 2040-2045 and replaces it largely with GT/DEFR, while the status quo and GT cases retire ~1,250-1,400 MW and add mostly imports, firm gas and some storage.

[→ See original PDF page 32 for visual rendering]

**Totals are cumulative as of each year. These amounts are incremental to firm (state contracted) supply additions**

[PDF p. 33 | printed p. 33]

### UCAP Surplus After Economic and Reliability Decisions

[DIAGRAM DESCRIPTION: UCAP Surplus After Economic and Reliability Decisions]

Clustered column chart with markers. Vertical axis: "UCAP Reserve Margin Surplus", -1% to 9% in steps of 1%. Horizontal axis: four periods (2026-30, 2031-35, 2036-40, 2041-45), each with four cases (Uni SQ, Uni GT, Uni GFC, Bifurc). Light-blue columns show the **Average** surplus; magenta diamonds show the **Minimum**. Approximate values (average / minimum):

| Period  | Uni SQ    | Uni GT    | Uni GFC    | Bifurc    |
| ------- | --------- | --------- | ---------- | --------- |
| 2026-30 | 7.7%/5.3% | 8.2%/5.6% | 5.1%/1.1%  | 4.9%/1.9% |
| 2031-35 | 6.7%/5.1% | 6.1%/5.2% | 1.5%/-0.1% | 3.7%/2.8% |
| 2036-40 | 4.6%/3.7% | 3.8%/3.0% | 0.3%/-0.1% | 1.3%/0.8% |
| 2041-45 | 2.0%/1.5% | 2.4%/2.1% | 0.3%/0.0%  | 1.2%/1.0% |

Callout printed on the chart (bold): "GFC and Bifurc cases maintain lower margins because existing units are incentivized to retire when there is a surplus. Reliability planning has more risk to over- or under-estimate needs when margins are frequently tight"

[→ See original PDF page 33 for visual rendering]

[PDF p. 34 | printed p. 34]

### NYCA Capacity Price

[DIAGRAM DESCRIPTION: NYCA Capacity Price]

Column chart. Vertical axis: "$/kW-year", 0 to 250 in steps of 50. Horizontal axis: four periods (2026-30, 2031-35, 2036-40, 2041-45), each with Uni SQ, Uni GT, Uni GFC and Bifurc. Legend: Uniform Price (magenta), Bifurcated Price (navy), Full Price (green, stacked on top of the Bifurcated Price in the Bifurc case; the top of the green segment is the price paid to new resources). Approximate values:

| Period  | Uni SQ | Uni GT | Uni GFC | Bifurc: bifurcated (existing) price | Bifurc: full price |
| ------- | ------ | ------ | ------- | ----------------------------------- | ------------------ |
| 2026-30 | ~38    | ~39    | ~49     | ~50                                 | ~61                |
| 2031-35 | ~87    | ~88    | ~67     | ~57                                 | ~140               |
| 2036-40 | ~87    | ~87    | ~62     | ~56                                 | ~213               |
| 2041-45 | ~107   | ~104   | ~67     | ~62                                 | ~253               |

Callouts printed on the chart (bold):

- (left) "More generators retire during near-term capacity surplus in GFC and Bifurc cases, leading to higher prices despite lower reference points"
- (center) "Prices are lowest in GFC case, but new capacity and some existing relies on reliability uplift payments"
- (right) "Full price rises significantly in Bifurc case because increased buildout of new storage lowers CAFs and raises UCAP Net CONE"

[→ See original PDF page 34 for visual rendering]

[PDF p. 35 | printed p. 35]

### NYC Capacity Price

[DIAGRAM DESCRIPTION: NYC Capacity Price]

Column chart, same layout and legend as slide 34, for New York City. Vertical axis: "$/kW-year", 0 to 350 in steps of 50. Approximate values:

| Period  | Uni SQ | Uni GT | Uni GFC | Bifurc: bifurcated (existing) price | Bifurc: full price |
| ------- | ------ | ------ | ------- | ----------------------------------- | ------------------ |
| 2026-30 | ~168   | ~158   | ~147    | ~147                                | ~171               |
| 2031-35 | ~134   | ~133   | ~142    | ~136                                | ~267               |
| 2036-40 | ~162   | ~148   | ~132    | ~154                                | ~309               |
| 2041-45 | ~225   | ~231   | ~161    | ~169                                | ~306               |

No callouts on this slide.

[→ See original PDF page 35 for visual rendering]

[PDF p. 36 | printed p. 36]

### Imports and Exports – Winter

[DIAGRAM DESCRIPTION: Imports and Exports – Winter]

Column chart with markers. Vertical axis: "MW", -3000 to 4000 in steps of 1000. Horizontal axis: four years (2030, 2035, 2040, 2045), each with Uni SQ, Uni GT, Uni GFC and Bifurc. Legend: Imports (light blue columns above zero), Exports (magenta columns below zero), Net (navy dots). Approximate values (imports / exports / net):

| Year | Uni SQ                | Uni GT                  | Uni GFC                 | Bifurc                |
| ---- | --------------------- | ----------------------- | ----------------------- | --------------------- |
| 2030 | 300 / -1,150 / -830   | 320 / -980 / -650       | 310 / -1,220 / -900     | 2,100 / -1,270 / +830 |
| 2035 | 2,050 / -2,600 / -550 | 1,580 / -2,600 / -1,000 | 500 / -2,700 / -2,200   | 3,500 / -2,730 / +780 |
| 2040 | 2,700 / -2,570 / +130 | 2,780 / -2,570 / +210   | 1,400 / -2,650 / -1,250 | 3,500 / -2,700 / +810 |
| 2045 | 3,500 / -600 / +2,900 | 3,500 / -320 / +3,200   | 1,360 / -2,650 / -1,280 | 3,500 / -2,660 / +840 |

Callout printed on the chart (bold, beside the 2040 Bifurc column): "In GFC and Bifurc cases, existing units export even as new capacity is needed"

[→ See original PDF page 36 for visual rendering]

**Includes both firm and economic external interface and UDR quantities**

[PDF p. 37 | printed p. 37]

### Imports and Exports – Summer

[DIAGRAM DESCRIPTION: Imports and Exports – Summer]

Column chart with markers, same layout and legend as slide 36, for summer. Vertical axis: "MW", -2000 to 4000 in steps of 1000. Approximate values (imports / exports / net):

| Year | Uni SQ                  | Uni GT                 | Uni GFC               | Bifurc                 |
| ---- | ----------------------- | ---------------------- | --------------------- | ---------------------- |
| 2030 | 1,760 / -300 / 1,460    | 1,780 / -300 / 1,480   | 1,760 / -300 / 1,460  | 2,550 / -300 / 2,250   |
| 2035 | ~3,200 / -1,600 / 1,580 | 2,750 / -1,490 / 1,270 | 1,950 / -1,650 / 300  | 3,620 / -1,700 / 1,920 |
| 2040 | 2,820 / -1,670 / 1,150  | 2,890 / -1,670 / 1,230 | 1,510 / -1,700 / -190 | 3,620 / -1,700 / 1,920 |
| 2045 | 3,620 / -460 / 3,160    | 3,620 / -150 / 3,480   | 1,480 / -1,700 / -220 | 3,620 / -1,700 / 1,920 |

(The top of the 2035 Uni SQ import column is partly hidden behind the legend.)

[→ See original PDF page 37 for visual rendering]

**Includes both firm and economic external interface and UDR quantities**

[PDF p. 38 | printed p. 38]

### Capacity Market Payments (20-Year Average)

[DIAGRAM DESCRIPTION: Capacity Market Payments (20-Year Average)]

Stacked column chart, one column per case (Uni SQ, Uni GT, Uni GFC, Bifurc), DEFR Delayed 1 scenario. Vertical axis: "$ Billion", 0 to 5.00 in steps of 0.50. Stack segments from bottom: Other (navy), Rel. Contract Cost (gold), 2003-2025 Entrants (light pink), Existing RE and SCR (purple), Public/TO (green hatched), Contracted (light blue hatched). A thin line with dots marks **Net Consumer Payments**, which equals the top of the Existing RE and SCR segment (everything below Public/TO).

Printed data labels:

| Segment                            | Uni SQ | Uni GT | Uni GFC | Bifurc |
| ---------------------------------- | ------ | ------ | ------- | ------ |
| Other                              | 1.53   | 1.50   | 1.13    | 1.61   |
| Rel. Contract Cost                 | -      | (none) | 0.59    | 0.00   |
| 2003-2025 Entrants                 | 0.55   | 0.54   | 0.46    | 0.46   |
| Existing RE and SCR                | 0.17   | 0.17   | 0.14    | 0.22   |
| **Net Consumer Payments**          | 2.25   | 2.21   | 2.32    | 2.29   |
| Public/TO (no label; read by eye)  | ~0.62  | ~0.62  | ~0.50   | ~0.48  |
| Contracted (no label; read by eye) | ~1.03  | ~1.01  | ~0.71   | ~1.61  |
| Total column height (read by eye)  | ~3.90  | ~3.84  | ~3.53   | ~4.38  |

_Extractor note (not source text): the printed segments sum to the printed net consumer payment in each case (e.g. Uni SQ 1.53 + 0 + 0.55 + 0.17 = 2.25; Uni GFC 1.13 + 0.59 + 0.46 + 0.14 = 2.32). The column totals match the "Total Capacity Payment" values printed for DEFR Delayed 1 on slide 42 (3.90, 3.84, 3.53, 4.38)._

[→ See original PDF page 38 for visual rendering]

[PDF p. 39 | printed p. 39]

### Capacity Market Payments Over Time

[DIAGRAM DESCRIPTION: Capacity Market Payments Over Time]

Stacked column chart with the same segments and legend as slide 38 (Other, Rel. Contract Cost, 2003-2025 Entrants, Existing RE and SCR, Public/TO, Contracted, and a Net Consumer Payment line), broken out by five-year period (2026-2030, 2031-2035, 2036-2040, 2041-2045) with Uni SQ, Uni GT, Uni GFC and Bifurc columns in each. Vertical axis: "$ Billion", 0 to 7.0 in steps of 1.0. No data labels; approximate values ($ billion per year):

| Period    | Case    | Other | Rel. Contract | Net Consumer Payment | Total (incl. Public/TO and Contracted) |
| --------- | ------- | ----- | ------------- | -------------------- | -------------------------------------- |
| 2026-2030 | Uni SQ  | ~1.1  | 0             | ~1.7                 | ~2.6                                   |
| 2026-2030 | Uni GT  | ~1.1  | 0             | ~1.7                 | ~2.6                                   |
| 2026-2030 | Uni GFC | ~1.1  | 0             | ~1.7                 | ~2.6                                   |
| 2026-2030 | Bifurc  | ~1.2  | 0             | ~1.8                 | ~2.8                                   |
| 2031-2035 | Uni SQ  | ~1.3  | 0             | ~2.0                 | ~3.35                                  |
| 2031-2035 | Uni GT  | ~1.25 | 0             | ~1.9                 | ~3.3                                   |
| 2031-2035 | Uni GFC | ~1.0  | ~0.15         | ~1.75                | ~2.9                                   |
| 2031-2035 | Bifurc  | ~1.15 | 0             | ~1.8                 | ~3.4                                   |
| 2036-2040 | Uni SQ  | ~1.45 | 0             | ~2.15                | ~3.9                                   |
| 2036-2040 | Uni GT  | ~1.35 | 0             | ~2.05                | ~3.8                                   |
| 2036-2040 | Uni GFC | ~1.0  | ~0.75         | ~2.3                 | ~3.5                                   |
| 2036-2040 | Bifurc  | ~1.5  | 0             | ~2.2                 | ~4.7                                   |
| 2041-2045 | Uni SQ  | ~1.5  | 0             | ~2.4                 | ~5.7                                   |
| 2041-2045 | Uni GT  | ~1.45 | 0             | ~2.4                 | ~5.7                                   |
| 2041-2045 | Uni GFC | ~0.9  | ~1.45         | ~3.0                 | ~5.05                                  |
| 2041-2045 | Bifurc  | ~2.05 | 0             | ~2.8                 | ~6.6                                   |

Payments grow over time in all cases, mostly from the Contracted (state-contracted resources) segment; the reliability contract cost in the Uni GFC case grows to the largest component of its net consumer payment by 2041-2045, and its net consumer payment is the highest of the four cases in that period.

[→ See original PDF page 39 for visual rendering]

[PDF p. 40 | printed p. 40]

### Investment Costs (Relative to Uni SQ Case)

[DIAGRAM DESCRIPTION: Investment Costs (Relative to Uni SQ Case)]

Stacked column chart with markers, showing each case's investment costs minus those of the Uni SQ case. Vertical axis: "$ Billion", (1.0) to 2.0 in steps of 0.5. Horizontal axis: three case groups (Uni GT, Uni GFC, Bifurc), each with periods labeled "2026-30", "2030-35" [sic; possibly intended "2031-35"], "2036-40" and "2041-45". Legend: Existing Units (navy), New Builds (magenta), Net Externals (green), Net (grey dots). A boxed annotation with an arrow pointing at a column reads "Average in five-year period". Approximate values:

| Case    | Period  | Existing Units | New Builds | Net Externals | Net    |
| ------- | ------- | -------------- | ---------- | ------------- | ------ |
| Uni GT  | 2026-30 | ~0             | ~0         | ~0            | ~+0.02 |
| Uni GT  | 2030-35 | ~-0.03         | ~0         | ~0            | ~-0.03 |
| Uni GT  | 2036-40 | ~-0.03         | ~0         | ~0            | ~-0.03 |
| Uni GT  | 2041-45 | ~0             | ~-0.04     | ~+0.02        | ~-0.02 |
| Uni GFC | 2026-30 | ~-0.05         | 0          | 0             | ~-0.05 |
| Uni GFC | 2030-35 | ~-0.23         | ~+0.21     | ~-0.06        | ~-0.08 |
| Uni GFC | 2036-40 | ~-0.43         | ~+1.04     | ~-0.09        | ~+0.53 |
| Uni GFC | 2041-45 | ~-0.61         | ~+2.14     | ~-0.27        | ~+1.25 |
| Bifurc  | 2026-30 | ~-0.07         | 0          | ~+0.05        | ~-0.02 |
| Bifurc  | 2030-35 | ~-0.27         | ~+0.08     | ~+0.17        | ~-0.01 |
| Bifurc  | 2036-40 | ~-0.37         | ~+0.42     | ~+0.14        | ~+0.19 |
| Bifurc  | 2041-45 | ~-0.43         | ~+1.27     | ~-0.06        | ~+0.78 |

Callout printed on the chart (bold): "GFC and Bifurc cases replace existing capacity and net imports with more expensive new builds, resulting in higher investment costs"

_Extractor note (not source text): the average of the 2036-40 and 2041-45 net values read here (Uni GFC ~0.89, Bifurc ~0.49) is consistent with the "2036-2045 Average vs. Status Quo" values printed for DEFR Delayed 1 on slide 42 (0.9 and 0.5)._

[→ See original PDF page 40 for visual rendering]

---

[PDF p. 41 | printed p. 41]

## Results – Comparison of Cases

[PDF p. 42 | printed p. 42]

### Summary of Outcomes – Base Assumptions

The table has three column groups: **Settlements (20-year average)** (Total Capacity Payment, Net Consumer Capacity Payment, Existing RE and SCR, 2003-25 Entrants), **Surplus** (Average Surplus, Minimum Surplus) and **Investment Costs** (20-Year Average vs. Status Quo, 2036-2045 Average vs. Status Quo). Rows are grouped by technology scenario.

| Technology Scenario             | Structure and Ref Point | Total Capacity Payment | Net Consumer Capacity Payment | Existing RE and SCR | 2003-25 Entrants | Average Surplus | Minimum Surplus | 20-Year Average vs. Status Quo | 2036-2045 Average vs. Status Quo |
| ------------------------------- | ----------------------- | ---------------------- | ----------------------------- | ------------------- | ---------------- | --------------- | --------------- | ------------------------------ | -------------------------------- |
| Zero by 2040                    | Uni SQ                  | 5.14                   | 3.07                          | 0.23                | 0.34             | 6%              | 1%              | 0.0                            | 0.0                              |
| Zero by 2040                    | Uni GT                  | 4.56                   | 2.95                          | 0.18                | 0.35             | 5%              | 0%              | -0.1                           | -0.2                             |
| Zero by 2040                    | Uni GFC                 | 4.31                   | 3.19                          | 0.14                | 0.32             | 2%              | -1%             | 0.2                            | 0.6                              |
| Zero by 2040                    | Bifurc                  | 5.02                   | 3.05                          | 0.22                | 0.32             | 3%              | 0%              | 0.1                            | 0.1                              |
| DEFR Delayed 1 (No new fossil)  | Uni SQ                  | 3.90                   | 2.25                          | 0.17                | 0.55             | 5%              | 1%              | 0.0                            | 0.0                              |
| DEFR Delayed 1 (No new fossil)  | Uni GT                  | 3.84                   | 2.21                          | 0.17                | 0.54             | 5%              | 2%              | 0.0                            | 0.0                              |
| DEFR Delayed 1 (No new fossil)  | Uni GFC                 | 3.53                   | 2.32                          | 0.14                | 0.46             | 2%              | 0%              | 0.4                            | 0.9                              |
| DEFR Delayed 1 (No new fossil)  | Bifurc                  | 4.38                   | 2.29                          | 0.22                | 0.46             | 3%              | 1%              | 0.2                            | 0.5                              |
| DEFR Delayed 2 (New GT allowed) | Uni SQ                  | 3.69                   | 2.11                          | 0.17                | 0.51             | 5%              | 2%              | 0.0                            | 0.0                              |
| DEFR Delayed 2 (New GT allowed) | Uni GT                  | 3.69                   | 2.11                          | 0.17                | 0.51             | 5%              | 2%              | 0.0                            | 0.0                              |
| DEFR Delayed 2 (New GT allowed) | Uni GFC                 | 3.22                   | 1.95                          | 0.14                | 0.47             | 2%              | 0%              | 0.0                            | 0.2                              |
| DEFR Delayed 2 (New GT allowed) | Bifurc                  | 3.59                   | 2.02                          | 0.17                | 0.47             | 3%              | 0%              | 0.1                            | 0.2                              |

_**Settlement and Investment Cost values in 2025$ billion**_

[PDF p. 43 | printed p. 43]

### Summary of Outcomes – Low Load

Same layout as slide 42, for the low load forecast (slide 53).

| Technology Scenario             | Structure and Ref Point | Total Capacity Payment | Net Consumer Capacity Payment | Existing RE and SCR | 2003-25 Entrants | Average Surplus | Minimum Surplus | 20-Year Average vs. Status Quo | 2036-2045 Average vs. Status Quo |
| ------------------------------- | ----------------------- | ---------------------- | ----------------------------- | ------------------- | ---------------- | --------------- | --------------- | ------------------------------ | -------------------------------- |
| Zero by 2040                    | Uni SQ                  | 4.08                   | 2.32                          | 0.22                | 0.32             | 7%              | 1%              | 0.0                            | 0.0                              |
| Zero by 2040                    | Uni GT                  | 3.63                   | 2.21                          | 0.18                | 0.32             | 5%              | 0%              | -0.1                           | -0.2                             |
| Zero by 2040                    | Uni GFC                 | 3.42                   | 2.40                          | 0.13                | 0.33             | 3%              | 0%              | 0.1                            | 0.4                              |
| Zero by 2040                    | Bifurc                  | 3.89                   | 2.29                          | 0.20                | 0.30             | 5%              | 0%              | 0.1                            | 0.1                              |
| DEFR Delayed 1 (No new fossil)  | Uni SQ                  | 2.83                   | 1.54                          | 0.14                | 0.46             | 6%              | 2%              | 0.0                            | 0.0                              |
| DEFR Delayed 1 (No new fossil)  | Uni GT                  | 2.89                   | 1.58                          | 0.15                | 0.47             | 6%              | 2%              | 0.0                            | 0.0                              |
| DEFR Delayed 1 (No new fossil)  | Uni GFC                 | 2.80                   | 1.70                          | 0.13                | 0.45             | 3%              | 0%              | 0.2                            | 0.5                              |
| DEFR Delayed 1 (No new fossil)  | Bifurc                  | 3.35                   | 1.70                          | 0.19                | 0.45             | 4%              | 1%              | 0.1                            | 0.2                              |
| DEFR Delayed 2 (New GT allowed) | Uni SQ                  | 2.89                   | 1.58                          | 0.15                | 0.47             | 6%              | 2%              | 0.0                            | 0.0                              |
| DEFR Delayed 2 (New GT allowed) | Uni GT                  | 2.89                   | 1.58                          | 0.15                | 0.47             | 6%              | 2%              | 0.0                            | 0.0                              |
| DEFR Delayed 2 (New GT allowed) | Uni GFC                 | 2.70                   | 1.55                          | 0.13                | 0.47             | 2%              | 0%              | 0.0                            | 0.2                              |
| DEFR Delayed 2 (New GT allowed) | Bifurc                  | 2.95                   | 1.56                          | 0.16                | 0.46             | 3%              | 1%              | 0.1                            | 0.1                              |

_**Settlement and Investment Cost values in 2025$ billion**_

---

[PDF p. 44 | printed p. 44]

## Observations

[PDF p. 45 | printed p. 45]

### Observations – Consumer Costs

- GFC and Bifurcated approaches raised long term average consumer costs or achieved minor consumer savings, compared to Status Quo and GT approaches
- Savings from paying reduced prices to existing units were offset by more retirements and greatly increased need for expensive new capacity over time
- In cases with apparent consumer savings from GFC and Bifurcated approaches, a large portion of savings came from:
  - Reduced payments to resources that made major investments since the capacity market demand curves were implemented
  - Reduced payment to existing wind, small hydro and SCRs

[PDF p. 46 | printed p. 46]

### Observations – Surplus and Reliability

- The GFC and Bifurcated cases consistently maintained lower levels of surplus than the Status Quo and GT approaches
  - These cases set reference points for existing units based on GFCs, encouraging retirements during even modest surpluses
- Frequently operating at low surplus creates a challenge for reliability planning
  - Procuring to meet requirements is risky given that future conditions (load, exports, project delays, etc) are uncertain
  - Procuring conservatively results in prolonged surplus conditions leading to more retirements of existing capacity
    - This approach could lead to a large share of the generation fleet requiring RMR contracts

[PDF p. 47 | printed p. 47]

### Observations – Investment Costs

- The Status Quo and GT cases consistently had lower investment costs than the GFC and Bifurcated cases
- Approaches with price discrimination incentivize less efficient behavior, ultimately resulting in greater need for expensive new capacity over time
  - Premature retirement of lower-cost existing units
  - Incentives for existing to export even when margins are tight
  - Weak incentives for existing to acquire firm fuel
  - Weak incentives to attract imports in GFC case

---

[PDF p. 48 | printed p. 48]

## Conclusions and Next Steps

[PDF p. 49 | printed p. 49]

### Value of Uniform Clearing Price

- Our results suggest there are advantages to uniform clearing prices linked to the Net Cost of New Entry _even when there is little or no merchant investment in the peaking technology_
  - Prospect of higher future prices incentivizes existing units to remain in service during 'bust' cycles when prices are below GFC
  - Rising prices during periods of scarcity attract imports, discourage exports and justify improvements to existing units (e.g. firm fuel, uprates)
- Uniform prices reward investments and behaviors consistently with the long term avoided cost of meeting reliability requirements

[PDF p. 50 | printed p. 50]

### Next Steps

- We will return to an upcoming ICAPWG with updated results and additional cases based on stakeholder feedback
  - Higher near term load growth
  - Delays in state renewable and/or storage deployment
  - Others based on stakeholder feedback
- Please provide any feedback or requested cases for analysis by email to [jcoscia@potomaceconomics.com](mailto:jcoscia@potomaceconomics.com)

---

[PDF p. 51 | printed p. 51]

## Appendix: Base Case Assumptions Detail

[PDF p. 52 | printed p. 52]

### Load Forecast - Baseline

[DIAGRAM DESCRIPTION: Load Forecast - Baseline]

Line chart of peak load. Horizontal axis: 2026 to 2045. Vertical axis: "MW", 0 to 45,000 in steps of 5,000. Four series:

- **NYCA Summer** (navy solid): ~31,300 (2026), ~32,200 (2030), ~33,800 (2035), ~35,400 (2040), ~36,700 (2045).
- **NYCA Winter** (magenta solid): ~24,200 (2026), ~26,300 (2030), ~30,200 (2035), ~34,000 (2038), crossing the summer line around 2038-2039 at ~34,800, ~37,000 (2040), ~43,300 (2045).
- **NYC Summer** (navy dashed): ~11,000 (2026), ~11,400 (2035), ~12,100 (2045).
- **NYC Winter** (magenta dashed): ~7,600 (2026), ~8,100 (2030), ~9,200 (2035), ~11,700 (2040; crossing NYC summer around 2040-2041), ~13,400 (2045).

[→ See original PDF page 52 for visual rendering]

- **2025 Gold Book load forecast**
- **Flexible large loads netted out from modeled peak load**

[PDF p. 53 | printed p. 53]

### Load Forecast – Low Scenario

[DIAGRAM DESCRIPTION: Load Forecast – Low Scenario]

Line chart, same layout and series as slide 52.

- **NYCA Summer** (navy solid): ~30,900 (2026), dipping slightly to ~30,600 in the early 2030s, ~31,000 (2045); essentially flat.
- **NYCA Winter** (magenta solid): ~23,600 (2026), ~24,200 (2030), ~26,300 (2035), ~30,100 (2040), crossing the summer line around 2041 at ~30,800, ~34,600 (2045).
- **NYC Summer** (navy dashed): ~10,800 (2026), declining to ~10,100 by 2045.
- **NYC Winter** (magenta dashed): ~7,300 (2026-2032), ~7,700 (2035), ~8,900 (2040), ~10,100 (2045), converging with NYC summer at the end.

[→ See original PDF page 53 for visual rendering]

- **2025 Gold Book Lower Demand Scenario**
- **Lower mainly due to slower electrification and more managed EV charging**

[PDF p. 54 | printed p. 54]

### UCAP Reserve Margins

[DIAGRAM DESCRIPTION: UCAP Reserve Margins]

Line chart. Horizontal axis: 2026 to 2045. Vertical axis: "% of Peak Load", 0% to 120% in steps of 20%. Series:

- **NYCA** (dark teal): flat at ~106% throughout.
- **NYC** (dark green): ~80% through 2030, stepping down to ~75% in 2031 and flat after (annotation box with arrow: "CPNY in 2031").
- **LI** (light blue): ~96% through 2029, dropping to ~56% in 2030 and flat after (annotation box with arrow: "LI PPTN in 2030").
- **G-J** (orange): ~75% from 2026 to 2029, then ends.
- **G-K** (purple): begins in 2030 at ~75%, ~72% from 2031 onward.

[→ See original PDF page 54 for visual rendering]

- **UCAP reserve margin targets by zone before effects of declining CAFs**
- **Recent historic levels held constant except for major new transmission**

[PDF p. 55 | printed p. 55]

### Firm Additions and Retirements

- Champlain Hudson Power Express (CHPE) in 2026
  - 1,250 MW in NYC
  - Modeled as firm import in summer, economic import option in winter
- Clean Path NY in 2031
  - Modeled as ~650 MW reduction to NYC and G-K LCR
- NYPA NYC Peakers (~400 MW) retire in 2031
- Remaining units affected by DEC Peaker Rule cease selling capacity in ozone season (May-Sep) in 2026

[PDF p. 56 | printed p. 56]

### State Contracted Resources

- Entry of state-contracted renewable and zero-emissions capacity to meet 70% of load by 2033 and equivalent of 100% of load by 2040
  - Pattern of new additions based on existing contracts, recent state contracting trends and NYISO Outlook study
- 9 GW offshore wind by 2035
- 6 GW battery storage by 2033
  - Modeled incremental supply-side storage net of ~1,300 MW BTM storage from Gold Book by 2033
  - Includes NYPSC requirements for 600 MW 8-hour storage and minimum 30% in NYC

[PDF p. 57 | printed p. 57]

### State Contracted Renewables and Zero Emissions

[DIAGRAM DESCRIPTION: State Contracted Renewables and Zero Emissions]

Stacked column chart of cumulative state-contracted nameplate capacity. Horizontal axis: 2026 to 2045. Vertical axis: "MW", 0 to 50,000 in steps of 5,000. Segments from bottom: OSW (navy), LBW (green), UPV (gold), Nuclear (purple). Approximate cumulative values (MW):

| Year | OSW     | LBW (segment) | UPV (segment) | Nuclear (segment) | Total   |
| ---- | ------- | ------------- | ------------- | ----------------- | ------- |
| 2026 | ~0      | ~200          | ~1,100        | 0                 | ~1,300  |
| 2027 | ~0      | ~600          | ~2,100        | 0                 | ~2,700  |
| 2028 | ~1,800  | ~1,300        | ~2,900        | 0                 | ~6,000  |
| 2029 | ~1,800  | ~1,700        | ~6,300        | 0                 | ~9,800  |
| 2030 | ~1,800  | ~2,000        | ~9,700        | 0                 | ~13,500 |
| 2031 | ~3,200  | ~2,400        | ~13,100       | 0                 | ~18,700 |
| 2032 | ~4,700  | ~2,600        | ~16,600       | 0                 | ~23,900 |
| 2033 | ~6,100  | ~3,000        | ~20,000       | 0                 | ~29,100 |
| 2034 | ~7,600  | ~3,200        | ~20,700       | 0                 | ~31,500 |
| 2035 | ~9,000  | ~3,600        | ~21,400       | ~100              | ~34,100 |
| 2036 | ~9,000  | ~3,800        | ~22,200       | ~900              | ~35,900 |
| 2037 | ~9,000  | ~4,100        | ~22,900       | ~1,700            | ~37,700 |
| 2038 | ~9,000  | ~4,400        | ~23,600       | ~2,600            | ~39,600 |
| 2039 | ~9,000  | ~4,700        | ~24,300       | ~3,400            | ~41,400 |
| 2040 | ~9,000  | ~5,000        | ~25,000       | ~4,200            | ~43,200 |
| 2041 | ~9,200  | ~5,200        | ~25,400       | ~4,400            | ~44,200 |
| 2042 | ~9,400  | ~5,400        | ~25,800       | ~4,500            | ~45,100 |
| 2043 | ~9,600  | ~5,600        | ~26,200       | ~4,800            | ~46,200 |
| 2044 | ~9,800  | ~5,800        | ~26,600       | ~5,000            | ~47,200 |
| 2045 | ~10,000 | ~6,000        | ~27,000       | ~5,200            | ~48,200 |

Offshore wind reaches ~9,000 MW in 2035, in line with the offshore wind target on slides 25 and 56; solar (UPV) is the largest component, and nuclear additions begin around 2035-2036.

[→ See original PDF page 57 for visual rendering]

**These resources are modeled as fixed new entry under state contracts regardless of capacity prices in case**

[PDF p. 58 | printed p. 58]

### State Contracted Storage

[DIAGRAM DESCRIPTION: State Contracted Storage]

Stacked column chart of cumulative state-contracted storage. Horizontal axis: 2026 to 2033. Vertical axis: "MW", 0 to 5,000 in steps of 500. Segments from bottom: 4-Hour NYC (navy), 8-Hour NYC (navy dotted), 4-Hour NYCA (light blue), 4-Hour GHI (green), 8-Hour GHI (green dotted), 4-Hour LI (magenta), 8-Hour LI (magenta dotted). Approximate cumulative stack tops (MW):

| Year | 4-Hour NYC | + 8-Hour NYC | + 4-Hour NYCA | + 4-Hour GHI | + 8-Hour GHI | + 4-Hour LI | + 8-Hour LI (total) |
| ---- | ---------- | ------------ | ------------- | ------------ | ------------ | ----------- | ------------------- |
| 2026 | 0          | 0            | 0             | 0            | 0            | 0           | 0                   |
| 2027 | ~50        | ~100         | ~190          | ~210         | ~220         | ~240        | ~250                |
| 2028 | ~200       | ~310         | ~770          | ~870         | ~900         | ~960        | ~990                |
| 2029 | ~380       | ~540         | ~1,360        | ~1,500       | ~1,540       | ~1,700      | ~1,745              |
| 2030 | ~530       | ~760         | ~1,930        | ~2,140       | ~2,200       | ~2,420      | ~2,470              |
| 2031 | ~690       | ~980         | ~2,510        | ~2,800       | ~2,860       | ~3,150      | ~3,210              |
| 2032 | ~860       | ~1,210       | ~3,100        | ~3,450       | ~3,530       | ~3,880      | ~3,970              |
| 2033 | ~1,030     | ~1,430       | ~3,700        | ~4,110       | ~4,200       | ~4,620      | ~4,710              |

_Extractor note (not source text): the ~4,700 MW of supply-side storage by 2033 plus the ~1,300 MW of behind-the-meter storage named on slides 25 and 56 equals the stated 6 GW. NYC storage (~1,430 MW) is about 30% of the ~4,700 MW supply-side total._

[→ See original PDF page 58 for visual rendering]

**These resources are modeled as fixed new entry under state contracts regardless of capacity prices in case**

[PDF p. 59 | printed p. 59]

### CAF Curves

[DIAGRAM DESCRIPTION: CAF Curves]

Two line charts stacked vertically (Summer on top, Winter below), each showing capacity accreditation factor (vertical axis 0% to 100% in steps of 20%) against installed MW of the technology (horizontal axis "MW", 0 to 12,000 in steps of 1,000). The curves are piecewise linear. Approximate values:

| Technology     | Summer CAF at 0 MW | Summer CAF at higher MW                    | Winter CAF at 0 MW | Winter CAF at higher MW                 |
| -------------- | ------------------ | ------------------------------------------ | ------------------ | --------------------------------------- |
| Solar          | ~20%               | falls to ~2% at ~9,000 MW, flat after      | ~10%               | falls to ~2% at ~5,000 MW, flat after   |
| LBW            | ~20%               | falls to ~10-11% at ~9,000-10,000 MW, flat | ~37%               | falls to ~10% at ~10,000 MW, flat after |
| OSW            | ~30%               | falls to ~10% at ~9,000 MW, flat after     | ~60%               | falls to ~10% at ~9,000 MW, flat after  |
| 4-Hour Battery | ~79%               | falls linearly to ~12% at 12,000 MW        | ~79%               | falls linearly to ~12% at 12,000 MW     |

[→ See original PDF page 59 for visual rendering]

- Simplified curves reflecting declining CAFs for renewables and storage
- Based on analysis by Brattle Group and MMU
- Adjustment applied to locality requirements for transmission security value
  - Limits OSW contribution to 10% summer, 20% winter
  - Limit 4-hour ESR contribution in NYC to 44%

[PDF p. 60 | printed p. 60]

### GFCs and Net Cost of New Entry

| 2025$/kW-year ICAP    | Rest of State | GHI | NYC | LI  |
| --------------------- | ------------- | --- | --- | --- |
| Steam Turbine GFC     | 50            | 55  | 120 | 80  |
| 4-Hour Battery (2026) | 101           | 105 | 228 | 95  |
| 4-Hour Battery (2030) | 78            | 81  | 187 | 92  |
| 4-Hour Battery (2045) | 55            | 55  | 142 | 64  |
| Gas Turbine (20-year) | 118           | 139 | 210 | 172 |
| DEFR                  | 257           | 269 | 354 | 282 |

- Existing unit GFCs escalated 1% per year in real terms
- 4-Hour Battery based on 2024 Demand Curve Reset
  - Applied cost reductions over time based on trajectory from 2024 NREL Annual Technology Baseline
- Gas Turbine based on 2024 Demand Curve Reset model
  - Value shown for LI reflects lower EAS revenues after LI PPTN
- DEFR based on NYISO 2023 Outlook 'Low Capital / High Operating' technology

[PDF p. 61 | printed p. 61]

### External Area Import and Export Limits

| Interface Limits (MW) | Import Limit | Export Limit           |
| --------------------- | ------------ | ---------------------- |
| ISO-NE                | 0            | 1400                   |
| IESO                  | 0            | 300 Summer, 400 Winter |
| Quebec                | 1120         | 1000                   |
| PJM                   | 1200         | 0                      |
| Linden VFT            | 315          | 0                      |
| CHPE                  | 1250         | 0                      |
| Neptune               | 660          | 0                      |
| Cross Sound Cable     | 330          | 0                      |

- Limits based on latest External ICAP Rights study and MARS topology
- Modeled firm imports:
  - 1,122 MW from Quebec in summer
  - 1,250 MW from CHPE in summer
  - Neptune modeled as firm until contract expiration in 2027

[PDF p. 62 | printed p. 62]

### External Area Prices ($/kW-month)

_Extractor note (not source text): the PDF text layer splits some IESO values (e.g. "1 5.2"); the table below was read from the rendered slide._

| Year | ISO-NE Summer | ISO-NE Winter | IESO Summer | IESO Winter | PJM Annual |
| ---- | ------------- | ------------- | ----------- | ----------- | ---------- |
| 2026 | 3.6           | 3.6           | 15.2        | 9.3         | 8.2        |
| 2027 | 3.6           | 3.6           | 15.2        | 9.3         | 8.1        |
| 2028 | 3.9           | 4.7           | 15.2        | 9.3         | 7.9        |
| 2029 | 4.2           | 5.7           | 15.2        | 9.3         | 7.8        |
| 2030 | 4.5           | 6.8           | 15.2        | 9.3         | 7.7        |
| 2031 | 4.8           | 7.9           | 14.0        | 10.5        | 7.5        |
| 2032 | 5.1           | 8.9           | 12.8        | 11.6        | 7.4        |
| 2033 | 5.4           | 10.0          | 11.6        | 12.8        | 7.2        |
| 2034 | 5.7           | 11.0          | 10.5        | 14.0        | 7.1        |
| 2035 | 6.1           | 12.1          | 9.3         | 15.2        | 7.0        |
| 2036 | 6.1           | 12.1          | 9.3         | 15.2        | 7.0        |
| 2037 | 6.1           | 12.1          | 9.3         | 15.2        | 7.0        |
| 2038 | 6.1           | 12.1          | 9.3         | 15.2        | 7.0        |
| 2039 | 6.1           | 12.1          | 9.3         | 15.2        | 7.0        |
| 2040 | 6.1           | 12.1          | 9.3         | 15.2        | 7.0        |
| 2041 | 6.1           | 12.1          | 9.3         | 15.2        | 7.0        |
| 2042 | 6.1           | 12.1          | 9.3         | 15.2        | 7.0        |
| 2043 | 6.1           | 12.1          | 9.3         | 15.2        | 7.0        |
| 2044 | 6.1           | 12.1          | 9.3         | 15.2        | 7.0        |
| 2045 | 6.1           | 12.1          | 9.3         | 15.2        | 7.0        |

- Near term prices based on recent capacity auctions
- Long term prices for ISO-NE and PJM reflect Net CONE
- ISO-NE assumed to adopt seasonal prompt market
- ISO-NE and IESO assumed to be winter peaking by mid-2030s
- Capacity imports/exports from Quebec/CHPE priced consistently with ISO-NE

[PDF p. 63 | printed p. 63]

### Firm Fuel Costs

[DIAGRAM DESCRIPTION: Firm Fuel Costs]

Line chart of firm gas supply curves. Horizontal axis: "MW of ICAP with Firm Gas", 0 to 3000 in steps of 500. Vertical axis: "$/kW-month", 0 to 20.0 in steps of 2.0. Three straight upward-sloping lines:

- **ROS / GHI** (navy, thick): ~5.8 at 0 MW rising to ~13.9 at 3,000 MW.
- **NYC** (magenta): ~9.9 at 0 MW rising to ~18.0 at 3,000 MW.
- **LI** (green): ~7.2 at 0 MW rising to ~15.3 at 3,000 MW.

All three lines have about the same slope (~$2.7/kW-month per 1,000 MW); NYC is highest, then LI, then rest of state / GHI.

[→ See original PDF page 63 for visual rendering]

- Cost of firm fuel estimated from historic forward and spot spark spread data
- Seasonal cost allocated across all months in winter period
- Price increases with higher level of purchases
