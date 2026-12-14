---
source_file: nyserda_2022_22-09_managed_charging_evs.pdf
citekey: nyserda_ManagedChargingElectric_2022
zotero_item: "SBNWTBGV"
public_url: https://www.documentcloud.org/documents/28990604-managed-charging-for-electric-vehicles-white-paper/
short_url: https://pub.switch.box/nyserda_ManagedChargingElectric_2022
md5: "13b368caae1430ea0d897c3c90824816"
validated: 2026-12-09
pages_total: 56
extraction_scope: full
citation_scheme: page
context: White paper published by NYSERDA as Report Number 22-09 in April 2022 (Contract 150855), prepared by The Cadmus Group and Michelle Levinson of the World Resources Institute; NYSERDA's preferred citation names NYSERDA as author.
contents: Landscape of active and passive managed charging measures (EV TOU rates, off-peak rebates, direct load control, telematics and networked chargers), communication protocols (OCPP, ISO/IEC 15118, OpenADR), named pilots (BMW ChargeForward, TVA SmartCharge and others), take-up rates and market elasticities for residential and commercial customers, EV-specific TOU on/off-peak price differences, and modeled New York winter and summer peak-day EV load with interventions for 2020-2050.
why_here: 'Landscape questions on EV rates that are not TOU and on design: compares take-up of EV TOU rates with off-peak rebates and direct load control, recommends default enrollment, and charts on/off-peak price differences across EV-specific TOU rates.'
---

# Managed Charging for Electric Vehicles: White Paper

**Source**: nyserda_2022_22-09_managed_charging_evs.pdf
**Pages**: 56 total PDF pages (cover, inside cover and title page unnumbered; front matter ii-vi; Executive Summary ES-1 to ES-2; body 1-33; Appendices A-1, B-1, C-1 to C-5; Endnotes EN-1 to EN-4; back matter)
**Date**: April 2022
**Author(s)**: The Cadmus Group LLC (Waltham, MA) and World Resources Institute (Washington, DC); Michelle Levinson, Manager, eMobility Financial Solutions, World Resources Institute
**Author affiliations**: Prepared for the New York State Energy Research and Development Authority (NYSERDA), Albany, NY (Adam Ruder, Assistant Director; Richard Mai, Project Manager). NYSERDA Report 22-09, NYSERDA Contract 150855.

_Extractor note (not source text): Page and footnote handling. The source's endnotes (numbered 1-93 continuously) are printed on PDF pp. 51-54; they are reproduced there as markdown footnote definitions, and the reference marks are placed in the body where the superscripts appear. Cross-reference errors in the source are corrected inline with a `[source says "..."]` annotation. Percentages in Figures 6-10 and C-1 to C-12 and numbers in Figure 5 are read from the rendered charts; values marked "approximately" are visual estimates._

---

[PDF p. 1]

Managed Charging
for Electric Vehicles
White Paper | Report Number 22-09 | April 2022

[PDF p. 2]

NYSERDA's Promise to New Yorkers:
NYSERDA provides resources, expertise,
and objective information so New Yorkers can
make confident, informed energy decisions.

Our Vision:
New York is a global climate leader building a healthier future with thriving communities; homes and
businesses powered by clean energy; and economic opportunities accessible to all New Yorkers.

Our Mission:
Advance clean energy innovation and investments to combat climate change, improving the health,
resiliency, and prosperity of New Yorkers and delivering benefits equitably to all.

[PDF p. 3]

Managed Charging for Electric Vehicles
White Paper

Prepared for:
New York State Energy Research and Development Authority
Albany, NY

Adam Ruder
Assistant Director

Richard Mai
Project Manager

Prepared by:
The Cadmus Group LLC
Waltham, MA

and

World Resources Institute
Washington, DC

Michelle Levinson
Manager, eMobility Financial Solutions

NYSERDA Report 22-09 NYSERDA Contract 150855 April 2022

[PDF p. 4 | printed p. ii]

## Notice

This report was prepared by the Cadmus Group LLC and World Resources Institute in the course of performing work contracted for and sponsored by the New York State Energy Research and Development Authority (hereafter "NYSERDA"). The opinions expressed in this report do not necessarily reflect those of NYSERDA or the State of New York, and reference to any specific product, service, process, or method does not constitute an implied or expressed recommendation or endorsement of it. Further, NYSERDA, the State of New York, and the contractor make no warranties or representations, expressed or implied, as to the fitness for particular purpose or merchantability of any product, apparatus, or service, or the usefulness, completeness, or accuracy of any processes, methods, or other information contained, described, disclosed, or referred to in this report. NYSERDA, the State of New York, and the contractor make no representation that the use of any product, apparatus, process, method, or other information will not infringe privately owned rights and will assume no liability for any loss, injury, or damage resulting from, or occurring in connection with, the use of information contained, described, disclosed, or referred to in this report.

NYSERDA makes every effort to provide accurate information about copyright owners and related matters in the reports we publish. Contractors are responsible for determining and satisfying copyright or other use restrictions regarding the content of reports that they write, in compliance with NYSERDA's policies and federal law. If you are the copyright owner and believe a NYSERDA report has not properly attributed your work to you or has used it without permission, please email print@nyserda.ny.gov

Information contained in this document, such as web page addresses, are current at the time of publication.

## Preferred Citation

New York State Energy Research and Development Authority (NYSERDA). 2022. "Managed Charging for Electric Vehicles White Paper," NYSERDA Report Number 22-09. Prepared by The Cadmus Group LLC and Michelle Levinson, World Resources Institute.

[PDF p. 5 | printed p. iii]

## Abstract

This white paper analyzes managed charging measures for electric vehicles, the current market penetration of various technologies and solutions, and discusses potential load implications of those managed charging measures.

## Keywords

Electric vehicles, vehicle grid integration, managed charging, charging infrastructure, charging load, load profiles, utilities, grid infrastructure, tariffs, take-up rates

## Table of Contents

- Notice (ii)
- Preferred Citation (ii)
- Abstract (iii)
- Keywords (iii)
- List of Figures (v)
- List of Tables (v)
- Acronyms and Abbreviations (vi)
- Executive Summary (ES-1)
- 1 EV Managed Charging (1)
  - 1.1 EV Managed Charging Measures and Market Penetration (1)
    - 1.1.1 EV Charging Management Communication Standards and Interoperability Standards (1)
    - 1.1.2 Vehicle Grid Integration Methods (5)
    - 1.1.3 Managed Charging Measure Categories (8)
      - 1.1.3.1 Behavioral EV Managed Charging Measures (8)
      - 1.1.3.2 Direct Load Control EV Managed Charging Measures (9)
    - 1.1.4 Deployment of EV Managed Charging Measures (11)
      - 1.1.4.1 Residential Managed Charging Measures (11)
      - 1.1.4.2 Public and Workplace Managed Charging Measures (13)
      - 1.1.4.3 Commercial Fleet and Heavy-Duty Managed Charging Measures (14)
    - 1.1.5 Future Opportunities (15)
  - 1.2 EV Managed Charging Load Implications (16)

[PDF p. 6 | printed p. iv]

- 1.2.1 Take-Up Rates of Managed Charging Measures (17)
  - 1.2.1.1 Residential Customers (17)
  - 1.2.1.2 Commercial Customers (20)
- 1.2.2 Market Elasticities of EV Managed Charging Measures (21)
  - 1.2.2.1 Residential Customers (21)
  - 1.2.2.2 Commercial Customers (23)
- 1.2.3 Estimated Opportunity for Managed Charging Measures in New York State (25)
  - 1.2.3.1 Assumed Take-Up and Effects of Charge Management Measures on Residential EV load (25)
  - 1.2.3.2 Assumed Take-Up and Effects of Charge Management Measures on Commercial EV Load (27)
  - 1.2.3.3 EV Charging Load Shapes with Interventions (28)
- 1.3 Discussion and Conclusions (31)
  - 1.3.1 EV Managed Charging Measures and Market Penetration (31)
  - 1.3.2 EV Managed Charging Load Implications (32)
  - 1.3.3 Opportunities for Future Work (33)
- Appendix A. Additional Data: Managed Charging Measures (A-1)
- Appendix B. EV Growing Pains Load Curves (B-1)
- Appendix C. EV Charging Load Shapes (C-1)
- Endnotes (EN-1)

[PDF p. 7 | printed p. v]

## List of Figures

- Figure 1. EV Communications Ecosystem (2)
- Figure 2. Electric Power Research Institute's Open Vehicle-Grid Integration Platform Architecture (4)
- Figure 3. BMW I ChargeForward System Architecture (7)
- Figure 4. Fleetcarma's C2 OBD II Device (8)
- Figure 5. Tennessee Valley Authority SmartCharge Pilot Program Home Charger Population Types (11)
- Figure 6. Difference in On- and Off-Peak Price per Kilowatt-Hours within EV-Specific TOU Rates (22)
- Figure 7. Effect of Managed Charging on 2020 Winter Peak Day Profiles (29)
- Figure 8. Effect of Managed Charging on 2030 Winter Peak Day Profiles (29)
- Figure 9. Effect of Managed Charging on 2040 Winter Peak Day Profiles (30)
- Figure 10. Effect of Managed Charging on 2050 Winter Peak Day Profiles (30)
- Figure 11. Seasonal Hourly Demand Patterns: 2019 (NYISO) (32)

## List of Tables

- Table 1. Examples of Communication Protocol Standards to Enable Vehicle Grid Integration (3)
- Table 2. EV Charging Plug Hardware Standards (4)
- Table 3. Examples of EV Supply Equipment Manufacturers with Networked Chargers (5)
- Table 4. Behavioral and Direct Load Control Measures for Enabling and Incentivizing Responsible EV Charging (10)
- Table 5. Examples of Residential Managed Charging Utility Rates and Plans (13)
- Table 6. Take-up of Opt-in Residential Time-of-Use Rates in New York State (17)
- Table 7. Summary of Take-Up Rates of Managed Charging Measures (20)
- Table 8. Effect Sizes of Behavioral Charge Management Measures (21)
- Table 9. Residential Managed Charging Modeling Assumptions: Take-Up Rates (26)
- Table 10. Residential Managed Charging Modeling Assumptions: Measure Effects (26)
- Table 11. MHDV Managed Charging Modeling Assumptions: Take-Up Rates (27)

[PDF p. 8 | printed p. vi]

## Acronyms and Abbreviations

| Acronym | Meaning                              |
| ------- | ------------------------------------ |
| DCFC    | direct current fast charging         |
| DER     | distributed energy resources         |
| DLC     | direct load control                  |
| EV      | electric vehicle                     |
| EVSE    | electric vehicle supply equipment    |
| MHDV    | medium-and-heavy duty vehicle        |
| NYISO   | New York Independent System Operator |
| OCPI    | Open Chargepoint Interface           |
| OCPP    | Open Chargepoint Protocol            |
| OEM     | original equipment manufacturer      |
| OpenADR | Open Automated Demand Response       |
| PEV     | plug-in electric vehicle             |
| TE      | transportation electrification       |
| TOU     | time-of-use                          |
| V2G     | vehicle-to-grid                      |
| VGI     | vehicle grid interaction             |

[PDF p. 9 | printed p. ES-1]

## Executive Summary

This white paper summarizes the Cadmus Group LLC and World Resources Institute's investigation of (1) electric vehicle (EV) charge management technologies, (2) vehicle grid integration (VGI) measures, (3) their EV current market penetration in the United States and worldwide, and (4) expected load shifting due to the implementation of VGI programs and policies.

The EV managed charging section provides a high-level landscape of EV managed charging measures that can be implemented for VGI, recommended communication protocols for hardware and software interoperability to enable efficient, cost-effective integration, currently available and future-looking technologies, and a summary of current market penetration. The load implication section investigates the effects of active and passive managed charging measures to illustrate the potential impact of their application to vehicle-related electric load in New York State. First, evidence of take-up rates for different program types was summarized. Next, there was a review of the load-shifting effects of active and passive measures—as documented in the literature and as theorized based on duty cycles and economic principles. The team utilized this foundation to define expected effectiveness of given measures under various conditions, providing predictions based on target year, assumed program take-up, and charger type (e.g., residential Level 1). These estimated program impacts are then scaled to size of the EV market under a decarbonization scenario aligned with the goals stated in New York State's Climate Leadership and Community Protection Act. These are presented in comparison to the baseline unmanaged scenario to illustrate the potential impact of managed charging measures.

As technologies and policies continue to develop over the next 30 years, it is likely that additional tools for managing EV load will become available that will further enable the flattening of EV electricity demand. Examples include real-time rates or dynamic pricing, low-cost energy storage, and direct load control through grid-integrated technologies.

This report provides insight into the set of measures proposed and in use to promote smart management of EV charging load. Among key findings, policies and programs should emphasize the need for communication protocol standards across EV and EVSE hardware and software for successful VGI. The market is starting to coalesce around OCPP in combination with either ISO/IEC 15118 or Open ADR. In the U.S., there is a need for widespread standardization to simplify VGI for utilities and encourage EV adoption.

[PDF p. 10 | printed p. ES-2]

Existing pilot programs have demonstrated the feasibility of VGI programs through successful implementation of EV driver incentives, networked chargers, and plug-in devices. Program administrators and analysts should consider factors such as the accuracy of EVSE integral meters versus revenue-grade meters, as EVSE accuracy can vary by service provider. However, higher cost solutions may have an impact on consumer up-take. As technology improves and new business models emerge, more research may be needed to further explore any tradeoffs that may exist between different solutions.

This study models the effects of managed charging measures to illustrate the potential impact of their application to vehicle-related electric load in New York State. The research indicates that program design decisions are central to enabling flexible load and maximizing the effect of these measures. Key components are:

- Applying the default principle to nudge EV owners towards charging behaviors preferred by the electricity grid.
- Embracing alternative sub-metering techniques to avoid installation of a secondary meter.

This analysis suggests that if New York State were to implement proven managed charging measures, the electricity grid could avoid substantial demand that would otherwise coincide with the system peak. Even today, when EV penetrations are quite low, the magnitude of this potential flexible load is estimated to be at least 10 megawatts (MW) during the summer system peak of 5:00 p.m. to 6:00 p.m.

As the number of EVs increases in the State, the available flexible load is also expected to increase. The team estimates that TE load in an unmanaged charging case is 38 MW in 2020 and increases to 26.9 GW by 2050, with the peak TE load occurring between 7:00-–8:00 p.m. for all years. This load includes all on-road electric vehicles but does not include other electrified equipment, such as aircraft, lawn equipment, forklifts, marine vessels, etc. With managed charging of TE load, the grid has an estimated 14 GW of avoided peak by 2050, equivalent to roughly 23% of New York State's expected peak demand.

[PDF p. 11 | printed p. 1]

# 1 EV Managed Charging

This white paper summarizes the Cadmus Group LLC and World Resources Institute's investigation of (1) electric vehicle (EV) charge management technologies, (2) vehicle grid integration (VGI) measures, (3) EV current market penetration in the United States as well as worldwide, and (4) expected load shifting due to the implementation of VGI programs and policies.

## 1.1 EV Managed Charging Measures and Market Penetration

This section provides a high-level landscape of EV managed charging measures that can be implemented for VGI, recommended communication protocols for hardware and software interoperability to enable efficient, cost-effective integration, currently available and future-looking technologies, and a summary of current market penetration.

