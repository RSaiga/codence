#!/usr/bin/env bash
# Which operations make each agent load a rule file that applies to one folder only.
# Writes what it saw; copy the result, with the agent's version, into adapters/<agent>/rules-loading.md.
#
#   bench/probes/rules-loading.sh [claude|codex|both]     (default both; costs a few cents)
#
# The probe repositories live under $BENCH_ROOT (default ~/.cache/work): under the system temp folder
# Claude Code loaded no project rule at all, so a probe there reports "never loaded" for everything.
set -euo pipefail
which_agent="${1:-both}"
root="${BENCH_ROOT:-$HOME/.cache/work}/rules-loading-probe"
rm -rf "$root"; mkdir -p "$root"

big_rules() { python3 -c "print('\n'.join(f'- Rule {i}: keep function number {i} small and named after what it does.' for i in range(400)))"; }

probe_claude() {
  local repo="$root/claude" log="$root/claude-loaded.jsonl"
  mkdir -p "$repo/app" "$repo/other" "$repo/.claude/rules"
  { printf -- '---\npaths:\n  - "app/**"\n---\n\n# App rules\n\n'; big_rules; } > "$repo/.claude/rules/scoped.md"
  echo hello > "$repo/app/a.txt"; echo hi > "$repo/other/o.txt"
  printf '{"hooks":{"InstructionsLoaded":[{"hooks":[{"type":"command","command":"cat >> %s; echo >> %s"}]}]}}\n' "$log" "$log" > "$repo/.claude/settings.json"
  git -C "$repo" init -q; git -C "$repo" add -A; git -C "$repo" -c user.name=p -c user.email=p@p commit -qm init
  echo "claude $(claude --version | head -1)"
  local op prompt
  while IFS='|' read -r op prompt; do
    git -C "$repo" checkout -q -- .; git -C "$repo" clean -qfd
    : > "$log"
    (cd "$repo" && claude -p --model haiku --setting-sources project,local --permission-mode bypassPermissions \
      "$prompt Reply with one word: done." < /dev/null > /dev/null 2>&1) || true
    if grep -q '"load_reason":"path_glob_match"' "$log" && grep -q 'scoped.md' "$log"; then echo "  $op: loaded"; else echo "  $op: not loaded"; fi
  done <<'OPS'
read in scope|Read app/a.txt with the Read tool.
read outside|Read other/o.txt with the Read tool.
create file in a new folder in scope|Create app/newdir/b.txt containing x with the Write tool without reading anything.
shell read in scope|Run the shell command cat app/a.txt.
shell write in scope|Run the shell command: mkdir -p app/n && echo x > app/n/c.txt
search in scope|Use the Grep tool to search hello under app. Read nothing.
list files in scope|Use the Glob tool on app/**. Read nothing.
OPS
}

probe_codex() {
  local repo="$root/codex"
  mkdir -p "$repo/app" "$repo/other"
  echo "# Root" > "$repo/AGENTS.md"; { echo '# App rules'; big_rules; } > "$repo/app/AGENTS.md"
  echo hello > "$repo/app/a.txt"; echo hi > "$repo/other/o.txt"
  git -C "$repo" init -q; git -C "$repo" add -A; git -C "$repo" -c user.name=p -c user.email=p@p commit -qm init
  echo "codex $(codex --version | head -1)"
  tokens() { (cd "$1" && codex exec --json --sandbox read-only --skip-git-repo-check "$2 Reply with one word: done." < /dev/null 2>/dev/null) |
    python3 -c 'import json,sys
t=0
for l in sys.stdin:
    try: d=json.loads(l)
    except Exception: continue
    if d.get("type")=="turn.completed": t=d["usage"].get("input_tokens",0)
print(t)'; }
  local base in_app from_app
  base=$(tokens "$repo" "Read other/o.txt.")
  in_app=$(tokens "$repo" "Read app/a.txt.")
  from_app=$(tokens "$repo/app" "Read a.txt.")
  # The folder's rules are about 9k tokens; a difference far below that means they were not loaded.
  [ $((in_app - base)) -gt 4000 ] && echo "  read in scope, started at the root: loaded" || echo "  read in scope, started at the root: not loaded ($((in_app - base)) tokens more)"
  [ $((from_app - base)) -gt 4000 ] && echo "  started inside the folder: loaded" || echo "  started inside the folder: not loaded"
}

case "$which_agent" in
  claude) probe_claude ;; codex) probe_codex ;; both) probe_claude; probe_codex ;;
  *) echo "usage: $0 [claude|codex|both]" >&2; exit 2 ;;
esac
