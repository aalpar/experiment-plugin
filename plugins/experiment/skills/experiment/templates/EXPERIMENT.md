# EXPERIMENT: <slug>

<!--
Sections 1-7 are frozen once the first run starts. Changing any of them later
goes in Amendments (section 9), never as an edit in place. A change to the
question, the population, the key or the primary measure starts a new
experiment, not an amendment.
Write "none" or "n/a" for a field that does not apply; a blank field is
undecided, and the first run is refused while any field is undecided.
-->

Status: draft
Opened: <YYYY-MM-DD>
Frozen at: <YYYY-MM-DD HH:MM UTC, time of the first run>

## 1. Summary

Question (one sentence, answerable yes/no or as a number):

Hypothesis and the result that would refute it:

## 2. Population

What the results are claimed to generalize to, and what was actually sampled:

Selection rule (how units entered the sample):

Does the selection rule correlate with the outcome? If so, which conclusions it
conditions:

<!-- If the selection rule correlates with the outcome, every comparison
between groups it drew is conditioned on that rule. -->

| fixture | content hash | ground truth kind |
|---|---|---|
| <name> | <hash of the tree under review> | synthetic plants / harvested / none |

<!-- "Recall" on synthetic plants, harvested plants and an empty key are
different measures. Never pool figures across ground-truth kinds. -->

## 3. Treatment contrast

| arm | identified by | differs from control in |
|---|---|---|
| control | <commit> | |
| <treatment> | <commit> | <the one manipulated variable> |

Held fixed across all arms (a run whose values differ belongs to no arm):

| field | value |
|---|---|
| harness commit | <commit> |
| model | <model id> |
| configuration (lenses, mode, flags) | <value> |
| key version | <hash, as in section 4> |
| scorer version | <commit, as in section 5> |
| shared rules and filters (matching, exclusion) | <name @ commit> |

Consumers of each shared rule (every script or table that applies it):

| rule | consumer | at version |
|---|---|---|
| <rule> | <script or table> | <commit> |

<!-- A figure pooled over runs from different commits measures no single
treatment. Identify arms by commit, not by a version label, a free-text note
or a working-tree edit: none of these pins the code that ran.
When a rule changes, each consumer moves to it or is listed here as frozen at
the old version. An unlisted consumer left on the old version produces figures
that silently mix versions. -->

## 4. Ground truth

Key: <path>, version <hash>

Provenance of every row:

| row | origin | matcher fitted to runs? | built by, results seen first |
|---|---|---|---|
| <id> | planted / harvested from run <NNNN> / adjudicated by <method> | no / yes, runs <list> | <who>, <none / which> |

<!-- Rows harvested from the system under test, or matchers fitted to its
output, bias every figure computed on the runs they came from. Mark them;
report figures on held-out runs separately. Any key change is a new version,
and comparisons stay within one version.
The same holds for pools and classifications: a classification written by a
judge who knew where the hits were cannot be validated by recovering them. -->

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

<!-- If hand and scorer counts disagree, the primary instrument decides. Do
not choose the instrument after seeing which shows the larger effect, and do
not let the author of an intervention hand-count its effect. Name the items a
test covers before the runs; never select them afterwards.
A new scorer version reopens every decision scored with the old one. Rescore
those runs and record the outcome in Amendments.
A change of coder, coder pair or prompt is a new instrument version. Agreement
between two copies of one model with one prompt is not comparable with
agreement between that model and a human.
A selection that flips with the seed is not a result.
A predictor read after the outcome, or a covariate fetched after it, measures
no prediction. -->

## 6. Sample collection

- Runs per arm: <n>, fixed in advance; justification:
- Order: interleaved / randomized / blocked
- Isolation: what the system under test can reach, and how it was checked
  that it could not read the key or scorer:
- Ledger: ledger.jsonl in this directory, written only by the plugin's
  script. Append-only: a rescore appends a new record carrying the scorer
  version; it never overwrites an earlier one.

<!-- Rewriting a score file destroys the numbers earlier decisions rest on.
Check isolation against every path the system under test can reach,
including directories above the ones it is told about. -->

## 7. Gates

| change | condition | threshold | if it fails |
|---|---|---|---|
| <commit> | <measure, from section 5> | <value> | reject / amendment required |

<!-- Decide the disposition on failure before the runs. A replacement metric
chosen after a failure is a new experiment, not a pass. A gate at ceiling
cannot show improvement; check headroom on the control first. -->

Derived artifacts (checks, recommendations or defaults shipped from the results):

| artifact | selection rule | rule fixed before the data? | evidence shown from the same data? |
|---|---|---|---|
| <name> | <rule> | yes / no | yes / no, held-out set <which> |

<!-- Fix the selection rule before seeing the results. Show evidence for an
artifact from data other than the data that selected it; in-sample figures
overstate it. -->

## 8. Results

One row per reported figure. `runs` lists ledger run ids (`0001-0003, 0007`).

| figure | value | runs | same section-3 values? | key version | scorer version | seed |
|---|---|---|---|---|---|---|

## 9. Amendments

Append only.

| date (UTC) | what changed | data seen before the change? | runs affected | still comparable with |
|---|---|---|---|---|