### 1.1.1 EV Charging Management Communication Standards and Interoperability Standards

There are many complex layers of communication protocols between the electric utility and an electric vehicle, as shown in Figure 1. Interoperability standards between different hardware manufacturers and software providers are key factors in product selection and ease of use, owing to the large array of options that customers have for EVs, charging infrastructure, charge management software, and renewable energy system interconnection. Open standards are vital to facilitating interoperability, allowing for different products from different original equipment manufacturers (OEMs) to work in the same network and to reduce the customer's risk for stranded assets.

A California Vehicle Grid Integration Working Group subcommittee developed recommended messaging protocol standards for managed charging in late 2017 as shown in Table 1. Until that point, most charging equipment manufacturers were using proprietary, non-standardized protocols, which caused confusion for EV drivers and created inconsistency for electricity grid operators.

- The charge management system to EV supply equipment (EVSE) OpenADR and IEEE 2030.5 standards are listed in the NIST/SGIP catalog of standards. Open automated demand response (OpenADR) is an open-source protocol for system operators to reliably communicate demand response and distributed energy resource (DER) events over the internet or any IP-based communications network. IEEE 2030.5 uses IoT plug-and-play concepts for a range of smart applications beyond EVs such as thermostats, meters, inverters, and appliances.

[PDF p. 12 | printed p. 2]

The Open Charge Point Protocol (OCPP) is the most widely utilized open-source protocol for communication between charging points and the EV charging network administrator's energy management system. OCPP version 1.6 includes smart charging support for load balancing. OCPP isn't a formalized standard in the International Electrotechnical Commission (IEC) yet, but it has been widely adopted and is under review to become formalized.

- Most EVs on the market today can be managed directly through built-in telematics and have capabilities such as Global Positioning System (GPS) location software, operator alters, and charging window programming. Telematics have the potential to be managed and automated by a utility to send signals directly to the EV if they are not proprietary to the vehicle OEM.

**Figure 1. EV Communications Ecosystem**

[DIAGRAM DESCRIPTION: Figure 1. EV Communications Ecosystem]

A network diagram of communication links between a utility and electric vehicles. At the top are two boxes, "UTILITY DATA CENTER" and "NSP DATA CENTER" (NSP = network service provider), joined by a double-headed arrow labelled link 1. A "SMART METER COMMUNICATIONS NETWORK" cloud at upper left connects to the Utility Data Center. Two cloud nodes, "BROADBAND" and "CELLULAR," sit beneath the data centers and are linked to them with links labelled 2 and 4. Two residential-and-multifamily scenes at the bottom show, on the left, a house with a smart meter, a smart phone, a home router/Wi-Fi radio, an EVSE and an EV; on the right a multi-unit building with its own smart meter, EVSE and EV. The home router connects to the EVSE with a link labelled 2; the EVSE connects to the EV with a link labelled 3; smart phones and routers connect to broadband through links labelled 4. Smart meters connect up to the smart meter communications network. The legend numbers the link types: (1) OPENADR AND OCF; (2) OCPP AND OPENADR; (3) SAE J1772 (PLUG), ISO/IEC 15118 (EV TO EVSE); (4) INTERNET PROTOCOL. Source line: Siemens, EV Technical Workshop, NY Public Service Commission, July 2018.

[→ See original PDF page 12 for visual rendering]

[PDF p. 13 | printed p. 3]

**Table 1. Examples of Communication Protocol Standards to Enable Vehicle Grid Integration**

See endnotes for more information [^1][^2]

| Domain of Communication          | Currently Available Communication Protocol Standards      | Maturity | Market Adoption                                                                                                        |
| -------------------------------- | --------------------------------------------------------- | -------- | ---------------------------------------------------------------------------------------------------------------------- |
| Charge Management System to EVSE | OpenADR 2.0b                                              | High     | Medium/High                                                                                                            |
| Charge Management System to EVSE | IEEE 2030.5                                               | High     | Low (limited use with EVs outside R&D)                                                                                 |
| Charge Management System to EVSE | OCPP 1.6                                                  | High     | High (implemented by many vendors in EU and U.S.)                                                                      |
| Charge Management System to EVSE | IEC 63110                                                 | Low      | Low (at early stage of development)                                                                                    |
| EVSE to EV                       | ISO/IEC 15118 v1                                          | Medium   | Low (limited use with EVs outside R&D)                                                                                 |
| EVSE to EV                       | IEEE 2030.5                                               | High     | Low (limited use with EVs outside R&D)                                                                                 |
| Vehicle OEM to EV                | Telematics[^3] using proprietary protocols or IEEE 2030.5 | Low      | Low (proprietary protocols lead to disjointed charging control strategies, underutilizing charging demand flexibility) |
| Electric Grid to EV              | EPRI's Open Vehicle-Grid Integration Platform (OVGIP)     | Low      | Low (OVGIP is in phase 3 of development)                                                                               |

The Electric Power Research Institute's (EPRI) Open Vehicle-Grid Integration Platform (OVGIP)[^4] is a software application that aims to connect various nodes to enable utilities to manage charging activity for a variety of grid needs. Using the OVGIP, a utility can communicate with the EV OEM's data center, which then uses the EV telematics to control charging. EPRI's OVGIP approach allows the use of default EV and charging station communication technologies with utility standard interface protocols. The OVGIP architecture is shown in Figure 2. The OVGIP is currently being piloted in Xcel Energy's "Charging Perks" smart charging program in Colorado.

[PDF p. 14 | printed p. 4]

**Figure 2. Electric Power Research Institute's Open Vehicle-Grid Integration Platform Architecture**

See endnotes for more information[^5]

Source: EPRI

