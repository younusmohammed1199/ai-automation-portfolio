# The automation program

**Role:** program lead and lead project manager for AI automation. I set the direction, designed the tools, led the team of 4 that built them, guided the logic of every build, approved each tool's production rollout, acted as the bridge between the designers and the developers, and built tools myself. **Period:** December 2024 to present. **Team:** 4 people, plus the design team as customers and reviewers.

## Summary

A utility design team spends most of its drafting time on work that follows rules: numbering callouts, dimensioning conduit against curbs, placing road labels, measuring quantities, retyping notes. Over two years the program turned ten of those tasks into automation tools, and I approved all ten for production rollout to the design team. The tools are rule-based geometry engines built with AI-assisted development, and each one was validated against designers' finished work before release.

## The problem

Designers are expensive and the repetitive work is exact. A missed callout number, a label on the wrong side of a boundary, a duct counted twice: each one comes back from review and costs a second pass. The same tasks repeat on every sheet of every package.

Two things made automation hard here:

- **The rules live in people's heads.** Nobody had written down how a designer decides where a dimension goes or which side of the road to number first. The rules had to be extracted, agreed and then defended against edge cases.
- **The developers were not designers.** The developers on the team were strong with AI-assisted coding and geometry, but had never produced a permit drawing. Someone had to translate in both directions.

That translation was my job.

## How the program ran

```mermaid
flowchart LR
    A[Designer's<br/>manual method] --> B[Rules and<br/>acceptance criteria]
    B --> C[Diagram of the<br/>proposed rule]
    C -->|checked against<br/>a real drawing| D[Build with<br/>AI assistance]
    D --> E[Test in AutoCAD on<br/>project drawings]
    E --> F[Compare with the<br/>designer's finished work]
    F -->|misses| B
    F -->|accepted| G[Portable release<br/>and guide]
```

1. **Intake.** I picked the tasks by hours spent and by how well the rules could be stated. Small proofs of concept came first. One early example extracted exemption notes from a single sheet into a schedule and flagged 4 of 19 for review.
2. **Rules.** I wrote each task down as a designer does it, with the exceptions, and turned it into acceptance criteria.
3. **Diagram before code.** Every new rule was drawn as a picture of what the tool would do. I checked it against a real drawing and corrected it before anything was built. The take-off tool has 31 of these.
4. **Build.** The developers built the tools using Claude Code as a development tool, and I guided the logic throughout: what a rule should do, which edge case comes next, and when an answer was wrong. I built two tools the same way.
5. **Test and validate.** Every change ran in AutoCAD on project drawings. Before release, each tool was compared with a designer's finished package and the misses were written up with the hits.
6. **Release.** I approved every production rollout. Releases are portable, path-free bundles with a one-page guide, shared with the design team and presented internally.
7. **Support.** I handled field problems. When the dimensioning tool duplicated 795 dimensions, I traced it to the drawing file rather than patching the engine.

## The suite

| Tool | What it does | Evidence | My role |
|---|---|---|---|
| Route callout and construction notes | Places and numbers route callouts, fills the construction-notes workbook | 15 to 19 hours to about 1 hour per package. 97% callout parity and 99.1% route-length agreement over 54 sheets | Designed and built |
| Utility take-off | Measures proposed duct and cable, fills the take-off sheet, marks every run in the drawing | Within 0.1% of manual on the first job. Blind run on a second job reproduced verified results | Designed and built |
| Auto-dimensioning | Dimensions conduit against curbs, property lines, utilities and street furniture | 8,000-line engine, 15 commands, more than 110 numbered changes. 82-sheet run in about 12 minutes | Led. Did the portable release and the root-cause work myself |
| Road-feature label placement | Places property-line, curb and sidewalk labels at every sheet-boundary crossing as native dynamic blocks | 123 of 125, 124 of 125 and 104 of 105 labels matched hand placement by type. 772 and 1,122 labels on two packages. Re-run adds zero duplicates | Led |
| Utility markup overlay | Extracts a carrier's buried plant from markup drawings, de-duplicates, trims to the survey, joins broken runs, ties pedestals | Median positional match 0.04 m. 1 of 101 pedestals outside 10 m. Hours per package to minutes | Led |
| Drafting QA checker | 18 rule-based checks for structures and text hiding the route, label pile-ups, dimension strikes and more | Findings clustered and drawn as review circles. Tuning on five drawings cut false positives, for example 16 to 0 on one sheet | Led |
| Notes-to-layout writer | Writes each sheet's construction notes from the workbook into its layout | Fills 90 to 125 layouts in one command. Consumes the workbook the callout tool produces | Led |
| Cover-sheet drawing list | Rebuilds the cover index from sheet title blocks | Previews every change and asks before writing. Handles two title-block styles and continuation tables | Led |
| Exemption-notes extraction | Reads clearance-exemption callouts from the drawing, matches each to its route callouts and street, and fills the exemption schedule with review flags | First sheet: 19 notes extracted, 4 flagged for review | Led |
| Conduit routing | Routes the proposed conduit between the streetline and the curb under utility clearance rules, switching to open trench only where conduit cannot fit | 20 utility clearance rules for two construction methods, an 8-step routing order, 7 modules | Led |

I guided the logic of every tool in this table and approved each one for production rollout. Across the suite that is more than 25,000 lines of AutoLISP, Python and PowerShell, counted from the files on disk.

## What the program established

- **A validation habit.** No tool went out on the strength of a demo. Each one was measured against finished human work, and the limits went into the write-up.
- **A release standard.** Nothing shipped may point at anyone's drive or machine. Each release is a dated folder with the tool, its engine and a guide. Setup is minutes, not an afternoon.
- **A pipeline.** The callout tool fills the workbook, the notes-to-layout writer reads it, and the dimensioning and label tools run on the same sheet boundaries, so a package moves through several tools without rework.
- **Flag, never guess.** Every tool marks what it is unsure of in the drawing or the sheet. Designers trusted the tools faster because the tools said when they were not sure.

## Limits and what is next

- **Time savings are estimates.** The hours figures come from internal comparisons of minutes per sheet, not timed studies. A timed study is the obvious next step.
- **Two tools are the deepest validated.** The callout and take-off tools have the most comparison data. The label and overlay tools were validated on fewer packages.

## What I would tell another lead

Put the designer-to-developer translation at the centre. The developers could build anything that could be stated clearly. Most of the program's progress came from stating things clearly, checking the statement against a real drawing, and only then letting anyone write code.
