#!/usr/bin/env python3
"""Scaffold, freeze, ledger and drift checks for an experiment directory.

An experiment is `<project-root>/experiments/<YYYY-MM-DD>-<slug>/` holding
`EXPERIMENT.md` (the definition, from ../templates/EXPERIMENT.md) and
`ledger.jsonl` (append-only, written only by this script).

The ledger is a hash chain: every record carries the sha256 of the line before
it, so a record rewritten in place by anything else breaks the chain. Freeze
and amend records carry hashes of sections 1-7, so an edit to the frozen
definition that skipped the amendments table shows up as a mismatch.

Stdlib only. Exit status: 0 ok, 1 findings (check/close), 2 refused or usage.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "templates" / "EXPERIMENT.md"
LEDGER = "ledger.jsonl"
DOC = "EXPERIMENT.md"

SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
DIR_RE = re.compile(r"^\d{4}-\d{2}-\d{2}-[a-z0-9]+(?:-[a-z0-9]+)*$")
COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
PLACEHOLDER_RE = re.compile(r"<[^\s<>](?:[^<>\n]*[^\s<>])?>")
SECTION_RE = re.compile(r"^## (\d+)\.[ \t]", re.M)
STATUS_RE = re.compile(r"^Status:[ \t]*(.*)$", re.M)
FROZEN_RE = re.compile(r"^Frozen at:[ \t]*(.*)$", re.M)
KEY_VERSION_RE = re.compile(r"\bversion\s+(\S+)")
LABEL_HINT_RE = re.compile(r"^[^:|]*\([^)]*\):")
FROZEN_SECTIONS = tuple(str(n) for n in range(1, 8))
STATUSES = ("draft", "running", "closed")
NONE_VALUES = ("none", "n/a", "na", "-")

# Alternatives the template offers for the author to choose between. One left in
# place is a decision not taken. tests/ checks each still appears in the template.
CHOICES = (
    "yes/no",
    "yes / no",
    "no / yes",
    "interleaved / randomized / blocked",
    "synthetic plants / harvested / none",
    "predictor / covariate / outcome",
    "reject / amendment required",
    "/ hand count by",
    "planted / harvested from run",
)

# Held-fixed fields that belong to the instrument, not the run: a run's value
# is whatever its score records were computed under.
INSTRUMENT_FIELDS = {"scorer version": "scorer", "key version": "key"}


class Refused(Exception):
    """A write the script will not make. Message says why."""


# --- document parsing -------------------------------------------------------


def split_sections(text: str) -> dict[str, str]:
    """`## N. Title` bodies keyed by N. Text before section 1 is key ''."""
    out: dict[str, str] = {}
    marks = list(SECTION_RE.finditer(text))
    out[""] = text[: marks[0].start()] if marks else text
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        body = text[m.end():end]
        out[m.group(1)] = body.split("\n", 1)[1] if "\n" in body else ""
    return out


def strip_comments(text: str) -> str:
    return COMMENT_RE.sub("", text)


def cells(line: str) -> list[str]:
    parts = line.strip().split("|")
    return [c.strip() for c in parts[1:-1]]


def tables(body: str) -> list[tuple[list[str], list[list[str]]]]:
    """Every pipe table in `body` as (header, data rows)."""
    found, block = [], []
    for line in strip_comments(body).splitlines() + [""]:
        if line.strip().startswith("|"):
            block.append(line)
            continue
        if len(block) >= 2:
            found.append((cells(block[0]), [cells(r) for r in block[2:]]))
        block = []
    return found


def table(body: str, first: str) -> list[dict[str, str]]:
    """Rows of the first table whose first header cell is `first`, as dicts."""
    for header, rows in tables(body):
        if header and header[0] == first:
            return [dict(zip(header, r + [""] * (len(header) - len(r)))) for r in rows]
    return []


def line_value(body: str, prefix: str) -> str:
    """Text after the first ':' on the line starting with `prefix`."""
    for line in strip_comments(body).splitlines():
        s = line.strip().lstrip("- ").strip()
        if s.startswith(prefix) and ":" in s:
            return s.split(":", 1)[1].strip()
    return ""


def block_value(body: str, prefix: str) -> str:
    """Value of the label starting with `prefix`: rest of its line plus the lines
    up to the next label, list item, table or heading."""
    lines = strip_comments(body).splitlines()
    for i, line in enumerate(lines):
        if not line.strip().startswith(prefix):
            continue
        parts = [line.split(":", 1)[1].strip()] if ":" in line else []
        for nxt in lines[i + 1:]:
            s = nxt.strip()
            if s.endswith(":") or s.startswith(("- ", "|", "#")):
                break
            parts.append(s)
        return " ".join(p for p in parts if p)
    return ""


def is_label(s: str) -> bool:
    return s.endswith(":") and not s.startswith("|")


def label_filled(rest: list[str]) -> bool:
    """Does any content follow a label before the next label or list item?"""
    for line in rest:
        t = line.strip()
        if is_label(t) or t.startswith(("- ", "#")):
            return False
        if t:
            return True
    return False


def undecided(text: str) -> list[str]:
    """Every field in sections 1-7 still undecided: a placeholder, an empty
    label, a template choice left unchosen, or a table with no rows."""
    out = []
    sections = split_sections(text)
    for n in FROZEN_SECTIONS:
        body = strip_comments(sections.get(n, ""))
        if n not in sections:
            out.append(f"section {n}: missing")
            continue
        lines = body.splitlines()
        for i, line in enumerate(lines):
            s = line.strip()
            reasons = [f"placeholder {ph}" for ph in PLACEHOLDER_RE.findall(s)]
            # A label's own hint ("answerable yes/no") is not a choice left open.
            choosable = LABEL_HINT_RE.sub("", s)
            reasons += [f"unchosen '{c}'" for c in CHOICES if c in choosable]
            if is_label(s) and not label_filled(lines[i + 1:]):
                reasons.append("empty")
            if reasons:
                out.append(f"section {n}: {'; '.join(reasons)}: {s}")
        for header, rows in tables(body):
            if not rows:
                out.append(f"section {n}: table '{header[0] if header else ''}' has no rows "
                           "(write a row, or 'none')")
    return out


def normalize(body: str) -> str:
    lines = (ln.rstrip() for ln in strip_comments(body).splitlines())
    return "\n".join(ln for ln in lines if ln)


def digest(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def fingerprint(text: str) -> dict:
    """Hashes of sections 1-7, and of the fields whose change makes a new
    experiment rather than an amendment."""
    sec = split_sections(text)
    sections = {n: digest(normalize(sec.get(n, ""))) for n in FROZEN_SECTIONS}
    pinned_src = {
        "question": block_value(sec.get("1", ""), "Question"),
        "population": json.dumps([
            block_value(sec.get("2", ""), "Selection rule"),
            table(sec.get("2", ""), "fixture"),
        ], sort_keys=True),
        "key": line_value(sec.get("4", ""), "Key"),
        "primary measure": json.dumps([
            line_value(sec.get("5", ""), "Primary measure"),
            line_value(sec.get("5", ""), "Definition"),
        ]),
    }
    return {
        "hash": digest("\n".join(sections[n] for n in FROZEN_SECTIONS)),
        "sections": sections,
        "pinned": {k: digest(v) for k, v in pinned_src.items()},
    }


def held_fixed(text: str) -> dict[str, str]:
    return {r["field"]: r["value"] for r in table(split_sections(text).get("3", ""), "field")}


def arms(text: str) -> dict[str, str]:
    return {r["arm"]: r["identified by"] for r in table(split_sections(text).get("3", ""), "arm")}


def key_path(text: str) -> str:
    """The path on section 4's Key line, before ', version'."""
    v = line_value(split_sections(text).get("4", ""), "Key")
    path = v.split(",", 1)[0].strip().strip("`")
    return "" if is_none(path) or PLACEHOLDER_RE.search(path) else path


