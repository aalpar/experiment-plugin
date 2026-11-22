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
in more than the variable under test. `crosscheck-drift-report.local.md` audits one such
series and finds eight cases of this; `github-public-check-drift-report.local.md` audits an
observational one and finds ten.

## Approach

Each experiment gets its own directory holding an `EXPERIMENT.md`, written before
the first run. Sections 1–7 freeze at the first run, and later changes go into an
append-only amendments table. The template is at `templates/EXPERIMENT.md`:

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

The additions to sections 2–5, 7 and 8 come from the github-public-check audit,
an observational series: repos instead of fixtures, collected data instead of
runs, and conclusions shipped as plugin checks.

## Files

| path | contents |
|---|---|
| `templates/EXPERIMENT.md` | experiment definition template |
| `crosscheck-drift-report.local.md` | drift audit that motivates the template's fields (local, gitignored) |
| `github-public-check-drift-report.local.md` | drift audit of an observational series; motivates the GPC-cited fields (local, gitignored) |
| [`BIBLIOGRAPHY.md`](BIBLIOGRAPHY.md) | experiment design texts behind the template |

## Open

- Naming convention for experiment directories
- Where run logs live
