#!/usr/bin/env python3
"""Keep the record of what was checked on a branch, taken from the commands' own output, not from a report.

    evidence.py run <label> [--cwd <dir>] -- <command> [<arg>...]
        Runs the command (no shell; put environment variables in with `env K=V`), shows its output as it
        runs, exits with its exit code, and appends one record to <root>/.codence/evidence/<branch>.jsonl:
        the label, the command, the exit code, the time taken, the commit, whether the working tree had
        changes, and the last lines of the output.
    evidence.py report [--base <ref>] [--lang ja]
        Prints Markdown: for each label, its last run and whether it ran on the commit at HEAD with no
        changes; the runs that did not; the list's progress; the commits since <base>.

<root> is the top of the git working tree, <branch> the current branch with "/" made "-".
"""
import datetime
import json
import shutil
import tempfile
import os
import subprocess
import sys
import time

TAIL = 40
WORDS = {
    "en": {"title": "What was checked",
           "lead": "Branch `{b}` at `{h}`{d}. Every line below comes from the command's own output, recorded by `evidence.py run` when it ran; the table holds the runs made on the files exactly as they are now.",
           "uncommitted": " with uncommitted changes",
           "none": "No runs were recorded on this branch.",
           "cols": "| | What | Command | Time |", "pass": "pass", "fail": "FAIL (exit {c})",
           "tail": "{l}: last lines of the output",
           "other": "Last run on other files (an older commit, or changes made since):",
           "dirty": "on `{c}` with uncommitted changes", "on": "on `{c}`",
           "list": "Test list: {x} done, {w} in progress, {o} not started.", "commits": "Commits since `{b}`:", "sep": ", "},
    "ja": {"title": "確かめたこと",
           "lead": "ブランチ `{b}` の `{h}`{d}。下はすべて、`evidence.py run` が実行したときにコマンドの出力から記録したもの。表には、今とまったく同じファイルで走らせたものだけを載せる。",
           "uncommitted": "（未コミットの変更あり）",
           "none": "このブランチでは実行の記録がない。",
           "cols": "| | 何を | コマンド | 時間 |", "pass": "成功", "fail": "失敗（終了コード {c}）",
           "tail": "{l}: 出力の最後の行",
           "other": "最後の実行が今と違うファイルだったもの（古いコミット、またはその後に変更した）:",
           "dirty": "`{c}` に未コミットの変更を加えた状態で", "on": "`{c}` で",
           "list": "テストリスト: 完了 {x}、作業中 {w}、未着手 {o}。", "commits": "`{b}` からのコミット:", "sep": "、"},
}


def git(*args, cwd=None):
    out = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    return out.stdout.strip() if out.returncode == 0 else ""


def where():
    root = git("rev-parse", "--show-toplevel")
    if not root:
        sys.exit("evidence.py: not inside a git working tree")
    branch = git("rev-parse", "--abbrev-ref", "HEAD", cwd=root) or "HEAD"
    return root, branch, branch.replace("/", "-")


def tree(root):
    """The git tree of the files as they are now (.codence/ left out): the same as the commit's tree once they are committed."""
    index = git("rev-parse", "--git-path", "index", cwd=root)
    with tempfile.TemporaryDirectory() as tmp:
        copy = os.path.join(tmp, "index")
        if index and os.path.exists(os.path.join(root, index)):
            # copy2 keeps the index's mtime: git trusts a file's stat only when it is older than the index,
            # and a fresh mtime would hide an edit made in the same second that kept the size.
            shutil.copy2(os.path.join(root, index), copy)
        env = dict(os.environ, GIT_INDEX_FILE=copy)
        subprocess.run(["git", "add", "-A", "--", ".", ":(exclude).codence"], cwd=root, env=env, capture_output=True)
        out = subprocess.run(["git", "write-tree"], cwd=root, env=env, capture_output=True, text=True)
    return out.stdout.strip()