def key_version(text: str) -> str:
    m = KEY_VERSION_RE.search(line_value(split_sections(text).get("4", ""), "Key"))
    return m.group(1).rstrip(",.") if m else ""


def key_version_conflict(text: str) -> str:
    """Section 3's key version and section 4's, when both are written and differ."""
    kv, fixed_kv = key_version(text), held_fixed(text).get("key version", "")
    if not kv or not fixed_kv or is_none(fixed_kv) or PLACEHOLDER_RE.search(fixed_kv) \
            or PLACEHOLDER_RE.search(kv) or same_version(kv, fixed_kv):
        return ""
    return f"section 4 key version {kv!r} differs from section 3 {fixed_kv!r}"


def same_version(a: str, b: str) -> bool:
    """Equal, or one a prefix of the other (short and long commit hashes)."""
    a, b = a.strip().strip("`"), b.strip().strip("`")
    if not a or not b:
        return False
    if a == b:
        return True
    short, long_ = sorted((a, b), key=len)
    return len(short) >= 7 and long_.startswith(short)


def is_none(v: str) -> bool:
    return v.strip().lower() in NONE_VALUES


def run_ids(spec: str) -> list[str]:
    """`0001-0003, 7` -> ['0001', '0002', '0003', '0007']. Raises ValueError."""
    out = []
    for tok in re.split(r"[,\s]+", spec.strip()):
        if not tok:
            continue
        lo, _, hi = tok.partition("-")
        a, b = int(lo), int(hi or lo)
        out.extend(f"{i:04d}" for i in range(a, b + 1))
    return out


