---
id: sim-skill-partial-seat
title: 'Guarded skills: say when a socket is on the head but not seated, and what finishes seating it'
track: sim
milestone: v1
priority: core
needs: gpu
size: small
status: todo
owner: ""
depends_on: [sim-guarded-skills]
touches:
  - "solarbench/tasks/skills.py"
  - "tests/test_skills.py"
  - "docs/tasks.md"
done_when:
  - "tools/check.sh --gpu"
  - "on bolts where the socket stops short of engagement depth, the seating skill's completion gives how far on the socket is and the skill's description says what can finish seating it; a unit test shows the completion"
  - "a scripted sequence of skill calls on dev episodes 0–31 of the bolt reaches at least the safe successes of the oracle on the same episodes"
---
## Why
On a contributor's fork, closed-loop skills for the bolt (`seat`, `tighten_to`, `unload`, `retract`) were driven by a fixed script and by a language model ([report](https://github.com/psyberLC/solarbench/blob/7bd1c4b99e73f013bf062a754516e4b4da005931/NOTES/SKILLS_REPORT.md), sections on the 32-episode comparison and section 2). The skills are profile R3, which is not in the interface yet.

- **The skills.** `seat` turned the socket under a light press until it counted as seated, or gave up after 10 s. `tighten_to` turned under a firmer press, following the sensed sideways force.
- **What happened.** On 6 of 32 dev bolts (episodes 9, 13, 16, 17, 18, 29), `seat` ended "not seated". The socket was on the head, wedged 1.9–2.2 mm onto the hex corners (`engaged` needs 2.5 mm).
- **What finished it.** The script ignored the message and called `tighten_to`, which finished seating every one of them: 32/32 safe. The model often took the message at face value and tried again, which cost time.
- **After a fix on the fork.** `seat` now gives up after searching 75°, which is more than every successful seat needed (at most 56°) and more than the hex's 60° period. It says how far on the socket is, says when it is likely wedged, and says that `tighten_to` can finish seating. With that, the script still got 32/32, and the wedged bolts released 1.0–4.5 s sooner. A model was not rerun with the fix.

`sim-guarded-skills` will meet the same bolts. A model can only choose well if a skill's completion tells it the difference between "missed the head" and "on the head, not seated".

## What
- **The completion.** The seating skill's completion reports the depth reached when it stops short of engagement depth, and flags a likely wedge (a search longer than the hex period with the socket on the head).
- **The description.** The skill's description says which skill can finish seating.
- **The task card.** Add a line to the bolt card on what a partial seat looks like to a policy.

## Log
<!-- Owner only. Newest last. Date and sign each entry. -->
