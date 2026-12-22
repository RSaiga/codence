#!/usr/bin/env bash
# Check grade.sh's agent: it passes only when a subagent of a matching type was started.
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
tmp="$(mktemp -d "${TMPDIR:-/tmp}/codence-bench-agent.XXXXXX")"
trap 'rm -rf "$tmp"' EXIT
fail() { echo "FAIL: $*" >&2; exit 1; }
printf 'agent lens-runner\n' > "$tmp/expect"
stream() {  # <subagent_type>
  python3 - "$1" <<'PY'
import json, sys
print(json.dumps({"type": "system", "subtype": "init", "plugins": []}))
print(json.dumps({"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "a1", "name": "Agent", "input": {"subagent_type": sys.argv[1], "prompt": "x"}}]}}))
print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "result": "lens-runner was not needed"}))
PY
}
verdict() { "$here/grade.sh" "$tmp/expect" "$1" 0 | python3 -c 'import json,sys; d=json.load(sys.stdin); print(d["pass"], d["detail"])'; }
stream "codence:lens-runner" > "$tmp/ok.jsonl"
[[ "$(verdict "$tmp/ok.jsonl")" == True* ]] || fail "a started lens-runner should pass"
stream "codence:acceptance-lens" > "$tmp/other.jsonl"
[[ "$(verdict "$tmp/other.jsonl")" == False* ]] || fail "another subagent type, or the answer naming it, should not pass"
echo "agent: all checks passed"