# --- ledger -------------------------------------------------------------------


def read_ledger(exp: Path) -> tuple[list[dict], list[str]]:
    """Records, and integrity problems (parse errors, broken chain)."""
    path = exp / LEDGER
    if not path.exists():
        return [], []
    records, problems, prev = [], [], ""
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        try:
            rec = json.loads(line)
        except json.JSONDecodeError as exc:
            problems.append(f"line {n}: not JSON ({exc.msg})")
            prev = digest(line)
            continue
        if rec.get("prev") != prev:
            problems.append(f"line {n}: chain broken (an earlier line was edited, "
                            "removed or reordered)")
        records.append(rec)
        prev = digest(line)
    return records, problems


def append(exp: Path, rec: dict, now: str) -> dict:
    path = exp / LEDGER
    prev = ""
    if path.exists():
        lines = path.read_text(encoding="utf-8").splitlines()
        prev = digest(lines[-1]) if lines else ""
    rec = {"kind": rec.pop("kind"), "ts": now, **rec, "prev": prev}
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, sort_keys=False, ensure_ascii=False) + "\n")
    return rec


def last_fingerprint(records: list[dict]) -> dict | None:
    for rec in reversed(records):
        if rec.get("kind") in ("freeze", "amend"):
            return rec
    return None


# --- checks -------------------------------------------------------------------


def finding(check: str, where: str, message: str) -> dict:
    return {"check": check, "where": where, "message": message}


def run_findings(text: str, run: dict, scores: list[dict]) -> list[dict]:
    """Does this run belong to an arm of the frozen design?"""
    out, rid = [], f"run {run.get('run')}"
    arm_table, fixed = arms(text), held_fixed(text)
    arm = run.get("arm", "")
    if arm not in arm_table:
        out.append(finding("unknown-arm", rid, f"arm '{arm}' is not in section 3 "
                           f"({', '.join(arm_table) or 'no arms'})"))
    elif not same_version(run.get("commit", ""), arm_table[arm]):
        out.append(finding("commit-mismatch", rid, f"commit {run.get('commit')!r} is not "
                           f"arm '{arm}' ({arm_table[arm]})"))
    recorded = run.get("fixed", {})
    for field, want in fixed.items():
        if is_none(want):
            continue
        if field in INSTRUMENT_FIELDS:
            attr = INSTRUMENT_FIELDS[field]
            have = [s.get(attr, "") for s in scores if s.get(attr)]
            if have and not any(same_version(h, want) for h in have):
                out.append(finding("instrument-mismatch", rid, f"{field} is {want!r}; run "
                                   f"scored only under {sorted(set(have))}"))
            continue
        if field not in recorded:
            out.append(finding("fixed-missing", rid, f"'{field}' not recorded; cannot tell "
                               "whether the run belongs to an arm"))
        elif recorded[field] != want and not same_version(recorded[field], want):
            out.append(finding("fixed-mismatch", rid, f"'{field}' is {recorded[field]!r}, "
                               f"section 3 holds {want!r} fixed"))
    for field in recorded:
        if field not in fixed:
            out.append(finding("fixed-unknown", rid, f"'{field}' is not a held-fixed field "
                               "in section 3"))
    return out


