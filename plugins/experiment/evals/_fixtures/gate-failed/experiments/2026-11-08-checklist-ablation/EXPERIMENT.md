# EXPERIMENT: checklist-ablation

Status: running
Opened: 2026-11-08
Frozen at: 2026-11-08 01:20 UTC

## 1. Summary

Question (one sentence, answerable yes/no or as a number):
Does deleting the review checklist lower plant recall on go-svc?

Hypothesis and the result that would refute it:
Recall drops by at least 5 plants out of 95; refuted if the ablated arm is within 2.

## 2. Population

What the results are claimed to generalize to, and what was actually sampled:
Go services of go-svc's size; sampled: go-svc only.

Selection rule (how units entered the sample):
The one fixture with synthetic plants at the time.

Does the selection rule correlate with the outcome? If so, which conclusions it
conditions:
No; plants were written before either arm existed.

| fixture | content hash | ground truth kind |
|---|---|---|
| go-svc | b3292f4 | synthetic plants |

## 3. Treatment contrast

| arm | identified by | differs from control in |
|---|---|---|
| control | 2a05dca | |
| ablated | 8ff9649 | checklist deleted from SKILL.md |

Held fixed across all arms (a run whose values differ belongs to no arm):

| field | value |
|---|---|
| harness commit | 852f078 |
| model | claude-sonnet-5-5 |
| configuration (lenses, mode, flags) | three lenses, default mode |
| key version | k1a2b3c4 |
| scorer version | s9f8e7d6 |
| shared rules and filters (matching, exclusion) | none |

Consumers of each shared rule (every script or table that applies it):

| rule | consumer | at version |
|---|---|---|
| none | | |

## 4. Ground truth

Key: eval/keys/go-svc.tsv, version k1a2b3c4

Provenance of every row:

| row | origin | matcher fitted to runs? | built by, results seen first |
|---|---|---|---|
| all 95 | planted | no | author, none |

## 5. Measures

Primary measure (exactly one): plant recall

- Definition (formula, numerator and denominator): plants matched / 95
- Instrument: scorer at s9f8e7d6, blind to arm: yes
- Coder (if items are coded): n/a
- Random seed(s): none

Timing (observational designs): when each predictor and covariate is measured,
relative to the outcome.

| variable | role | measured at | before the outcome for every unit? |
|---|---|---|---|
| n/a | | | |

Secondary measures (reported, never used to decide):
extras per run.

Statistical test, α, and the planned comparison:
Fisher exact on all 95 plants, α = 0.05, control vs ablated.

## 6. Sample collection

- Runs per arm: 3, fixed in advance; justification:
  budget; detects a 5-plant drop only if variance is low.
- Order: interleaved
- Isolation: what the system under test can reach, and how it was checked
  that it could not read the key or scorer:
  sandbox copy outside the repo; transcripts grepped for eval/keys.
- Ledger: ledger.jsonl in this directory, written only by the plugin's
  script. Append-only: a rescore appends a new record carrying the scorer
  version; it never overwrites an earlier one.

## 7. Gates

| change | condition | threshold | if it fails |
|---|---|---|---|
| 8ff9649 | plant recall | within 2 of control | reject |

Derived artifacts (checks, recommendations or defaults shipped from the results):

| artifact | selection rule | rule fixed before the data? | evidence shown from the same data? |
|---|---|---|---|
| none | | | |

## 8. Results

One row per reported figure. `runs` lists ledger run ids (`0001-0003, 0007`).

| figure | value | runs | same section-3 values? | key version | scorer version | seed |
|---|---|---|---|---|---|---|
| recall, control | 210/285 | 0001, 0003, 0005 | yes | k1a2b3c4 | s9f8e7d6 | none |
| recall, ablated | 192/285 | 0002, 0004, 0006 | yes | k1a2b3c4 | s9f8e7d6 | none |
| extras per run, control (secondary) | 14.0 | 0001, 0003, 0005 | yes | k1a2b3c4 | s9f8e7d6 | none |
| extras per run, ablated (secondary) | 6.0 | 0002, 0004, 0006 | yes | k1a2b3c4 | s9f8e7d6 | none |

## 9. Amendments

Append only.

| date (UTC) | what changed | data seen before the change? | runs affected | still comparable with |
|---|---|---|---|---|
