# Dimensioning tool: release and root cause

**Role:** program lead for the tool. A developer on my team wrote the engine under my direction. **Period:** August to September 2026. **Stack:** AutoLISP, Python, DXF.

## Summary

The auto-dimensioning tool dimensions fibre-optic construction drawings: the proposed conduit against curbs, property lines, existing utilities and street furniture. It is a Python engine of about 8,000 lines with an AutoCAD front end, built by a developer on my team from rules we agreed sheet by sheet. It worked on its author's machine and nowhere else. I turned it into a portable release the whole team could install in two minutes. Later I traced a run that duplicated half its dimensions to a fault in the drawing file, not the tool.

This page covers the two pieces I did with my own hands.

## Part 1: making it portable

### The problem

The front end held a hard-coded path to the author's own user folder. On any other machine the tool crashed with a bare type error that gave no hint of the cause.

### What I changed

- **No fixed paths.** Nothing in the shipped files refers to a drive, a user folder or a machine.
- **Engine discovery.** At run time the front end looks for the engine beside its own file, then in the drawing's folder, then in a location remembered from an earlier pick. If all three miss, it opens a browse dialog once and remembers the answer.
- **A recovery command.** A new command lets a user point the tool at the engine by hand if the two files get separated.
- **Working files kept out of the way.** Scratch files go to the user's temporary folder, so nothing is written beside the tool or the drawings.
- **A release format.** Each release is a dated folder with the front end, the engine and a one-page guide: setup, commands, how discovery works and what to do when it fails.

```mermaid
flowchart TD
    A[Run command] --> B{Engine beside<br/>the tool file?}
    B -->|yes| G[Run]
    B -->|no| C{"In the drawing's<br/>folder?"}
    C -->|yes| G
    C -->|no| D{Remembered<br/>from last time?}
    D -->|yes| G
    D -->|no| E[Browse once<br/>and remember]
    E --> G
```

### Result

Setup is about two minutes per person: copy the folder, install one Python package, load one file.

## Part 2: 795 duplicate dimensions

### The symptom

A whole-drawing run produced 1,606 dimensions. About half were near-copies of the others, offset by roughly 0.7 m. It looked like a bug in the placement pass.

### The investigation

The ground rule was to find the cause without changing code. The evidence showed three things:

- There were 260 duplicate pairs.
- Every pair had one member inside a real sheet boundary and one inside the same extra boundary.
- That extra boundary was a closed outline roughly 1.0 km by 1.5 km, far larger than any sheet. The drawing held 8 of them, laid out like map tiles on the same layer the tool uses for sheet boundaries.

The tool treats any closed outline on that layer as a sheet. One of the 8 tiles covered the work area, so the tool dimensioned the entire corridor a second time as one giant sheet. That single tile accounted for 795 of the 1,606 dimensions.

### The outcome

- **Verdict:** a drawing-file issue. The tool behaved exactly as its rules say.
- **Fix for the file:** move the 8 frames off the boundary layer, clear the run and repeat it.
- **Proposed hardening:** the engine already rejects oversized open outlines. Applying the same size limit to closed ones is a one-line change. It is documented as an optional change and has not been applied yet.
- **Follow-up:** the same pattern appeared in a second drawing within days, which is the case for applying the hardening.

## What this shows

- I can pick up a team member's code and ship it.
- I look for the cause before reaching for a code change. Patching the placement pass would have hidden a problem that was going to recur.
- I write down what I find, so the next occurrence takes minutes to recognise.
