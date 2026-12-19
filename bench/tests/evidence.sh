#!/usr/bin/env bash
# scripts/evidence.py records what a command really printed and returned, and counts a run as checked only
# while the files are exactly as they were when it ran.
set -euo pipefail

here="$(cd "$(dirname "$0")/../.." && pwd)"
ev="$here/scripts/evidence.py"
tmp="$(cd "$(mktemp -d "${TMPDIR:-/tmp}/codence-evidence.XXXXXX")" && pwd -P)"
trap 'rm -rf "$tmp"' EXIT
fail() { echo "FAIL: $*" >&2; exit 1; }

git init -q -b feat/x "$tmp/r"
cd "$tmp/r"
mkdir -p sub .codence/lists
echo a > f; git add f; git -c user.name=t -c user.email=t@example.invalid commit -qm one
base="$(git rev-parse HEAD)"
printf -- '- [x] a\n- [~] b\n- [ ] c\n- [ ] d\n' > .codence/lists/feat-x.md

# The command's output is shown and its exit code passed through.
out="$(python3 "$ev" run unit --cwd sub -- sh -c 'pwd; echo 3 passed')"
echo "$out" | grep -q '/sub$' || fail "--cwd not used: $out"
echo "$out" | grep -q '3 passed' || fail "output not shown: $out"
set +e; python3 "$ev" run lint -- sh -c 'echo bad; exit 3' >/dev/null; code=$?; set -e
[ "$code" = 3 ] || fail "exit code not passed through: $code"

rec=".codence/evidence/feat-x.jsonl"
[ "$(wc -l < "$rec" | tr -d ' ')" = 2 ] || fail "two records expected"
python3 - "$rec" "$base" <<'PY' || fail "record content"
import json, sys
a, b = [json.loads(l) for l in open(sys.argv[1])]
assert a["label"] == "unit" and a["exit"] == 0 and a["cwd"] == "sub" and a["commit"] == sys.argv[2] and a["dirty"] is False, a
assert a["tail"][-1] == "3 passed", a
assert b["exit"] == 3 and b["tail"] == ["bad"], b
PY

# An absolute --cwd is kept as the path from the top, so no machine's folders reach a report.
python3 "$ev" run abs --cwd "$tmp/r/sub" -- true >/dev/null
python3 "$ev" run top --cwd "$tmp/r" -- true >/dev/null
tail -2 "$rec" | python3 -c 'import sys,json; a,b=[json.loads(l) for l in sys.stdin]; assert a["cwd"]=="sub" and b["cwd"] is None, (a,b)' || fail "absolute cwd kept"
rep="$(python3 "$ev" report --base "$base")"
echo "$rep" | grep -q "$tmp" && fail "the machine's path reached the report: $rep"
echo "$rep" | grep -q '^<root>/sub$' || fail "the output's path should read <root>: $rep"
echo "$rep" | grep -q '| pass | unit |' || fail "unit should pass on HEAD: $rep"
echo "$rep" | grep -q '| FAIL (exit 3) | lint |' || fail "lint should show its failure: $rep"
echo "$rep" | grep -q 'Test list: 1 done, 1 in progress, 2 not started.' || fail "list progress: $rep"

# Runs are matched by the files' contents: a run on uncommitted changes still counts once they are committed
# unchanged, and a run on an older state does not.
echo b > f
python3 "$ev" run unit -- true >/dev/null
rep="$(python3 "$ev" report)"
echo "$rep" | grep -q 'with uncommitted changes\.' || fail "lead should say the tree has changes: $rep"
echo "$rep" | grep -q '| pass | unit |' || fail "a run on the current uncommitted files should count: $rep"
echo "$rep" | grep -q "lint: FAIL (exit 3) on \`${base:0:12}\`" || fail "lint ran on other files: $rep"
git -c user.name=t -c user.email=t@example.invalid commit -qam two
rep="$(python3 "$ev" report --base "$base" --lang ja)"
echo "$rep" | grep -q '^## 確かめたこと' || fail "ja heading: $rep"
echo "$rep" | grep -q '未コミットの変更あり' && fail "tree is clean after commit: $rep"
echo "$rep" | grep -q '| 成功 | unit |' || fail "the same files committed should still count: $rep"
echo "$rep" | grep -q 'two' || fail "commits since base: $rep"
echo c > f
rep="$(python3 "$ev" report)"
echo "$rep" | grep -q '| pass | unit |' && fail "a run before the last edit counted: $rep"
echo "$rep" | grep -q 'unit: pass on `.*` with uncommitted changes' || fail "unit should be listed as run on other files: $rep"

python3 "$ev" run x -- definitely-not-a-command >/dev/null 2>&1 && fail "a missing command should fail"
python3 "$ev" >/dev/null 2>&1 && fail "no arguments should exit non-zero"

echo "ok evidence"
