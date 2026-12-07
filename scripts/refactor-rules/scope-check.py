#!/usr/bin/env python3
"""Check that a narrower scope for a rule still covers the past work the rule was about.

  scope-check.py --repo <git tree> --old '<glob>,...' --new '<glob>,...' \
                 [--ident '<regex>' ...] [--place '<glob>' ...] [--limit 500] [--rev HEAD]

Files are gathered from the last --limit commits in two ways:
  --ident  files whose changed lines match the regex (names the rule mentions);
  --place  files added or changed under the places the rule is about, whether or not they name anything.
Only files the old scope covered count. Each must be covered by the new scope; a file a commit added must be
covered by a glob with '**' (a list of today's folders misses the next new one).
Prints JSON with the counts and every file left outside; exits 1 if any, 2 when nothing matched (no evidence either way). When some are outside, it also prints
`covering`: scopes built from folder globs that cover every gathered file, with how often each would still load.
"""
import argparse, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rulesfs import glob_match

def git(repo, *args):
    return subprocess.run(["git", "-c", "core.quotepath=off", "-C", repo, *args], capture_output=True, text=True, check=True).stdout

def by_ident(repo, rx, limit):
    found = {}
    out = git(repo, "log", REV, "-n", str(limit), "-G", rx, "--format=@@@COMMIT %H", "-p", "--unified=0", "--no-renames", "--no-color", "--no-ext-diff", "--src-prefix=a/", "--dst-prefix=b/")
    commit = path = None; added = False
    pat = re.compile(rx)
    for line in out.splitlines():
        if line.startswith("@@@COMMIT "): commit = line[10:]; continue
        if line.startswith("diff --git "): path = line.split(" b/", 1)[1]; added = False; continue
        if line.startswith("new file mode"): added = True; continue
        if line.startswith(("+++", "---")): continue
        if line[:1] in "+-" and path and pat.search(line[1:]):
            found.setdefault((commit, path), added)
    return found

def by_place(repo, place, limit):
    found = {}
    out = git(repo, "log", REV, "-n", str(limit), "--format=@%H", "--name-status", "--no-renames", "--", f":(glob){place}")
    commit = None
    for line in out.splitlines():
        if line.startswith("@"): commit = line[1:]; continue
        parts = line.split("\t")
        if len(parts) == 2 and parts[0] in ("A", "M"): found.setdefault((commit, parts[1]), parts[0] == "A")
    return found

def touched(repo, olds, limit):
    """For each recent commit, the files it touched inside the old scope."""
    out = git(repo, "log", REV, "-n", str(limit), "--format=@@@COMMIT %H", "--name-only", "--no-renames")
    commits, cur = [], None
    for line in out.splitlines():
        if line.startswith("@@@COMMIT "): cur = []; commits.append(cur); continue
        if line and any(glob_match(g, line) for g in olds): cur.append(line)
    return [c for c in commits if c]

def covering(repo, olds, paths, limit):
    """Scopes made of folder/** globs that cover every gathered file, from shallow to deep,
    each with the share of recent commits inside the old scope that would still load the rule."""
    base = min(len(g.split("**")[0].strip("/").split("/")) if g.split("**")[0].strip("/") else 0 for g in olds)
    history = touched(repo, olds, limit)
    out = []
    for depth in range(1, 4):
        globs = sorted({"/".join(p.split("/")[:base + depth]) + "/**" if p.count("/") >= base + depth else p for p in paths})
        if len(globs) > 12: break
        loads = sum(1 for c in history if any(glob_match(g, f) for g in globs for f in c))
        out.append({"globs": globs, "loads_in": f"{loads}/{len(history)} recent commits inside the old scope"})
    return out

def main():
    a = argparse.ArgumentParser()
    a.add_argument("--repo", required=True); a.add_argument("--old", required=True); a.add_argument("--new", required=True)
    a.add_argument("--ident", action="append", default=[]); a.add_argument("--place", action="append", default=[])
    a.add_argument("--limit", type=int, default=500); a.add_argument("--rev", default="HEAD")
    o = a.parse_args()
    global REV; REV = o.rev
    old = [g for g in o.old.split(",") if g]; new = [g for g in o.new.split(",") if g]
    if not o.ident and not o.place: sys.exit("give at least one --ident or --place")
    files = {}
    for rx in o.ident: files.update(by_ident(o.repo, rx, o.limit))
    for p in o.place: files.update(by_place(o.repo, p, o.limit))
    files = {k: v for k, v in files.items() if any(glob_match(g, k[1]) for g in old)}
    if not files:
        print(json.dumps({"commits": 0, "files": 0, "outside": [], "verdict": "inconclusive: no past change matched"}, indent=1))
        sys.exit(2)
    outside = []
    for (commit, path), added in sorted(files.items()):
        hit = [g for g in new if glob_match(g, path)]
        if not hit: outside.append({"commit": commit[:10], "file": path, "why": "not in the new scope"})
        elif added and not any("**" in g for g in hit):
            outside.append({"commit": commit[:10], "file": path, "why": "a new file, matched only by a glob without **"})
    commits = {c for c, _ in files}
    result = {"commits": len(commits), "files": len(files), "outside": outside}
    if outside: result["covering"] = covering(o.repo, old, sorted({p for _, p in files}), o.limit)
    print(json.dumps(result, ensure_ascii=False, indent=1))
    sys.exit(1 if outside else 0)

main()
