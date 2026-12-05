# Route callout and construction-notes automation

**Role:** owner and builder. **Period:** May 2026 to present. **Stack:** AutoLISP, Visual LISP, PowerShell, DXF, Excel automation.

## Summary

A fibre-optic permit package took a designer 15 to 19 hours of repetitive drafting. This tool does the same work in about an hour. On a 54-sheet comparison with a designer's finished package it placed 368 callouts against the designer's 358 and measured 6,038 m of route against 6,094 m.

## The problem

A permit package is split into sheet areas. The reference package has 58 of them. For every sheet a designer had to:

1. Place a numbered callout at every end, bend and junction of the proposed conduit and trench route.
2. Number the callouts consecutively by walking the route.
3. Fill a construction-notes workbook, one row per span: from callout, to callout, length, duct count and type, and construction method.

That is 15 to 20 minutes per sheet. The errors are predictable: a number skipped in the walk, a length read by eye, a 7-way duct counted as a 15-way, wording that drifts between sheets.

## What I built

The designer loads one file, runs one command, picks the sheet boundary and types the sheet number. The tool places the callouts and fills the workbook. A batch command does every sheet in a package from a single pick.

```mermaid
flowchart LR
    A[AutoCAD drawing] -->|export| B[DXF file]
    B --> C[Analysis engine<br/>PowerShell]
    C --> D[Callouts, spans<br/>and duct counts<br/>CSV]
    D --> E[Placement<br/>AutoLISP]
    E --> F[Numbered callouts<br/>in the drawing]
    D --> G[Workbook writer<br/>PowerShell and Excel]
    G --> H[Construction-notes<br/>workbook]
```

| Part | Job | Size |
|---|---|---|
| AutoCAD front end | 8 commands. Exports the drawing, imports the callout block from a library file, places and scales the callouts | 1,716 lines of AutoLISP |
| Analysis engine | Parses the DXF, builds the route graph, numbers the callouts, measures spans, counts ducts | 850 lines of PowerShell |
| Workbook writer | Attaches to the open workbook and fills the right sheet | 216 lines of PowerShell |

There are no third-party libraries. The DXF parser is hand-written and streams the file, which matters when one drawing export is 53 MB and 6.3 million lines.

## Hard problems

### A route graph from real drafting

Drawings are not clean. A straight run is often two polylines that happen to touch. A side street joins the main run in the middle of a segment. Three lines that should meet at a point miss each other by a metre.

- Vertices that join two collinear pieces are treated as pass-throughs, so a drafting break does not get a callout.
- Bends count only above a turn threshold.
- Endpoints that cluster within a few metres collapse into one junction when three or more distinct runs meet there.
- Lengths are clipped to the sheet boundary with point-in-polygon and segment intersection tests, and arcs are measured from polyline bulge values.

### Numbering the way a designer walks

The walk starts at the westernmost end of the route and always takes the straightest unvisited continuation. At a dead end it jumps to the nearest unfinished point, so one side of the road is finished before the walk crosses over. The [route numbering demo](../demos/route_numbering/) shows this logic on invented data.

### Placing callouts where they can be read

Each callout tip sits just off the route, perpendicular to it. Candidate positions are rejected if the callout would leave the sheet boundary or sit on a conduit. The rest are ranked by what they would cover, in priority order: text, conduit, dimensions, other blocks, other callouts. The search covers a narrow arc first and falls back to a full-circle sweep.

### Counting ducts through nested blocks

Duct lines live inside blocks that are nested inside other blocks, each with its own position, rotation and scale. The engine descends the nesting, composes the transforms, removes coincident duplicates, and chains the pieces with union-find. A direction test separates a duct that continues from one that forks.

### Writing into a workbook someone has open

The workbook is live, shared and full of formulas.

- The tool attaches to the open workbook and writes values only. It never overwrites a formula cell.
- After a run against an unexpected template variant damaged a sheet, I added a layout signature check. The tool now refuses any template it does not recognise.
- It detects read-only copies and cleans up orphaned Excel processes.

### Two debugging stories

- **Intermittent wrong answers.** Duct alignment failed on some runs and not others. The cause was a type-inference quirk in Windows PowerShell 5.1 inside a small coordinate helper. Fixing it took runtime errors from about 40 to 0.
- **A machine that would not run it.** On a locked-down workstation the tool died with an object error. The scripting shell it used to launch PowerShell was disabled by policy. I added a fallback that launches through a batch file and waits on a sentinel file.

## Results

Validation compared the tool with a designer's finished package, sheet by sheet.

| Measure | Result |
|---|---|
| Sheets compared | 54 |
| Callouts placed | 368 by the tool, 358 by the designer (97% parity) |
| Sheets with exactly the designer's callout count | 42 of 54 (78%) |
| Sheets within one callout | 50 of 54 (93%) |
| Total route length | 6,038 m by the tool, 6,094 m by the designer (99.1%) |
| Median error in a sheet's total length | 0.85% |
| Duct type agreement | 92% |
| Sheets accepted after engineer review | 49 of 54 (91%) |
| Errors found in the designer's own work | 3 |

Time, from the internal comparison:

| | Manual | Automated |
|---|---|---|
| Per sheet | 15 to 20 minutes | About 1 minute |
| Per 58-sheet package | 15 to 19 hours | About 1 hour |

The time figures are estimates, not stopwatch timings.

## Limits

- **Span lengths are weaker than totals.** Sheet totals agree closely, but individual spans differ from the designer's by a median of 2 m. The tool and the designer do not always break the route at the same points.
- **Strict scoring is lower than reviewed scoring.** 35 of 54 sheets passed an automatic comparison with no human judgement. The 91% figure is after an engineer reviewed the differences.
- **A designer still checks every sheet.** The tool writes review flags where it is unsure, for example where ducts may be over-counted.

## My role

I own this tool end to end. I wrote the placement and numbering rules from how designers do the work, built it using AI-assisted development tools, tested every change in AutoCAD on real packages, built the comparison against the designer's package, and prepared the internal results presentation. I released version 1.0 to the design team in July 2026. The tool has had more than a dozen dated updates, including a batch mode, support for a second workbook template and support for regional permit sheets.