def run(argv):
    if "--" not in argv or argv.index("--") < 1:
        sys.exit("usage: evidence.py run <label> [--cwd <dir>] -- <command> [<arg>...]")
    head, command = argv[:argv.index("--")], argv[argv.index("--") + 1:]
    if not command:
        sys.exit("evidence.py run: no command after --")
    label, cwd = head[0], None
    if "--cwd" in head:
        cwd = head[head.index("--cwd") + 1]
    root, branch, name = where()
    rundir = os.path.realpath(os.path.join(root, cwd) if cwd else os.getcwd())
    cwd = inside(root, rundir)
    commit, files = git("rev-parse", "HEAD", cwd=root), tree(root)
    dirty = files != git("rev-parse", "HEAD^{tree}", cwd=root)
    started = time.time()
    tail = []
    try:
        proc = subprocess.Popen(command, cwd=rundir, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                text=True, errors="replace")
    except OSError as e:
        sys.exit(f"evidence.py run: cannot start {command[0]}: {e}")
    for line in proc.stdout:
        sys.stdout.write(line)
        sys.stdout.flush()
        tail.append(line.rstrip("\n"))
        del tail[:-TAIL]
    code = proc.wait()
    record = {
        "label": label, "cwd": cwd, "command": command, "exit": code,
        "seconds": round(time.time() - started, 1),
        "at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "branch": branch, "commit": commit, "tree": files, "dirty": dirty, "tail": tail,
    }
    folder = os.path.join(root, ".codence", "evidence")
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, f"{name}.jsonl"), "a") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    return code


def inside(root, path):
    """The path from the top of the tree, so no machine's own folders reach a report; None at the top."""
    rel = os.path.relpath(os.path.realpath(path), os.path.realpath(root))
    if rel == ".":
        return None
    return rel if not rel.startswith("..") else os.path.basename(path)


def masked(line, root):
    """Output lines with this machine's folders replaced, so a report can be published."""
    for real in sorted({root, os.path.realpath(root)}, key=len, reverse=True):
        line = line.replace(real, "<root>")
    home = os.path.expanduser("~")
    for real in sorted({home, os.path.realpath(home)}, key=len, reverse=True):
        line = line.replace(real, "~")
    return line


def shown(record, root):
    cmd = " ".join(record["command"])
    cwd = record.get("cwd")
    if cwd and os.path.isabs(cwd):
        cwd = inside(root, cwd)
    return f"cd {cwd} && {cmd}" if cwd else cmd


def progress(root, name):
    path = os.path.join(root, ".codence", "lists", f"{name}.md")
    if not os.path.exists(path):
        return None
    marks = {"x": 0, "~": 0, " ": 0}
    for line in open(path):
        s = line.lstrip()
        if s.startswith("- [") and len(s) > 4 and s[4] == "]" and s[3] in marks:
            marks[s[3]] += 1
    return marks


def report(argv):
    base = argv[argv.index("--base") + 1] if "--base" in argv else None
    w = WORDS["ja" if "--lang" in argv and argv[argv.index("--lang") + 1] == "ja" else "en"]
    root, branch, name = where()
    head = git("rev-parse", "HEAD", cwd=root)
    path = os.path.join(root, ".codence", "evidence", f"{name}.jsonl")
    records = [json.loads(l) for l in open(path) if l.strip()] if os.path.exists(path) else []
    last = {}
    for r in records:
        last[r["label"]] = r
    now = tree(root)
    mark_d = w["uncommitted"] if now != git("rev-parse", "HEAD^{tree}", cwd=root) else ""
    out = [f"## {w['title']}", "", w["lead"].format(b=branch, h=head[:12], d=mark_d), ""]
    final = [r for r in last.values() if r.get("tree") == now]
    other = [r for r in last.values() if r not in final]
    if not records:
        out += [w["none"], ""]
    if final:
        out += [w["cols"], "|---|---|---|---|"]
        for r in final:
            mark = w["pass"] if r["exit"] == 0 else w["fail"].format(c=r["exit"])
            out.append(f"| {mark} | {r['label']} | `{shown(r, root)}` | {r['seconds']}s |")
        out.append("")
        for r in final:
            out += [f"<details><summary>{w['tail'].format(l=r['label'])}</summary>", "", "```",
                    *(masked(l, root) for l in r["tail"]), "```", "", "</details>", ""]
    if other:
        out += [w["other"], ""]
        for r in other:
            why = (w["dirty"] if r["dirty"] else w["on"]).format(c=r["commit"][:12])
            mark = w["pass"] if r["exit"] == 0 else w["fail"].format(c=r["exit"])
            out.append(f"- {r['label']}: {mark} {why}{w['sep']}{r['at']}")
        out.append("")
    marks = progress(root, name)
    if marks:
        out += [w["list"].format(x=marks["x"], w=marks["~"], o=marks[" "]), ""]
    if base:
        commits = git("log", "--format=%h %s", f"{base}..HEAD", cwd=root)
        if commits:
            out += [w["commits"].format(b=base), "", "```", *commits.splitlines(), "```", ""]
    print("\n".join(out).rstrip())
    return 0


def main(argv):
    if argv[:1] == ["run"] and len(argv) > 1:
        return run(argv[1:])
    if argv[:1] == ["report"]:
        return report(argv[1:])
    print(__doc__.strip(), file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
