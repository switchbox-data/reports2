---
source_file: brattle_pepco_dc_electrification_technical_appendix.pdf
citekey: brattle_AssessmentElectrificationImpacts_2025a
zotero_item: "9JAHXJGD"
public_url: https://drive.google.com/file/d/1ghv8HWkyj5RDUwMzOCy6sUiH5C2EKgsP/view
short_url: https://pub.switch.box/brattle_AssessmentElectrificationImpacts_2025a
source_url: https://www.brattle.com/wp-content/uploads/2025/11/An-Assessment-of-Electrification-Impacts-on-the-Pepco-DC-Distribution-System-Techncial-Appendix.pdf
md5: "afc9d02189d1f798931f3371c8ee591c"
validated: 2026-12-06
filing_date: 2025-10-31
filer: The Brattle Group (prepared for Pepco DC)
utility: Pepco DC (Potomac Electric Power Company, District of Columbia)
document_type: report
pages_total: 30
extraction_scope: full
citation_scheme: page
context: Volume II (October 31, 2025) of the Brattle Group's study for Pepco DC, published separately from the Volume I summary report.
contents: Scenario framework, customer count, building and transportation electrification assumptions, load shape modeling, the feeder and substation capacity planning method, and the unit cost table (Table 9) for 13 kV feeders, 210 MVA substations and transformer banks.
why_here: Pepco's own unit costs for new distribution capacity, for a bottom-up check on Pepco's distribution marginal cost in rate-design-platform. DC, not Maryland.
---

# An Assessment of Electrification Impacts on the Pepco DC Distribution System, Volume II: Technical Appendix

**Source**: brattle_pepco_dc_electrification_technical_appendix.pdf
**Pages**: 30 total (PDF); the report's own page numbers run i-ii (front matter) and 1-27
**Date**: October 31, 2025
**Author(s)**: Ryan Hledik, Akhilesh Ramakrishnan, Adam Bigelow, Sanem Sergici, Michael Hagerty, Oliver Grocott, Tina Zhang (The Brattle Group)
**Prepared for**: Pepco DC
**Author affiliations**: The PDF gives no affiliation block; the cover says "PREPARED BY" the seven authors above and "PREPARED FOR" Pepco DC, and the footer reads "Brattle.com".

_Extractor note (not source text): the text is transcribed verbatim from the PDF, including its minor typographical slips (for example "TFY" for TYF on PDF p. 19, "comprise of", "Table 5 summarize", "resolved with through"); none were corrected. Tables were read cell by cell against rendered page images. The charts and diagrams carry no printed data labels except those in Figure 2; approximate values read off a chart are labelled as extractor readings._

---

[PDF p. 1]

# An Assessment of Electrification Impacts on the Pepco DC Distribution System

## VOLUME II: TECHNICAL APPENDIX

PREPARED BY: Ryan Hledik, Akhilesh Ramakrishnan, Adam Bigelow, Sanem Sergici, Michael Hagerty, Oliver Grocott, Tina Zhang

PREPARED FOR: Pepco DC

OCTOBER 31, 2025

[PDF p. 2 | printed p. i]

## NOTICE

This report was prepared by The Brattle Group for Pepco. It is intended to be read and used as a whole and not in parts. The report reflects the analyses and opinions of the authors and does not necessarily reflect those of The Brattle Group's clients or other consultants.

The authors would like to thank the Pepco team, including Lindsay North, Jacob Burlin, Eric Moberg, Lingo Haile, Brendan Timmons, Will Davis, Bill Snodgrass, and Zinn Morton, for their invaluable insight and leadership throughout this study.

Copyright © 2025 The Brattle Group, Inc.

[PDF p. 3 | printed p. ii]

## TABLE OF CONTENTS

| Section | Page |
| --- | --- |
| Introduction | 1 |
| Scenario Framework and Assumptions | 2 |
| A. Scenario Framework | 2 |
| B. Pepco Customer Count Assumptions | 3 |
| C. Building Sector Assumptions | 3 |
| 1. Equipment Types and Penetration | 4 |
| 2. Equipment Efficiencies | 6 |
| 3. Fuel Consumption and Service Demand | 7 |
| D. Transportation Sector Assumptions | 10 |
| Electricity Demand Modeling | 13 |
| A. Baseline Year | 14 |
| B. Feeder and Substation Data | 14 |
| 1. Cleaning Feeder and Substation Load Data | 15 |
| 2. Forecast of Non-Electrification Load Growth | 17 |
| 3. Modeling Electrification Loads | 18 |
| Grid Needs and Solutions Modeling | 21 |
| A. Capacity Expansion Solutions and Cost Assumptions | 21 |
| B. Distribution Buildout Model Upgrade Criteria | 22 |
| Grid Flexibility Modeling | 24 |
| A. Overview | 24 |
| B. Grid Flexibility Measures | 24 |
| C. Impacts | 27 |

[PDF p. 4 | printed p. 1]

# Introduction

This study assessed the capacity expansion investments needed for Pepco's distribution grid to support full electrification, in line with the District's climate goals and roadmap through 2040. We describe the findings of the study in our Volume I: Summary Report. This Volume II: Technical Appendix provides further detail on the modeling approach and assumptions underlying the analysis.

The focus of the study is load growth-driven distribution system capacity expansion investments. We evaluated the incremental grid upgrade requirements at the feeder and substation level in a full electrification scenario relative to a scenario with no additional electrification. The full electrification scenario assumes a pathway toward achievement of the District's decarbonization goals and strategies, as enacted in the Climate Commitment Amendment Act of 2022[^1] and further enumerated in the Carbon Free DC and Clean Energy DC Roadmaps.[^2] The District's strategies include both measures that would increase electricity demand (e.g., electrification of buildings and transportation) and measures that would moderate electricity demand (e.g., more stringent building codes and more rooftop solar generation).

We estimated the potential for energy efficiency, demand flexibility, and distributed energy resources—collectively referred to as "grid flexibility technologies"—to defer some of the required grid upgrades. Grid flexibility is defined as the ability to shift demand or supply to meet grid needs. Our estimates consider a range of future flexibility technology adoption rates based on observed participation rates in programs across the US. Important barriers currently prohibiting full-scale deployment and use of grid flexibility will need to be addressed for the higher potential estimates in our study to be achieved.

The following sections summarize our modeling methodology and input assumptions. Section II contains the scenario descriptions and detailed assumptions, Section III provides an overview of the electricity demand modeling methodology, Section IV describes how we modeled grid