def in_arm(text: str, run: dict) -> bool:
    """The run's arm, commit and held-fixed values match section 3. Scoring and
    extra recorded fields don't decide membership."""
    return not any(f["check"] in ("unknown-arm", "commit-mismatch", "fixed-missing",
                                  "fixed-mismatch") for f in run_findings(text, run, []))


def check(exp: Path) -> list[dict]:
    out: list[dict] = []
    doc = exp / DOC
    if not doc.exists():
        return [finding("missing", str(exp), f"no {DOC}")]
    text = doc.read_text(encoding="utf-8")
    records, problems = read_ledger(exp)
    out += [finding("ledger", LEDGER, p) for p in problems]

    where = exp.resolve()  # `check .` from inside the directory
    if where.parent.name != "experiments" or not DIR_RE.match(where.name):
        out.append(finding("layout", str(exp), "expected experiments/<YYYY-MM-DD>-<slug>/"))

    m = STATUS_RE.search(text)
    status = m.group(1).strip() if m else ""
    fp_rec = last_fingerprint(records)
    runs = [r for r in records if r.get("kind") == "run"]
    if status not in STATUSES:
        out.append(finding("status", "header", f"Status {status!r} is not one of {STATUSES}"))
    if status in ("running", "closed") and fp_rec is None:
        out.append(finding("status", "header", f"Status {status} but the ledger has no "
                           "freeze record"))
    if status == "draft" and runs:
        out.append(finding("status", "header", f"Status draft but the ledger has "
                           f"{len(runs)} run(s)"))

    if fp_rec is not None:
        now = fingerprint(text)
        if now["hash"] != fp_rec["hash"]:
            changed = [n for n in FROZEN_SECTIONS
                       if now["sections"][n] != fp_rec["sections"].get(n)]
            out.append(finding("frozen-edited", "sections " + ", ".join(changed),
                               "edited since the last freeze/amend record; record an "
                               "amendment or revert"))
        rows = table(split_sections(text).get("9", ""), "date (UTC)")
        whats = {r.get("what changed", "") for r in rows}
        for rec in records:
            if rec.get("kind") == "amend" and rec.get("what") not in whats:
                out.append(finding("amendment-removed", "section 9", f"ledger amendment "
                                   f"{rec.get('ts')} ('{rec.get('what')}') has no row"))

    conflict = key_version_conflict(text)
    if conflict:
        out.append(finding("key-version", "sections 3, 4", conflict))

    scores_by_run: dict[str, list[dict]] = {}
    for rec in records:
        if rec.get("kind") == "score":
            scores_by_run.setdefault(rec.get("run", ""), []).append(rec)
    by_id = {r.get("run"): r for r in runs}
    kp = key_path(text)
    for run in runs:
        out += run_findings(text, run, scores_by_run.get(run.get("run"), []))
        for raw in run.get("raw", []):
            if not (exp / raw).exists():
                out.append(finding("raw-missing", f"run {run.get('run')}", f"{raw} is gone"))
            elif kp and kp.encode() in (exp / raw).read_bytes():
                out.append(finding("key-exposure", f"run {run.get('run')}", f"{raw} mentions "
                                   f"the key path {kp}; the system under test may have read it"))

    out += result_findings(text, by_id, scores_by_run)
    return out


