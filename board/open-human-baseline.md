---
id: open-human-baseline
title: A person driving the robot through the same interface
track: eval
milestone: open
priority: core
needs: gpu
size: large
status: todo
owner: ""
depends_on: []
touches: []
done_when:
  - "result files for at least three people on one task, on held-out seeds, each marked as a person's entry"
  - "the write-up says what the person was shown that a model is not, if anything"
---
## Why
A model's distance from the oracle mixes two things: what the model cannot do, and what the interface lets nobody do. A person given the same observations and the same commands separates them. No baseline here does.

## What
- A way for a person to act as the policy: the same channels, the same commands, the world waiting while they decide.
- Practice on the development seeds; the score comes from held-out seeds the person has not seen. Report each person, not a mean.
- A result file has no way to mark a person's entry today. That is a change to the result-file contract and goes through its own `contract` item first.

## Log
<!-- Owner only. Newest last. Date and sign each entry. -->
