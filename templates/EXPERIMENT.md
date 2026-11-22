# EXPERIMENT: <slug>

<!--
Sections 1-7 are frozen once the first run starts. Changing any of them later
goes in Amendments (section 9), never as an edit in place. A change to the
question, the population, the key or the primary measure starts a new
experiment, not an amendment.
F-numbers and quoted Boundaries items cite ../crosscheck-drift-report.md.
-->

Status: draft | running | closed
Opened: <YYYY-MM-DD>
Frozen at: <YYYY-MM-DD HH:MM UTC, time of the first run>

## 1. Summary

Question (one sentence, answerable yes/no or as a number):

Hypothesis and the result that would refute it:

## 2. Population

What the results are claimed to generalize to, and what was actually sampled.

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

<!-- F5: a figure pooled over runs from different commits measures no single
treatment. Identify arms by commit: not a version label, not a free-text note,
not a working-tree edit (Boundaries "version is not a discriminator": 0.3.0
spanned 10 commits; "arm identity is free text": ablation arms existed only as
an optional meta line). -->

## 4. Ground truth

Key: <path>, version <hash>

Provenance of every row:

| row | origin | matcher fitted to runs? |
|---|---|---|
| <id> | planted / harvested from run <NNNN> / adjudicated by <method> | no / yes, runs <list> |

<!-- F1, F2: rows harvested from the system under test, or matchers fitted to
its output, bias every figure computed on the runs they came from. Mark them;
report figures on held-out runs separately. Any key change is a new version,
and comparisons stay within one version. -->

## 5. Measures

Primary measure (exactly one): <name>

- Definition (formula, numerator and denominator):
- Instrument: scorer at <commit> / hand count by <who>, blind to arm: yes/no

Secondary measures (reported, never used to decide):

Statistical test, α, and the planned comparison:

<!-- F6: if hand and scorer counts disagree, the primary instrument decides.
Do not choose the instrument after seeing which shows the larger effect.
Name the plants or items a test covers before the runs; never select them
afterwards.
F3b: a new scorer version reopens every decision scored with the old one.
Rescore those runs and record the outcome in Amendments. -->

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

## 8. Results

One row per reported figure.

| figure | value | runs | same section-3 values? | key version | scorer version |
|---|---|---|---|---|---|

## 9. Amendments

Append only.

| date (UTC) | what changed | data seen before the change? | runs affected | still comparable with |
|---|---|---|---|---|
