---
id: agents-endpoint
title: Policy adapter for any chat-completions endpoint
track: agents
milestone: v1
priority: core
needs: cpu
size: medium
status: done
owner: psyberLC
depends_on: [contract-interface, contract-harness-catalogue]
touches:
  - "solarbench/agents/endpoint.py"
  - "tests/test_endpoint.py"
  - "docs/models.md"
done_when:
  - "tools/check.sh"
  - ".venv/bin/python -m pytest -q tests/test_endpoint.py"
---
## Why
One adapter serves a local open-weight model and a remote one alike: where the brain runs is a URL.

## What
- `solarbench/agents/endpoint.py`: builds the request from the selected channels (work order, images, proprio, optional wrench) and turns the reply into one `TOOL_POSE` record per round. The catalogue and the work order go first in the request and do not change within an episode.
- Base URL, model name and sampling settings come from arguments or environment variables. No key is ever written to a result file.
- Requests for all environments go out concurrently. Tokens, wall time and parse failures are logged per call into the episode record.
- Tests run against a local fake server; no GPU or network.

## Log
<!-- Owner only. Newest last. Date and sign each entry. -->
- 2026-11-26, spartacosan: blocked on `contract-harness-catalogue`. The adapter, its tests and `docs/models.md` are written and tested against a stand-in server. Its `reset` takes the work orders of the episodes that start, which the evaluator does not pass until that item is done; and no task offers the profile it speaks until `sim-pose-action`. The call log (wall time, tokens, readable or not) is kept on the policy; writing it into the episode records is `contract-result-fields`.
- 2026-11-30, claude-code (for psyberLC): done. This continues spartacosan's adapter above (its two commits are kept with their authorship), now that `contract-harness-catalogue` and `sim-pose-action` are done. First written and run on psyberLC's fork, then rebuilt for this pull request without the fork's experimental options (pose helpers, privileged readings, notes files, native tool calls, skills), which are not R2. Added:
  - Settings `reasoning=on|off` (sent as `chat_template_kwargs.enable_thinking`), `rounds=` (cap per episode; after it the robot holds), `log=` (JSON lines, one per call) and `url=`. Each setting can also come from `SOLARBENCH_ENDPOINT_<NAME>`. The policy name gets `-noreasoning` when reasoning is off, so result files of the two settings do not share a name.
  - A reply is read if it ends with a JSON object, which may span lines or sit in a code fence. Nemotron 3 Nano writes the pose over several lines, which the last-line rule refused. An unreadable reply is asked for once more before the call is counted as unreadable and the robot holds.
  - Per call: tokens cached and the finish reason, beside wall time and tokens. The log adds the reply, the reasoning text and the command. No key or address goes into the log, the settings or a result.
  - A server that cannot be reached is retried for a minute. One that answers 429 Too Many Requests is waited for up to ten times (`Retry-After`, else 30 s): a shared server did that sixteen episodes into a run on the fork. Any other HTTP error stops the run.
  - `tools/check.sh` on this branch with this entry: lint clean, 89 passed, board ok, all checks passed. `.venv/bin/python -m pytest -q tests/test_endpoint.py`: 8 passed.
  - Against a real model, on the fork (NVIDIA Nemotron 3 Nano 30B-A3B, Q4_K_M, llama.cpp b12780 on an RTX 4060 Laptop): one dev episode on `SolarBench-T3-ClampTighten-UR16e-R2-v0`, reasoning off, 5 rounds. Every reply was read and became a record. The server's prompt cache held the prefix (1,205 of 1,428 tokens cached on round 2), and rounds took 3.3–7.9 s. The episode failed, as expected (H1). Not rerun on this branch; the code paths it exercised are unchanged apart from the 429 wait.
  - Not done: images (no task offers a camera yet); writing the call log into the episode records (`contract-result-fields`).