[DIAGRAM DESCRIPTION: Figure 2. Electric Power Research Institute's Open Vehicle-Grid Integration Platform Architecture]

A block diagram of a rounded-rectangle "OPEN VGI PLATFORM." Left, four circular icons connect to the platform: UTILITY DRAS, HOME EMS, CHARGING NETWORK PROVIDER, BUILDING EMS. Right, five car images (different EV models) connect to the platform through a radiating hub. Inside the platform, a blue column labelled "UTILITY/INFRASTRUCTURE INTERFACE" contains: "IEEE 2030.5/ IEC/ISO 15118/ IEEE 2030.1.1/ OpenADR 2.0b"; "Data Analytics: Energy Use, Behavior, Customer Preferences"; "EVSE Network Interface"; "Open API". An orange column "GRID SERVICES" lists: Aggregation; Demand Response; Renewable Balancing; Measurement and Verification; Demand Charge Mitigation; Dynamic Pricing. A yellow sub-block "PHASE 3 EXTENSIONS" lists: Frequency Regulation; Energy/ISO Market Interface. A bar across the bottom reads "SYSTEMS COORDINATION," and the base of the platform reads "PRIVACY & SECURITY."

[→ See original PDF page 14 for visual rendering]

Charging hardware and plug equipment standards are also a key part of effective VGI. Hardware compatibility is important because it will allow for greater flexibility around which EVs can plug in to different chargers, increasing VGI opportunities and decreasing range anxiety and refueling concerns for EV drivers. Table 2 summarizes the current EV plug and charging hardware standards. Most EV OEMs are moving toward the J1772 plug standard.

**Table 2. EV Charging Plug Hardware Standards**

| Charger Type | Market Sector                  | Electrical Requirements      | EV Plug Compatibility                |
| ------------ | ------------------------------ | ---------------------------- | ------------------------------------ |
| Level 1      | Residential                    | 110 V/240 V; 12 to 16 A      | J1772                                |
| Level 2      | Residential, public, workplace | 240 V; 16 to 40 A            | J1772                                |
| Level 3      | Public, workplace, heavy-duty  | 480 V; 100+ A (50 to 350 kW) | CHAdeMO; CCS (J1772 improved); Tesla |

[PDF p. 15 | printed p. 5]

### 1.1.2 Vehicle Grid Integration Methods

There are multiple methods by which an EV can be connected to grid communication networks. With the appropriate communication protocols in place, VGI can be achieved through direct communication with the EVSE, communication with the EV's OEM-operated telematics, or communication through a third-party smart device.

**EV Supply Equipment Control:** Currently, the most common approach is through a networked EVSE. Once an EV is plugged into a networked charger, it has the potential to be controlled by the grid like other battery energy storage systems with features such as frequency and voltage regulation, load shifting and peak reduction, and automated optimization based on use. Examples of EVSE manufacturers with networked chargers are shown in Table 3.

**Table 3. Examples of EV Supply Equipment Manufacturers with Networked Chargers**

| Charger OEM | Networking                                  | Link                                                                                                                                                                                                                                                                                           |
| ----------- | ------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| ChargePoint | Offers networked and non-networked chargers | Networked AC home charging: https://www.chargepoint.com/drivers/home/ ; DC: https://www.chargepoint.com/files/datasheets/ds-cpe250.pdf                                                                                                                                                         |
| Enel X      | Offers networked home chargers only         | https://evcharging.enelx.com/store/residential                                                                                                                                                                                                                                                 |
| Siemens     | Offers networked and non-networked chargers | https://new.siemens.com/us/en/products/energy/topics/transportation-electrification/versicharge-solutions/versicharge-residential-ev-charging.html ; https://new.siemens.com/us/en/products/energy/topics/transportation-electrification/versicharge-solutions/versicharge-sg-residential.html |

In addition to a networked charger, implementing many of the managed charging measures such as EV-specific time-of-use (TOU) rates has historically relied on collecting data from dedicated utility-owned, revenue-grade meters, which are expensive and limit program enrollment. New York State Energy Research and Development Authority (NYSERDA) has expressed interest in investigating the use of non-revenue-grade meters for EV programs to reduce costs and simplify VGI implementation in New York State. Below are examples of how other utilities and energy agencies have implemented VGI with networked chargers, but without revenue-grade meters.

[PDF p. 16 | printed p. 6]

- Baltimore Gas & Electric's (BGE) EVsmart TOU program will collect charging data from their customers' residential networked Level 2 EVSE via EnergyHub's Mercury distributed energy resource management system (DERMS) to bill customers. To implement the EVsmart program, BGE installed, operates, and maintains a public network of EV chargers throughout their service territory. BGE obtained a regulatory waiver from the Public Service Commission to allow them to use the internal metrology of residential Level 2 EVSE as revenue-grade metering. This allowed them to implement an EV-only TOU rate without needing to install secondary meters. BGE noted that the waiver was vital as installing a second meter would have been cost prohibitive.[^6]
- The 2014 EV Innovators Pilot load impact evaluation performed by the Sacramento Municipal Utility District (SMUD) implemented direct EV load control using networked EVSE with Zigbee (IEEE 802.15.4-based specification for high-level communication protocols used to create personal area networks) radios which could receive load-control signals to reduce the maximum charging demand to 1.4 kilowatts (kW) during peak periods.[^7] Tesla owners were unable to participate in this control option due to issues with demand limiting.

While workarounds do exist, there is concern over the current accuracy and reliability of non-revenue grade meters. Phases 1 and 2 of the California Public Utilities Commission (CPUC)'s California Statewide Plug-In Electric Vehicle (PEV) Submetering Pilot compared the accuracy of various residential submeter options. Most of the Phase 1 participants used eMW's WattBox™ (stand-alone and Wi-Fi enabled to transmit recorded usage data from the submeter to the utility), while Phase 2 allowed the use of both stand-alone submeters and submeters integrated with Level 2 EVSE. The study compared usage data from a sample of submeters to measurements from data loggers, which were installed on electrical panels directly upstream of the submeters. The evaluation showed that only 5% of the submeters met required standards for accuracy on a 15-minute interval level. On a daily level, less than 10% of the submeters passed within a ±2% threshold.[^8] One of the study's key findings is that using third-party submetering technology to generate utility bills is not yet viable for full-scale deployment. However, the EVSE market appears to be trending toward improving the accuracy of integral meters to avoid the need for secondary, revenue-grade meters.

> Siemens offers a residential EVSE with an integrated revenue-grade meter (±0.5% standard accuracy) with the VersiCharge SG charging station.

[PDF p. 17 | printed p. 7]

**Telematics Control:** A less common method of managed charging is through an EV's internal telematics system, such as OnStar or Geotab. Telematics software defaults are usually set by the vehicle OEM and can be proprietary. However, more EV OEMs are adopting the communication standards described above and there have been VGI pilot projects that have utilized this method. BMW's i ChargeForward pilot operated in collaboration with PG&E in 2014 and utilized the EV OEM's proprietary aggregation software to delay charging via embedded vehicle telematics to reduce load on the electric grid during peak demand events.[^9]

**Figure 3. BMW I ChargeForward System Architecture**

PG&E initiates a Demand Response (DR) event to BMW (via Olivine) by sending a signal via a standard communication protocol (OpenADR 2.0b) similar to how PG&E communicates with other DR providers. Once the event has been triggered, BMW's aggregation software determines how much of the 100-kW load drop will be met by managed charging and how much by stationary storage resources made of used EV batteries, or a combination of both. [^10]

[DIAGRAM DESCRIPTION: Figure 3. BMW I ChargeForward System Architecture]

A schematic with a PG&E transmission-tower icon at left and a BMW server-stack icon at right. A dashed arrow numbered 1 runs from PG&E to BMW (the DR event signal). A dashed arrow numbered 2 runs from BMW to a "Managed Charging" block (three cars with plugs, a battery-level graphic, and an orange bar) in the lower middle. A dashed arrow numbered 3 runs from the managed-charging block, through a gauge/meter icon, back to PG&E (the load drop delivered).

[→ See original PDF page 17 for visual rendering]

**In-Vehicle Smart Device:** Building in popularity are third-party in-vehicle smart device networking tools, such as Fleetcarma's C2 OBD II device. This device is a data-tracking card inserted into the EV's OBD II port, shown in Figure 3 [source says "Figure 3"; the device is shown in Figure 4]. The C2 card can collect and organize EV charging, driving, and location information, although location information is only gathered when the car is charging in order to maintain customer privacy.[^11] The C2 allows charging to be tracked and managed outside of the home to include non-networked public or workplace charging stations.

[PDF p. 18 | printed p. 8]

**Figure 4. Fleetcarma's C2 OBD II Device**

[DIAGRAM DESCRIPTION: Figure 4. Fleetcarma's C2 OBD II Device]

A photograph of a small black rectangular OBD II telematics dongle with a plug connector at the bottom. The front face carries the "fleetcarma" logo, a QR code, the number 5160-0297, "Product Code: C2N 260L," and FCC, CE and RoHS compliance marks.

[→ See original PDF page 18 for visual rendering]

### 1.1.3 Managed Charging Measure Categories

When the requisite communication protocols, hardware, and software tools are implemented, there are several managed charging measures that can be used to achieve a variety of utility grid goals, such as reducing loads during peak periods and smoothing demand spikes during off-peak periods. These measures are grouped into behavioral and direct load control (DLC) managed charging categories, as defined below. As of October 2021, of the 40 managed charging programs currently offered by utilities in the country, 25 are DLC programs while 15 take a behavioral approach.[^12]

#### 1.1.3.1 Behavioral EV Managed Charging Measures

Behavioral EV charge management measures are less direct and can be less intrusive on customer experience. Such measures are currently being piloted in many residential programs throughout the country, including tariff structures, alternative Time-of-Use (TOU) rate structures, and incentives and/or reminders to encourage scheduled EV charging or charging during off-peak hours.

[PDF p. 19 | printed p. 9]

#### 1.1.3.2 Direct Load Control EV Managed Charging Measures

DLC EV managed charging measures are implemented by a utility or a third-party aggregator and usually require an opt-in by the EV driver. DLC measures can include automatic charge scheduling during off-peak periods, dynamic load control, and customer notifications of reduced charging power levels due to an upcoming peak demand period. According to a January 2020 ScienceDirect—Energy Policy article:

> With smart [DLC] charging, Plug-In Electric Vehicles (PEVs) usually participate in a demand response program whereby an aggregator (utility or third-party) remotely controls active charging to be on or off through the charger or vehicle software.[^13]

Grid-responsive DLC measures can be implemented by an operator or their staff through a dashboard interface or API, or through an automation controller programmed by utility staff. A third-party in some cases can implement DLC measures, typically through an automated system built by the third-party. In most cases, an EV driver still needs to enroll in a DLC managed charging measure.

While the automated aspects of DLC measures are appealing to utilities, like other networked systems there is a potential cyber security risk to the EV driver that will need to be considered and addressed as new communication protocols and managed charging programs are implemented.

Table 4 summarizes potential behavioral and DLC EV managed charging measures that could be used to meet various utility goals and includes examples of measure implementation.

[PDF p. 20 | printed p. 10]

**Table 4. Behavioral and Direct Load Control Measures for Enabling and Incentivizing Responsible EV Charging**

See endnotes for more information[^14]

| Utility Goal                              | Utility Benefit                                                                                                                     | Charge Management Measure                                                                                         | Type* | Example                                                                                                                 |
| ----------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------- | ----- | ----------------------------------------------------------------------------------------------------------------------- |
| Avoid Charging at Peak                    | Reduces peak load on grid—generation at peak load has the highest cost per kWh.                                                     | Time-based energy rates                                                                                           | B     | Con Edison's SmartCharge Rewards Program[^15]                                                                           |
| Avoid Charging at Peak                    | Reduces peak load on grid—generation at peak load has the highest cost per kWh.                                                     | Time-based demand rates                                                                                           | B     |                                                                                                                         |
| Avoid Charging at Peak                    | Reduces peak load on grid—generation at peak load has the highest cost per kWh.                                                     | Charge scheduling                                                                                                 | DLC   | Eversource's ConnectedSolutions[^16]                                                                                    |
| Avoid Synchronized (Multiple EV) Charging | Reduces peak load on grid—generation at peak load has the highest cost per kWh.                                                     | Staggered peak rates                                                                                              | B     |                                                                                                                         |
| Avoid Synchronized (Multiple EV) Charging | Reduces peak load on grid—generation at peak load has the highest cost per kWh.                                                     | Customer notification of rate increase.                                                                           | B     |                                                                                                                         |
| Avoid Synchronized (Multiple EV) Charging | Reduces peak load on grid—generation at peak load has the highest cost per kWh.                                                     | Charge scheduling                                                                                                 | DLC   |                                                                                                                         |
| Encourage Lower-Power Charging            | Reduces demand spikes, which can place strain on grid infrastructure.                                                               | Time-based demand rates with customer chosen kW threshold.                                                        | B     |                                                                                                                         |
| Encourage Lower-Power Charging            | Reduces demand spikes, which can place strain on grid infrastructure.                                                               | ...with utility chosen thresholds.                                                                                | B     | PG&E & SCE's Business EV Rates[^17][^18]                                                                                |
| Encourage Lower-Power Charging            | Reduces demand spikes, which can place strain on grid infrastructure.                                                               | ...with choice of charging level                                                                                  | B     |                                                                                                                         |
| Avoid High-power Charging                 | Reduces demand spikes, which can place strain on grid infrastructure.                                                               | Demand limiting                                                                                                   | DLC   | Eversource's ConnectedSolutions[^19]                                                                                    |
| Avoid High-power Charging                 | Reduces demand spikes, which can place strain on grid infrastructure.                                                               | Monthly demand rates                                                                                              | B     |                                                                                                                         |
| Avoid High-power Charging                 | Reduces demand spikes, which can place strain on grid infrastructure.                                                               | Real-time demand notification                                                                                     | B     |                                                                                                                         |
| Avoid Critical Peaks                      | Reduces peak load on grid—generation at peak load has the highest cost per kWh.                                                     | Customer notification of reduced power levels due to upcoming peak period.                                        | DLC   | PG&E EV Charge Network Load Management Plan[^20]; PG&E + BMW iChargeForward pilot[^21]                                  |
| Avoid Critical Peaks                      | Reduces peak load on grid—generation at peak load has the highest cost per kWh.                                                     | Dynamic energy rates                                                                                              | B     |                                                                                                                         |
| Avoid Critical Peaks                      | Reduces peak load on grid—generation at peak load has the highest cost per kWh.                                                     | Dynamic demand charges                                                                                            | B     |                                                                                                                         |
| Avoid Critical Peaks                      | Reduces peak load on grid—generation at peak load has the highest cost per kWh.                                                     | Dynamic load control                                                                                              | DLC   | Green Mountain Power Unlimited EV charging Rate[^22]; Eversource's ConnectedSolutions[^23]; SMUD EV Innovators TG3[^24] |
| Avoid Critical Peaks                      | Reduces peak load on grid—generation at peak load has the highest cost per kWh.                                                     | Communicating charger with end-of use-charging, choice of charging level, high price avoidance, managed charging. | B     |                                                                                                                         |
| Increase Consumption of Renewables        | Reduces curtailment of renewable generation by deploying flexible demand to coincide with instances of high renewables penetration. | Time-based energy rates                                                                                           | B     | PG&E & SCE's Business EV Rates[^25][^26]                                                                                |
| Increase Consumption of Renewables        | Reduces curtailment of renewable generation by deploying flexible demand to coincide with instances of high renewables penetration. | Dynamic load control                                                                                              | DLC   |                                                                                                                         |

\* Behavioral (B) or Direct Load Control (DLC) measure type.

[PDF p. 21 | printed p. 11]

> Networked charging and user incentives are key factors for unlocking the flexibility of EVs, which will be required for their successful grid integration in the future.[^27]

### 1.1.4 Deployment of EV Managed Charging Measures

This section describes various EV charge management measures that are currently in use across the country in residential, public and workplace, and commercial and heavy-duty fleet market segments.

#### 1.1.4.1 Residential Managed Charging Measures

Residential charging patterns are driven by cost and vehicle operating behaviors. For residential managed charging programs, ease of use, data security, and compatibility with multiple types of EVs and EVSEs are important for success. Additionally, proposed managed charging programs will likely need to provide incentives to convince residential customers at least initially to sign up, because those customers may be skeptical about a utility remotely utilizing the battery in their EVs.

The Tennessee Valley Authority (TVA) is currently conducting a study of EV managed charging and behavioral measure impacts in a pilot program called SmartCharge Nashville.[^28] The study found that of the program participants, only 10% of residential customers have networked Level 2 chargers, as shown in Figure 4 [source says "Figure 4"; the chart is Figure 5]. Managed charging for most of the participants in the study was performed using Fleetcarma's C2 OBD II port cards, described above. Cadmus expects that the nationwide home charger type distribution is reflective of these findings; therefore, utilities should not depend on using existing networked chargers to implement widespread residential VGI programs.

**Figure 5. Tennessee Valley Authority SmartCharge Pilot Program Home Charger Population Types**

[DIAGRAM DESCRIPTION: Figure 5. Tennessee Valley Authority SmartCharge Pilot Program Home Charger Population Types]

A pie chart of home charger types among SmartCharge Nashville participants, with four slices labelled with percentages: Non-Networked Level 2 Charger (Tesla) 45% (orange, largest, bottom); Non-Networked Level 1 Charger 25% (blue, upper right); Non Networked Level 2 Charger (other OEM) 20% (gray, left); Networked Level 2 Charger 10% (yellow, top left). The four slices sum to 100%.

[→ See original PDF page 21 for visual rendering]

[PDF p. 22 | printed p. 12]

The SmartCharge Nashville program was broken into three phases to develop a baseline and test various load management and incentive strategies.

- Phase 1—EV Charging Data Collection: EV drivers receive financial incentives to share their EV charging data with their utility.
- Phase 2—Customer-Controlled Charging: EV drivers receive financial incentives to program their vehicles to charge at desirable time periods.
- Phase 3—Utility-Controlled Charging: EV drivers receive financial incentives to allow the utility to control EV charging load at their homes (applicable to networked L2s).

The program is still in Phase 2 and results have not been released but the financial incentives have proven effective so far and the program has over 200 participants.

More utilities have created specific residential EV rates to make home charging more manageable:

- PG&E has two residential EV charging rates, one for consumers who want to meter their EV charging separately from their household energy use (EV-B), and one for households that have everything measured on one meter (EV2-A).[^29] Both rates are TOU and incentivize charging during super off-peak hours when energy is cheaper. The rates are non-tiered and therefore do not change based on expected demand. An important note is that consumers on this rate have a limited allowance and high-energy use consumers are not eligible.
- Con Edison also has a residential rate for electric vehicle chargers that operate on a dedicated meter.[^30] This rate has both a TOU component and a seasonal component. For residents charging without a dedicated meter, they have a price guarantee program. If consumers switch their entire residence to a TOU rate, after 12 months Con Edison will compare what they paid under TOU rates with their standard residential rate. If consumers paid more under TOU, Con Edison credits the difference to their account.
- Green Mountain Power (GMP) in Vermont created the EV Unlimited pilot program to incentivize residential EV adoption and encourage VGI. Participants received a free Level 2 charger (ChargePoint or Flo chargers with meter-grade data) and could charge their EVs as often as needed for a flat monthly rate. In exchange, GMP dynamically accessed their EV charging data and limited charging during peak demand events. Customers could opt-out of events but then had to pay an additional $0.60 per kilowatt-hours (kWh) consumed during the event. Between October 2018 and mid-January 2019, the average opt-out rate was only 1.1%.[^31] The success of this approach was codified in the EV rates approved by regulators in September 2020.[^32]

In the CPUC California Statewide PEV Submetering Pilot discussed above, the Phase 2 report found that of the residential customers enrolled and surveyed, the top two decision factors for enrollment were the ability to pay a lower rate for EV charging (97%) and the availability of an incentive for an EV submeter (94%).[^33] Table 5 summarizes additional examples of residential EV charging utility rates.

[PDF p. 23 | printed p. 13]

**Table 5. Examples of Residential Managed Charging Utility Rates and Plans**

See endnotes for more information[^34]

| Utility                            | Rate Description                                                   |
| ---------------------------------- | ------------------------------------------------------------------ |
| Pacific Gas and Electric (PG&E)    | Rate: TOU; DR: Flexible grid resource for CAISO—storage + EV       |
| San Diego Gas and Electric (SDG&E) | Rate: TOU rates with multiple price ratios                         |
| Xcel (Colorado)                    | Rate: TOU (not EV-specific); DR: avoid system peak load            |
| Pepco (Maryland)                   | Rate: TOU rate; DR: curtail demand by 80%                          |
| Toronto Hydro (Toronto, CA)        | DR: automated participation with option for manual opt-out         |
| Eversource (Massachusetts)         | Managed charging, through speed of charging. Shaping load profile. |

#### 1.1.4.2 Public and Workplace Managed Charging Measures

Charging network companies and charging site hosts have no direct control over the utilization patterns of their equipment. Nevertheless, through price signals, operators of these systems can incentivize alignment of charger utilization with the needs of the electricity grid.

As with residential applications, ease of use, reliability, data security, and compatibility with multiple types of vehicles are important for public and workplace charging and charge management. However, charging speed is more important in public than residential charging. Additionally, the scope of payment options for chargers is important for wider access, such as multiple credit card and smart phone payment options.

A few utilities across the U.S. have developed progressive commercial EV electric rates that make managing the energy costs of operating EVSE more manageable for commercial building managers and public entities. These utilities have tended to shift the bulk of the costs from demand (kW) to energy consumption (kWh) charges and have TOU pricing signals that incentivize charging during off-peak hours.

Southern California Edison, for example, has three non-residential EV rate options.[^35] All three options leverage TOU pricing and are based on different levels of demand. Option 1 is available to customers with charging demands of 20 kW or less; Option 2 is for customers with 20 kW to 500 kW of charging demand; and Option 3 is for customers with more than 500 kW of demand. All three rates are currently

[PDF p. 24 | printed p. 14]

in an introductory period (March 1, 2019 to March 1, 2024) and do not levy additional demand charges. Demand charges are expected to be added in after the five-year introductory period unless otherwise authorized by the Commission.

As large commercial buildings and campuses require building management systems to visualize and control energy use across multiple complex interior lighting and HVAC systems, they also need a centralized control system for their on-site charging stations. ChargePoint's Enterprise Charging Optimization (ECO) Site is one of the first EV charging optimization platforms for large businesses. ECO is designed to help organizations implement EV charging strategies that best fit their business and local grid requirements.[^36]

#### 1.1.4.3 Commercial Fleet and Heavy-Duty Managed Charging Measures

Fleet operators in the commercial and industrial sectors will prioritize charge management characteristics that allow them to minimize energy costs while accommodating vehicle use duty cycles. A managed charging program targeted at commercial and industrial customers will require a significantly different feature set than a residential program, with features for:

- System integration with fleet schedules that considers daily, weekly, and seasonal variations.
- Increasing resilience of fleet operations.
- Integration with on-site renewables energy generation.
- Customizable, automated control with easily adjustable set points.
- Compatibility with multiple EV and EVSE hardware options.
- Potentially the use of EV batteries as grid-energy storage for backup power, frequency and voltage regulation, and peak shaving (V2G).

Similar to residential and public managed charging measures, electric utilities have implemented specific commercial EV rates to encourage making the switch to electric fleets and off-peak charging. Pacific Gas and Electric (PG&E's) commercial EV rates, BEV-1 and BEV-2 are now available to low-use commercial customers (less than 100 kW) and high-use customers (greater than or equal to 100 kW) on a voluntary basis. These rates encourage the growth of electric fleets by charging the lowest rate during the "Super Off-Peak Period" of 9 a.m. to 2 p.m. during the lull between morning and afternoon commutes when most commercial fleet vehicles would be recharging. The peak period is 4 p.m. to 9 p.m., during which time most commercial fleet vehicles would be enroute and not charging.[^37]

[PDF p. 25 | printed p. 15]

There is also a growing number of energy management systems for commercial and transit fleets. For example, ChargePoint, Electriphi, GreenFlux, Driivz, and many others offer software solutions to dynamically optimize charging rates and reduce costs across multiple vehicles, while accounting for operational needs. Electriphi's Command Center utilizes machine learning to account for driver behavior, weather conditions, and route topology—and can be directly integrating into utility demand signaling using OpenADR.[^38]

### 1.1.5 Future Opportunities

The EV and VGI industry is progressing quickly and predicting future trends is challenging. Many technologies are in development and are likely to enter the market very soon, including a broader range of EV models from more automakers with greater networking capabilities and communications standards adoption.

Europe continues to be a pioneer in EV and managed charging technology development. Many of the charge management communications protocols, including Open Charge Point Protocol (OCPP) and Open Charge Point Interface (OCPI), were invented in the Netherlands. Europe and the Netherlands approached VGI policy and program structure in fundamentally different ways from the U.S. by the government taking the initiative to install EV charging stations and mandating that all public charging stations utilize open standards from day one.[^39] Due in part to these initiatives, EV ownership and EVSE are much more prevalent.

There are many examples of charge management software facilitating VGI in Europe. One such example is NTT DATA's Open Charging Station Controller (OCC) charge point management system, which has been implemented in Austria and Germany. The OCC system enables EV charging using an open, vendor-neutral administration platform and handles reservations, evaluations, and load management.[^40]

China's Shanghai Electric Company just completed a six-month VGI pilot program, the first of its kind in China to use EVs as energy resources for the electric grid. The pilot was conducting based on signals from the utility to the EV driver about when they should charge their vehicles, taking advantage of excess renewable energy.[^41]

Vehicle-to-Grid (V2G) systems are beginning to enter the market, taking advantage of internet communications between EVs and grid infrastructure. Nissan is piloting V2G tests in Denmark, Italy, and Chili[^42] and San Diego-based Nuvve is deploying 50 V2G charging platforms at UC San Diego.[^43]

[PDF p. 26 | printed p. 16]

With V2G systems, once an EV is plugged into a V2G charger, it can potentially function as a battery on the grid and can be dispatched freely by the controller/utility. The only condition is that EV batteries must gain or maintain a certain charge level after a given time. The impacts on battery life due to frequent cycling (charging and discharging) are still under research.

While networked EV chargers (which can integrate with V2G infrastructure) already exist, networked V2G in cars is less common. Tesla was skeptical on V2G in cars until very recently, and it is unclear whether Tesla vehicles sold now are compatible with V2G integration.[^44] Meanwhile, Honda's upcoming "Honda e" EV for its European markets is being released with a V2G-enabled charger called the "Honda Power Manager," a Level 2 AC charger.[^45]

In Japan, Nissan has also been exploring vehicle-to-home (V2H) technologies to allow EV owners to power their homes using their EV battery during periods of peak electric grid demand or during power outages and other emergencies, increasing resilience and reducing electric costs.[^46]

## 1.2 EV Managed Charging Load Implications

This section of the white paper investigates the effects of these active and passive managed charging measures to illustrate the potential impact of their application to vehicle-related electric load in New York State. The approach is distinct from prior efforts to assess the impact of managed charging measures on the charging behavior and resulting electric load profiles of EVs in that (a) there is no blanket assumption of 100% compliance with managed charging protocols and (b), where feasible, the team draws upon the (limited) set of post hoc studies that have evaluated the effects of these measures when applied in real-world contexts.

First, evidence of take-up rates for different program types was summarized. Next, there was a review of the load-shifting effects of active and passive measures—as documented in the literature, where available, and otherwise as theorized based on duty cycles and economic principles. The team utilized this foundation to define expected effectiveness of given measures under various conditions, providing predictions based on target year, assumed program take-up, and charger type (e.g., residential Level 1). These estimated program impacts are then scaled to size of the EV market under a decarbonization scenario aligned with the goals stated in New York State's Climate Leadership and Community Protection Act. These are presented in comparison to the baseline unmanaged scenario to illustrate the potential impact of managed charging measures.

[PDF p. 27 | printed p. 17]

### 1.2.1 Take-Up Rates of Managed Charging Measures

The breadth of a program's reach is a critical aspect of its total impact; programs that are highly effective at shaping participant behavior may have very limited total impacts if adoption is not widespread.

#### 1.2.1.1 Residential Customers

There are several factors that affect take-up rates of managed charging measures, but principle among these is the influence of the default set by the program administrator. The most effective way to ensure optimal charging behavior is to default participants into a managed charging program, providing them the choice to opt-out. The power of the default is extremely well documented throughout behavioral science literature, and specifically in the context of consumer responses to electricity choices.[^47][^48] Such patterns are observed in the take-up rates of residential TOU tariffs in the State of New York in Table 6, which illustrates given a default of a traditional flat rate, there is negligible up-take of TOU rates under an opt-in paradigm.[^49]

**Table 6. Take-up of Opt-in Residential Time-of-Use Rates in New York State**

| Utility        | Residential TOU Customers | Total Residential Customers | % TOU |
| -------------- | ------------------------- | --------------------------- | ----- |
| National Grid  | 5,624                     | 1,475,271                   | 0.40% |
| Con Edison     | 1,720                     | 2,896,029                   | 0.10% |
| Central Hudson | 1,000                     | 266,061                     | 0.40% |
| RG&E           | 1,273                     | 334,750                     | 0.40% |
| NYSEG          | 4,016                     | 766,954                     | 0.50% |
| O&R            | 3,399                     | 198,331                     | 1.70% |

These numbers are not unique to New York State. The vast majority of IOUs in the U.S. have offered voluntary opt-in time-based rates (e.g., time-of-use) for over forty years, yet most see fewer than 2% of their residential customers taking this service.[^50] We also see this default effect at play in the voluntary take-up of EV-specific rates. In both California and Minnesota, utilities report that most EV owners in their territories remain on the default tariff, rather than switching to a whole-house TOU or EV-specific tariff that is designed to be more cost-effective for EV owners.[^51][^52][^53]

Meanwhile, the nationwide Consumer Behavior Studies found robust evidence that opt-out programs produce substantially higher enrollment rates (93–98%), without affecting program retention patterns.[^54] Among the pilots reviewed, the increased scale of the program and reduced recruitment costs were documented to drive favorable cost-effectiveness results for opt-out protocols. For example, Sacramento

[PDF p. 28 | printed p. 18]

Municipal Utility District's TOU rate offering was found to be more cost-effective under a default enrollment approach than a voluntary one by almost 3 to 1, when considering benefits such as deferred grid infrastructure upgrades and peak shaving.

It is worth noting that if early EV adopters do not represent the general population, then the effectiveness of a measure may be lessened somewhat when it is introduced as the default for all. Extensive education and/or automated charge management should accompany implementation of an opt-out program to avoid the potential that, when transferred to a TOU rate, complacent consumers might not be aware of or take action to shift their behavior. In the absence of widespread understanding of the TOU program and/or automated implementation, introduction of an opt-out regime could result in some customers being made worse off unnecessarily.

Other lesser factors that have been documented to influence participant decisions to enroll in managed charging measures are predicted bill savings (and their scale), the approach to metering—whether the consumer can avoid installation of a secondary meter or there are incentives available to cover the cost of one, and clear messaging that the program is a utility-sponsored initiative, which has a positive effect on recruitment.[^55][^56]

Another variable that has been tracked across early studies of managed EV charging is whether tariffs are offered as whole-house or EV-specific. Recent data from California suggests that 95% of EV-owning households do not have a dedicated EV meter.[^57] The same study reports that, of households on an EV-specific rate, 96% did not have a dedicated EV meter, likely because of the cost associated with installing a separate meter. However, participation trends suggest consumers prefer a separate EV tariff over whole-house EV tariffs if the cost of the separate meter is subsidized. In the SMUD EV Innovators pilot, where an EV submeter was installed at no cost to the customer, the likelihood that a participant would choose the separately metered rate was more than two times the likelihood they would choose the whole-house rate.[^58][^59] However, it seems that the effect of a given metering approach on customer participation rates is a function of the cost of that approach and whether that cost is to be borne by the customer. It is also useful to understand whether and how take-up rates might differ depending on the type of managed charging measure applied. The preponderance of managed charging measures that have been implemented thus far in the U.S. rely on behavioral mechanisms, whether time-of-use tariffs or critical peak pricing. Thus, we supplement the limited evidence available on program take-up for direct control measures in the vehicle charging context with evidence on other technologies to ascertain expected consumer behavior.

[PDF p. 29 | printed p. 19]

The SMUD EV Innovators pilot also included a treatment group where direct load control was applied. Uptake for this segment of the program was set to 60% of study participants with an EV-specific meter and it is possible this take-up rate is further inflated because this was the only treatment group whose incentive included a free L2 EVSE. Similarly, the BMW iChargeForward program offered significant monetary incentives to participants in its direct load control program—$1,000 up front and ongoing rewards for each day they did not choose to opt-out, up to a maximum $540 over the 18-month pilot.[^60]

One EV pilot program that features a hybrid of the behavioral and direct control approaches is Green Mountain Power's EV Unlimited pilot program. The charging activity of program participants is limited when peak events are called, though they can choose to manually opt-out of these events and pay a premium for electricity delivered during the event window. Green Mountain Power boasts an event opt-out rate of 1.1% during this initial pilot. While opting out of an event and opting out of a program are distinct, this very low opt-out rate suggests that the power of the default may carry through to direct control measures in the EV space. This is further supported by findings from the Consumer Behavior Studies, where researchers observed that in the cases of programmable communicating thermostats and load controllers for air conditioners, water heaters, and swimming pool pumps, the inclusion of programmable control technologies in a utility program offer did not alter retention rates.[^61]

Factors that can affect uptake of direct load control (DLC) programs include:

- Size and type of incentives—up-front versus small recurring payments; loss aversion tendencies play out as awards enhance initial uptake, while penalties enhance ongoing compliance.
- Program emphasis on environmental benefits.
- Preservation of some driver control—participants in DLC programs favor the ability to opt-out for an event that is called and value the ability to set a minimum guaranteed charge-level.[^62]
- DLC programs require scale—viable trading of EV power on the wholesale market requires the aggregation of at least around 500 charging points or EVs.[^63]

Table 7 provides examples of take-up rates observed across a of variety of programs that implement managed charging measures and characterizes each according to these key influencing factors: measure type, charger level, metering structure, and enrollment approach.

[PDF p. 30 | printed p. 20]

**Table 7. Summary of Take-Up Rates of Managed Charging Measures**

| Utility/Program                | Measure Type     | Charger Level | Metering Approach  | Enrollment Approach | Program Take-up Rate (%) | Event Approach | Event Participation (%) |
| ------------------------------ | ---------------- | ------------- | ------------------ | ------------------- | ------------------------ | -------------- | ----------------------- |
| Xcel MN[^64]                   | Behavioral       | L1 or L2      | Single or separate | Opt-in              | 19.0%                    | N/A            | N/A                     |
| PG&E[^65]                      | Behavioral       | L2            | Separate           | Opt-in              | 0.02%                    | N/A            | N/A                     |
| PG&E[^16]                      | Behavioral       | L1 or L2      | Single             | Opt-in              | 2.80%                    | N/A            | N/A                     |
| SCE[^16]                       | Behavioral       | L2            | Separate           | Opt-in              | 0.03%                    | N/A            | N/A                     |
| SDG&E[^16]                     | Behavioral       | L2            | Separate           | Opt-in              | 0.14%                    | N/A            | N/A                     |
| SDG&E[^16]                     | Behavioral       | L1 or L2      | Single             | Opt-in              | 3.97%                    | N/A            | N/A                     |
| Consumer Behavior Studies[^66] | Behavioral & DLC | Not EVs       | Single             | Default-in          | 93-97%                   | N/A            | N/A                     |
| PG&E[^67]                      | DLC              | L2            | Separate           | Opt-in              | Unknown                  | Default-in     | 94.0%*                  |
| GMP[^68]                       | DLC              | L2            | Separate (virtual) | Opt-in              | Unknown                  | Default-in     | 98.9%*                  |
| HECO[^69]                      | DLC              | L2            | Separate (virtual) | Opt-in              | Unknown                  | Default-in     | 92.0%*                  |

\* These participation rates are event participation rates, not program participation rates.

_Extractor note (not source text): the endnote marks on the PG&E, SCE and SDG&E rows are printed as superscript 16, which in the endnotes is the Eversource EV Home Charger Demand Response web page; the source's table likely meant a different note (e.g. note 51, Joint IOU EV Load Research). Kept as printed._

#### 1.2.1.2 Commercial Customers

Take-up of managed charging measures likely varies across medium and heavy-duty vehicles (MHDV) categories and measure types. Generally, MHDV fleet managers are anticipated to be rational actors that will cost optimize. Unlike in the light-duty context, measure take-up decisions are not bounded by metering structure, but rather by the constraints of operational duty cycles.

There is limited evidence from real-world applications that allows us to characterize the take-up of managed charging measures in the Public L2 and direct current fast charging (DCFC) contexts. Some considerations that might differentiate adoption of managed charging measures in public contexts include:

- Public charging managers are likely to be more sophisticated consumers than residential EV owners, especially if EV load accounts for a significant portion of their total bill.
- Public charging managers that actively manage site energy costs are more likely to behave as rational actors and can be expected to select the best available tariff even if not defaulted on.
- To the extent public charging facilities are managed by EVSE network companies, e.g., Greenlots or ChargePoint, these facilities are well-positioned to aggregate EV load in response to real-time prices.

[PDF p. 31 | printed p. 21]

### 1.2.2 Market Elasticities of EV Managed Charging Measures

As described in the section Deployment of EV Managed Charging Measures, there are now more active than passive managed charging programs on offer. Nevertheless, the preponderance of programs for which empirical data is available, applied behavior-based managed charging measures in residential contexts. We draw on analyses that studied the implementation of these measures to understand how EV charging behavior responds. Because we have limited evidence on the effects of programs in public DCFC, public level-2 chargers (L2), commercial fleet, or medium- and heavy-duty vehicle (MHDV) settings, we are limited to insights gleaned from observed charging activity, stated user preference surveys, and theoretical modeling of consumer decisions.

#### 1.2.2.1 Residential Customers

Behavioral managed charging measures applied in residential contexts, such as time-of-use rates, have consistently been found to result in a lower proportion of load coinciding with the system peak, relative to the usage patterns of general residential customers.[^70][^71][^72][^73] Evidence suggests that sensitivity to managed charging measures holds across charging power levels and in both single-family (SFH) and multifamily (MUD) residential settings. Table 8 [source says "Table 1"] provides a summary of the observed changes in EV charging load compared to baseline residential consumption patterns, and the associated price differentials between time periods. The On:Off Price Ratio indicates the price differential embedded in each program design.

**Table 8. Effect Sizes of Behavioral Charge Management Measures**

| Study         | Level | Setting | Meter    | On:Off Price Ratio | Δ On-Peak Load (%) | Partial:Off Price Ratio | Δ Partial-Peak Load (%) |
| ------------- | ----- | ------- | -------- | ------------------ | ------------------ | ----------------------- | ----------------------- |
| CECJI--PG&E   | Mix   | SFH     | Single   | 3.24               | -8.00%             | 1.87                    | -6.00%                  |
| CECJI--PG&E   | Mix   | SFH     | Separate | 3.21               | -22.00%            | 1.84                    | -20.00%                 |
| CECJI--PG&E   | L2    | MUD     | Single   | 3.24               | -8.00%             | 1.87                    | -7.00%                  |
| CECJI--PG&E   | L2    | MUD     | Separate | 3.21               | -22.00%            | 1.84                    | -21.00%                 |
| CECJI--SCE    | Mix   | SFH     | Single   | 2.90               | -5.29%             | 1.75                    | -7.21%                  |
| CECJI--SCE    | Mix   | SFH     | Separate | 2.35               | -9.29%             | N/A                     | N/A                     |
| CECJI--SCE    | L2    | MUD     | Single   | 2.90               | -5.79%             | 1.75                    | -8.18%                  |
| EVInn—SMUD T1 | L1    | SFH     | Single   | 3.29               | -21.00%            | 1.76                    | -5.75%                  |
| EVInn—SMUD T2 | L2    | SFH     | Separate | 7.10               | -24.00%            | 3.58                    | -26.25%                 |

Note: Partial-Peak periods are TOU windows designed to appropriately price shoulder periods when the electric system load is neither in a peak nor a trough. Sources: CECJI (Vehicle Load Research–7th, 2019); EVInn (SMUD EV Innovators Pilot–2014).

[PDF p. 32 | printed p. 22]

The size of the effect of managed charging measures depends, in part, upon the price differential (the price ratios in Table 8 [source says "Table 1"]) that consumers face between incentivized and disincentivized charging periods. Figure 6 [source says "Figure 5"] summarizes ranges of the price differential within a TOU rate observed across a variety of programs. This effect can be conceived of as the price elasticity of charging demand.

**Figure 6. Difference in On- and Off-Peak Price per Kilowatt-Hours within EV-Specific TOU Rates**

See endnotes for more information.[^74]

[DIAGRAM DESCRIPTION: Figure 6. Difference in On- and Off-Peak Price per Kilowatt-Hours within EV-Specific TOU Rates]

A horizontal bar chart (single series, dark navy bars, no data labels). The y-axis, titled "Incentive Amount (Range)," has six categories listed top to bottom; the x-axis, titled "Number of Programs Offering Incentive," runs 0 to 15 in steps of 3. Bar lengths, read against the axis gridticks (counts of programs, so integers): "$0.002 - 0.05" about 13 programs; "$0.05 - 0.10" about 5; "$0.10 - 0.15" about 2; "$0.15 - 0.20" about 4; "$0.20 - 0.25" about 4; "$0.25+" about 3. The chart shows that most EV-specific TOU rates in the sample have an on-peak/off-peak price difference of 5 cents per kWh or less (the largest single bin), with a long tail up to $0.25+ per kWh. Source line on chart: Smart Electric Power Alliance, 2021.

| Price difference per kWh (on-peak minus off-peak), as labelled | Number of programs (approx., read from chart) |
| -------------------------------------------------------------- | --------------------------------------------- |
| $0.002 - 0.05                                                  | 13                                            |
| $0.05 - 0.10                                                   | 5                                             |
| $0.10 - 0.15                                                   | 2                                             |
| $0.15 - 0.20                                                   | 4                                             |
| $0.20 - 0.25                                                   | 4                                             |
| $0.25+                                                         | 3                                             |

[→ See original PDF page 32 for visual rendering]

Another key insight is the dampened effect of charging measures in the single-metered contexts compared to the separately metered contexts. This reinforces findings from other studies, where incremental load of EV owners on a single whole-house meter was slightly lower than the incremental load of EV owners with a separately metered charger.[^75] This may indicate that heavier users of EVs look to EV-specific rates to optimize energy costs, even though these rates necessitate a separate meter. However, technology readiness and regulatory acceptance of alternative metering approaches may eliminate the need for installation of a secondary EV-specific meter. Such advances would enable all metering contexts to exhibit the levels of price elasticity measured in separately metered contexts. In this analysis, we assume that the average effect of managed charging measures on residential chargers reflects the average effect found in separately metered contexts.

Both behavioral and DLC methods have been utilized for the purpose of reducing load during critical peak periods. The BMW iChargeFoward program provided proof-of-concept that vehicles can serve effectively as grid resources for this purpose.[^76] Preliminary evidence from SMUD of the effect of direct control managed charging measures suggests that there is no measurable difference between the effect

[PDF p. 33 | printed p. 23]

on critical peak consumption of DLC measures versus scheduled charging tools (behavioral).[^77] A limitation of this preliminary conclusion is that critical peaks were uniformly aligned with peak periods, so all participants, with scheduled charging enabled, avoided consumption during these peak periods.

No charge management measure covered in this analysis has attempted to apply signals representing dynamic, instantaneous, location-based grid prices to electric vehicle charging load. Illinois is the only state where such rates are available to consumers.[^78] This aligns with research finding that consumer energy consumption decisions are more likely based on average price than marginal price; the relevance of this principle in the context of EV charging behavior is somewhat suspect, but it is likely the case that fewer, simpler choice sets improve the speed and quality of consumers' EV charging decisions.[^79][^80] As direct load control technologies and automated virtual charge management tools become more prevalent, it will be critical to parse out their real-world effects.

Recent work out of Lawrence Berkeley Laboratory (LBNL) models this opportunity.[^81] The principal difference between the effect of the overnight TOU rate and the DLC measure modeled was that the DLC measure allowed for deployment of EV load coincident with high-renewables generation. Because more cars than might be expected are located at home midday, under a DLC protocol these can be dynamically dispatched on the days when such excess midday generation is available. This functionality cannot be achieved by an overnight TOU rate because consumers require a consistent timetable for price signals to schedule charging activity. In sum, the researchers found that unmanaged charging coincides with peak loads and yields higher prices, while the total utility system cost savings from managed charging measures average about $120/PEV per year with the DLC measure and about $90/PEV per year with TOU charging.

#### 1.2.2.2 Commercial Customers

There is also limited empirical evidence on the effect of either behavioral or DLC managed charging tools in public charging settings, whether workplace, public, or DCFC. Evidence from users of public chargers in the Netherlands suggests that they have some flexibility in their expectations of charging duration and session energy. If managed charging measures were implemented, it is possible that this observed flexibility could be translated to a measurable effect.[^82] Evidence from the U.S. suggests that behavioral measures can be used to reduce charge times. One study found that applying a time-based

[PDF p. 34 | printed p. 24]

fee reduced charge times; another study looking at the effect of flat prices found these correlated with longer charge sessions relative to free charging, potentially indicating that users over-consume when they are charged a flat fee. Stated choice studies have found that 80% of users express at least some price sensitivity in their public charging decisions.[^83]

Academic analyses suggest several approaches to apply dynamic pricing in public charging settings, such as using predicted location-based marginal prices to calculate the price of a charging session for a given kilowatt-hour and charging end time.[^84] Relying upon simulations of individual travel behavior, the LBNL researchers identified that, across a vehicle's duty cycle, the greatest share of flexible load occurs at residential chargers. In a sensitivity scenario with eight times more workplace chargers, researchers still determined that the load and grid flexibility available were still dwarfed by that of the residential load. On the flip side, even with a 20-fold increase in DCFC charging sessions, the number of charging-hours that can be shifted only decreases by 3%. Our understanding of the character of charging at work and public locations aligns with these findings. Such sessions tend to be shorter, concentrated in the mid-morning hours, and have much less flexibility because queues require unplugging immediately after active charging. In dense environments where fewer EV drivers have access to home charging, the scale of this flexible residential EV load would be proportionately lower.

A review of the cost of electricity for DCFC on available tariffs identified low-station utilization as the principal driver of cost.[^85] Other key design factors include preferential pricing during off-peak hours and limiting concurrent charging activity by throttling charger load to avoid peak demand charges. The effect sizes of these policies in real-world contexts are unknown.

Implementation of managed charging measures is increasingly common in the commercial fleet and medium- and heavy-duty segments. Nonetheless, there is limited real-world evidence on the effect sizes achieved by managed charging measures that have been implemented at scale in the medium- and heavy-duty segments.

Fleet managers are understood to be rational actors that will adopt managed charging measures whenever feasible for their vehicle use case. To that end, 24-hour load curves based on vehicle fleet duty cycles can be used to determine when the vehicle will be in the yard and available to charge.

> As daily vehicle miles traveled (VMT) requirements decrease and dwell times at the depot increase, fleet managers have a greater opportunity to shift demand temporally and/or reduce peak demand to minimize charging costs.[^86]

[PDF p. 35 | printed p. 25]

Managed charging measures are designed to shift EV charging activity to address system-level concerns. A principal method entails managing EV load around New York Independent System Operator (NYISO) system net load after integration of renewables—referred as "system-peak avoidance." Additionally, measures can address site-level peak demand, referred to as "demand management," to reduce a site's demand charges. As renewables continue to scale up in New York State, managed charging protocols can also shape behaviors to take advantage of daytime solar or late-night wind resources, maximizing integration of renewables, but this approach is outside the scope of this study.

In this study, managed charging is implemented through TOU periods that are designed around system peaks to enable system-peak avoidance. Duty cycles are shifted in response to signals from a TOU rate, and operational constraints will limit some fleet's ability to adjust their charging schedule. Additionally, we apply site-specific demand management designed to avoid demand spikes. When applied, energy is disbursed to the vehicle evenly over the entire time the vehicle is in the yard. This method requires consistent and predictable charging patterns within a fleet. Within the operational constraints of a given vehicle category, we apply an expectation of full compliance with the managed charging signal for those fleets that take-up the measure.

### 1.2.3 Estimated Opportunity for Managed Charging Measures in New York State

In this section we present modeling to assess the potential of managed charging measures to reduce grid impacts. Appendix C details the effects of charge management interventions for each charging context studied, illustrated by the unmanaged and managed load shapes.

#### 1.2.3.1 Assumed Take-Up and Effects of Charge Management Measures on Residential EV Load

A valuable contribution of this analysis, and how it differs from other similar projects, is that we do not apply a broad assumption of economically rational behavior. Both regarding decisions to participate in measures likely to provide cost-savings to EV owners as well as in the scale of users' responses to price signals, we draw from real-world data and thus incorporate some of the idiosyncrasies that characterize charging behavior. For this analysis we apply take-up rates of up to 92%, akin to those documented for single-metered charge management measures where participants are defaulted into participation (Table 7 [source says "Table 3"]). Again, this reflects the assumption that technology readiness and regulatory acceptance of virtual submetering or internal EVSE metering will eliminate the need for installation of a secondary

[PDF p. 36 | printed p. 26]

EV-specific meter. Participation rates for programs that require a separate meter for the EV are dampened due to the burden of initial installation costs, but without the requirement for a second meter we would expect take-up more akin to that of the single-metered measures. Table 9 shows the take-up rates of the managed charging protocols in benchmark years. These are applied in both the Reference and Mitigation Cases.

**Table 9. Residential Managed Charging Modeling Assumptions: Take-Up Rates**

| Vehicle Category | TOU Take-Up Rate 2020 | TOU Take-Up Rate 2030 | TOU Take-Up Rate 2040 | TOU Take-Up Rate 2050 |
| ---------------- | --------------------- | --------------------- | --------------------- | --------------------- |
| RLevel1          | 20%                   | 80%                   | 92%                   | 92%                   |
| RLevel2          | 20%                   | 80%                   | 92%                   | 92%                   |

As described above, early analyses indicate that EV charging load is elastic to price. However, the price regimes consumers face, whether TOU tariffs or critical peak pricing, are not continuous distributions, so we do not employ actual elasticities to model measure effects. Rather, we focus on the change in charging behavior relative to baseline activity during the period and the associated price ratio between the peak, partial-peak, and off-peak periods to ascertain generalizable relationships.

Table 10 provides the effect sizes of charge management measures applied in the modeling. For consistency across the analysis, these more closely reflect the documented effect sizes of the separately metered measures described above. These are the most appropriate effect sizes to apply to our baseline charging behavior because the baseline load shapes are from separately metered vehicles. Additionally, this enables us to carry through the assumption that EV owners will not require an EV-specific secondary meter to participate in EV-specific managed charging programs.

**Table 10. Residential Managed Charging Modeling Assumptions: Measure Effects**

| Setting        | On: Off Price Ratio | On-Peak Load Reduction (%) | Partial: Off Price Ratio | Partial-Peak Load Reduction (%) |
| -------------- | ------------------- | -------------------------- | ------------------------ | ------------------------------- |
| Residential L1 | 3.1427              | 0.7557                     | 1.7947                   | 0.8621                          |
| Residential L2 | 5.1526              | 0.5068                     | 2.7093                   | 0.4963                          |

_Extractor note (not source text): the printed values in the two "Load Reduction (%)" columns are decimals below 1 (e.g. 0.7557) and are reproduced as printed; the source does not state whether they are percentages or fractions of baseline load remaining. Compare Table 8, where on-peak load changes are expressed as negative percentages (e.g. -24.00%)._

These modeled effect sizes are based on evidence from past programs, thus presenting some limitations to their application in a new context. Most of the studies revealing consumer charging behavior that we utilize to formulate our take-up rates and effects were undertaken in California. There are fundamental geographic and demographic factors that could mean the California studies provide an imperfect

[PDF p. 37 | printed p. 27]

representation of the relationships that would be observed in New York State. Most programs report the activity of early adopters that have opted into the program, so their sensitivity to the measures applied may not be representative of the effectiveness of such measures as the population of EV adopters change. Nearly all of these programs implement behavioral measures, so the effect sizes have may be a poor representation of the potential effects of DLC measures. However, based upon the insights garnered from the limited DLC cases described above, it is likely that the effects of DLC measures would be greater than or similar to the behavioral measures modeled here.

#### 1.2.3.2 Assumed Take-Up and Effects of Charge Management Measures on Commercial EV Load

Due to the lack of empirical evidence on managed charging measures in the Public L2 and DCFC contexts, we do not model any take-up of managed charging measures applied to public chargers. The MHDV segment is considerably varied; as such, take-up varies substantially across the vehicle categories. In all cases, due to operational requirements, fewer than 100 percent of the State's MHDV fleets are anticipated to adopt managed charging measures. Table 11 presents assumptions of measure take-up over time.

**Table 11. MHDV Managed Charging Modeling Assumptions: Take-Up Rates**

| Vehicle Category                  | TOU Take-Up Rate 2020 | TOU Take-Up Rate 2030 | TOU Take-Up Rate 2040 | TOU Take-Up Rate 2050 |
| --------------------------------- | --------------------- | --------------------- | --------------------- | --------------------- |
| Light Commercial Trucks           | 20%                   | 40%                   | 60%                   | 60%                   |
| Transit Buses                     | 50%                   | 80%                   | 95%                   | 95%                   |
| School Buses                      | 50%                   | 80%                   | 95%                   | 95%                   |
| Refuse Trucks                     | 50%                   | 80%                   | 95%                   | 95%                   |
| Single Unit Short Haul Truck      | N/A                   | 20%                   | 40%                   | 60%                   |
| Combination Unit Short Haul truck | N/A                   | 20%                   | 40%                   | 60%                   |
| Single Unit Long Haul Truck       | N/A                   | 20%                   | 40%                   | 60%                   |
| Combination Unit Long Haul truck  | N/A                   | 20%                   | 40%                   | 60%                   |

[PDF p. 38 | printed p. 28]

The measure take-up rates are considered conservative, which is appropriate given how the effects of managed charging measures are modeled for the MHDV segment. As discussed above, for those fleets that do take-up measure, we assume complete responsiveness to the managed charging signal within the operational constraints of that vehicle category.

#### 1.2.3.3 EV Charging Load Shapes with Interventions

This section illustrates the effect of transportation electrification (TE) load on the magnitude and timing of the system peak in New York State out to 2050. All values discussed in this section relate to the M1 Scenario described in the New York Clean Transportation Roadmap. The M1 Scenario is the "high EV use" scenario in which nearly all on-road vehicles are battery electric vehicles by 2050. Vehicle miles traveled in the M1 Scenario rise by an average of 0.84% per year for all on-road vehicles, although the exact change differs by vehicle category (e.g., transit bus VMT rises by 2.2% per year whereas light-duty vehicle VMT rises by 0.8% per year).

To assess the cumulative potential for managed charging measures to mitigate EV-related grid impacts, the team identified the energy demand associated with each charger category in the years 2020, 2030, 2040, and 2050 under an economy-wide decarbonization scenario. Using the unmanaged load shapes detailed in appendix C, this load was integrated with the economy-wide peak day- profiles in each target year, indicated by the blue line in the figures below. This process was repeated for the managed charging scenario, but the load associated with the portion of each charger category that is anticipated to take up the managed charging measures was shifted to the managed charging load shape. The resulting economy-wide peak day, load profile, indicated by the orange line in the figures, illustrates the potential reduction in system peak that EV managed charging measures could achieve under the given assumptions. Notably, in 2020, when the scale of EV deployment and take-up of measures are assumed to be low, the effect is imperceptible; however, as the assumed deployment and take-up increase over the intervening decades, the magnitude of the effect of these measures is anticipated to become very meaningful for the electricity system, reaching 14 gigawatts (GW) in avoided peak load by 2050.

[PDF p. 39 | printed p. 29]

**Figure 7. Effect of Managed Charging on 2020 Winter Peak Day Profiles**

[DIAGRAM DESCRIPTION: Figure 7. Effect of Managed Charging on 2020 Winter Peak Day Profiles]

A line chart of the New York State winter peak-day system load. X-axis: hour of day, labelled 1:00, 2:00, ... 23:00, 0:00 (24 hourly ticks). Y-axis: "Gigawatts (GW)," 0 to 25 in steps of 5. Two series: blue line "with Unmanaged TE Load" and orange line "with Managed TE Load." The two lines coincide throughout (the managed line overlays the unmanaged one), consistent with the text that the effect in 2020 is imperceptible. Approximate values on both lines: about 17.5 GW at 1:00; a trough of about 16.4 GW at 4:00; rising to about 21 GW at 8:00 and about 22.4 GW from 11:00 to 12:00; about 21.8 GW at 15:00-16:00; a peak of about 23.7 GW at 18:00-19:00; then falling to about 19.3 GW at 0:00.

[→ See original PDF page 39 for visual rendering]

**Figure 8. Effect of Managed Charging on 2030 Winter Peak Day Profiles**

[DIAGRAM DESCRIPTION: Figure 8. Effect of Managed Charging on 2030 Winter Peak Day Profiles]

Same format as Figure 7 (blue "with Unmanaged TE Load" and orange "with Managed TE Load"; X-axis hours 1:00 to 0:00; Y-axis "Gigawatts (GW)," 0 to 30 in steps of 5). Both lines follow a similar daily shape from about 20 GW at 1:00 to a trough near 18 GW at 4:00-5:00, rising to about 23 GW at 8:00 and about 24.5 GW around midday, then about 25.9 GW at 18:00-19:00. They diverge in the evening: the unmanaged (blue) line peaks at about 27.5 GW at 20:00, then declines to about 26 GW at 21:00, 24.7 GW at 22:00 and 22.2 GW at 0:00. The managed (orange) line has no distinct evening spike, staying near 25.7 GW at 18:00-19:00 and about 25.3 GW at 20:00, then 24.6 GW at 22:00 and about 22.8 GW at 0:00. The managed line is slightly higher than unmanaged in the early morning (about 20.6 vs 20 GW at 1:00; about 18.4 vs 17.8 GW at 5:00). All values approximate, read from the chart.

[→ See original PDF page 39 for visual rendering]

[PDF p. 40 | printed p. 30]

**Figure 9. Effect of Managed Charging on 2040 Winter Peak Day Profiles**

[DIAGRAM DESCRIPTION: Figure 9. Effect of Managed Charging on 2040 Winter Peak Day Profiles]

Same format (blue "with Unmanaged TE Load," orange "with Managed TE Load"; Y-axis "Gigawatts (GW)," 0 to 50 in steps of 5). Unmanaged (blue): about 28.3 GW at 1:00, falling to a trough of about 22.5 GW at 4:00-5:00, about 23.7 GW at 6:00, about 29 GW at 8:00, about 31.8 GW around 12:00, about 33.8 GW at 18:00-19:00, a sharp evening peak of about 44 GW at 20:00, then about 38 GW at 21:00, about 34.5 GW at 22:00 and about 31.5 GW at 0:00. Managed (orange): about 30.7 GW at 1:00, about 25.5 GW at 5:00, about 23.7 GW at 6:00, about 33 GW at 12:00, about 33 GW at 18:00-19:00, about 32.3 GW at 20:00, about 31.7 GW at 21:00, about 34.5 GW at 22:00 and about 33.7 GW at 23:00-0:00. The managed profile removes the 20:00 spike and shifts load to the early-morning and late-night hours. All values approximate.

[→ See original PDF page 40 for visual rendering]

**Figure 10. Effect of Managed Charging on 2050 Winter Peak Day Profiles**

[DIAGRAM DESCRIPTION: Figure 10. Effect of Managed Charging on 2050 Winter Peak Day Profiles]

Same format (blue "with Unmanaged TE Load," orange "with Managed TE Load"; Y-axis "Gigawatts (GW)," 0 to 70 in steps of 10). Unmanaged (blue): about 38.3 GW at 1:00, about 36.5 GW at 2:00, about 32.5 GW at 3:00, about 26.7 GW at 4:00-5:00, about 28 GW at 6:00, about 37 GW around 12:00, about 39.5 GW at 18:00-19:00, a sharp evening peak of about 60.5 GW at 20:00, then about 51 GW at 21:00, about 45 GW at 22:00 and about 42.7 GW at 0:00. Managed (orange): about 41.8 GW at 1:00, about 37.5 GW at 4:00, about 35 GW at 5:00, about 28.5 GW at 6:00, about 38.5 GW at 12:00, about 38 GW at 18:00-19:00, about 37.5 GW at 20:00, about 36.5 GW at 21:00, a small peak of about 46.2 GW at 22:00 and about 45.3 GW at 0:00. The managed profile eliminates the 20:00 peak and moves the system maximum to about 22:00 at a much lower level. All values approximate.

[→ See original PDF page 40 for visual rendering]

Not only does managed charging reduce the total system peak, but it also moderates the slope of the system ramp. The system peak with unmanaged transportation load, represented by the blue line, includes a 20 GW surge in electricity demand between 7:00 and 8:00 p.m. When the managed charging measures are applied, the challenge of the achieving the system ramp is doubly reduced—not only is the magnitude of the ramp is smaller, but it occurs more gradually, as indicated by the more moderate rise of the orange

[PDF p. 41 | printed p. 31]

line over the two-hour period between 9:00 and 11:00 p.m. Note that despite their distinct forms, both load shapes illustrated by the blue lines provide the same total energy over the course of the day. The lower and later peak can lessen the need for additional electrical capacity and infrastructure upgrades, resulting in cost-savings.

## 1.3 Discussion and Conclusions

As technologies and policies continue to develop over the next 30 years, it is likely that additional tools for managing EV load will become available that will further enable the flattening of EV electricity demand. Examples include real-time rates or dynamic pricing, low-cost energy storage, and direct load control through grid-integrated technologies.

### 1.3.1 EV Managed Charging Measures and Market Penetration

This report provides insight into the set of measures proposed and in use to promote smart management of EV charging load. Among our key findings, we note that policies and programs should emphasize the need for communication protocol standards across EV and EVSE hardware and software for successful VGI. The market is starting to coalesce around OCPP in combination with either ISO/IEC 15118 or Open ADR.[^87] In the U.S., there is a need for widespread standardization to simplify VGI for utilities and encourage EV adoption.

Existing pilot programs have demonstrated the feasibility of VGI programs through successful implementation of EV driver incentives, networked chargers, and plug-in devices. Program administrators and analysts should consider factors such as the accuracy of EVSE integral meters versus revenue-grade meters, as EVSE accuracy can vary by service provider. However, higher cost solutions may have an impact on consumer up-take. As technology improves and new business models emerge, more research may be needed to further explore any tradeoffs that may exist between different solutions.

In this quickly evolving space, it is useful to keep an eye toward the global market. European countries, especially the Netherlands, have been strong leaders in VGI, but the U.S. has unique size, infrastructure, and cultural challenges. Forward-thinking policy and program design should account for upcoming V2G and V2H market applications.

[PDF p. 42 | printed p. 32]

### 1.3.2 EV Managed Charging Load Implications

This study models the effects of managed charging measures to illustrate the potential impact of their application to vehicle-related electric load in New York State. Our research indicates that program design decisions are central to enabling flexible load and maximizing the effect of these measures. Key components are:

- Applying the default principle to nudge EV owners toward charging behaviors preferred by the electricity grid.
- Embracing alternative sub-metering techniques to avoid installation of a secondary meter.

This analysis suggests that if New York State were to implement proven managed charging measures, the electricity grid could avoid substantial demand that would otherwise coincide with the system peak. Even today, when EV penetrations are quite low, the magnitude of this potential flexible load is estimated to be at least 10 megawatts (MW) during the summer system peak of 5:00 p.m. to 6:00 p.m., as illustrated in Figure 11 [source says "Figure 10"; the NYISO seasonal demand patterns are Figure 11]. For context, this is 0.15% of the State's required reserve margin of 6,674 MW.[^88]

**Figure 11. Seasonal Hourly Demand Patterns: 2019 (NYISO)**[^89]

[DIAGRAM DESCRIPTION: Figure 11. Seasonal Hourly Demand Patterns: 2019 (NYISO)]

A line chart of average hourly system demand by season. X-axis: "Hour of Day," 1 to 24. Y-axis: "MW (Thousands)," from 12 to 25 in steps of 1. Four series (legend at left): Summer (Jun-Sep, dark blue), Winter (Dec-Mar, light blue), Fall (Oct-Nov, gray), Spring (Apr-May, green). Approximate values read from the chart: Summer starts near 17.1 (hour 1), falls to about 15.3 (hours 4-5), rises steeply to about 19 (hour 8) and about 21 (hour 11), and peaks at about 22.8 (hours 17-18), then falls to about 18.2 (hour 24); it is the highest curve from about hour 9 onward. Winter starts near 15.8, bottoms near 15.0 (hours 3-4), rises to about 18.1 (hour 8), plateaus near 19.0 through the midday, dips slightly to about 18.7 (hour 15), and peaks at about 20.3 (hours 19-20) before falling to about 16.7 (hour 24). Fall starts near 14.0, bottoms near 13.1 (hour 4), rises to about 17.1 by hours 10-14, has a small evening peak of about 18.4 (hours 18-19) and falls to about 14.8 (hour 24). Spring starts near 13.5, bottoms near 12.6 (hour 4), rises to about 16.6 by hours 11-15, edges up to about 17.2 (hours 20-21) and falls to about 14.4 (hour 24). Summer peaks in the late afternoon and evening; winter, fall and spring show a flatter daytime profile with a smaller evening peak.

[→ See original PDF page 42 for visual rendering]

As the number of EVs increases in the State, the available flexible load is also expected to increase. The team estimates that TE load in an unmanaged charging case is 38 MW in 2020 and increases to 26.9 GW by 2050, with the peak TE load occurring between 7:00–8:00 p.m. for all years. This load includes all on-road electric vehicles but does not include other electrified equipment, such as aircraft, lawn equipment, forklifts, marine vessels, etc. With managed charging of TE load, the grid has an estimated 14 GW of avoided peak by 2050, equivalent to roughly 23% of New York State's expected peak demand.

[PDF p. 43 | printed p. 33]

### 1.3.3 Opportunities for Future Work

One key area for further research is the collection and analysis of empirical data on the take-up and effects of managed charging measures in MHDV fleet settings. This is stymied by the nascent nature of electrification in many of these vehicle segments. Study of rates of adoption of managed charging measures by light-duty commercial vehicle fleets and insights from stated preference surveys of MHDV fleet managers are a few avenues for near-term research that could inform future analyses.

A second area of interest for future inquiry is the opportunity for managed charging at public chargers, especially in urban areas like the New York City metropolitan area. In contexts where access to residential charging is limited, public charging will become more prevalent and mechanisms to manage that load will need to be developed. It is possible public chargers could be sited in multipurpose lots and be occupied consistently throughout night and day by consumers. In this scenario, these public chargers would have a much flatter load shape than residential load shapes that peak at night or public load shapes that peak during the day. Therefore, the impact of a charger intervention measure might look significantly different than the analysis currently conducted on residential and commercial MHDV chargers.

[PDF p. 44 | printed p. A-1]

# Appendix A. Additional Data: Managed Charging Measures

The studies summarized in Table A-1 [source says "Table 12"] do not have a clear set of data points to serve as the baseline or counterfactual, against which the effect of the pricing structure that was applied can be assessed. Nonetheless, the studies illustrate the distribution of charging load over different periods of the day and reflect the same patterns and trends as would be expected.

**Table A-1. Incidence of EV Load by TOU Period and Price Ratio**

| Study            | Level | Setting | Meter    | On: Off Price Ratio | Share On-Peak Load (%) | Partial: Off Price Ratio | Share Partial-Peak Load (%) |
| ---------------- | ----- | ------- | -------- | ------------------- | ---------------------- | ------------------------ | --------------------------- |
| CECJI--SDG&E     | ?     | ?       | Single   | 1.71                | 23.78%                 | 1.15                     | 36.36%                      |
| CECJI--SDG&E     | ?     | ?       | Separate | 1.71                | 7.42%                  | 1.15                     | 13.78%                      |
| TOU+Tech - SDG&E | L2    | SFH     | Separate | 1.63                | 7.50%                  | 1.21                     | 7.00%                       |
| TOU+Tech - SDG&E | L2    | SFH     | Separate | 3.43                | 6.00%                  | 2.22                     | 5.50%                       |
| TOU+Tech - SDG&E | L2    | SFH     | Separate | 5.27                | 4.50%                  | 2.11                     | 5.00%                       |

Note: Partial-peak periods are TOU windows designed to appropriately price shoulder periods when the electric system load is neither in a peak nor a trough.

[PDF p. 45 | printed p. B-1]

# Appendix B. EV Growing Pains Load Curves

Figure B-1 and Figure B-2 [source says "Figure 11 and Figure 12"] below are the load profiles from the EV Growing Pains report.[^90][^91] The load shapes created were customized based on the changes in peaks the figures depicted.

**Figure B-1. Winter Load Profile**

[DIAGRAM DESCRIPTION: Figure B-1. Winter Load Profile]

A line chart titled on the chart "Average daily weekday max power per vehicle in January, 2014 & 2019 (kW)." X-axis: time of day, 0:00 to 24:00 (labelled at hourly ticks). Y-axis: kW, 0 to 1.2 in steps of 0.2. Two series: teal "2014" and dark blue "2019." 2019 (dark blue): jumps to about 0.85 shortly after midnight, peaks at about 0.97 near 1:30-2:00, declines to about 0.5 by 5:00, about 0.43-0.45 from 6:00 to 7:30, drops to about 0.25 at 8:00, and sits at about 0.13-0.22 through the daytime (9:00-16:00); it then rises through the evening to about 0.5 around 20:00-21:00 and falls to about 0.34 at 24:00. 2014 (teal): about 0.52 near 0:30-1:00, declining to about 0.3 at 6:00-7:00, about 0.2 through the daytime, rising from about 0.3 at 17:00 to an evening peak of about 0.7 at 20:00-21:00, then declining to about 0.38 at 24:00. The chart shows the 2019 vehicle fleet charging much more heavily right after midnight, while 2014 shows a larger evening peak. All values approximate.

[→ See original PDF page 45 for visual rendering]

**Figure B-2. Summer Load Profile**

[DIAGRAM DESCRIPTION: Figure B-2. Summer Load Profile]

A line chart titled on the chart "Average daily weekday max power per vehicle in July, 2014 & 2019 (kW)." Same axes as Figure B-1 (X: 0:00 to 24:00; Y: kW 0 to 1.2). Series: teal "2014," dark blue "2019." 2019 (dark blue): jumps to about 1.1 by 1:00 and stays about 1.1 through about 2:30, declining to about 0.7 at 4:00, about 0.3 at 6:00-7:00, about 0.18 through the daytime, then rising slowly from about 0.2 at 16:00 to about 0.45 at 22:00-23:00 and about 0.42 at 24:00. 2014 (teal): about 0.35-0.4 at 1:00, declining to about 0.15 by 6:00-7:00 and about 0.07 at 8:00-12:00, then rising from about 0.1 at 16:00 to about 0.37 at 20:00, and about 0.3 at 24:00. All values approximate.

[→ See original PDF page 45 for visual rendering]

[PDF p. 46 | printed p. C-1]

# Appendix C. EV Charging Load Shapes

The residential and public unmanaged load shapes are derived from empirical data obtained from the Idaho National Lab's (INL) Advanced Vehicles Project and from supporting data that the National Renewable Energy Lab (NREL) provided for their Impact of Uncoordinated Plug-In Electric Vehicle Charging on Residential Power Demand Research Paper.[^92][^93] The daily load shapes are calculated in terms of Percent Daily Load, indicating the share of daily load occurring in each hour.

**Figure C-1. Residential Level 1 Charger: Daily Load Shape**

[DIAGRAM DESCRIPTION: Figure C-1. Residential Level 1 Charger: Daily Load Shape]

A single-series line chart. X-axis: hour of day, 0 to 24. Y-axis: "% Daily Load," 0% to 8% in steps of 1%. Approximate values: about 4.8% at hour 0, declining to about 3.2% at hour 3, about 2.0% at hour 4-5, a trough of about 0.6% at hour 6, rising to about 1.4% at hour 8, about 2.2% at hour 10, about 3.5% at hours 12-14, then rising steeply from hour 14 to about 7.4% at hour 17, a plateau of about 7.5-7.6% at hours 18-20, easing to about 6.9% at hour 21 and about 6.4% at hour 23. The residential Level 1 load peaks in the evening (hours 17-20).

[→ See original PDF page 46 for visual rendering]

The residential Level 2 load data does not differentiate between single- and multifamily homes but is assumed to include both. Note that because these load shapes are based on a limited number of EV models, they likely understate the natural staggering of EV load that occurs when a diverse set of vehicle models with varied battery capacities and daily energy needs are managed to unique target end times.

**Figure C-2. Residential Level 2 Charger: Daily Load Shape**

[DIAGRAM DESCRIPTION: Figure C-2. Residential Level 2 Charger: Daily Load Shape]

A single-series line chart. X-axis: hour of day, 0 to 24. Y-axis: "% Daily Load," 0% to 12% in steps of 2%. Approximate values: about 9.8% at hour 0, about 9.5% at hour 1, falling steeply to about 4% at hour 3 and about 1.2% at hour 4, a trough of about 0.6% at hours 5-7, rising slowly to about 1.0% at hour 9, about 2% at hour 12, about 3% at hour 15-16, then rising to about 5% at hour 17, about 6.5% at hour 19, about 7.5% at hour 20-21 and about 8% at hour 23. The Level 2 load is concentrated late evening through the early morning hours.

[→ See original PDF page 46 for visual rendering]

[PDF p. 47 | printed p. C-2]

The public Level 2 load shape depicted below represents chargers both on public land, such as in the right-of-way or on municipal lots, and at workplaces.

**Figure C-3. Public Level 2 Charger: Daily Load Shape**

[DIAGRAM DESCRIPTION: Figure C-3. Public Level 2 Charger: Daily Load Shape]

A single-series line chart. X-axis: hour of day, 0 to 24. Y-axis: "% Daily Load," 0% to 10% in steps of 2%. Approximate values: about 0.9% at hour 0, about 0.6% at hours 2-5, rising sharply from hour 6 (about 1.2%) to about 4.5% at hour 7 and about 8.2% at hour 9, a broad daytime plateau of about 8.8-9.2% from hour 10 to hour 13 (peak about 9.2% near hours 12-13), declining to about 7.5% at hour 15, about 4% at hour 17, about 3% at hour 19, about 1.9% at hour 21 and about 1.1% at hour 23. The public Level 2 (including workplace) load peaks during the middle of the day.

[→ See original PDF page 47 for visual rendering]

The DCFC included in this data set are rated at 50 kW. To account for DCFC that are rated higher than 50 kW, the slope of the curve was increased to reflect a higher power rating when charging starts in the morning, and when it tapers off in the evening.

**Figure C-4. Public Direct Current Fast Charging: Daily Load Shape**

[DIAGRAM DESCRIPTION: Figure C-4. Public Direct Current Fast Charging: Daily Load Shape]

A single-series line chart. X-axis: hour of day, 0 to 24. Y-axis: "% Daily Load," from -2% to 10% (gridlines at 0%, 2%, ..., 10%; the lowest axis label reads 2%, evidently a negative-2% label). Approximate values: about 0.5% at hour 0, about 0% from hour 1 to hour 5, rising from hour 5 to about 1.5% at hour 7, about 4.6% at hour 9, about 5% at hour 10, about 7.7% at hours 12-13 with a small dip to about 7.5% at hour 14, about 8.6-8.7% at hours 15-18, then falling sharply to about 6% at hour 19, about 4.5% at hour 21 and about 1.8% at hour 23. The DCFC load runs through the daytime and early evening with a peak at hours 15-18.

[→ See original PDF page 47 for visual rendering]

MHDV unmanaged and managed daily load shapes present the average charger profile as a percentage of total daily load. These load shapes assume take-up of managed charging measures vary across MHDV categories and measure types, and MHDV fleet managers act rationally and will cost optimize. Unlike the above light-duty vehicle (LDV) load shapes where metering structure bounds measure take-up decisions, MHDV measure adoption decisions are constrained by vehicles' 24-hour duty cycles.

[PDF p. 48 | printed p. C-3]

**Figure C-5. Light Commercial Truck Charger: Daily Load Shape**

[DIAGRAM DESCRIPTION: Figure C-5. Light Commercial Truck Charger: Daily Load Shape]

A two-series line chart (blue "Unmanaged," orange "Managed"). X-axis: hour of day, 0 to 24. Y-axis: "% Daily Load," 0% to 60% in steps of 10%. Unmanaged: 0% except for a single bump from about hour 19 to hour 22, peaking at about 53% around hours 20-21. Managed: about 10% from hour 1 to hour 5 (small bump to about 11% at hour 5), 0% from hour 6 to 11, a small bump of about 10% at hour 12, 0% from hour 13 to hour 19, then about 11% at hour 21 and about 10% from hour 22 to hour 24. Managed charging spreads load across overnight and midday hours instead of concentrating it in the evening.

[→ See original PDF page 48 for visual rendering]

**Figure C-6. School Bus Charger: Daily Load Shape**

[DIAGRAM DESCRIPTION: Figure C-6. School Bus Charger: Daily Load Shape]

A two-series line chart (blue "Unmanaged," orange "Managed"). X-axis: hour of day, 0 to 24. Y-axis: "% Daily Load," 0% to 20% in steps of 5%. Unmanaged: 0% from hour 1 to hour 17, jumping at hour 17-18 to about 15% and staying at about 14.3% from hour 19 through hour 24. Managed: about 7.7% from hour 1 to hour 3 (bump to about 8.2% at hour 4), 0% from hour 5 to hour 8, about 8.2% at hour 9 and about 7.7% from hour 10 to hour 12 (bump to about 8.3% at hour 13), 0% from hour 14 to hour 20, then about 8.2% at hour 21 and about 7.7% through hour 24.

[→ See original PDF page 48 for visual rendering]

**Figure C-7. Transit Bus Charger: Daily Load Shape**

[DIAGRAM DESCRIPTION: Figure C-7. Transit Bus Charger: Daily Load Shape]

A two-series line chart (blue "Unmanaged," orange "Managed"). X-axis: hour of day, 0 to 24. Y-axis: "% Daily Load," 0% to 25% in steps of 5%. Unmanaged: about 20% at hour 1 (peaking at about 20.8% near hour 1.5-2), falling to 0% by hour 3, 0% from hour 4 to hour 21, then jumping at hour 21-22 to about 20.8% and staying at about 20% through hour 24. Managed: about 11% from hour 1 to hour 5 (bump to about 11.8% at hour 6), falling to 0% by hour 7, 0% from hour 7 to hour 20, then rising at hour 21 to about 11.8% at hour 22 and about 11% through hour 24.

[→ See original PDF page 48 for visual rendering]

[PDF p. 49 | printed p. C-4]

**Figure C-8. Refuse Truck Charger: Daily Load Shape**

[DIAGRAM DESCRIPTION: Figure C-8. Refuse Truck Charger: Daily Load Shape]

A two-series line chart (blue "Unmanaged," orange "Managed"). X-axis: hour of day, 0 to 24. Y-axis: "% Daily Load," 0% to 20% in steps of 5%. Unmanaged: 0% from hour 1 to hour 18, rising at hours 18-19 to about 17.2% (slight peak at hour 19) and about 16.6% from hour 20 through hour 24. Managed: about 14.3% from hour 1 to hour 2 (bump to about 14.8% at hours 2-3), falling to 0% by hour 4, 0% from hour 4 to hour 20, then rising at hours 20-21 to about 14.8% and about 14.3% from hour 22 through hour 24.

[→ See original PDF page 49 for visual rendering]

**Figure C-9. Single Unit Short-Haul Truck Charger: Daily Load Shape**

[DIAGRAM DESCRIPTION: Figure C-9. Single Unit Short-Haul Truck Charger: Daily Load Shape]

A two-series line chart (blue "Unmanaged," orange "Managed"). X-axis: hour of day, 0 to 24. Y-axis: "% Daily Load," 0% to 100% in steps of 10%. Unmanaged: 0% except for a single narrow spike from about hour 19 to hour 21, reaching 100% at hour 20 (all of the daily load in one hour). Managed: about 12% from hour 1 to hour 3 (bump to about 13% at hours 3-4), 0% from hour 5 to hour 19, then rising from hour 20 to about 13% at hour 21 and about 12% through hour 24.

[→ See original PDF page 49 for visual rendering]

**Figure C-10. Single Unit Long-Haul Truck Charger: Daily Load Shape**

[DIAGRAM DESCRIPTION: Figure C-10. Single Unit Long-Haul Truck Charger: Daily Load Shape]

A two-series line chart (blue "Unmanaged," orange "Managed"). X-axis: hour of day, 0 to 24. Y-axis: "% Daily Load," 0% to 60% in steps of 10%. Unmanaged: 0% except for a single bump from about hour 19 to hour 22, peaking at about 53% around hours 20-21. Managed: about 12.5% from hour 1 to hour 3 (bump to about 13.5% at hours 3-4), 0% from hour 5 to hour 19, rising at hours 20-21 to about 13.5% and about 12.5% through hour 24.

[→ See original PDF page 49 for visual rendering]

[PDF p. 50 | printed p. C-5]

**Figure C-11. Combination Short-Haul Truck Charger: Daily Load Shape**

[DIAGRAM DESCRIPTION: Figure C-11. Combination Short-Haul Truck Charger: Daily Load Shape]

A two-series line chart (blue "Unmanaged," orange "Managed"). X-axis: hour of day, 0 to 24. Y-axis: "% Daily Load," 0% to 20% in steps of 5%. Unmanaged: about 14.3% at hour 1 (peak about 15% near hours 1.5-2), falling to 0% by hour 3, 0% from hour 4 to hour 19, rising at hours 19-20 to about 15% and about 14.3% from hour 21 through hour 24. Managed: about 11% from hour 1 to hour 4 (bump to about 11.8% at hours 4-5), falling to 0% by hour 6, 0% from hour 6 to hour 20, rising at hours 20-21 to about 11.8% at hour 21 and about 11% through hour 24.

[→ See original PDF page 50 for visual rendering]

**Figure C-12. Combination Long-Haul Truck Charger: Daily Load Shape**

[DIAGRAM DESCRIPTION: Figure C-12. Combination Long-Haul Truck Charger: Daily Load Shape]

A two-series line chart (blue "Unmanaged," orange "Managed"). X-axis: hour of day, 0 to 24. Y-axis: "% Daily Load," 0% to 15% in steps of 5%. Unmanaged: about 12.5% from hour 1 to hour 2 (bump to about 13% at hours 2-3), falling to 0% by hour 4, 0% from hour 5 to hour 19, rising at hours 19-20 to about 13% and about 12.5% from hour 21 through hour 24. Managed: about 11% from hour 1 to hour 4 (bump to about 11.6% at hours 4-5), falling to 0% by hour 6, 0% from hour 6 to hour 20, rising at hours 20-21 to about 11.6% at hour 21 and about 11% through hour 24.

[→ See original PDF page 50 for visual rendering]

[PDF p. 51 | printed p. EN-1]

## Endnotes

[^1]: Ibid. California Vehicle Grid Integration Communications Protocols Working Group, with edits from SEPA. 2017. Page 31. Additional details on each of these standards can be found on page 32.

[^2]: Mind the gap- open communication protocols for vehicle grid integration. February 10, 2020. Table 2. https://link.springer.com/article/10.1186/s42162-020-0103-1#Sec3

[^3]: Telematics refer to the communication of data between a data center/cloud and an EV, including sending control commands and retrieving charging session data.

[^4]: EPRI. Open Vehicle-Grid Integration Platform: General Overview. July 2016. https://www.epri.com/research/products/000000003002008705

[^5]: Xcel Energy to Bring Advanced Smart Charging to Colorado. September 2019. https://www.nrdc.org/experts/pamela-macdougall/xcel-energy-bring-advanced-smart-charging-colorado

[^6]: EnergyHub and Baltimore Gas and Electric Deploy BYOT and EV Charging Programs. March 2020. https://www.energyhub.com/blog/bge-byot-and-ev-charging-der-programs

[^7]: SMUD’s EV Innovators Pilot ‐ Load Impact Evaluation. December 2014. https://www.smud.org/-/media/Documents/Corporate/About-Us/Energy-Research-and-Development/research-EV-innovators.ashx?la=es&hash=488CFB24FB4DEA344117ED51D2DF8F64A939F640

[^8]: California Statewide PEV Submetering Pilot – Phase 1 Report. April 2016. https://www.cpuc.ca.gov/WorkArea/DownloadAsset.aspx?id=6442453395; California Statewide PEV Submetering Pilot – Phase 2 Report. April 2019. https://www.cpuc.ca.gov/WorkArea/DownloadAsset.aspx?id=6442461657

[^9]: Kaluza, S., Almeida, D., & Mullen, P. 2016. BMW i ChargeForward: PG&E’s Electric Vehicle Smart Charging Pilot. https://www.pgecurrents.com/wp-content/uploads/2017/06/PGE-BMW-iChargeForward-Final-Report.pdf

[^10]: Kaluza et al. 2016.

[^11]: SmartCharge Profile—System-wide load profiling of electric vehicles. https://www.fleetcarma.com/smartcharge/profile/

[^12]: Smart Electric Power Alliance. October 2021. Managed Charging Incentive Design: Guide to Utility Program Development. https://sepapower.org/resource/managed-charging-incentive-design/

[^13]: Reduced grid operating costs and renewable energy curtailment with electric vehicle charge management. January 2020. https://www.sciencedirect.com/science/article/pii/S030142151930638X

[^14]: SMUD’s EV Innovators Pilot. Dec 2014. https://www.smud.org/-/media/Documents/Corporate/About-Us/Energy-Research-and-Development/research-EV-innovators.ashx

[^15]: Frequently Asked Questions – SmartCharge New York. https://www.fleetcarma.com/smartchargenewyork/faq/

[^16]: EV Home Charger Demand Response. https://www.eversource.com/content/ema-c/residential/save-money-energy/explore-alternatives/electric-vehicles/ev-charger-demand-response

[^17]: Business Electric Vehicle (EV) rate plans. https://www.pge.com/en_US/small-medium-business/energy-alternatives/clean-vehicles/ev-charge-network/electric-vehicle-rate-plans.page

[^18]: Electric Vehicle Rates for Business. https://www.sce.com/business/rates/electric-car-business-rates/business/rates/electric-car-business-rates

[^19]: EV Home Charger Demand Response. https://www.eversource.com/content/ct-c/residential/save-money-energy/explore-alternatives/electric-vehicles/ev-charger-demand-response#:~:text=EV%20Charger%20Demand%20Response%20EV%20Home%20Charger%20Demand,of%20peak%20demand%2C%20when%20others%20are%20using%20more

[^20]: EV Charge Network Load Management Plan. https://www.pge.com/pge_global/common/pdfs/solar-and-vehicles/your-options/clean-vehicles/charging-stations/program-participants/Load-Management-Plan-Guide.pdf

[^21]: BMW i ChargeForward: PG&E’s Electric Vehicle Smart Charging Pilot. https://www.pgecurrents.com/wp-content/uploads/2017/06/PGE-BMW-iChargeForward-Final-Report.pdf

[^22]: Green Mountain Power Electric Vehicle Programs & Outlook. March 2019. https://legislature.vermont.gov/Documents/2020/WorkGroups/Senate%20Transportation/Electric%20Vehicles/Electric%20Vehicle%20Charging%20Tariff%20Testimony/W~Robert%20Dostis~Green%20Mountain%20Power%20Electric%20Vehicle%20Programs%20Outlook~3-1-2019.pdf

[PDF p. 52 | printed p. EN-2]

[^23]: EV Home Charger Demand Response. https://www.eversource.com/content/ct-c/residential/save-money-energy/explore-alternatives/electric-vehicles/ev-charger-demand-response#:~:text=EV%20Charger%20Demand%20Response%20EV%20Home%20Charger%20Demand,of%20peak%20demand%2C%20when%20others%20are%20using%20more

[^24]: SMUD’s EV Innovators Pilot – Load Impact Evaluation. December 2014. https://www.smud.org/-/media/Documents/Corporate/About-Us/Energy-Research-and-Development/research-EV-innovators.ashx

[^25]: Business Electric Vehicle (EV) rate plans. https://www.pge.com/en_US/small-medium-business/energy-alternatives/clean-vehicles/ev-charge-network/electric-vehicle-rate-plans.page

[^26]: Electric Vehicle Rates for Business. https://www.sce.com/business/rates/electric-car-business-rates/business/rates/electric-car-business-rates

[^27]: International Renewable Energy Agency. 2019. Innovation Outlook: Smart Charging for Electric Vehicles. https://www.irena.org/publications/2019/May/Innovation-Outlook-Smart-Charging

[^28]: SmartCharge Nashville to Help Prepare City for Growing Power Demand From Electric Vehicle Drivers. September 2018. https://www.fleetcarma.com/smartcharge-nashville-help-prepare-city-growing-power-demand-electric-vehicle-drivers/

[^29]: Residential Electric Vehicle (EV) rate plans. https://www.pge.com/en_US/residential/rate-plans/rate-plan-options/electric-vehicle-base-plan/electric-vehicle-base-plan.page

[^30]: Rate Options for EV Owners Charging at Home. https://www.coned.com/en/our-energy-future/technology-innovation/electric-vehicles/electric-vehicle-drivers/electric-vehicles-and-your-bill

[^31]: Green Mountain Power’s EV Unlimited Program Featured in SEPA Report. May 2019. https://blog.virtual-peaker.com/green-mountain-power-ev-unlimited-program-featured-in-sepa-report

[^32]: New GMP Electric Vehicle Charging Rates Help Customers Save Money. September 2020. https://greenmountainpower.com/new-gmp-electric-vehicle-charging-rates-help-customers-save-money/

[^33]: Nexant California Phase 2. 2019.

[^34]: NREL. 2019. Electric Vehicle Charging Implications for Utility Ratemaking in Colorado. https://www.nrel.gov/docs/fy19osti/73303.pdf

[^35]: Electric Vehicle Rates for Businesses. 2020. https://www.sce.com/business/rates/electric-car-business-rates/business/rates/electric-car-business-rates

[^36]: ChargePoint ECO Capabilities. https://www.chargepoint.com/products/chargepoint-eco/

[^37]: PG&E implements new rates and increases existing ones. May 2020. https://www.energytoolbase.com/newsroom/blog/pacific-gas-electric-pge-implements-new-rates-and-increases-existing-ones

[^38]: Electriphi Command Center. https://www.electriphi.ai/features

[^39]: The Charging market in Europe and the US: EVBox explains the difference. February 2018. https://chargedevs.com/features/the-charging-market-in-europe-and-the-us-evbox-explains-the-difference/

[^40]: Open Charging Station Controller for the development of future mobility society. https://www.nttdata.com/global/en/success-stories/2018/february/open-charging-station-controller-for-future-mobility-society

[^41]: How EV Charging Can Clean Up China's Electricity Grid. June 2020. https://www.nrdc.org/experts/barbara-finamore/how-ev-charging-can-clean-chinas-electricity-grid

[^42]: Not Just a Car: The Possibilities of Vehicle to Grid Technologies. June 2020. https://www.advancedenergy.org/2020/06/11/not-just-a-car-the-possibilities-of-vehicle-to-grid-technologies/

[^43]: Nuvve and UC San Diego to Demonstrate Vehicle-to-Grid Technology Through Energy Commission Grant. June 2017.https://ucsdnews.ucsd.edu/pressrelease/nuvve_and_uc_san_diego_to_demonstrate_vehicle_to_grid_technology

[^44]: Tesla quietly adds bidirectional charging capability for game-changing new features. May 2020. https://electrek.co/2020/05/19/tesla-bidirectional-charging-ready-game-changing-features/

[^45]: Honda Reveals Charging Solutions for Home, Public & DC/V2G. September 2019. https://insideevs.com/news/371233/honda-charging-solutions-home-public-v2g/

[^46]: Powering resilience: How EVs can help communities bounce back after a disaster. September 2019. https://global.nissannews.com/en/releases/release-b8a1567ee6066d582c91ef8f1d0b47ad-190920-00-e

[^47]: Ebeling, Felix and Sebastian Lotz. 2015. Domestic Uptake of Green Energy Promoted by Opt-out Tariffs. Nature Climate Change. https://www.nature.com/articles/nclimate2681

[PDF p. 53 | printed p. EN-3]

[^48]: Cappers, Peter, and Rich Scheer. November 2016. American Recovery and Reinvestment Act of 2009: Final Report on Customer Acceptance, Retention, and Response to Time-Based Rates from Consumer Behavior Studies.https://eta-publications.lbl.gov/sites/default/files/lbnl-1007279.pdf

[^49]: Synapse. 2018. http://www.synapse-energy.com/sites/default/files/NY-EV-Rate-%20Report-18-021.pdf

[^50]: Cappers, P., et al. 2016. Time-of-Use as a Default Rate for Residential Customers: Issues and Insights. Lawrence Berkeley National Laboratory, LBNL-1005704. https://eta-publications.lbl.gov/sites/default/files/lbnl-1005704.pdf

[^51]: California Energy Commission. 2019. Joint IOU Electric Vehicle Load Research - 7th Report. https://efiling.energy.ca.gov/GetDocument.aspx?tn=228787-14&DocumentContentId=60075

[^52]: Burlig, F., Bushnell, J., Rapson, D., & Wolfram, C. 2020. Supercharged? Electricity Demand and the Electrification of Transportation in California. UC Office of the President: University of California Institute of Transportation Studies. http://dx.doi.org/10.7922/G29C6VN1 Retrieved from. https://escholarship.org/uc/item/9t62s2sd

[^53]: Xcel preps new EV programs to address 'suboptimal' charging incentives in Minnesota. June 5, 2020. https://www.utilitydive.com/news/xcel-preps-new-ev-programs-to-address-suboptimal-charging-incentives-in-m/579217/

[^54]: Cappers, Peter, and Rich Scheer. November 2016.

[^55]: Smart Electric Power Alliance. 2019. Residential Electric Vehicle Rates That Work. https://sepapower.org/resource/residential-electric-vehicle-time-varying-rates-that-work-attributes-that-increase-enrollment/

[^56]: Nexant California Phase 1. 2016.

[^57]: Burlig et al. 2020.

[^58]: Vehicle Load Research - 7th, 2019.

[^59]: Herter 2014.

[^60]: Kaluza et al. 2016.

[^61]: Cappers, Peter, and Scheer, Rich. November 2016.

[^62]: Kaluza et al. 2016.

[^63]: Limmer, Steffen. 2019. Dynamic Pricing for Electric Vehicle Charging—A Literature Review. Energies. https://www.researchgate.net/publication/335919327_Dynamic_Pricing_for_Electric_Vehicle_Charging-A_Literature_Review/fulltext/5d8375fea6fdcc8fd6f3d5ba/Dynamic-Pricing-for-Electric-Vehicle-Charging-A-Literature-Review.pdf

[^64]: Excel Energy. June 2020. 2020 Transportation Electrification Plan, In the Matter of a Commission Inquiry into Electric Vehicle Charging and Infrastructure.https://www.documentcloud.org/documents/6937428-XcelTEMinn.html

[^65]: Vehicle Load Research—7th, 2019.

[^66]: Cappers, Peter, and Rich Scheer. November 2016.

[^67]: Kaluza et al. 2016.

[^68]: Green Mountain Power’s EV Unlimited Program Featured in SEPA Report. May 2019.https://blog.virtual-peaker.com/green-mountain-power-ev-unlimited-program-featured-in-sepa-report

[^69]: Smart Charge Hawai’i Case Study, Enel X and Hawaiian Electric and Elemental Excelerator, https://info.evcharging.enelx.com/smart-charge-hawaii-case-study Retrieved June 18, 2020.

[^70]: Vehicle Load Research—7th, 2019.

[^71]: SMUD’s EV Innovators Pilot—Load Impact Evaluation. December 2014. https://www.smud.org/-/media/Documents/Corporate/About-Us/Energy-Research-and-Development/research-EV-innovators.ashx?la=es&hash=488CFB24FB4DEA344117ED51D2DF8F64A939F640

[^72]: California Statewide PEV Submetering Pilot – Phase 1 Report. April 2016. https://www.cpuc.ca.gov/WorkArea/DownloadAsset.aspx?id=6442453395

[^73]: Smart Electric Power Alliance. 2019. Residential Electric Vehicle Rates That Work. https://sepapower.org/resource/residential-electric-vehicle-time-varying-rates-that-work-attributes-that-increase-enrollment/

[^74]: Smart Electric Power Alliance. October 2021.

[^75]: Burlig et al. 2020.

[^76]: Kaluza et al. 2016.

[PDF p. 54 | printed p. EN-4]

[^77]: SMUD’s EV Innovators Pilot. Dec 2014.

[^78]: Zethmayr, Jeff and David Kolata. 2019. Charge for Less: An Analysis of Hourly Electricity Pricing for Electric Vehicles. Citizens Utility Board. https://www.mdpi.com/2032-6653/10/1/6

[^79]: Ito, Koichiro. February 2014. “Do Consumers Respond to Marginal or Average Price? Evidence from Nonlinear Electricity Pricing.” American Economic Review (2014) 104(2): 537–563. http://dx.doi.org/10.1257/aer.104.2.537

[^80]: Limmer, Steffen. 2019.

[^81]: Reduced grid. 2020.

[^82]: Limmer, Steffen. 2019.

[^83]: Limmer, Steffen. 2019.

[^84]: Limmer, Steffen. 2019.

[^85]: Muratori et al. 2019. Electricity rates for electric vehicle direct current fast charging in the United States. Renewable and Sustainable Energy Reviews. https://www.sciencedirect.com/science/article/abs/pii/S1364032119304356?via%3Dihub

[^86]: Borlaug et al. June 2021. Heavy-duty truck electrification and the impacts of depot charging on electricity distribution systems. Nature Energy. https://www.nature.com/articles/s41560-021-00855-0?proof=thttps%3A%2F%2F

[^87]: Smart Electric Power Alliance. November 2021. The State of Managed Charging in 2021. https://sepapower.org/resource/the-state-of-managed-charging-in-2021/

[^88]: Khalid, Usman. March 2021. NY regulators approve increase in reserve margins to deal with summer peaks. https://www.spglobal.com/marketintelligence/en/news-insights/latest-news-headlines/ny-regulators-approve-increase-in-reserve-margins-to-deal-with-summer-peaks-63253183

[^89]: New York Independent System Operator. 2019. Power Trends 2020: The New York Iso Annual Grid & Markets Report. https://www.nyiso.com/documents/20142/2223020/2020-Power-Trends-Report.pdf/dd91ce25-11fe-a14f-52c8-f1a9bd9085c2?t=1591790409174

[^90]: Fleetcarma. 2020. EV Growing Pains Report. https://www.fleetcarma.com/resources/electric-vehicle-growing-pains/

[^91]: Muratori, M. 2017. Impact of uncoordinated plug-in electric vehicle charging on residential power demand – supplementary data. NREL. https://data.nrel.gov/submissions/69

[^92]: INL. 2013. Advanced Vehicles Project https://avt.inl.gov/project-type/data

[^93]: Muratori, M. 2017.

[PDF p. 55]

NYSERDA, a public benefit corporation, offers objective information and analysis, innovative programs, technical expertise, and support to help New Yorkers increase energy efficiency, save money, use renewable energy, and reduce reliance on fossil fuels. NYSERDA professionals work to protect the environment and create clean-energy jobs. NYSERDA has been developing partnerships to advance innovative energy solutions in New York State since 1975.

To learn more about NYSERDA's programs and funding opportunities, visit nyserda.ny.gov or follow us on Twitter, Facebook, YouTube, or Instagram.

New York State Energy Research and Development Authority
toll free: 866-NYSERDA
local: 518-862-1090
fax: 518-862-1091
17 Columbia Circle
Albany, NY 12203-6399
info@nyserda.ny.gov
nyserda.ny.gov

[PDF p. 56]

State of New York
Kathy Hochul, Governor

New York State Energy Research and Development Authority
Richard L. Kauffman, Chair | Doreen M. Harris, President and CEO