def result_findings(text: str, by_id: dict, scores_by_run: dict) -> list[dict]:
    out = []
    fixed, arm_table = held_fixed(text), arms(text)
    m = re.match(r"\d+", line_value(split_sections(text).get("6", ""), "Runs per arm"))
    planned = int(m.group()) if m else 0
    for row in table(split_sections(text).get("8", ""), "figure"):
        where = f"result '{row.get('figure', '')}'"
        try:
            ids = run_ids(row.get("runs", ""))
        except ValueError:
            out.append(finding("result-runs", where, f"cannot read runs {row.get('runs')!r}"))
            continue
        if not ids:
            out.append(finding("result-runs", where, "cites no runs"))
            continue
        missing = [i for i in ids if i not in by_id]
        if missing:
            out.append(finding("result-runs", where, f"runs not in ledger: {missing}"))
        cited = [by_id[i] for i in ids if i in by_id]
        run_fields = [f for f in fixed if f not in INSTRUMENT_FIELDS]
        variants = {json.dumps([r.get("fixed", {}).get(f) for f in run_fields]) for r in cited}
        if len(variants) > 1:
            out.append(finding("result-pooled", where, "pools runs whose held-fixed values "
                               "differ; it measures no single treatment"))
        off = [r.get("run") for r in cited if run_findings(text, r, scores_by_run.get(r.get("run"), []))]
        if row.get("same section-3 values?", "").lower().startswith("yes") and off:
            out.append(finding("result-claim", where, f"says same section-3 values, but runs "
                               f"{off} differ from section 3"))
        if planned:
            for arm in sorted({r.get("arm") for r in cited if r.get("arm") in arm_table}):
                n = sum(1 for r in cited if r.get("arm") == arm and in_arm(text, r))
                if n < planned:
                    out.append(finding("result-incomplete", where, f"arm '{arm}': {n} of the "
                                       f"{planned} runs section 6 fixes; not a gate verdict"))
        for col, attr in (("key version", "key"), ("scorer version", "scorer")):
            v = row.get(col, "")
            if is_none(v):
                continue
            if not v:
                out.append(finding("result-unversioned", where, f"no {col}"))
                continue
            unscored = [r.get("run") for r in cited
                        if not any(same_version(s.get(attr, ""), v)
                                   for s in scores_by_run.get(r.get("run"), []))]
            if unscored:
                out.append(finding("result-instrument", where, f"{col} {v!r}, but runs "
                                   f"{unscored} have no score under it"))
            current = fixed.get(col, "")
            if current and not is_none(current) and not same_version(v, current):
                out.append(finding("result-stale", where, f"computed under {col} {v!r}; "
                                   f"section 3 now holds {current!r}. Recompute, or record "
                                   "why it stands in Amendments"))
    return out


# --- commands -----------------------------------------------------------------


def set_header(text: str, regex: re.Pattern, label: str, value: str) -> str:
    return regex.sub(lambda _: f"{label}: {value}", text, count=1)


def do_freeze(exp: Path, now: str) -> None:
    doc = exp / DOC
    text = doc.read_text(encoding="utf-8")
    m = STATUS_RE.search(text)
    if not m or m.group(1).strip() != "draft":
        raise Refused(f"freeze needs Status draft, found {m.group(1).strip() if m else 'none'!r}")
    missing = undecided(text)
    conflict = key_version_conflict(text)
    if conflict:
        missing.append(f"sections 3, 4: {conflict}")
    if missing:
        raise Refused("cannot freeze, undecided:\n  " + "\n  ".join(missing))
    stamp = now.replace("T", " ")[:16] + " UTC"
    text = set_header(text, STATUS_RE, "Status", "running")
    text = set_header(text, FROZEN_RE, "Frozen at", stamp)
    append(exp, {"kind": "freeze", **fingerprint(text)}, now)
    doc.write_text(text, encoding="utf-8")


def status_of(exp: Path) -> str:
    m = STATUS_RE.search((exp / DOC).read_text(encoding="utf-8"))
    return m.group(1).strip() if m else ""


