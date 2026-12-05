# Utility take-off automation

**Role:** owner and builder. **Period:** July to September 2026. **Stack:** AutoLISP, Visual LISP, PowerShell, headless AutoCAD, Excel automation.

## Summary

Designers of electrical distribution jobs measured every duct and cable run by hand and typed the lengths into a take-off sheet. This tool reads the design drawing, measures the proposed work and fills the sheet. On the first verified job it measured 1,643.85 m of duct against a manual figure of 1,642.9 m.

## The problem

A take-off sheet lists what the civil crew will build: metres of directional drilling by duct size, metres of underground cable, and an allowance at every pull box, transformer and riser. Each row was measured in CAD and typed in, for example "pull box 1 to front of house 67, 180.4 m".

The drawing makes this harder than it sounds:

- The design appears **four times** in model space, including separate civil and electrical views. Summing everything on the duct layer counts it several times over.
- Cables are drawn with gaps of 2 to 8 m where they meet equipment symbols.
- Some runs are arcs and splines, not straight polylines.
- Duct types are written in callout boxes connected by leader lines, and some branches have no callout.
- Proposed and existing plant share layers.

## What I built

The designer runs one command in AutoCAD. The tool reads the drawing directly, with no export step, and produces:

- the filled take-off workbook, with the original backed up first;
- a CSV and a plain-text report listing every measured run;
- numbered markers and highlight polylines in the drawing, so a reviewer can click any row's geometry.

```mermaid
flowchart LR
    A[Design drawing] --> B[Find the design window]
    B --> C[Classify<br/>proposed or existing]
    C --> D[Build topology<br/>nodes and runs]
    D --> E[Read duct size<br/>from callouts]
    E --> F[Measure<br/>and add allowances]
    F --> G[Take-off workbook]
    F --> H[CSV and report]
    D --> I[Numbered markers<br/>in the drawing]
```

A PowerShell runner drives AutoCAD's headless console for testing. It writes the run configuration, takes a one-time backup of the drawing and the workbook, and checks that nobody has the drawing open.

| Part | Size |
|---|---|
| Duct engine | 1,257 lines of AutoLISP |
| Cable engine | 2,297 lines of AutoLISP |
| General engine for new jobs | 3,155 lines of AutoLISP |
| Runners and test kit | 661 lines of PowerShell |

## Hard problems

### Counting the design once

The first engine used a fixed window around one copy of the design. The general engine finds the windows itself by clustering linework spatially and keeping clusters with enough length to be a real design view.

### Topology from loose ends

Piece endpoints are clustered into nodes. Pieces are chained through plain two-way nodes into runs, and runs break at junctions and equipment. A deterministic depth-first walk numbers the markers, so the same drawing always gives the same numbering. The [take-off demo](../demos/network_takeoff/) shows the chaining on invented data.

### Reading duct type from callouts

A callout is a block with text such as "3-64". The leader arrowhead is snapped to the nearest duct and the tail to the nearest callout box. Some callouts are nested inside other blocks with their text split into fragments, so the engine descends up to four levels of nesting and reassembles the string. An unlabelled branch is folded into the longest labelled run at its junction. A leader that does not touch any duct is reported as a warning, with its distance, and is not guessed.

### Coverage

Three fixes turned a plausible total into a correct one:

- Run ends are extended to the equipment insertion point when the cable stops short of the symbol.
- Arcs and splines are sampled. Skipping them had been silently dropping about 480 m of drawn cable.
- A pull box cuts only the cable that actually passes through its symbol, not a cable a few metres away.

### Matching the civil view to the electrical view

Cable allowances depend on how many cables enter each piece of equipment, which is only shown in the electrical view. The two views are offset by a distance that drifts across the drawing, so a single shift does not align them. The engine matches sections by shared equipment labels first and then snaps locally. On the verified job all 19 equipment IDs matched.

### Excel that can be re-run

Runs are idempotent: the tool recognises rows it wrote earlier and replaces them. It writes values only and never edits a formula. Two details came from failures:

- A merged cell in the template silently swallowed every write to its row, so the tool unmerges those bands first.
- Lengths are written at two decimals because rounding to one decimal cost 4 cm in the total.

## Results

**First job, duct**

| Measure | Manual | Automated | Difference |
|---|---|---|---|
| Total duct | 1,642.9 m | 1,643.85 m | +0.06% |
| Duct type 3 | 1,163.9 m | 1,163.18 m | -0.06% |
| Duct type 4 | 479.0 m | 476.72 m | -0.48% |

Row by row, 19 of 21 paired rows are within 0.5 m of the manual figure. The mean difference is 0.26 m and the largest is 1.21 m. The tool also isolated a 3.95 m span of a third duct type that the manual sheet did not list separately.

**First job, cable**

| Measure | Result |
|---|---|
| Equipment allowances | 188 m, the same as the designer's manual figure |
| Cable length | 2,120.56 m against about 2,128 m manual (-0.35%) |

**Second job**

| Measure | Manual | Automated | Difference |
|---|---|---|---|
| Drilling, 64 mm duct | About 2,135 m | About 2,133 m | About -0.1% |

The second job was then run blind: the same drawing under a neutral file name, with no job-specific settings. The tool found the design windows itself and reproduced the verified results line for line.

## Limits

- **Two jobs are verified.** A third job runs end to end but has not yet been checked against a designer's manual take-off.
- **No timing study.** I have not measured the hours saved, so this page does not claim a figure.
- **Legacy path.** The first job still runs through its original engine, kept frozen because its results are verified. New jobs use the general engine.

## My role

I own this tool end to end. I supplied the take-off rules and the corrections, built it using AI-assisted development tools, and verified every result against the manual sheets and the drawing. Each rule was reviewed as a diagram before it was built, 31 diagrams in all. Development ran through about 500 AutoCAD sessions over 24 days, 288 of them headless. The method is documented in a knowledge base, and the tool ships with a production guide and a tester kit.