[^1]: D.C. Law 24-176. [Climate Commitment Amendment Act of 2022.](https://code.dccouncil.gov/us/dc/council/laws/24-176)
[^2]: [Carbon Free DC 2045 Strategy](https://sustainable.dc.gov/sites/default/files/dc/sites/sustainable/page_content/attachments/Carbon%20Free%20DC.pdf) and [Clean Energy DC](https://doee.dc.gov/sites/default/files/dc/sites/ddoe/page_content/attachments/Clean%20Energy%20DC%20-%20Full%20Report_0.pdf)

[PDF p. 5 | printed p. 2]

needs and solutions, and Section V describes how we modeled grid flexibility technologies and deferral potential.

# Scenario Framework and Assumptions

This section describes the three study scenarios and assumptions regarding electrified equipment penetration, equipment efficiencies, end-use service demand, and fuel consumption in each scenario.

## A. Scenario Framework

The framework for this study consists of three scenarios for the Pepco DC system in 2040. The framework is intended to demonstrate the incremental demand impacts of electrification, followed by the mitigating impacts of grid flexibility technologies. The three scenarios are described below.

**Scenario 1: No Additional Electrification, No Additional Grid Flexibility**

This scenario holds the current (i.e., 2024) fuel mix for transportation and buildings constant through 2040 and assumes no additional distributed energy resources (DERs), energy efficiency, or demand flexibility. The purpose of the scenario is to serve as the status quo baseline relative to which impacts of electrification and grid flexibility can be evaluated. Load growth in this scenario is driven primarily by the forecasted load and customer count growth in Pepco's Ten-Year Forecast (TYF).

**Scenario 2: Full Electrification, No Additional Grid Flexibility**

This scenario assumes a 2040 fuel mix for transportation and buildings consistent with the electrification strategies enumerated in various District's climate initiatives. Apart from the additional electrification, this scenario preserves the other aspects of Scenario 1, including Pepco's forecasted growth of non-electrification loads. The purpose of this scenario is to allow estimation of grid needs to support the District's electrification goals in the absence of grid flexibility, and to serve as the basis for evaluating the potential value of grid flexibility to the distribution grid.

[PDF p. 6 | printed p. 3]

**Scenario 3: Full Electrification, Achievable Grid Flexibility**

This scenario builds on Scenario 2 by assuming plausible levels of deployment of grid flexibility technologies—i.e., DERs, energy efficiency, and demand flexibility—by 2040. The purpose of this scenario is to demonstrate the potential value of mitigating grid needs using grid flexibility technologies and to highlight the relative contributions of different technologies. Three different deployment levels—Low, Mid, and High—are modeled in this scenario to reflect the uncertainty in customer adoption rates and in the development of the technical, commercial, and regulatory mechanisms needed to enable the use of these technologies to serve distribution grid needs.

None of the scenarios are intended to be bottom-up forecasts of technology adoption or load growth based on historical trends or technology economics. They are scenarios designed based on policy-driven assumptions about 2040, intended to enable the study of grid upgrade costs and the role of grid flexibility in a full electrification scenario per the Commission's directive.

## B. Pepco Customer Count Assumptions

Table 1 shows the system-level customer counts provided by Pepco for 2024 and 2040. Additionally, Pepco provided customer counts for each substation and feeder in 2024. We used the system-level residential and commercial compound annual growth rates (CAGRs) to scale existing customer counts at the substation and feeder levels.

**TABLE 1: CUSTOMER COUNTS IN 2024 AND 2040—ALL SCENARIOS**

| | 2024 | 2040 | Annual CAGR |
| --- | --- | --- | --- |
| Residential | 317,842 | 469,960 | 2.47% (+48%) |
| Commercial | 28,029 | 28,936 | 0.20% (+3.2%) |

## C. Building Sector Assumptions

Space and water heating comprise a large share of building energy needs and are the primary end-uses that are targeted for electrification in the District's climate initiatives related to the building sector. We first characterized the existing fuel mix and technologies that serve these end-uses in the District today and then developed assumed penetration levels for electrified technologies in 2040 based on District policies. To develop assumptions on the service demand, (i.e., the useful output energy) needed for these end-uses, we calibrated to the fuel consumed for each end use in 2024 and then assumed efficiencies for each technology to estimate the

[PDF p. 7 | printed p. 4]

useful output energy. This service demand per customer is assumed to remain unchanged through 2040 regardless of which equipment type the customer uses. For example, the average residential customer is assumed to require the same amount of useful heat in 2040 as they did in 2024. We also developed efficiency assumptions for each technology based on today's standards and forecasts, to enable estimate of electricity demand in 2040.

### 1. Equipment Types and Penetration

In the Full Electrification scenarios, we made the following assumptions on electrified space heating and water heating stock in 2040:

- **Electrified Equipment Penetration**: 90% of stock is heat pumps for both space heating and water heating to align with the Climate DC roadmap initiative for 90% of all homes and buildings to be fossil fuel free by 2040. All customers who used electric resistance heating in 2024 are also converted to using heat pumps by 2040 to align with the recommendations in the Clean Energy DC Plan on phasing out resistance heat.[^3] We assumed ground source heat pumps comprise of 1% of the heat pump stock, and the other 99% is air source heat pumps with auxiliary resistive heating.
- **Non-electrified Portion**: The 10% of buildings not converted to electric heat pumps are assumed to be natural gas customers or buildings that use the district heating system. All district heating customers are assumed to remain on district heat and are included in the 10% of stock that is not electrified.

Table 2 summarizes the equipment penetration and count for 2024 and 2040 in each scenario. Throughout this report, we use "penetration" to refer to a percentage of total installed stock.

[^3]: [Clean Energy DC](https://doee.dc.gov/sites/default/files/dc/sites/ddoe/page_content/attachments/Clean%20Energy%20DC%20-%20Full%20Report_0.pdf)

[PDF p. 8 | printed p. 5]

Table 2 gives, for residential and commercial buildings separately, the equipment count in thousands of buildings with its share of stock in parentheses, for 2024, 2040 No Electrification and 2040 Electrification. A dash means no entry was printed. Row groups are Space Heating and Water Heating.

**TABLE 2: 2024 AND 2040 EQUIPMENT PENETRATION (%) AND EQUIPMENT COUNT ('000 BUILDINGS)**

| End use | Equipment | Residential 2024 | Residential 2040 No Electrification | Residential 2040 Electrification | Commercial 2024 | Commercial 2040 No Electrification | Commercial 2040 Electrification |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Space Heating | Natural Gas | 178 (56%) | 255 (56%) | 44.9 (10%) | 7.7 (26%) | 8.8 (26%) | 2.9 (8%) |
| Space Heating | Fuel Oil | 4.9 (2%) | 7.0 (2%) | - | 1.8 (6%) | 2.0 (6%) | - |
| Space Heating | Electric Resistance | 82.6 (26%) | 118 (26%) | - | 8.6 (29%) | 9.9 (29%) | - |
| Space Heating | ASHP | 48.0 (15%) | 68.8 (15%) | 40.0 (87%) | 6.5 (22%) | 7.5 (22%) | 30.9 (89%) |
| Space Heating | GSHP | - | - | 0.4 (1%) | - | - | 0.3 (1%) |
| Space Heating | Other | - | - | - | 5.0 (17%) | 5.8 (17%) | - |
| Space Heating | District Heat | - | - | - | 0.27 (1%) | 0.32 (1%) | 0.3 (1%) |
| Space Heating | No Heating | 6.4 (2%) | 9.2 (2%) | 9.2 (2%) | 0.21 (1%) | 0.25 (1%) | 0.3 (1%) |
| Water Heating | Natural Gas | 148.3 (46%) | 212.7 (46%) | 45.8 (10%) | 7.3 (26%) | 8.9 (26%) | 3.0 (9%) |
| Water Heating | Fuel Oil | 3.0 (1%) | 4.3 (1%) | - | 0.1 (0%) | 0.1 (0%) | - |
| Water Heating | Electric Resistance | 167.7 (52%) | 240.3 (52%) | - | 21.7 (73%) | 25.2 (73%) | - |
| Water Heating | Heat Pump | - | - | 412.6 (90%) | - | - | 31.2 (90%) |
| Water Heating | Other | - | - | - | - | - | - |
| Water Heating | District Heat | - | - | - | 0.05 (0%) | 0.05 (0%) | 0.06 (0%) |
| Water Heating | No Heating | - | - | - | 0.35 (1%) | 0.41 (1%) | 0.41 (1%) |

Sources: Existing space heating and water heating stock penetration and energy usage estimated using EIA's Residential Energy Consumption Survey ([RECS](https://www.eia.gov/consumption/residential/)) and Commercial Building Energy Consumption Survey ([CBECS](https://www.eia.gov/consumption/commercial/))

[PDF p. 9 | printed p. 6]

### 2. Equipment Efficiencies

Table 3 summarizes our assumed coefficients of performance (COP) for each equipment type.

**TABLE 3: EQUIPMENT COP ASSUMPTIONS**

| End use | Equipment | Residential 2024 | Residential 2040 | Commercial 2024 | Commercial 2040 |
| --- | --- | --- | --- | --- | --- |
| Space Heating | Natural Gas | 0.80 | 0.95 | 0.85 | 0.85 |
| Space Heating | Fuel Oil | 0.83 | 0.85 | 0.85 | 0.87 |
| Space Heating | Electric Resistance | 0.98 | 1.00 | 1.00 | 1.00 |
| Space Heating | ASHP | Varies based on temperature. See Figure 1. | (same, spans all four columns) | (same) | (same) |
| Space Heating | GSHP | 3.60 | 3.60 | 3.50 | 3.50 |
| Water Heating | Natural Gas | 0.61 | 0.61 | 0.82 | 0.95 |
| Water Heating | Fuel Oil | 0.64 | 0.66 | 0.81 | 0.81 |
| Water Heating | Electric Resistance | 0.92 | 0.92 | 0.98 | 0.98 |
| Water Heating | Heat Pump | 3.33 | 3.33 | 3.90 | 3.90 |

Sources: The 2024 and 2040 assumptions are based on the EIA Residential and Commercial Building Technologies Reference Case[^4].

ASHP COPs, as shown in Figure 1, are modeled based on a temperature-COP curve. The COP varies in each hour based on the outdoor temperature in that hour in the modeled weather year. The auxiliary resistive heating is assumed to begin operating at temperatures below 32°F to supplement the heat pump. As the temperature gets colder, the overall COP of the system (ASHP + resistive heat) worsens as the resistive heating supplies a greater portion of the output. In the Full Electrification with Grid Flexibility scenario, we model deployment of cold-climate air source heat pumps (ccASHPs) in lieu of a portion of the ASHPs. The ccASHPs are modeled as

[^4]: [EIA Residential and Commercial Building Technologies Reference Case](https://www.eia.gov/analysis/studies/buildings/equipcosts/pdf/appendix-a.pdf)

[PDF p. 10 | printed p. 7]

being sized to meet the full heating load without resistive backup, and therefore, their COPs are slightly higher at lower temperatures.

**FIGURE 1: ASHP COP CURVE**

[DIAGRAM DESCRIPTION: FIGURE 1: ASHP COP CURVE]

A line chart. The x-axis is outdoor temperature in degrees F, with ticks every 4 degrees from 16 to 68; the y-axis is COP from 0 to 5. Three lines are labelled directly on the chart. "Resistive Heating" (teal) is flat at COP 1 across all temperatures. "ASHP with Auxiliary Resistive Heating" (light blue) rises roughly linearly with temperature, from a COP near 1.9 at 16F, through about 2.9 at 32F, to about 4.7 at 68F; below 32F it bends down more steeply toward the resistive-heat COP of 1 as the resistive backup supplies a larger share of output. "ccASHP" (dark blue) lies on top of the ASHP line at and above about 32F and sits above it below that, at about 2.3 at 16F, i.e. a smaller drop at low temperatures because there is no resistive backup. No data labels are printed. (Values here are extractor readings off the chart, not source text; the report's text on PDF p. 28 gives the ccASHP COP as 2.34 at 16F.)

Source: The heat pump COP-temperature curve is from Gibb, et al., [Coming in from the cold: Heat Pump efficiency at low temperatures](https://www.cell.com/action/showPdf?pii=S2542-4351%2823%2900351-3). We estimate the curve for ASHPs with auxiliary resistive heating by blending the resistive heating COP of 1 at temperatures below 32F.

[→ See original PDF page 10 for visual rendering]

Due to uncertainty around federal standards for appliance efficiency, we do not assume efficiency improvements for the installed stock of heat pumps by 2040.

### 3. Fuel Consumption and Service Demand

We calibrated to the 2024 fuel consumption by technology type based on per customer estimates in EIA's Residential Energy Consumption Survey (RECS) and Commercial Energy Consumption Survey (CBECS), multiplied by customer counts in the District. We benchmarked the resulting electricity and natural gas consumption estimates against historically reported utility sales to confirm the accuracy of the baselines and make District-specific adjustments where needed.

We used the fuel consumption assumptions, in conjunction with assumed equipment efficiencies, to develop estimates of service demand, i.e., the demand for end-use energy for space and water heating. We assume service demand per customer remains the same as 2024 in 2040, with growth in overall service demand due to a growing customer count. Table 4 and

[PDF p. 11 | printed p. 8]

Table 5 summarize the resulting fuel consumption and service demand assumptions for the residential and commercial sectors.

**TABLE 4: RESIDENTIAL FUEL CONSUMPTION AND SERVICE DEMAND**

Units are thousand MMBtu ("000 MMBtu") for both blocks.

| End use | Equipment | Fuel Consumption 2024 | Fuel Consumption 2040 No Electrification | Fuel Consumption 2040 Electrification | Service Demand 2024 | Service Demand 2040 No Electrification | Service Demand 2040 Electrification |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Space Heating | Natural Gas | 6,676 | 8,060 | 1,420 | 5,341 | 7,657 | 1,349 |
| Space Heating | Fuel Oil | 55 | 76 | - | 45 | 65 | - |
| Space Heating | Electric Resistance | 445 | 626 | - | 436 | 626 | - |
| Space Heating | ASHP | 244 | 350 | 2,416 | 818 | 1,173 | 8,090 |
| Space Heating | GSHP | - | - | 23 | - | - | 82 |
| Space Heating | Other | - | - | - | - | - | - |
| Space Heating | District Heat | - | - | - | - | - | - |
| Space Heating | No Heating | - | - | - | - | - | - |
| Water Heating | Natural Gas | 3,249 | 4,658 | 1,004 | 1,982 | 2,841 | 612 |
| Water Heating | Fuel Oil | 38 | 83 | - | 38 | 55 | - |
| Water Heating | Electric Resistance | 1,254 | 1,798 | - | 1,154 | 1,654 | - |
| Water Heating | Heat Pump | - | - | 1,182 | - | - | 3,937 |
| Water Heating | Other | - | - | - | - | - | - |
| Water Heating | District Heat | - | - | - | - | - | - |
| Water Heating | No Heating | - | - | - | - | - | - |

[PDF p. 12 | printed p. 9]

**TABLE 5: COMMERCIAL FUEL CONSUMPTION AND SERVICE DEMAND**

Units are thousand MMBtu ("000 MMBtu") for both blocks.

| End use | Equipment | Fuel Consumption 2024 | Fuel Consumption 2040 No Electrification | Fuel Consumption 2040 Electrification | Service Demand 2024 | Service Demand 2040 No Electrification | Service Demand 2040 Electrification |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Space Heating | Natural Gas | 7,101 | 8,211 | 2,698 | 6,036 | 6,979 | 2,293 |
| Space Heating | Fuel Oil | 483 | 545 | - | 410 | 474 | - |
| Space Heating | Electric Resistance | 1,088 | 1,258 | - | 1,088 | 1,258 | - |
| Space Heating | ASHP | 180 | 208 | 2,452 | 605 | 700 | 8,258 |
| Space Heating | GSHP | - | - | 24 | - | - | 83 |
| Space Heating | Other | 1,244 | 1,439 | - | 1,058 | 1,223 | - |
| Space Heating | District Heat | 199 | 231 | 231 | 169 | 196 | 196 |
| Space Heating | No Heating | - | - | - | - | - | - |
| Water Heating | Natural Gas | 1,069 | 1,067 | 358 | 877 | 1,014 | 340 |
| Water Heating | Fuel Oil | 13 | 15 | - | 11 | 12 | - |
| Water Heating | Electric Resistance | 558 | 645 | - | 546 | 632 | - |
| Water Heating | Heat Pump | - | - | 338 | - | - | 1,318 |
| Water Heating | Other | - | - | - | - | - | - |
| Water Heating | District Heat | 33 | 33 | 33 | 27 | 32 | 32 |
| Water Heating | No Heating | - | - | - | - | - | - |

[PDF p. 13 | printed p. 10]

## D. Transportation Sector Assumptions

Electrification of light-, medium-, and heavy-duty vehicles (LDVs, MDVs, and HDVs) is a key part of the District's climate initiatives. We developed 2040 electrified LDV assumptions based on the EV sales targets set in the Advanced Clean Cars Act.[^5] Sale targets increase from around 20% today to 100% by 2035. Our MDV and bus electrification assumptions are based on the Clean Energy DC Omnibus Amendment Act requirement that all public buses and privately operated fleets must be low-or-zero emission vehicles.[^6] Finally, we developed the electric HDV penetration based on the target for residual emissions from diesel in the Clean Energy DC roadmap, assuming that most residual diesel consumption is for non-electrified HDVs.

The following tables summarize our assumptions on vehicle counts, efficiencies, average annual mileage per vehicle, and total fuel demand.

[^5]: [DC Adoption of Advanced Clean Car Act.](https://doee.dc.gov/release/notice-final-rulemaking-%E2%80%93-adoption-california-vehicle-emission-standards)
[^6]: [Clean Energy DC Omnibus Amendment Act](https://code.dccouncil.gov/us/dc/council/laws/22-257)

[PDF p. 14 | printed p. 11]

Table 6 gives vehicle counts with share of the vehicle class in parentheses. The 2040 Electrification column shows the vehicle count after the policy-driven shift to EVs. The unit in the title is thousand vehicles ("000 VEHICLES"), but the cells print whole-number counts such as 298,290 for light-duty ICE vehicles, which is consistent with vehicles rather than thousands of vehicles.

**TABLE 6: 2024 AND 2040 PENETRATION (%) AND EQUIPMENT COUNT ('000 VEHICLES)**

| Vehicle class | Type | 2024 | 2040 No Electrification | 2040 Electrification |
| --- | --- | --- | --- | --- |
| Light-Duty Vehicle Usage | ICE | 298,290 (92%) | 306,451 (92%) | 91,639 (27%) |
| Light-Duty Vehicle Usage | EV | 8,100 (2%) | 8,322 (2%) | 245,530 (73%) |
| Light-Duty Vehicle Usage | HEV | 18,100 (6%) | 18,595 (6%) | - |
| Light-Duty Vehicle Usage | PHEV | 3,700 (1%) | 3,801 (1%) | - |
| Medium-Duty Vehicle Usage | ICE | 3,357 (100%) | 3,449 (100%) | 690 (20%) |
| Medium-Duty Vehicle Usage | EV | - | - | 2,759 (80%) |
| Heavy-Duty Vehicle Usage | ICE | 480 (100%) | 493 (100%) | 443 (90%) |
| Heavy-Duty Vehicle Usage | EV | - | - | 49 (10%) |
| Bus Usage | ICE | 7,573 (92%) | 7,780 (92%) | 848 (10%) |
| Bus Usage | EV | 38 (0.5%) | 39 (0.5%) | 7,636 (90%) |
| Bus Usage | HEV | 648 (7.5%) | 666 (7.5%) | - |

Source: 2024 vehicle counts estimated using Alternative Fuels Data Center[^7] and VIUS Census Data.[^8] Abbreviations: Internal combustion engine (ICE), battery electric vehicles (EVs), hybrid EVs (HEVs), plug-in hybrid EVs (PHEVs).

[^7]: [Alternative Fuels Data Center](https://afdc.energy.gov/vehicle-registration): Vehicle Registration Counts by State
[^8]: [VIUS211A: All Vehicles by ... - Census Bureau Table](https://data.census.gov/table/VIUSA2021.VIUS211A?q=vius211a&g=010XX00US,$0400000&nkd=PRICHAR%7E03)

[PDF p. 15 | printed p. 12]

**TABLE 7: 2024 AND 2040 ANNUAL MILEAGE AND VEHICLE EFFICIENCIES**

Annual mileage is in millions of miles. Efficiencies are printed with the unit in each cell, for 2024 and 2040.

| Vehicle class | Type | Mileage 2024 | Mileage 2040 No Electrification | Mileage 2040 Electrification | Efficiency 2024 | Efficiency 2040 |
| --- | --- | --- | --- | --- | --- | --- |
| Light-Duty Vehicle Usage | ICE | 2,985 | 3,200 | 957 | 38 mpg | 45 mpg |
| Light-Duty Vehicle Usage | EV | 81 | 87 | 2,564 | 3.28 mi/KWh | 4.1 mi/kWh |
| Light-Duty Vehicle Usage | HEV | 181 | 194 | - | 1.78 mi/kWh | 1.8 mi/kWh |
| Light-Duty Vehicle Usage | PHEV | 37 | 40 | - | 3.86 mi/kWh | 4.8 mi/kWh |
| Medium-Duty Vehicle Usage | ICE | 35 | 38 | 8 | 9 mpg | 11 mpg |
| Medium-Duty Vehicle Usage | EV | - | - | 31 | 0.72 mi/kWh | 0.97 mi/kWh |
| Heavy-Duty Vehicle Usage | ICE | 25 | 28 | 25 | 6.5 mpg | 7.8 mpg |
| Heavy-Duty Vehicle Usage | EV | - | - | 3 | 0.42 mi/kWh | 0.45 mi/kWh |
| Bus Usage | ICE | 125 | 135 | 15 | 5.3 mpg | 5.3 mpg |
| Bus Usage | EV | 1 | 1 | 133 | 0.47 mi/kWh | 0.47 mi/kWh |
| Bus Usage | HEV | 11 | 12 | - | 0.19 mi/kWh | 0.19 mi/kWh |

Source: Vehicle efficiencies and average VMTs from EV Database,[^9] EIA,[^10] and Federal Highway Administration.[^11]

[^9]: [Energy consumption of full electric vehicles cheatsheet - EV Database](https://ev-database.org/cheatsheet/energy-consumption-electric-car); PHEV electric efficiency is assumed to be EV multiplied by ratio of average PHEV to EV efficiency.
[^10]: [U.S. Energy Information Administration - EIA - Independent Statistics and Analysis](https://www.eia.gov/outlooks/aeo/data/browser/)
[^11]: [Table MV-1 - Highway Statistics 2023 - Policy | Federal Highway Administration](https://www.fhwa.dot.gov/policyinformation/statistics/2023/mv1.cfm)

[PDF p. 16 | printed p. 13]

**TABLE 8: 2024 AND 2040 FUEL CONSUMPTION**

Fuel consumption is in GWh or million gallons, as labelled on each row. The printed row labels are "ICE (000,000 gallons)" for light-, medium- and heavy-duty vehicles and "ICE (gallons)" for buses.

| Vehicle class | Type (unit) | 2024 | 2040 No Electrification | 2040 Electrification |
| --- | --- | --- | --- | --- |
| Light-Duty Vehicle Usage | ICE (000,000 gallons) | 78.5 | 71.6 | 21.4 |
| Light-Duty Vehicle Usage | EV (GWh) | 25 | 21 | 627 |
| Light-Duty Vehicle Usage | HEV (GWh) | 102 | 110 | - |
| Light-Duty Vehicle Usage | PHEV (GWh) | 10 | 8 | - |
| Medium-Duty Vehicle Usage | ICE (000,000 gallons) | 3.9 | 3.6 | 0.73 |
| Medium-Duty Vehicle Usage | EV (GWh) | - | - | 32 |
| Heavy-Duty Vehicle Usage | ICE (000,000 gallons) | 3.9 | 3.6 | 3.3 |
| Heavy-Duty Vehicle Usage | EV (GWh) | - | - | 6 |
| Bus Usage | ICE (gallons) | 23.6 | 25.5 | 2.8 |
| Bus Usage | EV (GWh) | 1 | 1 | 281 |
| Bus Usage | HEV (GWh) | 57 | 62 | - |

Source: Based on stock, efficiencies, and annual mileage from above tables

# Electricity Demand Modeling

This section describes our approach to modeling hourly load in 2040 at the feeder and substation level. The approach consisted of three steps:

- Gather and clean 2024 historical hourly load for each feeder and substation provided by Pepco

[PDF p. 17 | printed p. 14]

- Disaggregate 2024 load into electrification and non-electrification loads and grow baseline loads based on Pepco's feeder-specific load forecast through 2040
- Add on electrification loads in 2040 based on the assumed technology penetration levels in the scenario and hourly load shapes for each electrified technology

The sub-sections below describe each of these steps in further detail.

## A. Baseline Year

We selected 2024 as the baseline year for the study, used as the source for the baseline hourly load shape and as the baseline weather year, which influences heating needs and COPs. Peak load varies from year to year, partly due to the maximum summer and minimum winter temperatures. More extreme temperatures generally result in higher peak loads. Pepco's normal planning process uses a 90/10 year, which corresponds to a minimum temperature of 10°F and a maximum temperature of 101°F.[^12] 2024 corresponded reasonably closely to various 90/10 year metrics. The winter minimum temperature in 2024 was 16°F, and the summer maximum temperature was 103°F.[^13]

In addition, using 2024 ensures that we use the most recent available full year of data, which captures impacts of customer growth, changes in behavior, deployment of energy efficiency and DERs, and various other dynamics.

## B. Feeder and Substation Data

Using Pepco's Ten-Year Forecast and other supplemental data, we collect the following information on each feeder and substation to inform our 2040 load growth estimates:

- **Pepco 2025–2034 Ten-Year Plan**: For each feeder and substation, the 2024 peak load, the 2034 planned peak load, rated capacity, and any load transfers that are planned out to 2034.
- **2024 Hourly Load**: Actual 2024 substation and feeder level hourly load.

[^12]: Over the last 30 years, the maximum annual temperature was 101°F in the 90th percentile year (August 3, 2006), and the minimum annual temperature was 10°F in the 90th percentile year (February 6, 1996).
[^13]: Temperature data reported from Reagan National Airport (DCA) weather station.

[PDF p. 18 | printed p. 15]

- **2024 Customer Counts**: 2024 residential and commercial customer counts for each feeder and substation.

### 1. Cleaning Feeder and Substation Load Data

#### a. Feeder Data

Figure 2 describes our treatment of the hourly feeder load data for Pepco DC's system. Because most of the data was complete, our approach was to eliminate the few feeders with insufficient data from the study. In addition, due to the complexity of load transfers occurring between neighboring feeders within the baseline-year period, we developed a set of data completeness criteria to identify feeders that were more accurately characterized by the aggregated hourly load of the whole feeder group. We modeled the 299 feeders identified through this process as 44 feeder groups, rather than as individual feeders in order reflect the ability to frequently shift load between the feeders. We modeled the other 418 feeders as individual feeders, and we dropped a total of 54 feeders due to insufficient data.

**FIGURE 2: FEEDER DATA CLEANING PROCESS**

[DIAGRAM DESCRIPTION: FIGURE 2: FEEDER DATA CLEANING PROCESS]

A flow diagram of boxes and arrows (counts are numbers of feeders, "n"), with a shaded "Non-CVGs" band on top, a shaded "CVGs" band at bottom, and a "Final Feeder Sample" panel at right. Flow, left to right:

- "Pepco DC System (Active) (n = 827)" leads down to "Load Data Feeder Sample (n = 812)". From the Load Data Feeder Sample, one arrow goes down to "MTPS Feeders (n = 72)" (in the CVGs band) and another goes right to "Non-MTPS Feeders (n = 740)".
- Non-MTPS Feeders (n = 740) splits two ways. Upward to "Non-CVG (n = 705)" (Non-CVGs band), and downward to "CVG/Single Commercial 11 groups (n = 35)" (CVGs band).
- Non-CVG (n = 705) leads right to "Acceptable Non-CVG (n = 659)", and down to "Dropped Non-CVG (n = 46)" (grey). An arrow from the dropped box leads right to "Recovered through load transfer (n = 10)".
- Acceptable Non-CVG (n = 659) splits into "Individual (n = 377)" and "Aggregated (n = 282)". Aggregated (n = 282) splits into "Aggregated due to peak day 5 groups (n = 28)" and "Aggregated due to low load 39 groups (n = 237)", and has a down arrow to "Dropped Aggregated 7 groups (n = 17)" (grey).
- "New feeders proxied after load transfer (n = 31)" is a standalone box in the Non-CVGs band.
- CVG/Single Commercial 11 groups (n = 35) leads right to "Acceptable CVG/Single Commercial 10 groups (n = 34)", then right to "Aggregated CVG 10 groups (n = 34)". A down arrow from CVG/Single Commercial leads to "Dropped CVG (n = 1)" (grey).
- Final Feeder Sample panel, headed "(676 load data feeders + 41 transfer feeders)": "Total Indiv. (n = 418 feeders)"; "Total Aggregated (n = 299 feeders)" containing "Aggregated Non-CVG (n = 44 feeder groups)" and "Aggregated CVG 10 groups (n = 34)"; and "Total Dropped (n = 54)" (grey).

_Extractor note (not source text): the figure's counts are transcribed as printed; the diagram's own sums are not re-derived here._

[→ See original PDF page 18 for visual rendering]

The data cleaning process consisted of the following steps:

1. We received 2024 hourly load for 812 of 827 feeders in operation in 2024. The 15 feeders we did not receive data for were feeders that do not have SCADA systems and, therefore, do not have hourly load data readily available.
2. We preserved the 72 feeders that serve DC Metro stations, labeled Metro Traction Power System (MTPS) feeders, as-is through 2040, with only Pepco-forecasted load growth in all scenarios.

[PDF p. 19 | printed p. 16]

3. We subset the remaining 740 non-MTPS feeders into our primary feeder sample (705) and Common Voltage Group (CVG) feeders (35), typically pairs of feeders serving single commercial customers. We aggregated hourly loads for individual CVG feeders up to the feeder group level to form 11 CVG feeder groups, with 10 CVG groups meeting our data sufficiency criteria, described in the next step, to be modeled in our sample.
4. We processed the hourly load data for 705 feeders individually for completeness. Individual hourly feeder data that met one of the criteria below was dropped from the sample if there were no customers assigned to the feeder and aggregated to the feeder group level if there were customers assigned to the feeder. We used the following thresholds to check for data sufficiency:
   - Average hourly load less than 0.05 MW in 2024
   - One or more sets of consecutive null values of more than three weeks (504 hours)
   - Any null values during winter and summer system peak days in 2024

   28 feeders were dropped due to these filters.
5. We aggregated feeder groups containing a flagged feeder with active customer counts and retested the feeder group hourly load for completeness. We dropped 7 groups from the sample. The remaining 44 aggregated groups (containing 299 individual feeders) and 377 individual feeders made up the active 2024 feeders used in our modeling sample.
6. An additional 41 feeders are added to the sample by way of load transfers and already-planned new asset builds through 2034, in accordance with Pepco's plan.

#### b. Substation Data

We received hourly 2024 load data for 41 of 45 substations. The four substations not included in the study were 4kV primary network substations with a combined contribution to system peak of less than 1%. Our 2040 sample contained 38 substations and incorporated the planned decommissioning of three substations per Pepco's TYF.

#### c. Load Transfers

Before forecasting load data into the future, we first initiate all feeder and substation load transfers identified in Pepco's TFY so that usage shapes are preserved. For example, a feeder or substation that gets 50% of its load transferred out has its load shape preserved, and the feeder/substation that receives the transfer has the exact load shape transferred onto it. Figure 3 shows substation peaks after load transfers. We apply a similar step for feeder loads.

[PDF p. 20 | printed p. 17]

**FIGURE 3: PLANNED SUBSTATION LOAD TRANSFERS RELATIVE TO 2024 PEAK LOAD**

[DIAGRAM DESCRIPTION: FIGURE 3: PLANNED SUBSTATION LOAD TRANSFERS RELATIVE TO 2024 PEAK LOAD]

A bar chart with substations on the x-axis (41 substations, labelled by number, sorted roughly from largest to smallest 2024 peak) and MW on the y-axis from -100 to 150. Dark grey bars show "Peak load 2024"; light grey bars show "Load transfers in/out" (positive bars above the axis are transfers in, negative bars below the axis are transfers out). X-axis labels in order: 7, 52, 223, 2, 129, 18, 197, 212, 12, 136, 230, 117, 124, 10, 133, 190, 13, 161, 77, 168, 74, 21, 38, 27, 8, 48, 150, 90-W, 90-E, 146, 93, 92, 71, 145, 70, 30, 61, 89, 157, 181, 28. No data labels are printed.

Extractor readings of the chart (approximate, not source text): the largest 2024 peaks are about 130 to 140 MW (substations 7, 52, 223, 212 about 130), falling to about 10 MW or less from substation 8 onward. The largest transfers out are from substation 212 (about -45 MW), substation 10 (about -35 MW), and substation 161 (about -25 MW); 52 and 223 transfer out roughly 15 to 18 MW each. The largest transfers in are to substation 230 (about +65 MW on a base of about 18 MW, reaching about 83 MW) and substation 13 (about +37 MW on a base of about 28 MW, reaching about 65 MW); substation 168 receives a small increase (about +6 MW), and substations 181 and 28 show small transfers out (about -7 and -10 MW).

[→ See original PDF page 20 for visual rendering]

### 2. Forecast of Non-Electrification Load Growth

To avoid double-counting electrification loads, we first disaggregate the 2024 load into electric space and water heating and transportation loads (collectively referred to as electrification loads) and other loads (non-electrification loads). Because feeder-specific heating/transportation equipment saturations were not available, for the purposes of disaggregation, we assume that the residential and commercial technology penetration on each feeder is equal to the Pepco system average penetration (provided in Section II). This allowed us to disaggregate the 2024 load into four primary components: residential baseline load, residential electrified load, commercial baseline load, and commercial electrified load.

By disaggregating and isolating the baseline load in 2024 from any electrification load, we were able to scale baseline residential and commercial load components at their respective, distinct growth rates from Pepco's feeder-specific load forecast. We modeled 2034 load for each distribution asset such that each load shape reflected the peak load growth forecasted in Pepco's TYF. Because Pepco's TYF ends in 2034, we used customer count growth through 2040 to extrapolate the non-electrification load growth on each asset through 2040.

[PDF p. 21 | printed p. 18]

### 3. Modeling Electrification Loads

Electrification load on each feeder is modeled based on the count of electrified space and water heating equipment and vehicles on each feeder, combined with an assumed hourly load shape for each electrified end use.

The count of electrified equipment on each feeder is developed based on the residential and commercial customer counts and the system-wide average equipment penetration for each type of equipment. We do not attempt to develop a feeder-specific allocation of equipment because at high penetration levels approaching 100%, all locations begin to converge to similar penetration levels. Therefore, we assume for example, that if 90% of residential customers in the District have heat pumps, 90% of residential customers on every feeder have heat pumps. LDVs are allocated based on residential customer count, and MHDVs are allocated based on commercial customer count. There is a significant amount of feeder-level load shape variation in this study due to the use of actual 2024 data as the baseline, and allocation of electrified loads based on the feeder-specific proportion of residential and commercial customers.

We model hourly electrification load based on assumed hourly load shapes for each type of equipment. These load shapes and their sources are provided in Figures 4–6 below.

**Space Heating**: The space heating load shape varies across the 8,760 hours of the year based on hourly temperature in the 2024 weather year. We develop hourly heating demand based on an allocation of annual heating service demand to each hour of the year proportional to the share of annual heating degree days (HDDs) on each day. Electric resistance and GSHP load scales linearly with HDDs. ASHPs are modeled on a more granular level as they get less efficient the colder it gets. Further, we assume that some share of ASHP heating load is served by electric resistance backup during any hour in which the temperature drops below freezing. The ASHP COP efficiency curve is shown in Figure 4. We look up the ASHP COP in each hour of the 2024 weather year to dynamically model the associated heating load.

[PDF p. 22 | printed p. 19]

**FIGURE 4: ASHP COP CURVE**

[DIAGRAM DESCRIPTION: FIGURE 4: ASHP COP CURVE]

The same chart as Figure 1: a line chart of COP (y-axis, 0 to 5) against outdoor temperature in degrees F (x-axis, 16 to 68 in steps of 4). "Resistive Heating" is flat at COP 1; "ASHP with Auxiliary Resistive Heating" rises from about 1.9 at 16F to about 4.7 at 68F; "ccASHP" tracks the ASHP line above about 32F and is higher below it (about 2.3 at 16F). No data labels are printed. (Approximate values are extractor readings.)

Source: The heat pump COP-temperature curve is from Gibb, et al., [Coming in from the cold: Heat Pump efficiency at low temperatures](https://www.cell.com/action/showPdf?pii=S2542-4351%2823%2900351-3). We estimate the curve for ASHPs with auxiliary resistive heating by blending the resistive heating COP of 1 at temperatures below 32°F.

[→ See original PDF page 22 for visual rendering]

**Water Heating**: Water heating load is modeled using the daily shape in Figure 5.

**FIGURE 5: WATER HEATING LOAD SHAPE (SHARE OF DAILY LOAD %)**

[DIAGRAM DESCRIPTION: FIGURE 5: WATER HEATING LOAD SHAPE (SHARE OF DAILY LOAD %)]

A line chart of the share of daily water heating load (y-axis, 0% to 8%) by hour of day (x-axis, hours 0 to 23), with two lines labelled directly: "Residential" (dark blue) and "Commercial" (teal). No data labels are printed. Extractor readings (approximate, not source text): the Residential line starts near 2.5% at hours 0-1, dips to about 1.8% at hours 2-3, climbs to a morning peak of about 7.2% at hour 8 (about 6.5% at hour 7), falls to a trough of about 3.2% at hour 15, rises to a second, smaller peak of about 5.4% at hour 19, and ends near 3.9% at hour 23. The Commercial line is smoother: about 1.8% at hours 0-2, rising to a broad plateau of about 6% from hour 9 to about hour 14 (peak about 6.1% at hours 10-11), then falling steadily to about 2.2% at hour 23.

Source: [EPRI Load Shape Library](https://loadshape.epri.com/enduse)

[→ See original PDF page 22 for visual rendering]

**EV Charging**: LDV, MDV, HDV, and bus charging loads are modeled using the hourly shapes in Figure 6.

[PDF p. 23 | printed p. 20]

**FIGURE 6: DAILY EV CHARGING SHAPE (SHARE OF DAILY LOAD %)**

[DIAGRAM DESCRIPTION: FIGURE 6: DAILY EV CHARGING SHAPE (SHARE OF DAILY LOAD %)]

A line chart of the share of daily EV charging load (y-axis, 0% to 12%) by hour of day (x-axis, hours 0 to 23) with four lines labelled directly: "LDV" (dark blue), "MDV" (teal), "HDV" (green) and "Bus" (yellow/orange). No data labels are printed. Extractor readings (approximate, not source text): LDV is about 2.7% at hour 0, falls to under 1% around hours 3-5, rises through the morning to about 5% at hour 9, holds near 4% from hours 12-14, then rises to an evening peak of about 8.5% at hours 18-19 and falls to about 4% at hour 23. MDV stays near 0.5-1% overnight, rises sharply from hour 6 to a daytime peak of about 10% at hour 9, and declines through the afternoon and evening to about 1.5% at hour 23. HDV is highest overnight (about 8% at hour 0, declining to about 3% by hour 6), falls to near 0% at hour 7, rises to about 5.5% at hour 11, falls to about 1.8% at hour 16, then rises through the evening to about 8% at hour 23. Bus is under 2% overnight, jumps to about 8.6% at hour 8, stays between about 6% and 7.5% through hour 17, and falls to about 0.4% at hour 23.

Source: LDV shape from EVI Pro-Lite. MDV from commercial LDV load shape in the [California Load Shapes Report](https://www.energy.ca.gov/sites/default/files/2021-06/CEC-500-2019-046.pdf). HDV and bus from tractor trailer and school bus load shape respectively in [2021 California Report](https://www.energy.ca.gov/sites/default/files/2021-09/5%20LBNL-FTD-EAD-HEVI-LOAD%20Medium-%20and%20Heavy-Duty%20Load%20Shapes_ADA.pdf)

[→ See original PDF page 23 for visual rendering]

The outcome of the asset-specific load modeling process in the Full Electrification scenario is illustrated in Figure 7 for one example substation's peak day.

**FIGURE 7: 2024 AND 2040 PEAK DAY LOAD IN THE FULL ELECTRIFICATION, NO ADDITIONAL GRID FLEXIBILITY SCENARIO FOR SUBSTATION 7)**

[DIAGRAM DESCRIPTION: FIGURE 7: 2024 AND 2040 PEAK DAY LOAD IN THE FULL ELECTRIFICATION, NO ADDITIONAL GRID FLEXIBILITY SCENARIO FOR SUBSTATION 7)]

Two side-by-side stacked area charts of hourly load in MW (y-axis 0 to 250, same scale) over the hours of the peak day (x-axis ticks 1, 3, 5, ..., 23): the left panel is headed "2024", the right panel "2040". The 2040 legend lists the stack layers, bottom to top: "Residential Baseline" (dark grey), "Commerical Baseline" [sic] (mid grey), "Residential Electrification" (dark teal), "Commercial Electrification" (light teal), and "Solar" (yellow, a thin top layer). The 2024 panel shows only baseline load (almost entirely the dark residential layer with a thin grey layer on top), about 60 to 95 MW across the day, with a small spike near hour 7 and a high near hours 17-19. The 2040 panel shows a much larger stack: residential baseline about 20-50 MW, commercial baseline bringing the stack to about 95-120 MW, residential electrification bringing it to about 150-200 MW, and commercial electrification bringing the total to about 190-235 MW, with a peak of about 235 MW around hours 9-10 and a second, lower peak of about 220 MW around hour 21; solar is a thin sliver around the midday hours. No data labels are printed; values are extractor readings, not source text.

Notes: In 2024, Substation 7 is a summer peaking asset with the highest observed load on July 15, 2024 at 7PM. In 2040, Substation 7 is a winter peaking asset with the highest observed load on January 17, 2040 at 9AM.

[→ See original PDF page 23 for visual rendering]

[PDF p. 24 | printed p. 21]

# Grid Needs and Solutions Modeling

This section describes our methodology for modeling the grid upgrades that would be needed in overloaded locations, and the cost assumptions we received from Pepco for each type of capacity expansion project.

## A. Capacity Expansion Solutions and Cost Assumptions

Pepco provided cost estimates based on recent representative projects for each type of capacity expansion solution. The set of solutions includes new feeder builds, feeder conversions, load transfers, building a new transformer bank at a substation, and building a new substation. Because not every type of capacity expansion project is possible at every asset, we developed rules of thumb to disallow certain solutions in some locations. For example, we do not allow addition of transformer banks to substations located in Wards 2 or 6 because these locations were flagged by Pepco as being unlikely to have the physical space for a new transformer. Table 9 summarizes the set of upgrades we used to model solutions to overloads at the feeder and substation level in each scenario.

[PDF p. 25 | printed p. 22]

**TABLE 9: CAPACITY EXPANSION SOLUTION COSTS**

| Component | Upgrade Type | Description | Cost (2025$) |
| --- | --- | --- | --- |
| Feeder | New 13kV Feeder | Construct new 13.8kV overhead feeder with summer normal rating of 8.5MVA[^14] | $11 million / mile |
| Feeder | 4kV Overhead Feeder Conversion | Convert 4kV feeder to 13kV feeder. Transfer load out from 4kV substation | $6.2 million |
| Feeder | Feeder Load Transfer | Transfer feeder overload MVA to a new 13kV feeder | Included in cost of new feeder construction |
| Substation | New Transformer Bank _(Available for select <100 MVA Substations)_ | Install new transformer at substation with available bank space. Increase firm capacity to 144 MVA | $8 million |
| Substation | New Transformer Bank _(Available for <165 MVA Substations)_ | Install new transformer at substation with available bank space. Increase firm capacity to 210 MVA | $8 million |
| Substation | New 210 MVA Substation | Construct new 210 MVA substation | $294 million |
| Substation | Substation Load Transfer | Transfer substation overload MVA to new 210 MVA substation | Included in cost of new substation construction |

## B. Distribution Buildout Model Upgrade Criteria

In alignment with Pepco's capacity planning criteria, we flag an asset as requiring a capacity expansion solution if its peak hourly load is greater than 100% of normal rated seasonal capacity[^15] in any hour of the year in 2040.

[^14]: Per Pepco's rule of thumb, we assign new 13kV feeders an average length of one mile to treat the construction of a new feeder as unit cost of $11 million.
[^15]: Asset MVA ratings are higher in the winter due to colder conditions.

[PDF p. 26 | printed p. 23]

**Feeders.** For any 13kV feeder or aggregated feeder group with an identified winter or summer overload, new 13kV feeders with a normal rating of 8.5 MVA are constructed to meet overload capacity. If the overload on the feeder or group is greater than 8.5 MVA, the lowest possible number of new 8.5 MVA feeders are constructed to meet overload capacity, and the overload is distributed across newly constructed feeders. For any 4kV feeder or feeder group experiencing a winter or summer overload, a 4kV feeder is converted to a 13kV feeder and all load is transferred to the new 13kV feeder.

**Substations.** Prior to implementing the distribution buildout model, we identified the possible upgrade capabilities for all substations on the Pepco DC system. For substations with a capacity under 100 MVA, Pepco provided a comprehensive breakdown of maximum feasible capacity increases through additional transformer banks. For substations with capacity of 140–165 MVA, we assume an additional transformer bank can be added to increase firm capacity to 210 MVA. Existing substations located in Pepco DC Wards 2 and 6 are exceptions to this rule, as they do not have space for an additional transformer bank. This means overloads to substations in these two Wards must be resolved through construction of a new substation. An exception is made for Mt. Vernon Sub 230, a new substation energized in 2024 in Ward 6, because it was planned with room for an additional transformer bank.

For all substation overloads, our model selects the lowest-cost option that satisfies component- and Ward-specific feasibility requirements. For 5 of 10 overloaded substations on the Pepco DC system, the lowest cost option is to install an additional transformer bank to increase firm capacity to 210 MVA. For substations with an existing firm capacity of 210–216 MVA, new substations must be constructed to mitigate observed overloads. Overloaded substations serving 4kV overhead feeders are afforded the mitigation option of feeder conversion and load transfer out to a substation within the same Ward. This is the lowest-cost mitigation option when an existing or new substation is observed to have the available headroom. In these cases, a 4kV feeder served by the overloaded substation is converted to a 13kV feeder, connected to an existing or new substation in the same ward, and all feeder load is transferred to the converted 13kV feeder.

[PDF p. 27 | printed p. 24]

# Grid Flexibility Modeling

## A. Overview

We considered a range of grid flexibility solutions that potentially could help reduce peak load and as a result defer peak demand-driven upgrades to the distribution system. The grid flexibility solutions considered in our study include DERs, energy efficiency, and demand flexibility measures.

As described in the Volume I report, there is significant potential for grid flexibility to defer upgrades to the distribution system. However, various conditions must be met for this outcome to be achieved. For example, the cost of enabling grid flexibility needs to be less than the cost of the distribution upgrade, grid flexibility measures need to be adopted at significant levels in a specific location of the grid to provide a sufficient magnitude of demand reduction, and the utility needs infrastructure that provides the necessary visibility and control to manage the grid flexibility resources. Regulatory, technical, and market barriers likely will need to be overcome for those conditions to be achieved.

Given the uncertainty in how grid flexibility opportunities may evolve on the Pepco DC system over our study horizon, we created an illustrative portfolio of grid flexibility resources and analyzed the portfolio's ability to defer distribution upgrades at various levels of adoption. The analysis is not intended to represent a comprehensive assessment of all possible grid flexibility measures. In other words, it is not a potential study. Rather, our study illustrates the technical ability of grid flexibility to impact distribution upgrade needs at various significant levels of deployment.

## B. Grid Flexibility Measures

Below, we describe how we modeled each grid flexibility option included in the portfolio.

**BTM solar.** The District has a requirement that 15% of annual energy demand be served from distributed solar by 2041.[^16] Our analysis considered a scenario in which that level of deployment is met as well as two scenarios in which the target is not met. We assume each

[^16]: [Local Solar Expansion Amendment Act of 2022](https://code.dccouncil.gov/us/dc/council/laws/24-314)

[PDF p. 28 | printed p. 25]

substation or feeder's load is served by that same share of solar generation. Our assumed hourly solar generation profile is based on NREL's System Advisor Model (SAM) for a location in Pepco's service territory.[^17] The hourly load profile is subtracted from each feeder or substation's load to establish the contribution of BTM solar to reducing local peak demand. We note that basing this analysis on the representative solar output profile for single year is a simplification and may overstate the contribution of standalone solar to distribution upgrade deferral, as solar output is variable across years and may not be attributed to distribution capacity value in certain planning contexts.

**Weatherization.** This measure refers to building envelope upgrades that reduce the building's heating demand, such as air sealing, attic insulation, duct sealing, and window upgrades. The reduction in heating demand is measured as a proportional decrease in demand for heating in all hours. We assume a 10% reduction in heating demand per building.[^18] We use illustrative adoption assumptions of 20%, 10%, and 5% of all buildings in the District for the three grid flexibility scenarios. Weatherization is generally a valuable but more difficult energy efficiency option for customers to adopt, due to up-front costs and the inconvenience of installing the measures, among other factors.

**Cold climate heat pumps.** Whereas standard air source heat pumps often include auxiliary resistive heating for temperatures below 32°F, cold climate air-source heat pumps do not require resistive heating and therefore, are more efficient on the coldest days of the year that drive winter peak demand. As shown in Figure 4 above, we assumed cold climate ASHPs would have a coefficient of performance of 2.34 at 16°F (the coldest modeled hour), representing roughly a 20% improvement in efficiency relative to ASHPs with auxiliary resistive heating. We assumed illustrative cold climate heat pump adoption levels of 50%, 25%, and 12.5% of all heat pumps in the District across the three grid flexibility scenarios.

**EV managed charging.** This measure assumes that EV charging load will be shifted away from system peak load hours and into overnight hours with lower demand. That load shifting could be driven by response to a time-of-use rate or active control by the utility or an aggregator; our analysis is agnostic to the incentive mechanism or means of control. We make the simplifying assumption that the EV managed charging load profiles are static and designed to shift load away from the hours of the system peak. We assume 50% of charging load during the peak hours of 6am–9am and 2pm–7pm would be reduced and shifted to all other hours, based on a

[^17]: [NREL SAM](https://sam.nrel.gov/)
[^18]: Based on the energy savings ranges for the Weatherization Assistance Program reported in Oak Ridge National Lab's National Evaluations Summary Reports.

[PDF p. 29 | printed p. 26]

review of utility managed charging pilots across the US. Figure 8 below illustrates the assumed charging load profiles before and after load shifting.

**FIGURE 8: EV MANAGED CHARGING SHAPES (% OF DAILY LOAD)**

[DIAGRAM DESCRIPTION: FIGURE 8: EV MANAGED CHARGING SHAPES (% OF DAILY LOAD)]

A 2-by-2 grid of line charts, one per vehicle class (LDV top left, MDV top right, HDV bottom left, Bus bottom right). Each panel plots share of daily charging load (y-axis, 0% to 12%) by hour of day (x-axis ticks 0 to 22 in steps of 2) with two lines labelled "Unmanaged" (darker) and "Managed" (lighter). The Unmanaged lines repeat the shapes in Figure 6. No data labels are printed. Extractor readings (approximate, not source text): in LDV, the managed line is higher overnight (about 4% at hour 0, about 2% at hours 3-5) and drops to about 0.7% at hour 6, rises to about 6.3% at hour 9, then falls to about 2% at hour 14 (unmanaged is about 4% there), and then jumps to a peak of about 9.6% at hour 19 (unmanaged peaks near 8.5% at hours 18-19). In MDV, the managed line peaks higher (about 11.4% at hour 8) and drops to about 3% at hour 13 versus about 6% unmanaged, with a later bump of about 5% at hour 19. In HDV the managed and unmanaged lines are close, with managed slightly higher in the overnight hours and lower in the afternoon (about 1% at hours 15-16 versus about 2%). In Bus, managed load is higher in hours 0-5 and 9-12, and lower in hours 13-18 (about 3.7% versus about 7%), with a bump of about 7% at hour 19.

[→ See original PDF page 29 for visual rendering]

**Heating load control.** While heat pump load control is still in the early stages of deployment, with technical barriers to be addressed, it has the potential to be an important grid flexibility option given that it targets the end use that is primarily driving winter peak demand. We assume participants in the heating load control program reduce between 20% and 40% of their heating load during a three-hour demand response event, with up to 15 events being called per year, based typical program event limits observed across various U.S. utility smart thermostat programs.[^19] The curtailed load is entirely offset by two hours of pre-heating before the event and three hours of "snapback" after the event. The events are called to target each feeder or substation's peak demand individually, after accounting for changes in load due to the other demand flexibility measures described above. We assume 25%, 12.5%, and 5% participation scenarios among customers with heat pumps. While heating load control is largely still in the

[^19]: [The State of Demand Flexibility Programs and Rates and Their Role in Managing Peak Demand](https://www.aceee.org/sites/default/files/proceedings/ssb24/assets/attachments/20240722163144580_642941f7-2dfb-48d3-a376-b74d7ca40b9f.pdf)

[PDF p. 30 | printed p. 27]

pilot phase, some utilities have achieved air-conditioning load control participation rates at the levels modeled in our scenarios.

**Batteries.** After accounting for the impacts of the grid flexibility measures described above, we identified any distribution assets that had remaining overloads that could be reasonably resolved with through deployment of distributed batteries. We assumed that a feeder or substation would need to satisfy the following illustrative conditions in order to be a candidate for deferral with distributed storage: (1) overloads of up to 2.5% in the low case, 5% in the mid case, and 10% in the high case, to ensure a feasible level of storage deployment relative to total load at the location; (2) less than four hours of overloading on any given day, to align with the likely duration of deployed batteries; and (3) fewer than 35 overloaded hours in the low/mid cases and 70 hours in the high case, to allow for value stacking in the wholesale market and otherwise limit dispatch events for batteries located behind the customer's meter. Under those conditions, we dispatched storage to mitigate the overloads.

## C. Impacts

Based on the assumptions described above, each grid flexibility option makes a different contribution to relieve grid overloads. Figure 9 below summarizes the total megawatts of overload attributed to each grid flexibility option.[^20]

**FIGURE 9: GRID FLEXIBILITY DEMAND REDUCTIONS THAT ELIMINATE OVERLOADS**

[DIAGRAM DESCRIPTION: FIGURE 9: GRID FLEXIBILITY DEMAND REDUCTIONS THAT ELIMINATE OVERLOADS]

A stacked bar chart with three bars, Low, Mid and High (grid flexibility deployment levels), and a y-axis in MW from 0 to 70. Stack layers (legend, top to bottom): Solar (yellow), Weatherization (dark teal), ccASHP (teal), Heating Load Control (light blue), EV Managed Charging (green) and Storage (orange). No data labels are printed. Extractor readings (approximate, not source text): the Low bar totals about 2 MW (a thin sliver of each layer); the Mid bar totals about 20 MW (storage about 4 MW at the bottom, EV managed charging under 1 MW, heating load control about 3 MW, ccASHP about 4 MW, weatherization about 1 MW, solar about 6 MW); the High bar totals about 60 MW (storage about 8 MW, EV managed charging about 2 MW, heating load control about 11 MW, ccASHP about 13 MW, weatherization about 5 MW, solar about 21 MW).

[→ See original PDF page 30 for visual rendering]

[^20]: We assigned savings value to each grid flexibility option based on the dispatched MWhs on days in which the option was utilized on an overloaded distribution asset. If there were additional savings beyond the rated capacity during that hour, the savings that contributed to the overload were allocated to each grid flexibility technology proportional to the total dispatch during the overloaded hours.