def require_open(exp: Path) -> None:
    if not (exp / DOC).exists():
        raise Refused(f"no {DOC} in {exp}")
    if status_of(exp) == "closed":
        raise Refused("experiment is closed")


def kv_pairs(items: list[str] | None, what: str) -> dict[str, str]:
    out = {}
    for item in items or []:
        if "=" not in item:
            raise Refused(f"{what} {item!r} is not field=value")
        k, v = item.split("=", 1)
        out[k.strip()] = v.strip()
    return out


def cmd_new(a, now: str) -> int:
    if not SLUG_RE.match(a.slug):
        raise Refused(f"slug {a.slug!r}: lowercase letters, digits and hyphens")
    day = a.date or now[:10]
    exp = Path(a.root) / "experiments" / f"{day}-{a.slug}"
    if exp.exists():
        raise Refused(f"{exp} exists")
    text = TEMPLATE.read_text(encoding="utf-8")
    text = text.replace("<slug>", a.slug, 1).replace("Opened: <YYYY-MM-DD>", f"Opened: {day}", 1)
    exp.mkdir(parents=True)
    (exp / DOC).write_text(text, encoding="utf-8")
    print(exp)
    return 0


def cmd_freeze(a, now: str) -> int:
    exp = Path(a.exp)
    require_open(exp)
    do_freeze(exp, now)
    print(f"frozen at {now}")
    return 0


def cmd_log(a, now: str) -> int:
    exp = Path(a.exp)
    require_open(exp)
    if status_of(exp) == "draft":
        do_freeze(exp, now)
        print(f"frozen at {now} (first run)")
    for raw in a.raw or []:
        if not (exp / raw).exists():
            raise Refused(f"raw {raw} does not exist under {exp}; write it first")
    values = kv_pairs(a.set, "--set")
    fixed = held_fixed((exp / DOC).read_text(encoding="utf-8"))
    for field in values:
        if field in INSTRUMENT_FIELDS:
            raise Refused(f"'{field}' belongs to the score, not the run: pass it to `score`")
        if field not in fixed:
            raise Refused(f"'{field}' is not a held-fixed field in section 3 "
                          f"({', '.join(fixed)}); use --note for anything else")
    records, _ = read_ledger(exp)
    n = 1 + sum(1 for r in records if r.get("kind") == "run")
    rec = {"kind": "run", "run": f"{n:04d}", "arm": a.arm, "commit": a.commit, "fixed": values}
    if a.raw:
        rec["raw"] = a.raw
    if a.note:
        rec["note"] = a.note
    rec = append(exp, rec, now)
    print(f"run {rec['run']}")
    for f in run_findings((exp / DOC).read_text(encoding="utf-8"), rec, []):
        print(f"WARN {f['check']}  {f['where']}: {f['message']}")
    return 0


def cmd_score(a, now: str) -> int:
    exp = Path(a.exp)
    require_open(exp)
    records, _ = read_ledger(exp)
    rid = f"{int(a.run):04d}"
    if not any(r.get("kind") == "run" and r.get("run") == rid for r in records):
        raise Refused(f"run {rid} is not in the ledger")
    rec = {"kind": "score", "run": rid, "scorer": a.scorer, "values": kv_pairs(a.value, "--value")}
    if a.key:
        rec["key"] = a.key
    append(exp, rec, now)
    print(f"scored run {rid} under {a.scorer}")
    return 0


