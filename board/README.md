# The board

One file per piece of work. This is how people and agents work on the repository at the same time without colliding, and how anyone can see what is done, what is open and who holds what.

```bash
python tools/board.py next     # what you could start now on this machine, smallest first
python tools/board.py          # status: what is ready, what is waiting, who holds what
python tools/board.py check    # validate; fails if your item touches files another claimed item holds
```

## Where to start
The board holds everything from an hour of reading to an open research question. This is a reading order by what you have to give, with one line on what each item asks of you. It is not the status: `python tools/board.py` says what is taken or done, and each item's own file says exactly when it is finished.

**An hour or two, no compute.** Reading carefully and writing it down.
- `sources-check`: open every cited datasheet and standard and confirm the number is still there.
- `field-watch`: add this week's relevant results to the [map of the field](../docs/field.md).
- `deps-watch`: read the simulator stack's release notes for anything that touches contact or friction.
- `eval-own-entries`: write down how the maintainers' own entries are made.
- `paper-validity`: one paragraph on what a score here lets a reader claim, with the work each design choice rests on.

**An afternoon, with a laptop or one GPU.** Small and checkable.
- `audit-cross-gpu`: run the oracle on your card and add its row. The quickest way to contribute a result.
- `audit-degenerate`: policies that do nothing useful must score nothing.
- `audit-invariance`: the score must not move with the time step or the batch size.
- `specs-trace`: a test that every physical value names a source.
- `contract-result-fields`, `contract-rankable`: make a result file say how it was made.
- `atlas-coverage`, `eval-tracker`: two figures, from data that is already here.
- `sim-fast-friction-guard`, `infra-throughput-figures`, `infra-fork-claims`: loose ends with a clear finish.

**About a day.** Builds something others will use.
- `audit-readback`: prove that every configured physical value reached the engine.
- `assets-enclosure`: an enclosure with a hinged door and a latch, from datasheet values.
- `sim-cameras`, `sim-difficulty-dial`: images for models that see, and the dial that turns a pass or fail into a margin.
- `atlas-second-coder`, `atlas-sources`: code the task list independently, or fill the subsystems it is missing. No compute, and it takes judgement.
- `specs-keys`, `infra-container`, `infra-open-robots`: make sources resolvable by a script, and make the benchmark run on a cluster and from openly licensed robot models.

**Several days, on the way to the first experiment.**
- `sim-ur-connector`: the connector on the arm, so one body does both tasks.
- `sim-door-task`: opening an enclosure, the most common contact skill in the atlas.
- `sim-guarded-skills`, `agents-skill-tools`: the rung where a model says what to do and how hard.
- `agents-serve`, `eval-v1-matrix`: serve the models and run the matrix. Needs a large GPU or a cluster.

**Open questions.** Larger tracks where taste matters more than hours. Whoever takes one cuts it into items first.
- *Understanding:* `open-backend-gap` (why two physics engines disagree on tight contact), `open-harness-sensitivity` (how much of a score is the way the model was asked), `open-human-baseline` (what the interface lets anybody do), `open-body-screen` (which robots can physically do each task, with no policy at all).
- *Compute:* `open-rl-baseline` (can these tasks be learned at all), `open-vla-baselines`, `open-hidden-split`.
- *Scope:* `open-task-families`, `open-contact-sensing`, `open-carry`, `open-humanoid-base`, `open-fleet-interface`, `open-asset-catalogue`.
- *Real hardware:* `assets-measure-bolt` and `assets-measure-connector` (an hour each with a real part and an instrument), `open-real-arm` (the test that says whether any of this holds).

If what you want to do is not here, add an item for it in a pull request of its own.

## An item
```yaml
---
id: sim-obs-channels            # equals the file name
title: ...
track: sim                      # contract | field | atlas | assets | sim | audit | agents | eval | paper | infra
milestone: v1                   # v1 = the first experiment; open = a larger track anyone can take; ongoing = repeats
priority: core                  # core | stretch
needs: gpu                      # none | cpu | gpu | gpu-large | bench (see below)
size: medium                    # small = an hour or two; medium = about a day; large = several days
status: todo                    # todo | doing (on its own branch only) | blocked | done
owner: ""                       # the accountable person's handle; agents work under a person
depends_on: [contract-interface]
touches: [...]                  # every path the work may change (globs)
done_when: [...]                # commands that pass, or observations a reviewer can make
---
## Why      one or two sentences
## What     the work, as checkable statements
## Log      owner only, newest last, dated and signed
```

