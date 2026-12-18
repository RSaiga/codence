#!/usr/bin/env bash
# bench/summary.py groups runs by task and variant and shows cost next to the four token counts.
set -euo pipefail

here="$(cd "$(dirname "$0")/.." && pwd)"
tmp="$(mktemp -d "${TMPDIR:-/tmp}/codence-bench-summary.XXXXXX")"
trap 'rm -rf "$tmp"' EXIT
fail() { echo "FAIL: $*" >&2; exit 1; }

cat > "$tmp/r.jsonl" <<'EOF'
{"task":"t1","variant":"old","status":"ok","pass":true,"cost_usd":0.10,"input":10,"cache_write":2000,"cache_read":1500000,"output":300,"turns":4}
{"task":"t1","variant":"old","status":"ok","pass":false,"cost_usd":0.30,"input":30,"cache_write":4000,"cache_read":2500000,"output":700,"turns":6}
{"task":"t1","variant":"new","status":"ok","pass":true,"cost_usd":0.20,"input":20,"cache_write":3000,"cache_read":2000000,"output":500,"turns":5}

{"task":"t2","variant":"new","status":"error","pass":null,"cost_usd":null,"turns":null}
EOF

out="$(python3 "$here/summary.py" "$tmp/r.jsonl")"
echo "$out" | grep -q 'cache_read' || fail "no token header: $out"
row="$(echo "$out" | grep '^t1 *old')" || fail "no t1/old row: $out"
read -r -a f <<< "$row"
[ "${f[2]}" = 2 ] || fail "t1/old should have 2 runs: $row"
[ "${f[3]}" = 1 ] || fail "t1/old should have 1 pass: $row"
[ "${f[4]}" = 0.200 ] || fail "t1/old mean cost should be 0.200: $row"
[ "${f[6]}" = 0.100 ] && [ "${f[7]}" = 0.300 ] || fail "t1/old min/max: $row"
[ "${f[8]}" = 20 ] && [ "${f[9]}" = 3k ] && [ "${f[10]}" = 2.00M ] && [ "${f[11]}" = 500 ] || fail "t1/old tokens: $row"
[ "${f[12]}" = 5.0 ] || fail "t1/old turns: $row"
echo "$out" | grep -q '^t2 *new  *1  *0  *0.000' || fail "a run with no cost or tokens should count as zero: $out"

only="$(python3 "$here/summary.py" "$tmp/r.jsonl" --task t2)"
echo "$only" | grep -q '^t1' && fail "--task t2 still shows t1: $only"

python3 "$here/summary.py" "$tmp/r.jsonl" --task none >/dev/null 2>&1 && fail "no matching runs should exit non-zero"
python3 "$here/summary.py" >/dev/null 2>&1 && fail "no arguments should exit non-zero"

echo "ok summary"
