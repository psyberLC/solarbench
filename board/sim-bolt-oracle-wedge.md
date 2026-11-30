---
id: sim-bolt-oracle-wedge
title: 'Bolt oracle: a socket wedged on the hex corners turns the bolt into the window without engaging'
track: sim
milestone: v1
priority: core
needs: gpu
size: small
status: todo
owner: ""
depends_on: [sim-pose-action]
touches:
  - "solarbench/oracle/clamp_oracle.py"
  - "ASSUMPTIONS.md"
done_when:
  - "tools/check.sh --gpu"
  - "the oracle on SolarBench-T3-ClampTighten-UR16e-v0 and on its R2 id, dev split, 32 episodes, Newton, with --num_envs 1 and with --num_envs 16: dev episodes 13 and 18 are safe successes in all four runs, or this item's log says why not"
---
## Why
On a contributor's fork, the oracle lost dev episodes 13 and 18 of the bolt in all three one-environment runs: 30/32 once, 17/19 twice ([report](https://github.com/psyberLC/solarbench/blob/7bd1c4b99e73f013bf062a754516e4b4da005931/NOTES/SKILLS_REPORT.md), section 3). The runs were on `SolarBench-T3-ClampTighten-UR16e-R2-v0`, where the oracle sends each step as a one-tick `TOOL_POSE`. The oracle and the bolt were the code on main.

- **What happened.** The socket came down only 1.9–2.2 mm onto the hex and wedged on the chamfered corners. A seated socket sits at about 5 mm, and `engaged` needs 2.5 mm. From there it turned the bolt at 0.7–1.0 N·m, the bolt's running torque, under the seat phase's 2 N·m guard.
- **How the episode ended.** The seat phase timed out after 10 s, and the turn phase tightened to 16.09 N·m, inside the window. The episode then ran its full 30 s without `engaged` ever counting. The evaluator is right not to count it.
- **With 16 environments** the same episodes were safe successes, with the socket about 5 mm on whenever the bolt turned. Why one environment changes the outcome is not known. A probe showed the arm's target starts each episode on the tool, so it is not a stale target.

**Not verified.** These are exploratory runs on development episodes, and the fork's probes kept no output files. Nobody has tried the R1 id or main.

## What
- **Reproduce first.** Run the oracle on dev episodes 0–31, on the R1 and R2 ids, with 1 and 16 environments.
- **Detect the wedge.** The seat phase ends on `engaged` or after 10 s. A socket that turns the bolt at running torque while short of engagement depth passes neither. Detect it (the bolt turning while not engaged, or a search longer than the hex's 60° period with the socket on the head), then lift and reseat. This is a controller choice, so record it in ASSUMPTIONS M11.
- **The environment count.** Why the number of environments changes the outcome is the question of `audit-invariance`. Put what is found in its log as well.

## Log
<!-- Owner only. Newest last. Date and sign each entry. -->
