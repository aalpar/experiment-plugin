# Checks and ledger

`experiment.py check <exp>` prints one line per finding, `<check>  <where>: <message>`,
or `clean`. `--json` gives `{"experiment", "findings": [{"check", "where", "message"}]}`.

## Findings

| check | means | do |
|---|---|---|
| `missing` | no `EXPERIMENT.md` in the directory | wrong path |
| `layout` | directory is not `experiments/<YYYY-MM-DD>-<slug>/` | move it |
| `status` | `Status` disagrees with the ledger (running with no freeze, draft with runs) or is not draft/running/closed | the ledger is right; ask how it happened |
| `ledger` | a line is not JSON, or the hash chain broke: an earlier record was edited, removed or reordered | the scores decisions were made on may be gone; tell the user, do not repair silently |
| `frozen-edited` | sections 1-7 differ from the last freeze or amend record (comments and blank lines ignored) | `amend`, or revert |
| `amendment-removed` | a ledger amendment has no row in section 9 | restore the row |
| `key-version` | section 3's key version differs from section 4's | one of them is stale |
| `unknown-arm` | a run's arm is not in section 3 | the run belongs to no arm |
| `commit-mismatch` | a run's commit is not its arm's | the run belongs to no arm |
| `fixed-missing` | a run did not record a held-fixed field | cannot tell which arm it belongs to |
| `fixed-mismatch` | a run's held-fixed value differs from section 3 | the run belongs to no arm; never pool it |
| `fixed-unknown` | a run recorded a field section 3 no longer holds fixed (removed by an amendment) | say whether the amendment makes the run comparable |
| `instrument-mismatch` | a run was scored, but never under section 3's scorer or key version | rescore it |
| `raw-missing` | a run's `--raw` file is gone | restore it |
| `key-exposure` | a run's raw output (a transcript, a report) mentions the section 4 key path | the run may have read the key; log raw transcripts so this can be checked |
| `result-runs` | a section 8 row cites no runs, unreadable runs, or runs not in the ledger | fix the row |
| `result-pooled` | a row's runs differ in held-fixed values | split the figure by value |
| `result-claim` | a row says "same section-3 values" but its runs differ from section 3 | correct the row |
| `result-incomplete` | for some arm, a row cites fewer runs belonging to it than section 6's runs per arm | run the missing runs; until then the figure decides no gate |
| `result-unversioned` | a row has no key or scorer version (`n/a` is an answer) | fill it |
| `result-instrument` | a cited run has no score under the row's key or scorer version | rescore, or correct the row |
| `result-stale` | the row's key or scorer version is no longer section 3's | recompute, or record in Amendments why it stands |

Freeze refuses while a field in sections 1-7 is undecided: a `<placeholder>`, a
label with nothing after it, a template choice left in place (`yes / no`,
`interleaved / randomized / blocked`, ...), or a table with no rows.

`amend` refuses when the question, the selection rule or fixture table, the key
line, or the primary measure and its definition changed: those start a new
experiment.

## Ledger

`ledger.jsonl`, one JSON record per line, appended only by the script. Every
record has `kind`, `ts` (UTC) and `prev` (sha256 of the previous line, `""` for
the first).

| kind | fields |
|---|---|
| `freeze` | `hash`, `sections` (per-section hashes of 1-7), `pinned` (hashes of question, population, key, primary measure) |
| `run` | `run` (`0001`...), `arm`, `commit`, `fixed` (held-fixed field → value as it was), optional `raw`, `note` |
| `score` | `run`, `scorer`, optional `key`, `values` |
| `amend` | `what`, `data_seen`, `runs`, `comparable`, and the new `hash`, `sections`, `pinned` |
| `close` | |

Scorer and key versions belong to score records, not runs: a run rescored under a
new scorer is the same run.
