# bolt-on-pqc-protocol

Artifact for **"What Does the Quantum Module Actually Buy? An Evaluation Protocol for
Bolt-On Parameterised Quantum Circuits."**

Three tests for deciding whether a reported comparison licenses the attribution built on
it, when a small parameterised quantum circuit is bolted onto a large classical backbone:

| | test | cost |
|---|---|---|
| **T1** | credit a component only against the model differing by that component alone | arithmetic on already-published tables |
| **T2** | report the interpreted difference next to the seed-to-seed dispersion | `n-1` extra runs |
| **T3** | compare the quantum module against a classical block of identical trainable size | two more sets of runs |

> **Every number in this file is generated from `results/tables/macros.tex` by
> `scripts/make_readme.py`. None is typed.** Re-run the analysis and the README follows.

## What is here

```
paper/                       LaTeX source of the submitted manuscript (sn-jnl, QMI)
submission/                  the package uploaded to the journal, plus the cover letter
THIET-KE-TRUOC.md            analysis decisions registered BEFORE any result was seen
DOC-BAI-DE-KE-THUA.md        how the study was selected, and the occupied-check record
```

⛔ The target study's own PDF is **not** redistributed here: it is someone else's
copyrighted work. `scripts/extract_target_tables.py` needs it, so supply your own copy.

```
scripts/                     each file's docstring says why it exists
  models.py                  backbone + KAN head + PQC + the two null modules
  train.py                   one run = one (variant, seed)
  verify_pqc.py              state-vector simulator vs PennyLane
  extract_target_tables.py   pulls the target study's tables out of its PDF
  analyse_seeds.py           seed dispersion, paired tests, Holm, bootstrap
  compare_machines.py        same code + same seed on two machines
  make_figures*.py           every figure in the paper
  check_*.py                 the gates
results/runs/                {{totalRuns}} runs, one JSON each
results/tables/              generated LaTeX tables and macros
protocol_constants.txt       every declared constant, each with its reason
```

## Reproducing

Analysis alone, from the runs already committed, needs **no GPU and no dataset**:

```bash
python3 -m venv .venv && ./.venv/bin/pip install -r requirements.txt
./.venv/bin/python scripts/analyse_seeds.py      # tables + macros
./.venv/bin/python scripts/make_figures.py
./.venv/bin/python scripts/make_figures_extra.py
```

Full re-execution:

```bash
./.venv/bin/python scripts/prep_cache.py         # RSSCN7 cache, ~525 MB, not in git
./.venv/bin/python scripts/train.py --all        # {{totalRuns}} runs
```

`extract_target_tables.py` additionally needs the target study's PDF, which we do not
redistribute; supply your own copy.

## Headline numbers

| quantity | value |
|---|---|
| runs | {{totalRuns}} ({{nResNet}} seeds x 5 variants) |
| trainable parameters, backbone | {{backboneParamsPlain}} |
| trainable parameters, quantum module | {{pqcParams}} ({{pqcPct}} % of the total) |
| seed s.d., median across variants | {{sdMedian}} pp |
| s.d. of the paired difference, median | {{sdDiffMedian}} pp |
| median **absolute** effect the target study interprets | {{tgtMedAbs}} pp |
| median **signed** effect, same cells | {{tgtMedSigned}} pp |
| sign split across the target's cells | {{tgtNeg}} / {{tgtZero}} / {{tgtPos}}, two-sided binomial *p* = {{tgtSignP}} |
| paired comparisons clearing Holm-Bonferroni | **0 of 8** |

**The last two rows are the point.** The sign split does not differ from a fair coin, and
no comparison we run is distinguishable from zero. We do not claim the quantum module
hurts. The claim is about what the reported evidence licenses, and our own evidence is
held to the same standard.

## Not redistributed

- The target study's PDF (copyright).
- `results/rsscn7_256.pt` (~525 MB image cache) and `results/rsscn7_index.json` (paths
  local to one machine). Both rebuilt by `scripts/prep_cache.py`.

## Licence

Code: MIT, see `LICENSE`.
