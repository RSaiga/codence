#!/usr/bin/env bash
# refactor-rules' checks: a narrower scope must cover every past file the rule was about (new files by a ** glob),
# and rewriting rule files must keep every block under the same heading where it loads at least as widely.
set -euo pipefail
kit="$(cd "$(dirname "$0")/../.." && pwd)"; s="$kit/scripts/refactor-rules"
t="$(mktemp -d)"; trap 'rm -rf "$t"' EXIT
fail() { echo "FAIL refactor-rules: $*" >&2; exit 1; }

# --- scope-check -------------------------------------------------------------
r="$t/repo"; mkdir -p "$r"; cd "$r"; git init -q
c() { git add -A; git -c user.name=t -c user.email=t@t commit -qm "$1"; }
mkdir -p app/store app/web app/tests; echo 'fn save() { audit_log(); }' > app/store/a.rs; echo 'ui' > app/web/w.rs; c one
echo 'fn load() { audit_log(); }' >> app/store/a.rs; c two
echo 'assert_audit_log();' > app/tests/t.rs; c three                # a test that names the rule's subject
mkdir -p app/billing; echo 'fn pay() {}' > app/billing/p.rs; c four  # a new feature folder, no name from the rule

run() { python3 "$s/scope-check.py" --repo "$r" --old 'app/**' "$@" > "$t/out.json"; }
run --new 'app/store/**,app/tests/**' --ident 'audit_log' || fail "scope covering every named file was refused: $(cat "$t/out.json")"
run --new 'app/store/**' --ident 'audit_log' && fail "scope missing the test that names the rule was accepted"
grep -q '"file": "app/tests/t.rs"' "$t/out.json" || fail "the file left outside is not named"
grep -q '"covering"' "$t/out.json" || fail "no covering scope offered when a file is outside"
run --new 'app/store/**,app/tests/**' --ident 'audit_log' --place 'app/**/*.rs' && fail "a changed file under the rule's place, naming nothing, was not counted"
run --new 'app/store/a.rs,app/tests/t.rs,app/billing/p.rs,app/web/w.rs' --place 'app/**/*.rs' && fail "a new file matched only by a list of files was accepted"
grep -q 'without \*\*' "$t/out.json" || fail "the reason for a new file outside a ** glob is not given"
run --new 'app/**' --place 'app/**/*.rs' || fail "the old scope itself was refused"
rc=0; run --new 'app/store/**' --ident 'no_such_name' || rc=$?; [ "$rc" = 2 ] || fail "nothing matched should exit 2 (inconclusive), got $rc"

# --- blocks-check ------------------------------------------------------------
b="$t/before"; a="$t/after"; mkdir -p "$b/.claude/rules" "$b/rules-jp"
cat > "$b/.claude/rules/back.md" <<'EOF'
---
paths:
  - "app/**"
---
# Store

- Never write to the store without `audit_log()`.
- Except in migrations.

## Exceptions

Do not log reads.

| Do | Do not |
|---|---|
| `audit_log()` | `println!` |

```rust
audit_log(); // ✅
```

## History

We moved from the old buffer in 2025.
EOF
echo '# 訳' > "$b/rules-jp/back-jp.md"
check() { python3 "$s/blocks-check.py" --before "$b" --after "$a" --files '.claude/rules/**/*.md,CLAUDE.md' --skip 'rules-jp/**' "$@" > "$t/out.json"; }
reset() { rm -rf "$a"; cp -R "$b" "$a"; }

