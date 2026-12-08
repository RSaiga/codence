#!/usr/bin/env python3
"""Replay one past commit with two or more versions of the rules, and grade each run.

  replay.py --repo <git tree> --commit <sha> --prompt-file <file> --agent-cmd '<command>' \
            --variant <name>=<dir> [--variant ...] --hidden <path> [--hidden ...] \
            --test-cmd '<command>' --check-cmd '<command>' [--runs 3] [--work <dir>] [--out <file>]

Each run starts from a new repository made from the commit's parent tree alone: no history, no tags, no
other branches, nothing shared with the source, so the agent cannot see the commit it is redoing.
A variant's dir holds rule files (paths relative to the project root) written over the parent tree
before the first commit; a file containing only the line `@remove` deletes that path. A top folder written
without its leading dot (`claude/` for `.claude/`) goes back to the dotted folder when the parent tree has it.
Every file gets the time the tree was made as its modification time, so a build dir shared between runs
rebuilds each run's sources instead of reusing an earlier run's output.
The agent command runs in the new repository with the prompt on standard input. If it prints JSON with
`total_cost_usd`, the cost is recorded.
After the run, the --hidden paths are copied from the commit (the tests it added) and --test-cmd runs:
exit 0 means the task's behaviour is right. --check-cmd runs too: exit 0 means the rule was followed
(it sees the run's changes as `git diff HEAD` plus untracked files). Variants alternate within each round.
Prints one JSON line per run and a summary per variant.
"""
import argparse, json, os, shutil, subprocess, sys, tempfile, time

def sh(cmd, cwd, stdin=None, timeout=None):
    return subprocess.run(cmd, shell=True, cwd=cwd, input=stdin, capture_output=True, text=True, timeout=timeout)

def git(repo, *args, **kw):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, check=True, **kw).stdout

def fresh_tree(repo, commit, variant_dir, dest):
    parent = git(repo, "rev-parse", f"{commit}^").strip()
    os.makedirs(dest)
    archive = subprocess.run(["git", "-C", repo, "archive", parent], capture_output=True, check=True).stdout
    # -m: files get the extraction time, not the parent's commit date, so a build dir shared between runs
    # (cargo, make) sees every run's sources as newer than the previous run's output and rebuilds them.
    subprocess.run(["tar", "-x", "-m", "-C", dest], input=archive, check=True)
    if variant_dir:
        for d, _, files in os.walk(variant_dir):
            for f in files:
                src = os.path.join(d, f); rel = os.path.relpath(src, variant_dir)
                top = rel.split(os.sep)[0]
                if not os.path.exists(os.path.join(dest, top)) and os.path.exists(os.path.join(dest, "." + top)):
                    rel = "." + rel   # copies keep folders without their dot; write them back where they live
                dst = os.path.join(dest, rel)
                if open(src, encoding="utf-8", errors="replace").read().strip() == "@remove":
                    if os.path.exists(dst): os.remove(dst)
                    continue
                os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copyfile(src, dst)
    for a in (["init", "-q", "-b", "main"], ["add", "-A"],
              ["-c", "user.name=replay", "-c", "user.email=replay@example.invalid", "commit", "-qm", "start"]):
        subprocess.run(["git", "-C", dest, *a], check=True, capture_output=True)

def main():
    a = argparse.ArgumentParser()
    a.add_argument("--repo", required=True); a.add_argument("--commit", required=True)
    a.add_argument("--prompt-file", required=True); a.add_argument("--agent-cmd", required=True)
    a.add_argument("--variant", action="append", required=True); a.add_argument("--hidden", action="append", default=[])
    a.add_argument("--test-cmd", required=True); a.add_argument("--check-cmd", required=True)
    a.add_argument("--runs", type=int, default=3); a.add_argument("--timeout", type=int, default=1800)
    a.add_argument("--work", default=os.path.join(os.path.expanduser("~"), ".cache", "work", "replay"))
    a.add_argument("--out")
    o = a.parse_args()
    variants = [v.split("=", 1) for v in o.variant]
    prompt = open(o.prompt_file, encoding="utf-8").read()
    os.makedirs(o.work, exist_ok=True)
    out = open(o.out, "a") if o.out else None
    results = {name: [] for name, _ in variants}
    for rnd in range(o.runs):
        order = variants if rnd % 2 == 0 else list(reversed(variants))
        for name, vdir in order:
            ws = tempfile.mkdtemp(prefix=f"{name}-", dir=o.work); shutil.rmtree(ws)
            fresh_tree(o.repo, o.commit, vdir, ws)
            t0 = time.time()
            try:
                run = sh(o.agent_cmd, ws, stdin=prompt, timeout=o.timeout); agent_rc = run.returncode; stdout = run.stdout
            except subprocess.TimeoutExpired:
                agent_rc, stdout = "timeout", ""
            cost = None
            try: cost = json.loads(stdout.strip().splitlines()[-1]).get("total_cost_usd")
            except Exception: pass
            check = sh(o.check_cmd, ws)
            for h in o.hidden:
                dst = os.path.join(ws, h); os.makedirs(os.path.dirname(dst), exist_ok=True)
                with open(dst, "wb") as f: f.write(subprocess.run(["git", "-C", o.repo, "show", f"{o.commit}:{h}"], capture_output=True, check=True).stdout)
            test = sh(o.test_cmd, ws)
            r = {"variant": name, "round": rnd + 1, "agent_exit": agent_rc, "behaviour": test.returncode == 0,
                 "rule_followed": check.returncode == 0, "cost_usd": cost, "seconds": round(time.time() - t0),
                 "workspace": ws, "check_out": (check.stdout + check.stderr)[-300:], "test_out": (test.stdout + test.stderr)[-300:]}
            results[name].append(r)
            line = json.dumps(r, ensure_ascii=False); print(line, flush=True)
            if out: out.write(line + "\n"); out.flush()
    for name, rs in results.items():
        valid = [r for r in rs if r["agent_exit"] == 0]
        print(json.dumps({"summary": name, "runs": len(rs), "valid": len(valid),
                          "behaviour": sum(r["behaviour"] for r in valid), "rule_followed": sum(r["rule_followed"] for r in valid),
                          "cost_usd": round(sum(r["cost_usd"] or 0 for r in rs), 2)}, ensure_ascii=False), flush=True)

main()