| `needs` | Means |
|---|---|
| `none` | Reading, writing and web access. No code is run |
| `cpu` | Runs code and tests; no GPU |
| `gpu` | One NVIDIA GPU with 8 GB or more |
| `gpu-large` | 48 GB or more of GPU memory in total, for serving large models or long sweeps |
| `bench` | A real part and a measuring instrument |

**Repeating items** (`milestone: ongoing`, with `repeat: weekly` or `monthly`) are never done. Each pass is one claim and one pull request that updates the files, adds a dated line to the item's log, and sets `status: todo` and an empty `owner` again before it merges.

**Open items** start with an empty `touches`. Whoever takes one fills it in as the first step, and splits the work into smaller items if it is large.

## Rules
1. **Claim before you start.** Fork the repository, create a branch named exactly after the item id, set `status: doing` and `owner:` in the item's file, commit that as `board: claim <id>`, push it to your fork and open a draft pull request. The earliest open pull request for an item holds it; a later one fails its check and is told who does. Then run `python tools/board.py check`.
   ```bash
   git switch -c sim-obs-channels origin/main
   # edit board/sim-obs-channels.md: status: doing, owner: <you>
   git commit -am "board: claim sim-obs-channels" && git push -u <your fork> sim-obs-channels
   ```
   Keep `origin` pointing at this repository, so the tool sees everyone's claims. With write access you may push the branch here instead.
2. **Stay inside `touches`.** The branch may change only the paths its item lists, its own board file, and the append-only files. `python tools/board.py diff` checks this and runs on every pull request. If the work needs another path, add it to `touches` on your branch and push; the overlap check will say if someone else holds it.
3. **Two claimed items never share a path.** `check` enforces it. If two pieces of work need the same file, make one depend on the other.
4. **Done means `done_when` passes.** The pull request sets `status: done` (a repeating item goes back to `todo`), quotes the output of each `done_when` line, and is reviewed by a person who did not write it. Merging or closing the pull request releases the item. `main` never carries `status: doing`.
5. **Blocked is a status, not a silence.** Set `status: blocked`, say why in the log, and name what would unblock it.
6. **New work gets a new item.** Found a bug or a gap outside your item? Add a `todo` item for it in a pull request of its own. Do not fix it in passing. A branch that changes only files under `board/` needs no claim.
7. **Releasing a claim.** Close the pull request. If something was learned, put it in the item's log through a small pull request.

## Append-only files
`ASSUMPTIONS.md`, `solarbench/tasks/__init__.py` and `docs/tasks.md` are extended by many items. Add lines or sections; never reorder or rewrite what is there as part of other work.

## Contracts
Three things let tracks work in parallel. They change only through an item in the `contract` track, reviewed by the maintainer:
- the policy protocol ([`solarbench/agents/__init__.py`](../solarbench/agents/__init__.py));
- the observation, action and timing contract ([`docs/interface.md`](../docs/interface.md));
- the result-file contract ([`solarbench/eval/schema.py`](../solarbench/eval/schema.py)).

## Who owns which paths
| Track | Paths |
|---|---|
| field | `docs/field.md` |
| atlas | `atlas/` |
| assets | `assets/`, `solarbench/specs/`, `solarbench/assets/`, `docs/sources.md` |
| sim | `solarbench/tasks/`, `solarbench/oracle/`, `solarbench/render/` |
| agents | `solarbench/agents/` |
| eval, audit | `solarbench/eval/`, `scripts/`, `results/` |
| paper | `paper/` |
| infra | `tools/`, `.github/`, `pyproject.toml`, `uv.lock` |

An item may touch another track's path if its `touches` says so.

## Review and merge
`main` takes changes only through pull requests, squash-merged. A pull request needs the checks to pass and an approval from someone other than its author. Changes to the rules, the contracts and the tooling (see [`.github/CODEOWNERS`](../.github/CODEOWNERS)) also need the maintainer's approval.