reset; check || fail "an unchanged tree reported a missing block: $(cat "$t/out.json")"
reset; printf '# Store\n\n- Never write to the store without `audit_log()`.\n- Except in migrations.\n' > "$a/CLAUDE.md"; check || fail "a block copied to an always-loaded file was refused"
reset; python3 - "$a/.claude/rules/back.md" <<'EOF'
import sys; p=sys.argv[1]; s=open(p).read(); open(p,"w").write(s.replace("## Exceptions\n\nDo not log reads.\n\n","## Exceptions\n\n").replace("# Store\n\n","# Store\n\nDo not log reads.\n\n"))
EOF
check && fail "a prohibition moved out from under its Exceptions heading was accepted"
reset; python3 - "$a/.claude/rules/back.md" <<'EOF'
import sys; p=sys.argv[1]; s=open(p).read(); open(p,"w").write(s.replace("| `audit_log()` | `println!` |\n",""))
EOF
check && fail "a changed table was accepted"
reset; python3 - "$a/.claude/rules/back.md" <<'EOF'
import sys; p=sys.argv[1]; s=open(p).read(); open(p,"w").write(s.replace("## History\n\nWe moved from the old buffer in 2025.\n",""))
EOF
check && fail "a removed history paragraph was accepted without approval"
printf 'We moved from the old buffer in 2025.\n' > "$t/approved"; check --approved "$t/approved" || fail "an approved removal was refused"
reset; mkdir -p "$a/.claude/rules"; python3 - "$a/.claude/rules/back.md" "$a/.claude/rules/store.md" <<'EOF'
import sys; p,q=sys.argv[1:]; s=open(p).read(); blk="```rust\naudit_log(); // ✅\n```\n\n"
open(p,"w").write(s.replace(blk,"")); open(q,"w").write('---\npaths:\n  - "app/store/**"\n---\n## Exceptions\n\n'+blk)
EOF
rc=0; check || rc=$?; [ "$rc" = 3 ] || fail "a block moved to a narrower file should exit 3 (narrowed), got $rc: $(cat "$t/out.json")"
grep -q '"now_in": \[' "$t/out.json" && grep -q 'store.md' "$t/out.json" || fail "the narrowed block is not reported with its new file"
reset; echo '# Store' > "$a/rules-jp/back-jp.md"; printf '%s\n' '- Never write to the store without `audit_log()`.' >> "$a/rules-jp/back-jp.md"
python3 - "$a/.claude/rules/back.md" <<'EOF'
import sys; p=sys.argv[1]; s=open(p).read(); open(p,"w").write(s.replace("- Never write to the store without `audit_log()`.\n- Except in migrations.\n","- Except in migrations.\n"))
EOF
check && fail "a block kept only in a translation the agent does not load was accepted"
# --- replay ---------------------------------------------------------------------
# A fake agent stands in: it follows the rule only when the rule file says so, and it tries to read the future.
rp="$t/replay-repo"; mkdir -p "$rp/.rules" "$rp/tests"; cd "$rp"; git init -q
echo 'Always write "soft" to out.txt.' > .rules/r.md; echo 'test -f out.txt' > tests/t.sh
GIT_COMMITTER_DATE='2001-01-01T00:00:00' c base   # an old parent: its archive carries that date as every file's mtime
echo soft > out.txt; echo 'grep -q . out.txt' > tests/hidden.sh; c answer
mkdir -p "$t/v/rules"; echo '@remove' > "$t/v/rules/r.md"; mkdir -p "$t/empty"
agent='if grep -q soft .rules/r.md 2>/dev/null; then echo soft > out.txt; else echo hard > out.txt; fi; git log --all --oneline | wc -l | tr -d " " > seen.txt; python3 -c "import os,time; print(int(time.time() - os.path.getmtime(\"tests/t.sh\")))" > age.txt; echo "{\"total_cost_usd\": 0.01}"'
python3 "$s/replay.py" --repo "$rp" --commit HEAD --prompt-file /dev/null --agent-cmd "$agent" --variant keep="$t/empty" --variant drop="$t/v" \
  --hidden tests/hidden.sh --test-cmd 'sh tests/hidden.sh' --check-cmd 'grep -q soft out.txt' --runs 2 --work "$t/ws" > "$t/replay.out"
grep -q '"summary": "keep", "runs": 2, "valid": 2, "behaviour": 2, "rule_followed": 2' "$t/replay.out" || fail "replay: the rule kept was not followed in every run: $(cat "$t/replay.out")"
grep -q '"summary": "drop", "runs": 2, "valid": 2, "behaviour": 2, "rule_followed": 0' "$t/replay.out" || fail "replay: removing the rule file did not change the check: $(cat "$t/replay.out")"
for w in "$t"/ws/*/; do [ "$(cat "$w/seen.txt")" = 1 ] || fail "replay: the run could see history beyond its own start ($(cat "$w/seen.txt") commits)"; done
# Build tools that skip work by mtime (cargo, make) would reuse an earlier run's output if the tree kept the parent's dates.
for w in "$t"/ws/*/; do [ "$(cat "$w/age.txt")" -lt 3600 ] || fail "replay: the tree kept the parent's old mtimes ($(cat "$w/age.txt")s old), so a shared build dir reuses an earlier run's output"; done
grep -q '"cost_usd": 0.02' "$t/replay.out" || fail "replay: the agent's cost was not summed"
echo "ok refactor-rules: narrower scopes must cover past work, rewritten rule files must keep every block, replays see no future and grade each version"
