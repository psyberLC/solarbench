---
id: sim-mc4-insert-margin
title: 'Connector: a one-tick hold before insertion jams plugs that start 0.75–0.8 mm off the axis'
track: sim
milestone: v1
priority: core
needs: gpu
size: small
status: todo
owner: ""
depends_on: []
touches:
  - "solarbench/oracle/mc4_oracle.py"
  - "docs/tasks.md"
  - "ASSUMPTIONS.md"
done_when:
  - "tools/check.sh --gpu"
  - "a table in this item's log: connector oracle success against the plug's offset from the sleeve's axis when insertion starts, with and without a one-tick hold before it, on at least 64 dev episodes"
  - "the oracle's realign threshold is set from that table and recorded in ASSUMPTIONS.md, or the connector card in docs/tasks.md lists the margin as a known gap"
---
## Why
On a contributor's fork, a policy let a language model order the connector oracle's own phases ([report](https://github.com/psyberLC/solarbench/blob/7bd1c4b99e73f013bf062a754516e4b4da005931/NOTES/SKILLS_REPORT.md), section 1).

- **The setup.** That version held the robot still for one tick at each phase boundary while the model was asked. With a fixed plan on 64 dev episodes and 16 environments, it got 63/64.
- **What failed.** Every insertion that failed began 0.75–0.8 mm off the sleeve's axis and caught the rim of the mouth.
- **Why it is marginal.** The oracle's realign phase hands over to insertion on the first tick the lateral offset is under 0.8 mm (`mc4_oracle.py`, phase 6). The offset swings between about 0.1 and 0.9 mm.
- **Without the hold.** The same plan with no hold, which is exactly the oracle, got 64/64, and its insertions from 0.78–0.8 mm off all latched.
- **In the comparison runs.** In 32-episode runs with one environment, the held version lost 2 episodes (fixed plan) and 3 (model), each with the insertion ending unlatched. With the hold removed, it lost none (31/31 and 32/32 valid).

So the oracle succeeds near the edge of its threshold only because it keeps moving. A policy that pauses at that moment, such as a model asked between skills, a slower controller, or a future R3 skill runner on the connector, fails there. Whether the threshold should be tighter, or the insertion should wait for a settled offset, is a controller choice to make from measurements.

**Not verified.** These are exploratory runs on development episodes. The probe outputs were scratch files and were not kept.

## What
- **Measure the margin.** Find success against the starting offset, with and without a one-tick hold before insertion.
- **Act on it.** Set the realign threshold, or a settle condition, from that table and record it in ASSUMPTIONS.md. Otherwise, list the margin as a known gap on the connector card.

## Log
<!-- Owner only. Newest last. Date and sign each entry. -->
