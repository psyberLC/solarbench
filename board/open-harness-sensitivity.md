---
id: open-harness-sensitivity
title: How much the harness moves a model's score
track: eval
milestone: open
priority: core
needs: gpu-large
size: large
status: todo
owner: ""
depends_on: [agents-endpoint]
touches: []
done_when:
  - "safe success for one model on one task under at least three harness variants fixed in advance, on the same held-out seeds, in one table"
  - "the spread is reported beside the main result for that model"
---
## Why
Each model is driven through one adapter with one fixed prompt set, and `paper/hypotheses.md` lists that as a threat: no claim is made about the best achievable prompt. Until the spread is measured, nobody can say how much of a score belongs to the model and how much to the way it was asked.

## What
- One model, one task, the same seeds. Change one thing at a time: the wording of the body description and the work order, how the readings are written out, whether earlier rounds stay in the context.
- Choose the variants on the development seeds and fix them before any held-out run.
- Every variant's settings go in its result file, so the rows can be told apart.

## Log
<!-- Owner only. Newest last. Date and sign each entry. -->
