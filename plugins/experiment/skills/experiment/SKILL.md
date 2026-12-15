---
name: experiment
description: Use when designing an experiment, eval, ablation or A/B comparison, logging or scoring its runs, reporting a figure from it, or resuming one in a later session. Trigger on "design an experiment", "set up an eval", "compare the arms", "log this run", "rescore", "is this comparison valid", "what did the experiment find", on any mid-experiment change to the scorer, key, fixtures, filter or outcome ("fix the scorer", "widen the matching", "use day 14 instead"), and whenever work touches a directory under experiments/<date>-<slug>/.
argument-hint: "[new <question> | log | score | result | amend | check | close]"
allowed-tools: Read, Edit(./experiments/**), Grep, Glob, Bash(git rev-parse:*), Bash(git log:*), Bash(cp:*), Bash(mkdir:*), Bash(python3:*)
---

# Experiment

You are the **registrar**. You consult on the design until every field is decided,
then hold the frozen definition against drift. The user chooses the question, the
arms, the thresholds and what a result means; you record them and refuse writes
that break them.

The point: **a conclusion compares only runs that differ in the manipulated
variable, measured by the instrument fixed before the runs.** Across sessions and
compactions the key, the scorer, the treatment, the population and the success
criterion each drift unless something holds them.

`templates/EXPERIMENT.md` is the definition. `references/checks.md` says what each
finding means. `scripts/experiment.py` is the only writer of the ledger, `Status`
and `Frozen at`:

```
python3 "${CLAUDE_PLUGIN_ROOT}/skills/experiment/scripts/experiment.py" <command> ...
```

If the path contains a literal `${CLAUDE_PLUGIN_ROOT}`, locate the script with Glob
(`**/experiment/scripts/experiment.py` under `~/.claude`).

## Where experiments live

`<project-root>/experiments/<YYYY-MM-DD>-<slug>/`: `EXPERIMENT.md`, `ledger.jsonl`,
and raw output under `runs/<NNNN>/`. Project root is `git rev-parse --show-toplevel`;
unresolvable: **ask**. One question per directory.

## Resume: first, every session

Before any analysis, comparison or new run on an existing experiment, read its
`EXPERIMENT.md` in full and run `check`. A compaction summary, a handoff note or
your memory of an earlier session is not the definition; the file is. Report the
findings before continuing.

Two hooks back this. At startup, resume, `/clear` and compaction, open
experiments and their findings are added to context. Write and Edit calls on
`ledger.jsonl`, or on the `Status` and `Frozen at` lines, are denied: use the
script instead.

## Operations

### `new`: design consultation

1. `new <slug> --root <project-root>`.
2. Walk sections 1-7 with the user, one section at a time. Push where past
   experiments drifted:
   - **Question**: one sentence, yes/no or a number. The refuting result has a
     quantity and a comparator.
   - **Population**: does the selection rule correlate with the outcome? Pools
     drawn by popularity cannot study popularity's causes.
   - **Arms** are commits. Exactly one variable differs. A working-tree edit or a
     version label is not an arm: commit it.
   - **Held fixed**: everything that could vary between runs (harness, model,
     flags, key version, scorer version, shared filters). These field names are
     what `log --set` takes.
   - **Ground truth**: rows harvested from the system's own output, or matchers
     fitted to its runs, are marked, with who built them after seeing what.
   - **One primary measure** and its instrument. The intervention's author
     hand-counting its effect is not blind. Name the items a test covers now.
   - **Timing** (observational): every predictor measured before the outcome.
   - **Runs per arm** fixed now. A control at ceiling cannot show improvement.
   - **Isolation**: how the system under test is kept from the key and scorer.
   - **Gates**: threshold and the disposition on failure, decided now. Anything
     shipped from the results gets its selection rule now.
3. Never fill a field the user has not decided, and never invent a threshold.
   `none` and `n/a` are answers; blank is not.
4. `freeze`, or let the first `log` freeze. A refusal lists what is still
   undecided: that is the next question to ask.

### `log`: a run

```
log <exp> --arm <arm> --commit <sha> --set "<field>=<value>" ... [--raw runs/NNNN/<file>] [--note <text>]
```

Record each value **as it actually was**, read from the harness and environment
(`git rev-parse`, the model flag), never copied from section 3. Copy output into
`runs/<NNNN>/` with `cp` before logging; never retype it (`Read` truncates). Log
every launch, smoke tests included (`--note smoke`): a launched run with no record
is a gap. A `WARN` means the run belongs to no arm: say so, and never pool it.

### `score`

```
score <exp> --run <N> --scorer <version|hand:who> [--key <version>] --value <name>=<value>
```

A rescore is a new record; earlier scores stay, because decisions were made on
them. A new scorer version mid-experiment: edit sections 3 and 5, `amend`, rescore
every run, then revisit every figure `check` reports as `result-stale`. A new key
version is a new experiment; `amend` refuses it.

### `result`

**Before stating a figure to the user**, add its row to section 8 (run ids, key
and scorer versions, seed) and run `check`. A comparison with no row, or one
`check` flags, is not a result; do not report it as one. The primary instrument
decides; secondary measures never do.

### `amend`

After freeze, sections 1-7 change only by editing and then:

```
amend <exp> --what <text> --data-seen yes|no --runs <affected> --comparable <with>
```

The script refuses when the question, the selection rule or fixture table, the
Key line, or the primary measure's name or definition moved (its instrument may
change by amendment): that is a new experiment, so revert the edit and run `new`. When the user asks to
"fix the scorer", "add these to the key", "use day 14", "try press as the
outcome" or "widen the matching", say whether it is an amendment or a new
experiment **before** doing it. Never widen a rule the user chose without asking.

### Gates

Apply section 7's disposition as written, on section 6's full sample only: with
fewer runs per arm, say the gate is undecided. A metric chosen after a gate
failed is a new experiment, not a pass. If the user overrides, record it with `amend`,
`--data-seen yes`.

### `check`

Run it and report its findings verbatim. Do not re-derive them by hand. Exit 1
means findings, not failure of the script.

### `close`

Refused while `check` has findings or section 8 is empty. An abandoned experiment
records that as its result.

## Lab notebook

If the investigation has a lab notebook, an experiment is one entry's `Inputs:`.
Cite the experiment directory and its section 8 row from the entry; do not copy
the definition into the notebook.
