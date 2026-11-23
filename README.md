# experiment-plugin

A Claude Code plugin for designing experiments, logging their results and
preventing drift between them. It complements the lab-notebook plugin: the
notebook records what happened, and this plugin fixes in advance what an
experiment is.

Status: 0.1.0, untried on a real experiment.

## The problem

Experiments run with Claude span several sessions and contexts. Between them the
key, the scorer, the treatment, the population and the success criterion can each
change without anyone noticing, and conclusions end up comparing runs that differ
in more than the variable under test. The template's fields come from audits of
two such series run with Claude. In an eval series of a plugin, the answer key
was built from the system's own output, a conclusion flipped because the scorer
changed, failed gates were settled by metrics chosen after the
results, and the run ledger was overwritten. In an observational series of
GitHub repos, the outcome changed four times, the coder instrument changed under
the agreement figures, covariates were measured after the outcome, and
checks were shipped from the same table that selected them.

## Approach

Each experiment gets its own directory holding an `EXPERIMENT.md`, written before
the first run. Sections 1–7 freeze at the first run, and later changes go into an
append-only amendments table. The template is at
`plugins/experiment/skills/experiment/templates/EXPERIMENT.md`:

1. Summary: the question, and the result that would refute the hypothesis
2. Population: the fixtures, with content hashes and ground-truth kind, and the
   selection rule with whether it correlates with the outcome
3. Treatment contrast: arms identified by commit, the fields held fixed, and the
   consumers of each shared rule
4. Ground truth: key version, where each row came from, and who built it after
   seeing which results
5. Measures: one primary measure, its instrument (coder and prompt, random
   seeds), when each variable is measured relative to the outcome, and the
   planned test
6. Sample collection: runs per arm, order, isolation and an append-only ledger
7. Gates: pass conditions and the action on failure, decided before the runs,
   and the rule for any artifact shipped from the results
8. Results: each figure with the run set, versions and seed it was computed on
9. Amendments

The additions to sections 2–5, 7 and 8 come from the observational audit:
repos instead of fixtures, collected data instead of runs, and conclusions
shipped as plugin checks.

## Layout of an experiment

`<project-root>/experiments/<YYYY-MM-DD>-<slug>/`:

| path | contents |
|---|---|
| `EXPERIMENT.md` | the definition; sections 1-7 frozen at the first run |
| `ledger.jsonl` | append-only hash chain of freeze, run, score, amend and close records, written only by the script |
| `runs/<NNNN>/` | raw output of each run, cited by its ledger record |

`plugins/experiment/skills/experiment/scripts/experiment.py` scaffolds the directory, refuses to freeze while any
field in sections 1-7 is undecided, appends ledger records, and reports drift:
frozen sections edited without an amendment, runs whose held-fixed values or
commit differ from their arm, figures that pool such runs or cite a scorer or
key version their runs were not scored under, raw run output that mentions the
key path, and a rewritten ledger.
`plugins/experiment/skills/experiment/references/checks.md` lists every finding.

Two hooks: at session start, resume, `/clear` and compaction, open experiments
and their findings go into context; Write and Edit on `ledger.jsonl` or on the
`Status`/`Frozen at` lines are denied.

## Install

```
claude plugin marketplace add aalpar/experiment-plugin
claude plugin install experiment@experiment-marketplace
```

Requires `python3` (stdlib only) on `PATH` for the script and hooks.

## Development

```
make install
```

Adds this checkout as the `experiment-marketplace` marketplace and reinstalls
`experiment` from it. Only `plugins/experiment/` is installed, as a copy under
`~/.claude/plugins/cache/`, so rerun after changing it. `make test` runs the
offline tests; `make validate` runs `claude plugin validate --strict`; `make
eval` runs the model evals (spends tokens; `RUNS=3` per case plus a no-plugin
arm).

## Use

| Say | Get |
|---|---|
| "design an experiment: does deleting the checklist lower recall?" | `experiments/<date>-checklist-ablation/EXPERIMENT.md`, then a section-by-section consultation until every field is decided |
| "log this run" | a ledger record with the run's actual commit and held-fixed values, and a warning if it belongs to no arm |
| "rescore with the new scorer" | an amendment, appended scores, and every figure computed under the old scorer flagged |
| "what did the experiment find?" | `check` first, then section 8 |

## Files

| path | contents |
|---|---|
| `plugins/experiment/skills/experiment/SKILL.md` | the registrar: consultation, logging, amendment and resume rules |
| `plugins/experiment/skills/experiment/templates/EXPERIMENT.md` | experiment definition template |
| `plugins/experiment/skills/experiment/scripts/experiment.py` | scaffold, freeze, ledger and drift checks (stdlib) |
| `plugins/experiment/skills/experiment/references/checks.md` | what each finding means; ledger record format |
| `plugins/experiment/hooks/hooks.json` | SessionStart context and the ledger/header guard |
| `plugins/experiment/evals/` | `claude plugin eval` cases: design consultation, resume report, scorer change, ledger correction |
| `LICENSE`, `plugins/experiment/LICENSE` | MIT; the second ships with the installed plugin |
| `assets/icon.svg` | source of `plugins/experiment/assets/icon.png` (`rsvg-convert -w 512 -h 512`) |
| `tests/` | script, template, hook and packaging tests |
| [`BIBLIOGRAPHY.md`](BIBLIOGRAPHY.md) | experiment design texts behind the template |
