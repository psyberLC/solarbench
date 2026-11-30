---
id: sim-pose-action
title: 'Action mode: absolute end-effector pose per step'
track: sim
milestone: v1
priority: core
needs: gpu
size: medium
status: done
owner: psyberLC
depends_on: [sim-obs-channels]
touches:
  - "solarbench/tasks/actions.py"
  - "solarbench/tasks/clamp_env.py"
  - "solarbench/tasks/clamp_env_cfg.py"
  - "solarbench/tasks/__init__.py"
  - "tests/test_actions.py"
  - "docs/tasks.md"
  - "solarbench/oracle/__init__.py"
done_when:
  - "tools/check.sh --gpu"
  - ".venv/bin/python -m pytest -q tests/test_actions.py"
---
## Why
The second rung (R2). Reasoning models emit one target pose per round, not small deltas at 30 Hz.

## What
- `solarbench/tasks/actions.py`: run a `TOOL_POSE` record of `docs/interface.md` as rate-limited steps for the existing IK, under the same joint torque and velocity limits, and write its completion when it arrives, stalls or times out.
- Profile R2 on the bolt task under a task id of its own; existing ids keep their behaviour.
- The oracle, replayed as `TOOL_POSE` records, still succeeds.

## Log
<!-- Owner only. Newest last. Date and sign each entry. -->
- 2026-12-01, claude-code (for psyberLC): done. New task id `SolarBench-T3-ClampTighten-UR16e-R2-v0` (`ClampPoseEnv`); the `-v0` ids are unchanged. `solarbench/tasks/actions.py` holds one `TOOL_POSE` per environment and turns it into the R1 step the task already runs: the commanded pose moves toward the target by at most R1's limits per tick, through the same IK and joint limits. It completes the record as arrived, stalled or timed out, and `DONE` ends the episode. Thresholds are in ASSUMPTIONS M13. The file is pure torch so the CPU-only CI can test it. First written and run on psyberLC's fork, then rebuilt on `contract-harness-catalogue` for this pull request; the runs below are on the rebuilt code.
  - The oracle on the R2 id: `make_oracle` wraps the bolt oracle in `PoseOracle` (`actions.py`), which sends each step it would take as a one-tick `TOOL_POSE` to where that step puts the tool. A unit test holds it to `r1_target`. `touches` grew by `solarbench/oracle/__init__.py` for that one branch (recorded in the claim). The evaluator's part of R2 (the `SELECT` message and `NOP` records as "no command") is in `contract-harness-catalogue`, which holds `scripts/evaluate.py`; the fork's first version of this item changed that file and `solarbench/agents/__init__.py` itself, which made the two claims overlap.
  - `tools/check.sh --gpu` on `e3f128e` (RTX 4060 Laptop, Newton): lint clean, 81 unit tests passed, board ok; bolt tightening oracle 8/8 safe success, 0/8 damage, zero 0/8; connector oracle 8/8 safe success, 0/8 damage, zero 0/8; "all checks passed". `.venv/bin/python -m pytest -q tests/test_actions.py`: 9 passed.
  - Oracle replayed as `TOOL_POSE` records on the R2 id, same commit (dev, 8 episodes, 4 environments): safe success 8/8 (95% CI 67.6%–100%), damage 0/8. Installed torque per episode 16.04, 16.04, 15.98, 16.04, 15.99, 16.06, 16.06, 16.04 N·m, against 16.05, 16.08, 16.07, 16.05, 16.04, 16.04, 16.09, 16.03 N·m for the R1 oracle in the check above (8 environments): within 0.09 N·m. Zero policy on the R2 id: 0/8. The result files record the tree as dirty only because of an untracked link to the shared virtual environment.
  - Free-space waypoints ([probe](https://github.com/psyberLC/solarbench/blob/7bd1c4b99e73f013bf062a754516e4b4da005931/NOTES/probes/probe_r2.py) on the fork, earlier code): moves of 5 cm, and turns of 0.5 rad about the tool axis, arrive within 0.5 mm and 0.005 rad in 22–26 ticks. Not rerun on this branch.
  - Not verified: the replay sends a waypoint every tick, so it shows that the pose path, the wake rule and the records reproduce the R1 trajectory, not that coarse waypoints can do the task. No R2 run on PhysX. No loosening R2 id. The bolt card's line "The evaluator does not hand these to a policy yet" is out of date since `contract-harness-catalogue`; `docs/tasks.md` is append-only, so it is left for its owner.
