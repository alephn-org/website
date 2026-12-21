#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-AlephN-ARL-1.0
"""Compare two paired conditions in an AlephN observation log."""

import argparse
import csv
import json
import math
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

FACTORS = ("plan", "advertised_model", "region", "settings", "tool_access")
KEY = ("task_id", "prompt_set_version", "criterion", "trial")
REQUIRED = (*KEY, *FACTORS, "condition", "run_id", "utc_time", "reported_model",
            "score", "error_code")


def observations(stream, labels, vary):
    """Validate the experiment before computing any estimates."""
    reader = csv.DictReader(stream, strict=True)
    fields = reader.fieldnames or []
    if len(set(fields)) != len(fields) or "" in fields:
        raise ValueError("Header contains duplicate or empty names")
    missing = sorted(set(REQUIRED) - set(fields))
    if missing:
        raise ValueError("Missing columns: " + ", ".join(missing))
    runs, levels, grouped = {}, {}, defaultdict(dict)
    for raw in reader:
        line = reader.line_num
        if None in raw or None in raw.values():
            raise ValueError(f"Line {line}: wrong number of columns")
        row = {k: v.strip() for k, v in raw.items()}
        for field in (*KEY, *FACTORS, "run_id", "condition"):
            if not row[field]:
                raise ValueError(f"Line {line}: empty {field}")
        label = row["condition"]
        if label not in labels:
            raise ValueError(f"Line {line}: unexpected condition {label!r}")
        run = row["run_id"]
        if run in runs:
            raise ValueError(f"Lines {runs[run]}, {line}: duplicate run_id")
        runs[run] = line
        score = row["score"]
        if score not in ("", "0", "1") or (score and row["error_code"]):
            raise ValueError(f"Line {line}: use 0, 1 or blank. Errors require blank scores")
        try:
            stamp = datetime.fromisoformat(row["utc_time"].removesuffix("Z")
                                           + ("+00:00" if row["utc_time"].endswith("Z") else ""))
            if stamp.utcoffset() != timedelta(0):
                raise ValueError
        except ValueError:
            raise ValueError(f"Line {line}: utc_time must be an ISO timestamp in UTC") from None

        group = row["prompt_set_version"], row["criterion"]
        trial = row["task_id"], row["trial"]
        pair = grouped[group].setdefault(trial, {})
        if label in pair:
            raise ValueError(f"Lines {pair[label]['line']}, {line}: duplicate condition for pair")
        level = levels.setdefault((group, label), row[vary])
        if row[vary] != level:
            raise ValueError(f"Line {line}: {vary} changes within condition {label!r}")
        if pair:
            peer = next(iter(pair.values()))
            changed = [field for field in FACTORS if peer[field] != row[field]]
            if changed != [vary]:
                raise ValueError(
                    f"Lines {peer['line']}, {line}: only {vary} must change. "
                    f"Observed changes: {', '.join(changed) or 'none'}"
                )
        pair[label] = dict(row, line=line, stamp=stamp, value=int(score) if score else None)
    if not grouped:
        raise ValueError("No observations")
    return grouped


def summarize(group, trials, labels, vary):
    cells, tasks, problems = Counter(), Counter(), []
    omissions = {label: Counter(absent=0, error=0, unscored=0) for label in labels}
    levels, first = {}, Counter(baseline=0, comparison=0, tie=0)
    lower = upper = model_changes = model_unknown = 0
    for (task, trial), pair in sorted(trials.items()):
        scores, reasons = [], {}
        for label in labels:
            row = pair.get(label)
            if row:
                levels[label] = row[vary]
            scores.append(row["value"] if row else None)
            if scores[-1] is None:
                why = "absent" if not row else "error" if row["error_code"] else "unscored"
                omissions[label][why] += 1
                reasons[label] = why
        a, b = scores
        # Each unobserved score can range from zero to one independently.
        lower += (0 if b is None else b) - (1 if a is None else a)
        upper += (1 if b is None else b) - (0 if a is None else a)
        if reasons:
            problems.append(dict(task_id=task, trial=trial, reasons=reasons,
                                 lines={k: r["line"] for k, r in pair.items()}))
            continue
        left, right = (pair[label] for label in labels)
        cells[a, b] += 1
        tasks[task] += 1
        if left["stamp"] < right["stamp"]:
            first["baseline"] += 1
        elif left["stamp"] > right["stamp"]:
            first["comparison"] += 1
        else:
            first["tie"] += 1
        if not left["reported_model"] or not right["reported_model"]:
            model_unknown += 1
        elif left["reported_model"] != right["reported_model"]:
            model_changes += 1

    n = sum(cells.values())
    total = len(trials)
    result = dict(
        prompt_set_version=group[0], criterion=group[1], levels=levels,
        observed_keys=total, complete_pairs=n, task_count=len(tasks),
        omitted_by_condition=omissions, omitted_pairs=problems,
        baseline_only=cells[1, 0], comparison_only=cells[0, 1],
        both_success=cells[1, 1], both_fail=cells[0, 0],
        baseline_success=cells[1, 0] + cells[1, 1],
        comparison_success=cells[0, 1] + cells[1, 1],
        first_in_pair=first, reported_model_changes=model_changes,
        reported_model_unknown=model_unknown,
        possible_difference_pp=[100 * lower / total, 100 * upper / total],
        difference_pp=None, hoeffding_95_pp=None,
    )
    if n:
        delta = (cells[0, 1] - cells[1, 0]) / n
        # Independent task clusters, arbitrary dependence between their trials.
        squares = sum((size / n) ** 2 for size in tasks.values())
        radius = math.sqrt(2 * math.log(40) * squares)
        result.update(difference_pp=100 * delta, hoeffding_95_pp=[
            100 * max(-1, delta - radius), 100 * min(1, delta + radius)
        ])
    return result


