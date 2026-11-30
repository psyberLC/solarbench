---
id: open-rl-baseline
title: A reinforcement-learning policy that does one task to specification
track: agents
milestone: open
priority: core
needs: gpu
size: large
status: todo
owner: ""
depends_on: []
touches: []
done_when:
  - "a rankable result file for a learned policy on one task, on held-out seeds, with its training configuration and wall time recorded"
  - "the result is reported whatever it is, with the failure labels if it fails"
---
## Why
The benchmark swaps the brain, and the only learned brain run so far is one short reinforcement-learning run on the connector, which fails the task. Whether these tasks can be learned at all within the robot's real limits is the first thing a reader from robot learning will ask, and nothing here answers it.

## What
- Train on the development seeds only, on either task, starting from the registered training configurations (`solarbench/tasks/clamp_ppo_cfg.py`, `solarbench/tasks/mc4_ppo_cfg.py`).
- No physical value changes to make training easier. If the reward is shaped, say with what.
- Evaluate with `scripts/evaluate.py` on the held-out seeds. A policy that reads the privileged observation is a privileged row and is never ranked against a sensor-only one.

## Log
<!-- Owner only. Newest last. Date and sign each entry. -->
