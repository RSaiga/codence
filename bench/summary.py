#!/usr/bin/env python3
"""Summarise a bench results.jsonl per task and variant: cost and the four token counts side by side.

    python3 bench/summary.py <results.jsonl> [--task <name>]

The verdict is still made on cost (criteria.md section 4). The token counts are shown next to it so
that a difference can be named: cache reads are the most numerous and the cheapest, output the
most expensive, so their sum alone would mostly measure cache reads.
"""
import json
import statistics
import sys

KINDS = ("input", "cache_write", "cache_read", "output")


def short(n):
    if n >= 1e6:
        return f"{n / 1e6:.2f}M"
    if n >= 1e3:
        return f"{n / 1e3:.0f}k"
    return f"{n:.0f}"


def main(argv):
    if not argv or argv[0].startswith("-"):
        print(__doc__.strip().splitlines()[2].strip(), file=sys.stderr)
        return 2
    path, only = argv[0], None
    if "--task" in argv:
        only = argv[argv.index("--task") + 1]
    groups = {}
    for line in open(path):
        line = line.strip()
        if not line:
            continue
        r = json.loads(line)
        if only and r.get("task") != only:
            continue
        groups.setdefault((r.get("task"), r.get("variant")), []).append(r)
    if not groups:
        print("no runs", file=sys.stderr)
        return 1
    head = f"{'task':24s} {'variant':14s} {'n':>2s} {'pass':>4s} {'mean$':>7s} {'median$':>7s} {'min$':>6s} {'max$':>6s} " \
           + " ".join(f"{k:>11s}" for k in KINDS) + f" {'turns':>5s}"
    print(head)
    for (task, variant), runs in sorted(groups.items()):
        costs = [r.get("cost_usd") or 0 for r in runs]
        passed = sum(1 for r in runs if r.get("status") == "ok" and r.get("pass") is True)
        tokens = " ".join(f"{short(statistics.mean(r.get(k) or 0 for r in runs)):>11s}" for k in KINDS)
        turns = statistics.mean(r.get("turns") or 0 for r in runs)
        print(f"{str(task)[:24]:24s} {str(variant)[:14]:14s} {len(runs):>2d} {passed:>4d} "
              f"{statistics.mean(costs):>7.3f} {statistics.median(costs):>7.3f} {min(costs):>6.3f} {max(costs):>6.3f} "
              f"{tokens} {turns:>5.1f}")
    print("tokens are means per run; the verdict uses cost (criteria.md section 4)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
