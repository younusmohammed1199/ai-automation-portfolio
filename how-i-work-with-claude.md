# How I work with Claude

I build with Claude Code as my development tool. The design, the rules and the judgement stay with me and the domain experts. Below are my method, the context I give the tool, the prompts that consistently work, and the places I do not let AI decide.

## The loop

```mermaid
flowchart LR
    A[Learn the rules<br/>from experts] --> B[Register inputs<br/>and assumptions]
    B --> C[Diagram of the rule<br/>on a real example]
    C -->|I correct it against<br/>real data| D[I build with<br/>Claude Code]
    D --> E[Evaluate against<br/>ground truth]
    E -->|misses| B
    E -->|passes| F[Release with<br/>a guide and demo]
```

The step that saves the most time is the third one. Before I build a new rule, I have Claude Code draw a diagram of how it reads the rule on a real example. I mark it up, it redraws, and only then do I build. On one project there were 31 of these diagrams. Each one cost minutes and saved a wrong build.

## Context engineering

Long builds fail when each session starts from a slightly different picture of the problem. I keep the picture in files that Claude reads at the start of every session.

| File | What it holds |
|---|---|
| Project instruction file | The goal, the fixed rules, the data rules, the current status, decisions and why, open problems |
| Knowledge base | The domain explained in plain language, with the worked examples the rules came from |
| Input register | Every input, its source document, and any conflict between sources |
| Memory notes | Short facts that must survive between sessions: where things live, what was agreed, what failed before |

On the drafting tool the project instruction file grew to about 640 lines over four months of dated changes. It is the reason a fix in September did not undo a rule agreed in June.

### Example project instruction file

This is a shortened, invented example in the shape I use.

```markdown
# Duct take-off tool

## Goal
Measure proposed duct and cable in the drawing and fill the take-off sheet.
Every number must trace to geometry a reviewer can click.

## Fixed rules (from the senior estimator, do not change without asking)
- Count only the design inside the take-off window. The drawing holds copies.
- A cable that stops within 14 m of equipment connects to it. Add the gap.
- Arcs and splines count. Sample them, never skip them.
- An unlabelled branch takes the size of the longest labelled run at its junction.
- A leader that does not touch a duct is a WARNING with its distance. Never guess.

## Data rules
- Source drawings and workbooks are read-only. Work on copies.
- Client data never leaves this machine.

## Status (2026-08-24)
- Job A verified: duct within 0.1% of manual, cable allowances exact.
- Job B verified. Blind run under a neutral file name reproduces it.
- Job C runs end to end, not yet checked against a manual sheet.

## Decisions
- 2026-07-19: write lengths at 2 decimals. 1 decimal lost 4 cm in the total.
- 2026-08-17: match the two drawing views by equipment label, then snap.
  A single fixed offset failed because the views drift.

## Open
- Pull box rule near driveways: waiting on estimator's answer.
```

## Prompts that consistently work

- **"Show me your understanding as a diagram on this example before you build anything."** It catches misread rules before they become code.
- **"Find the cause. Do not change any code."** It stops a symptom from being patched while the real problem survives. This is how a run with 795 duplicated dimensions was traced to stray frames in the drawing file, not the tool.
- **"Write every assumption into the register with its source."** It makes conflicts between documents visible instead of silently resolved.
- **"When unsure, flag it in the output. Never guess."** Experts trust a tool faster when it says what it does not know.
- **"Report the misses as well as the hits."** It keeps evaluation honest and points at the next fix.

## Evaluation

I do not present an AI-built result until it has been checked against something independent.

| Project | Ground truth | Result |
|---|---|---|
| Drafting workflow | A designer's finished 54-sheet package | 97% callout parity, 99.1% length agreement |
| Quantity estimation | The estimator's manual take-off, then a blind run on a second job | Within 0.1%, blind run reproduced |

## What I do not hand to AI

- **The domain rules.** They come from the experts. Claude helps me state them precisely.
- **The release decision.** A person checks the evaluation and decides.
- **Anything that would publish client data.** Data rules sit at the top of every project instruction file.
- **Machine learning where a rule will do.** Where every number must be traceable, the tools are deterministic code that I build and verify. That is why a reviewer can click any figure and see where it came from.
