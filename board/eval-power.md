---
id: eval-power
title: Set the episode count from a power calculation
track: eval
milestone: v1
priority: core
needs: cpu
size: small
status: done
owner: spartacosan
depends_on: []
touches:
  - "scripts/power.py"
done_when:
  - "python scripts/power.py prints, for 30 and 100 paired episodes, the probability that H2's analysis detects a given rise in safe success"
  - "this item's log records the smallest rise H2's analysis detects with 80% probability at 30 and at 100 paired episodes, for paper-prereg to choose the count from"
---
## Why
H2 is decided by a 95% interval of the paired difference excluding zero, with at least 30 episodes per cell. Nothing in `paper/hypotheses.md` says what difference 30 episodes can detect, so a null H2 would not separate "force feedback does not help" from "too few episodes to see it". A simulation of H2's analysis outside this repository, not yet reproduced here, gave a 47–61% chance of detecting a rise from 10% to 30% at 30 episodes and 95–99% at 100 (range over seed correlation 0 to 0.5, 2,000 simulated experiments each). STEP reports power generally low for gaps under 20 percentage points even at 100 trials [P, supplement Fig. 7] https://arxiv.org/abs/2503.10966

## What
- `scripts/power.py`: simulate H2's own analysis (the same seeds with force off and on, 95% bootstrap interval of the mean paired difference) over a grid of off and on safe-success rates and seed correlations; print the probability of detection for 30 and 100 episodes. Fixed seed; no GPU.
- Put three options to the owner of `paper-prereg`, who chooses before the freeze and records the choice in that item's log: raise the language-model cells to the count the script gives; or keep a cap and stop early with a sequential test, STEP for safe success or N-SCORE for furthest stage reached [P] https://arxiv.org/abs/2603.13616 ; or keep 30 and state in the hypotheses the smallest rise H2 can detect.
- H2 is tested for two models on two tasks. State the correction for testing more than once, or why none is needed.

## Log
<!-- Owner only. Newest last. Date and sign each entry. -->
- 2026-11-30, spartacosan: done. `scripts/power.py` simulates H2's analysis for one task and one model: the same seeds with force off and on, and the 95% percentile-bootstrap interval of the mean paired difference above zero, by the rule of `solarbench.eval.stats.bootstrap_ci` (2,000 resamples, lower bound at index 50). 4,000 simulated experiments per cell, fixed seed, 150 s on a CPU. Checked against `bootstrap_ci` itself on ten samples: it agrees on the eight that are clearly decided (for example 3 gains of 30 never detected, 4 of 30 always) and on the two at the boundary within what 20 orderings can show (2/20 against 9%, 4/20 against 28%).
- Smallest rise detected with 80% probability, by safe success with force off and by the correlation between a seed's two outcomes (0, 0.25, 0.5):
  - **30 episodes:** off 0%: +18 points. Off 5%: +28, +23, +18. Off 10%: +32, +27, +19.
  - **100 episodes:** off 0%: +6 points. Off 5%: +13, +11, +8. Off 10%: +16, +13, +11.
- A rise from 10% to 30% is detected 48%, 59% and 85% of the time at 30 episodes and 94%, 99% and 100% at 100. The figures quoted in Why (47–61% and 95–99%) are reproduced at correlation 0 and at 100 episodes; at correlation 0.5 and 30 episodes this script gives more. Here correlation is the Pearson correlation of the two outcomes, which at 0.5 leaves almost no seed that succeeds only with force off; the outside simulation's model of correlation is not known.
- With no true rise the interval lies above zero in 0–3% of experiments, as a one-sided 2.5% test should.
- **More than one test.** H2 asks for a detection on each of two tasks, by at least one of two models. Under no effect anywhere that happens with probability at most (2 × 0.03)², under 0.4%, so no correction is needed to keep H2's false-positive rate below 5%. The cost is on the other side: with one model responding on each task and independent tasks, H2 is met with the square of the per-task probability, so 80% for H2 needs about 89% on each task.
- **For the owner of `paper-prereg`, three options.** (a) 100 episodes in the cells H2 compares (R2, dial 1.0, force off and on, both models, both tasks: eight cells) and 30 elsewhere; H2 then sees a rise of 6 to 16 points on a task. (b) A cap of 100 with a sequential test, STEP for safe success, stopping early where the answer is clear. (c) Keep 30 and state in the hypotheses that H2 can only see a rise of 18 to 32 points on a task, so a null H2 does not show that force feedback does not help.
