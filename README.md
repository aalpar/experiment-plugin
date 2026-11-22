# experiment-plugin

A Claude Code plugin for designing experiments, logging their results and
preventing drift between them. It complements the lab-notebook plugin: the
notebook records what happened, and this plugin fixes in advance what an
experiment is.

Status: design stage. No plugin code yet.

## The problem

Experiments run with Claude span several sessions and contexts. Between them the
key, the scorer, the treatment, the population and the success criterion can each
change without anyone noticing, and conclusions end up comparing runs that differ
in more than the variable under test. `crosscheck-drift-report.md` audits one such
series and finds eight cases of this.

## Approach

Each experiment gets its own directory holding an `EXPERIMENT.md`, written before
the first run. Sections 1–7 freeze at the first run, and later changes go into an
append-only amendments table. The template is at `templates/EXPERIMENT.md`:

1. Summary: the question, and the result that would refute the hypothesis
2. Population: the fixtures, with content hashes and ground-truth kind
3. Treatment contrast: arms identified by commit, plus the fields held fixed
4. Ground truth: key version and where each row came from
5. Measures: one primary measure, its instrument and the planned test
6. Sample collection: runs per arm, order, isolation and an append-only ledger
7. Gates: pass conditions and the action on failure, decided before the runs
8. Results: each figure with the run set and versions it was computed on
9. Amendments

## Files

| path | contents |
|---|---|
| `templates/EXPERIMENT.md` | experiment definition template |
| `crosscheck-drift-report.md` | drift audit that motivates the template's fields |
| [`BIBLIOGRAPHY.md`](BIBLIOGRAPHY.md) | experiment design texts behind the template |

## Open

- Naming convention for experiment directories
- Where run logs live
