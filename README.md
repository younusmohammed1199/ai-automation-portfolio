# Younus Mohammed

**AI automation lead. I take expert-heavy problems I have never solved before and solve them with AI.**

I lead AI automation at an engineering firm, as lead project manager across its telecom and utility projects, with a team of 4. With Claude Code I have automated drafting, dimensioning, quantity estimation and design QA work, and I use AI to get bids and proposals up to speed in unfamiliar territory. I learned each of those fields on the job. Every result is proven against expert work or an independent check before anyone relies on it.

## Results at a glance

| Problem | What I did with AI | Result |
|---|---|---|
| [A drafting workflow](case-studies/01-route-callout-automation.md) that took 15 to 19 hours per permit package | Built a rule-based CAD tool with Claude Code | About 1 hour per package. 97% match with expert output across 54 sheets |
| [Quantity estimation](case-studies/02-utility-takeoff-automation.md) measured by hand from engineering drawings | Built a measurement engine that marks every run for review | Within 0.1% of the expert's manual figure. A blind test reproduced verified results |
| [Eight more automation tools](#every-tool-in-the-suite) across the design team | Led them as project manager: scope, logic guidance, acceptance criteria and production approval | All 10 tools approved for production over two years, including label placement at 98 to 99% agreement with experts |
| [An international consortium bid](case-studies/04-bids-and-proposals.md) in a country new to the team | AI-assisted research into the funder's eligibility rules, local licensing and partners | A 12-page eligibility brief in about two days, 7 local firms contacted, 7 team resumes collected |
| [A scanner proposed for automation](case-studies/04-bids-and-proposals.md#2-evaluating-inspection-technology-before-buying-it) on a won 6,329-pole inspection contract | AI-assisted evaluation of 17 inspection items, with a camera resolution model | An item-by-item answer, with 4 vendor questions as the gate before purchase |

Time figures come from internal comparisons, not stopwatch timings. Each case study says where its numbers come from and what the tool still gets wrong.

## The pattern I use on every problem

The domains change. The method does not.

1. **Learn the domain from the people and the documents.** I sit with the experts and read the standards until I can write down their rules, including the exceptions.
2. **Register every input before computing anything.** Every input and assumption is written down with its source, so conflicts between documents are visible instead of silently resolved.
3. **Picture before code.** Every new rule is drawn as a diagram of what the tool will do, checked against real data and corrected before it is built.
4. **Build with Claude Code, with persistent context.** Project instruction files, knowledge bases and memory keep multi-month builds consistent across hundreds of sessions.
5. **Evaluate against ground truth.** Expert output, a blind test on unseen data, or an independent check. Misses are reported alongside hits.
6. **Flag, never guess.** When a tool is unsure, it marks the item for a person to review.
7. **Ship like a product.** Portable releases, a one-page guide, a demo for the team.

[How I work with Claude, in detail](how-i-work-with-claude.md)

## Featured work

### Drafting workflow automation

![Route walk and callout numbering on a synthetic network](assets/route-numbering-demo.svg)

On every sheet of a permit package, a designer numbered dozens of callouts along a conduit route and typed each span's length and construction details into a workbook.

- **What I built:** a CAD tool that reads the route geometry, numbers the callouts the way a designer walks the route, places them clear of other linework, and fills the workbook.
- **Result:** 15 to 19 hours cut to about 1 hour per package. Validation against a designer's finished package also caught 3 errors in the manual work.

[Read the case study](case-studies/01-route-callout-automation.md) · [Run the demo](demos/route_numbering/)

### Quantity estimation from drawings

![Duct take-off on a synthetic network](assets/network-takeoff-demo.svg)

Estimators measured every duct and cable run in CAD and typed the lengths into a spreadsheet. The drawing held the design four times over, and cables stopped short of equipment, so a simple sum was wrong.

- **What I built:** an engine that finds the real design, chains pieces into runs, measures arcs correctly and fills the spreadsheet, with a numbered marker on every run so a reviewer can check any figure.
- **Result:** 1,643.85 m automated against 1,642.9 m measured by hand. It also found a silent 480 m under-count.

[Read the case study](case-studies/02-utility-takeoff-automation.md) · [Run the demo](demos/network_takeoff/)

### Bids and proposals

Bids land in unfamiliar territory with a deadline. I used AI research to produce a 12-page eligibility brief for an international consortium bid in about two days, ran the outreach to local partners and collected the team resumes. On a won inspection contract, I evaluated a proposed scanner item by item before any money was spent.

[Read the case study](case-studies/04-bids-and-proposals.md)

### Leading the automation program

Ten automation tools over two years, delivered by a team of 4 that I led as project manager. I guided the logic of every build, bridged the designers and the developers, and approved each tool's production rollout.

[Read the case study](case-studies/00-automation-program.md) · [Release engineering and a root-cause story](case-studies/03-dimensioning-release-and-root-cause.md)

## Every tool in the suite

I led all ten: I set the scope, guided the team's logic through every build and approved each production rollout. I also built the first two myself.

| Tool | What it replaced | Result |
|---|---|---|
| [Drafting workflow automation](case-studies/01-route-callout-automation.md) | Numbering route callouts and typing span details into a workbook, sheet by sheet | 15 to 19 hours cut to about 1 hour per package. 97% match with expert output |
| [Quantity estimation](case-studies/02-utility-takeoff-automation.md) | Measuring every duct and cable run by hand | Within 0.1% of the manual figure. A blind test reproduced verified results |
| [Auto-dimensioning](case-studies/03-dimensioning-release-and-root-cause.md) | Dimensioning the route against curbs, property lines and utilities by hand | An 82-sheet drawing in about 12 minutes. Portable release with a 2-minute setup |
| Road-feature label placement | Placing hundreds of property-line, curb and sidewalk labels per package | About 770 to 1,120 labels per package, 98 to 99% agreement with hand placement |
| Utility map overlay | Tracing a carrier's buried plant from markup drawings onto the survey | Hours per package down to minutes. Median positional error 0.04 m |
| Drafting QA checker | Sheet-by-sheet visual review for hidden routes and label pile-ups | 18 rule-based checks, with every finding circled in the drawing for review |
| Notes-to-layout writer | Retyping construction notes into every sheet layout | 90 to 125 layouts filled in one command from the workbook |
| Cover-sheet drawing list | Typing the cover index by hand as sheets changed | Rebuilt from the sheet title blocks, with a preview before anything is written |
| Exemption-notes extraction | Reading clearance-exemption callouts and retyping them into a schedule | Each note matched to its route callouts and street, with uncertain rows flagged |
| Conduit routing | Drafting the conduit route by hand while checking every utility clearance | Routes between the streetline and the curb under 20 clearance rules, using open trench only where needed |

[How the program was run](case-studies/00-automation-program.md)

## Skills

| Area | Detail |
|---|---|
| AI and LLMs | Claude Code, prompt engineering, context engineering (project instruction files, knowledge bases, memory), AI-assisted development, evaluation against ground truth, human-in-the-loop design |
| Code | Python (shapely, ezdxf), PowerShell, AutoLISP, Excel and Office automation, Git |
| Consulting and delivery | Process discovery, requirements and acceptance criteria, project management, RFP and proposal support, technology evaluation, stakeholder management, rollout and training, technical writing |
| Domains learned on the job | CAD drafting and design, quantity estimation, utility and telecom design |
| Earlier background | IT support, cybersecurity and penetration testing, AWS, ServiceNow |

## What is in this repository

The production tools and the data they run on belong to my employer and its clients, so they are not here. Client names, project names, locations, equipment data and team members' names have been removed from everything in this repository.

| Folder | Contents |
|---|---|
| [case-studies/](case-studies/) | The problem, the approach, the results and the limits of each project |
| [how-i-work-with-claude.md](how-i-work-with-claude.md) | My working method with Claude Code, with an example project instruction file |
| [demos/](demos/) | Two small Python programs that show core techniques on invented data, with tests |
| [assets/](assets/) | Pictures generated by the demos |

The demos are clean-room illustrations written for this portfolio. They are not the production code.

## Run the demos

Python 3.10 or later. No packages to install.

```
cd demos/route_numbering
python route_numbering.py
python -m unittest

cd ../network_takeoff
python network_takeoff.py
python -m unittest
```
