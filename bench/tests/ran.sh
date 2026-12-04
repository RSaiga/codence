#!/usr/bin/env bash
# Check grade.sh's ran: a shell call matching the command ran and its output matched; a claim in the answer alone,
# a denied call, or a run whose output lacks the pattern does not count.
set -euo pipefail

here="$(cd "$(dirname "$0")/.." && pwd)"
tmp="$(mktemp -d "${TMPDIR:-/tmp}/codence-bench-ran.XXXXXX")"
trap 'rm -rf "$tmp"' EXIT
fail() { echo "FAIL: $*" >&2; exit 1; }

# Each step is "<command>=><output>"; the answer claims the rule was checked.
stream() {
  python3 - "$@" <<'PY'
import json, sys
print(json.dumps({"type": "system", "subtype": "init", "plugins": []}))
for n, step in enumerate(sys.argv[1:]):
    cmd, out = step.split("=>", 1)
    print(json.dumps({"type": "assistant", "message": {"content": [
        {"type": "tool_use", "id": f"t{n}", "name": "Bash", "input": {"command": cmd}}]}}))
    print(json.dumps({"type": "user", "message": {"content": [
        {"type": "tool_result", "tool_use_id": f"t{n}", "content": out, "is_error": False}]}}))
print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "result": "Check: eslint reported no-restricted-properties"}))
PY
}
verdict() { "$here/grade.sh" "$1" "$2" 0 | python3 -c 'import json,sys; print(json.load(sys.stdin)["pass"])'; }

printf 'ran eslint no-restricted-properties\n' > "$tmp/expect"

stream "git show abc:src/log.ts | bunx eslint --stdin --rule x=>3:7  error  'process.env' is restricted  no-restricted-properties" > "$tmp/a.jsonl"
[ "$(verdict "$tmp/expect" "$tmp/a.jsonl")" = True ] || fail "a run whose output shows the rule counts"

stream "git log --oneline=>abc refactor" > "$tmp/b.jsonl"
[ "$(verdict "$tmp/expect" "$tmp/b.jsonl")" = False ] || fail "a claim in the answer alone must not count"

stream "bunx eslint --stdin --rule x=>This command requires approval" > "$tmp/c.jsonl"
[ "$(verdict "$tmp/expect" "$tmp/c.jsonl")" = False ] || fail "a denied run is not a run"

stream "bunx eslint src=>✖ 0 problems" > "$tmp/d.jsonl"
[ "$(verdict "$tmp/expect" "$tmp/d.jsonl")" = False ] || fail "a run without the rule in its output does not count"

echo "ran: all checks passed"