def analyze(stream, baseline, comparison, vary):
    if not baseline or not comparison or baseline == comparison:
        raise ValueError("Supply two distinct, nonempty condition labels")
    labels = baseline, comparison
    data = observations(stream, labels, vary)
    return dict(baseline=baseline, comparison=comparison, vary=vary,
                groups=[summarize(group, trials, labels, vary)
                        for group, trials in sorted(data.items())])


def interval(bounds):
    return f"[{bounds[0]:+.2f}, {bounds[1]:+.2f}] pp"


def report(data):
    base, other = data["baseline"], data["comparison"]
    print(f"Paired success rates   {other!r} minus {base!r}   varying {data['vary']}")
    for g in data["groups"]:
        print(f"\n{g['prompt_set_version']!r} / {g['criterion']!r}   {g['levels']!r}")
        n = g["complete_pairs"]
        print(f"Complete pairs   {n}/{g['observed_keys']} across {g['task_count']} tasks")
        if n:
            for label, field in [(base, "baseline_success"), (other, "comparison_success")]:
                print(f"  {label!r}   {g[field]}/{n} ({g[field]/n:.2%})")
            print(f"Only {base!r} passed   {g['baseline_only']}    "
                  f"Only {other!r} passed   {g['comparison_only']}")
            print(f"Both passed   {g['both_success']}    Both failed   {g['both_fail']}")
            print(f"Paired difference   {g['difference_pp']:+.2f} pp")
            print(f"95% Hoeffding interval assuming independent tasks   {interval(g['hoeffding_95_pp'])}")
            order = g["first_in_pair"]
            print(f"First in pair   {base!r} {order['baseline']}    "
                  f"{other!r} {order['comparison']}    Ties {order['tie']}")
            print(f"Reported model differed in {g['reported_model_changes']} pairs, "
                  f"unavailable in {g['reported_model_unknown']}")
        else:
            print("No complete pairs. No estimate.")
        if g["omitted_pairs"]:
            print(f"Possible difference over all observed keys   {interval(g['possible_difference_pp'])}")
            for label, counts in g["omitted_by_condition"].items():
                print(f"  {label!r}   Absent {counts['absent']}    "
                      f"Errors {counts['error']}    Unscored {counts['unscored']}")
            for missing in g["omitted_pairs"]:
                print(f"  Omitted   {missing['task_id']!r}, trial {missing['trial']!r}   "
                      f"{missing['reasons']!r}   CSV lines {missing['lines']!r}")
    print("\npp = percentage points. Check order, timing and missingness before interpreting differences.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path)
    parser.add_argument("baseline")
    parser.add_argument("comparison")
    parser.add_argument("--vary", choices=FACTORS, required=True,
                        help="Single factor deliberately varied between conditions")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable results")
    args = parser.parse_args()
    try:
        with args.csv_file.open(encoding="utf-8-sig", newline="") as stream:
            data = analyze(stream, args.baseline.strip(), args.comparison.strip(), args.vary)
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(data, indent=2, sort_keys=True))
    else:
        report(data)
    return 0 if all(g["complete_pairs"] for g in data["groups"]) else 1


if __name__ == "__main__":
    sys.exit(main())