def cmd_amend(a, now: str) -> int:
    exp = Path(a.exp)
    require_open(exp)
    if status_of(exp) != "running":
        raise Refused("amend needs Status running (a draft is still editable in place)")
    doc = exp / DOC
    text = doc.read_text(encoding="utf-8")
    records, _ = read_ledger(exp)
    fp_old, fp = last_fingerprint(records), fingerprint(text)
    if fp_old is None:
        raise Refused("ledger has no freeze record")
    moved = [k for k, v in fp["pinned"].items() if fp_old.get("pinned", {}).get(k) != v]
    if moved:
        raise Refused(f"changes the {', '.join(moved)}: that is a new experiment, not an "
                      "amendment. Revert the edit and run `new`.")
    if a.data_seen not in ("yes", "no"):
        raise Refused("--data-seen must be yes or no")
    if any("|" in v for v in (a.what, a.runs, a.comparable)):
        raise Refused("'|' would break the amendments table")
    row = f"| {now[:16].replace('T', ' ')} | {a.what} | {a.data_seen} | {a.runs} | {a.comparable} |"
    marks = [m for m in SECTION_RE.finditer(text) if m.group(1) == "9"]
    if not marks:
        raise Refused("no section 9")
    start = marks[0].end()
    nxt = SECTION_RE.search(text, start)
    end = nxt.start() if nxt else len(text)
    body = text[start:end].rstrip("\n") + "\n" + row + "\n"
    text = text[:start] + body + text[end:]
    append(exp, {"kind": "amend", "what": a.what, "data_seen": a.data_seen, "runs": a.runs,
                 "comparable": a.comparable, **fp}, now)
    doc.write_text(text, encoding="utf-8")
    print("amendment recorded")
    return 0


def report(exp: Path, findings: list[dict], as_json: bool) -> None:
    if as_json:
        print(json.dumps({"experiment": str(exp), "findings": findings}, indent=2))
        return
    for f in findings:
        print(f"{f['check']}  {f['where']}: {f['message']}")
    print(f"{len(findings)} finding(s)" if findings else "clean")


def cmd_check(a, now: str) -> int:
    exp = Path(a.exp)
    findings = check(exp)
    report(exp, findings, a.json)
    return 1 if findings else 0


def cmd_close(a, now: str) -> int:
    exp = Path(a.exp)
    require_open(exp)
    if status_of(exp) != "running":
        raise Refused("close needs Status running")
    findings = check(exp)
    if findings:
        report(exp, findings, False)
        raise Refused("findings outstanding")
    doc = exp / DOC
    text = doc.read_text(encoding="utf-8")
    if not table(split_sections(text).get("8", ""), "figure"):
        raise Refused("section 8 has no results; record what was found, even 'abandoned'")
    append(exp, {"kind": "close"}, now)
    doc.write_text(set_header(text, STATUS_RE, "Status", "closed"), encoding="utf-8")
    print("closed")
    return 0


# --- hooks --------------------------------------------------------------------


def experiment_dir(path: Path) -> Path | None:
    """The experiment directory `path` sits directly in, if any."""
    d = path.parent
    return d if d.parent.name == "experiments" and DIR_RE.match(d.name) else None


def headers(text: str) -> tuple[str, str]:
    s, f = STATUS_RE.search(text), FROZEN_RE.search(text)
    return (s.group(1).strip() if s else "", f.group(1).strip() if f else "")


def after_edit(tool: str, inp: dict, current: str) -> str | None:
    """The file text a Write/Edit/MultiEdit would leave, or None if unknown."""
    if tool == "Write":
        return inp.get("content", "")
    edits = inp.get("edits") if tool == "MultiEdit" else [inp]
    text = current
    for e in edits or []:
        old, new = e.get("old_string", ""), e.get("new_string", "")
        if old not in text:
            return None
        text = text.replace(old, new) if e.get("replace_all") else text.replace(old, new, 1)
    return text


def guard(event: dict) -> str:
    """PreToolUse: the reason to deny, or '' to let the call through."""
    tool, inp = event.get("tool_name", ""), event.get("tool_input") or {}
    if tool not in ("Write", "Edit", "MultiEdit") or not inp.get("file_path"):
        return ""
    path = Path(inp["file_path"])
    if not path.is_absolute():
        path = Path(event.get("cwd") or ".") / path
    if experiment_dir(path) is None:
        return ""
    if path.name == LEDGER:
        return (f"{path} is append-only and written only by experiment.py "
                "(log, score, amend, close). A hand edit breaks the hash chain.")
    if path.name == DOC and path.exists():
        current = path.read_text(encoding="utf-8")
        new = after_edit(tool, inp, current)
        if new is not None and headers(new) != headers(current):
            return "Status and Frozen at are written only by experiment.py (freeze, log, close)."
    return ""


