#!/usr/bin/env python3
"""Check that rewriting the rule files keeps every rule block reachable where it was.

  blocks-check.py --before <tree> --after <tree> --files '<glob>,<glob>' [--after-files '<glob>,...'] [--skip '<glob>,...'] [--approved <file>]

--files   the rule files the agent loads by itself (globs relative to the tree root).
--skip    copies the agent does not load (translations) — never compared, never a destination.
--approved a file of blocks the user agreed to move out of auto-loaded files, separated by lines '-----'.

Every block (paragraph, whole list, table, code fence) of a rule file before the change must appear,
under a heading with the same text, in a rule file after the change that is loaded at least as widely.
Prints JSON: kept, narrowed (now only in narrower files: check them with scope-check.py), missing.
Exits 1 when any block is missing, 3 when none is missing but some now load more narrowly
(that is a change of scope: it needs the loading and the measurement, not this check alone).
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rulesfs import blocks, scope_of, covers, glob_match

def rule_files(root, globs, skip):
    out = []
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in (".git", "node_modules")]
        for f in files:
            rel = os.path.relpath(os.path.join(d, f), root)
            if any(glob_match(g, rel) for g in globs) and not any(glob_match(s, rel) for s in skip):
                out.append(rel)
    return sorted(out)

def index(root, globs, skip):
    idx = []
    for rel in rule_files(root, globs, skip):
        scope = scope_of(root, rel)
        for heading, text in blocks(open(os.path.join(root, rel), encoding="utf-8").read()):
            idx.append({"file": rel, "scope": scope, "heading": heading, "text": text})
    return idx

def main():
    a = argparse.ArgumentParser()
    a.add_argument("--before", required=True); a.add_argument("--after", required=True)
    a.add_argument("--files", required=True); a.add_argument("--skip", default="")
    a.add_argument("--after-files", default="", help="globs for --after when its paths differ (default: --files)")
    a.add_argument("--approved")
    o = a.parse_args()
    globs = [g for g in o.files.split(",") if g]; skip = [g for g in o.skip.split(",") if g]
    approved = set()
    if o.approved:
        approved = {b.strip() for b in open(o.approved, encoding="utf-8").read().split("\n-----\n") if b.strip()}
    after_globs = [g for g in o.after_files.split(",") if g] or globs
    before, after = index(o.before, globs, skip), index(o.after, after_globs, skip)
    kept = narrowed = 0; missing, narrow = [], []
    for b in before:
        if b["text"] in approved: continue
        same = [x for x in after if x["text"] == b["text"] and x["heading"] == b["heading"]]
        if any(covers(x["scope"], b["scope"]) for x in same): kept += 1; continue
        where = {"file": b["file"], "heading": b["heading"], "first_line": b["text"].splitlines()[0][:120]}
        if same:
            narrowed += 1; narrow.append({**where, "now_in": sorted({x["file"] for x in same}), "now_scope": same[0]["scope"]})
        else:
            missing.append(where)
    print(json.dumps({"kept": kept, "narrowed": narrow, "missing": missing}, ensure_ascii=False, indent=1))
    sys.exit(1 if missing else (3 if narrow else 0))

main()
