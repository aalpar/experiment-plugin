# EXPERIMENT: <slug>

<!--
Sections 1-7 are frozen once the first run starts. Changing any of them later
goes in Amendments (section 9), never as an edit in place. A change to the
question, the population, the key or the primary measure starts a new
experiment, not an amendment.
Bare F-numbers and quoted Boundaries items cite ../crosscheck-drift-report.local.md;
"GPC F" numbers cite ../github-public-check-drift-report.local.md.
-->

Status: draft | running | closed
Opened: <YYYY-MM-DD>
Frozen at: <YYYY-MM-DD HH:MM UTC, time of the first run>

## 1. Summary

Question (one sentence, answerable yes/no or as a number):

Hypothesis and the result that would refute it:

## 2. Population

What the results are claimed to generalize to, and what was actually sampled.

Selection rule (how units entered the sample):

Does the selection rule correlate with the outcome? If so, which conclusions it
conditions:

<!-- GPC F7: both pools were drawn by stars, then used to study attention and
adoption. Every gap between them was conditioned on the star split. -->

| fixture | content hash | ground truth kind |
|---|---|---|
| <name> | <hash of the tree under review> | synthetic plants / harvested / none |

<!-- Boundaries "recall means four things": "recall" on synthetic plants,
harvested plants and an empty key are different measures. Never pool figures
across ground-truth kinds. -->

## 3. Treatment contrast

| arm | identified by | differs from control in |
|---|---|---|
| control | <commit> | |
| <treatment> | <commit> | <the one manipulated variable> |

Held fixed across all arms (a run whose values differ belongs to no arm):

| field | value |
|---|---|
| harness commit | |
| model | |
| configuration (lenses, mode, flags) | |
| key version | (section 4) |
| scorer version | (section 5) |
| shared rules and filters (matching, exclusion) | <name @ commit> |

Consumers of each shared rule (every script or table that applies it):

| rule | consumer | at version |
|---|---|---|

<!-- F5: a figure pooled over runs from different commits measures no single
treatment. Identify arms by commit: not a version label, not a free-text note,
not a working-tree edit (Boundaries "version is not a discriminator": 0.3.0
spanned 10 commits; "arm identity is free text": ablation arms existed only as
an optional meta line).
GPC F6: when a rule changes, each consumer moves to it or is listed here as
frozen at the old version. One consumer kept an old press filter so a table
would not move. -->

## 4. Ground truth

Key: <path>, version <hash>

Provenance of every row:

| row | origin | matcher fitted to runs? | built by, results seen first |
|---|---|---|---|
| <id> | planted / harvested from run <NNNN> / adjudicated by <method> | no / yes, runs <list> | <who>, <none / which> |

<!-- F1, F2: rows harvested from the system under test, or matchers fitted to
its output, bias every figure computed on the runs they came from. Mark them;
report figures on held-out runs separately. Any key change is a new version,
and comparisons stay within one version.
GPC F4: the same holds for pools and classifications. A title classification
written by a judge who knew where the hits were cannot be validated by
recovering those hits. -->

## 5. Measures

Primary measure (exactly one): <name>

- Definition (formula, numerator and denominator):
- Instrument: scorer at <commit> / hand count by <who>, blind to arm: yes/no
- Coder (if items are coded): <human / model id>, prompt <path @ hash>; for
  agreement, the coder pair and what "agreed" means for that pair
- Random seed(s): <value>, and which selections depend on them

Timing (observational designs): when each predictor and covariate is measured,
relative to the outcome.

| variable | role | measured at | before the outcome for every unit? |
|---|---|---|---|
| <name> | predictor / covariate / outcome | <time or age> | yes / no, <how many not> |

Secondary measures (reported, never used to decide):

Statistical test, α, and the planned comparison:

<!-- F6: if hand and scorer counts disagree, the primary instrument decides.
Do not choose the instrument after seeing which shows the larger effect.
Name the plants or items a test covers before the runs; never select them
afterwards.
F3b: a new scorer version reopens every decision scored with the old one.
Rescore those runs and record the outcome in Amendments.
GPC F5: a change of coder, coder pair or prompt is a new instrument version.
Agreement between two copies of one model with one prompt is not comparable
with agreement between that model and a human.
GPC F2: a selection that flips with the seed is not a result.
GPC F3, GPC F8: a predictor read after the outcome (148 of 243 events), or a
covariate fetched after it, measures no prediction. -->

## 6. Sample collection

- Runs per arm: <n>, fixed in advance; justification:
- Order: interleaved / randomized / blocked
- Isolation: what the system under test can reach, and how it was checked
  that it could not read the key or scorer:
- Ledger: <path>. Append-only: a rescore appends a new record carrying the
  scorer version; it never overwrites an earlier one.

<!-- F7: overwritten score files lost the numbers that decisions were made on.
F8: the key sat three directories above a path the model was told about. -->

## 7. Gates

| change | condition | threshold | if it fails |
|---|---|---|---|
| <commit> | <measure, from section 5> | <value> | reject / amendment required |

<!-- F3, F4: decide the disposition on failure before the runs. A replacement
metric chosen after a failure is a new experiment, not a pass. A gate at
ceiling cannot show improvement; check headroom on the control first. -->

Derived artifacts (checks, recommendations or defaults shipped from the results):

| artifact | selection rule | rule fixed before the data? | evidence shown from the same data? |
|---|---|---|---|
| <name> | <rule> | yes / no | yes / no, held-out set <which> |

<!-- GPC F1, GPC F2: plugin checks were picked from a results table, by hand and
then by a rule written after the intervals were seen, and shipped beside the
numbers that selected them. -->

## 8. Results

One row per reported figure.

| figure | value | runs | same section-3 values? | key version | scorer version | seed |
|---|---|---|---|---|---|---|

## 9. Amendments

Append only.

| date (UTC) | what changed | data seen before the change? | runs affected | still comparable with |
|---|---|---|---|---|