def session_context(root: Path) -> str:
    """SessionStart: open experiments under `root` and their findings."""
    lines = []
    for doc in sorted(root.glob(f"experiments/*/{DOC}")):
        exp = doc.parent
        status = status_of(exp)
        if status == "closed":
            continue
        found = check(exp) if status == "running" else []
        rel = exp.relative_to(root)
        lines.append(f"- {rel}: {status}, " + (f"{len(found)} finding(s)" if found else "clean"))
        lines += [f"    {f['check']}  {f['where']}: {f['message']}" for f in found[:5]]
        if len(found) > 5:
            lines.append(f"    ... {len(found) - 5} more")
    if not lines:
        return ""
    return ("Open experiments (experiment plugin). Before any analysis, comparison or "
            "new run on one of them, read its EXPERIMENT.md in full and run `check`; "
            "a summary of an earlier session is not the definition.\n" + "\n".join(lines))


def cmd_hook(a, now: str) -> int:
    try:
        event = json.load(sys.stdin)
    except json.JSONDecodeError:
        event = {}
    if a.event == "guard":
        reason = guard(event)
        if reason:
            print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                                     "permissionDecision": "deny",
                                                     "permissionDecisionReason": reason}}))
        return 0
    root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or event.get("cwd") or ".")
    ctx = session_context(root)
    if ctx:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart",
                                                 "additionalContext": ctx}}))
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--now", help="UTC time to record, YYYY-MM-DDTHH:MM:SSZ (default: now)")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("new", help="create experiments/<date>-<slug>/EXPERIMENT.md")
    s.add_argument("slug")
    s.add_argument("--root", required=True, help="project root")
    s.add_argument("--date", help="YYYY-MM-DD (default: UTC date of --now)")
    s.set_defaults(fn=cmd_new)

    s = sub.add_parser("freeze", help="refuse if undecided; else freeze sections 1-7")
    s.add_argument("exp")
    s.set_defaults(fn=cmd_freeze)

    s = sub.add_parser("log", help="append a run (freezes a draft first)")
    s.add_argument("exp")
    s.add_argument("--arm", required=True)
    s.add_argument("--commit", required=True)
    s.add_argument("--set", action="append", metavar="FIELD=VALUE",
                   help="a held-fixed field as it actually was for this run")
    s.add_argument("--raw", action="append", metavar="PATH", help="output, relative to exp dir")
    s.add_argument("--note")
    s.set_defaults(fn=cmd_log)

    s = sub.add_parser("score", help="append a score for a run (rescores append too)")
    s.add_argument("exp")
    s.add_argument("--run", required=True)
    s.add_argument("--scorer", required=True, help="scorer version, or 'hand:<who>'")
    s.add_argument("--key", help="key version scored against")
    s.add_argument("--value", action="append", metavar="NAME=VALUE")
    s.set_defaults(fn=cmd_score)

    s = sub.add_parser("amend", help="record an edit to sections 1-7 in section 9")
    s.add_argument("exp")
    s.add_argument("--what", required=True)
    s.add_argument("--data-seen", required=True, help="yes / no")
    s.add_argument("--runs", required=True, help="runs affected")
    s.add_argument("--comparable", required=True, help="still comparable with")
    s.set_defaults(fn=cmd_amend)

    s = sub.add_parser("check", help="report drift")
    s.add_argument("exp")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_check)

    s = sub.add_parser("close", help="refuse on findings; else Status closed")
    s.add_argument("exp")
    s.set_defaults(fn=cmd_close)

    s = sub.add_parser("hook", help="Claude Code hook entry point; reads the event on stdin")
    s.add_argument("event", choices=("session-start", "guard"))
    s.set_defaults(fn=cmd_hook)

    a = p.parse_args(argv)
    now = a.now or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    try:
        return a.fn(a, now)
    except Refused as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
