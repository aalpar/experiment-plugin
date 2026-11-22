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
series and finds eight cases of this; `github-public-check-drift-report.md` audits an
observational one and finds ten.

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

### Not yet in the template

The github-public-check audit is observational: repos instead of fixtures, collected
data instead of runs, and conclusions shipped as plugin checks. It surfaced
parameters the template doesn't capture (F-numbers cite
`github-public-check-drift-report.md`):

- Selection rule of the population, and whether it correlates with the outcome.
  Both pools were drawn by stars, then used to study attention (F7).
- Derived artifacts: what gets shipped from the results, by what rule, decided
  when. Gates cover code changes, not checks or recommendations chosen from a
  results table (F1, F2).
- Measurement time of each predictor and covariate relative to the outcome
  (F3, F8).
- Coder identity and prompt. A change of coder pair or prompt is a new
  instrument version, and "agreed" is defined per pair (F5).
- Who built a pool, classification or key, and which results they had seen (F4).
- RNG seed per analysis, and whether any selection depends on it (F2).
- Consumers of a shared rule. When a matching rule or filter changes, each
  consumer either moves to it or is listed as frozen at the old version (F6).

## Files

| path | contents |
|---|---|
| `templates/EXPERIMENT.md` | experiment definition template |
| `crosscheck-drift-report.md` | drift audit that motivates the template's fields |
| `github-public-check-drift-report.md` | drift audit of an observational series; lists fields the template lacks |
| [`BIBLIOGRAPHY.md`](BIBLIOGRAPHY.md) | experiment design texts behind the template |

## Open

- Naming convention for experiment directories
- Where run logs live
