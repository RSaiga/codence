#!/usr/bin/env bash
# mods/parse.ts counts a test list the way tdd.md writes it: items by mark, scenarios as groups,
# the first in-progress item as the current one, parked items, and the decision log's last entry.
set -euo pipefail
kit="$(cd "$(dirname "$0")/../.." && pwd)"
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
# Codex reads hooks/hooks.json from a plugin by default, so the Claude Code module lives in mods/ instead.
[ ! -e "$kit/hooks/hooks.json" ] || { echo "FAIL: hooks/hooks.json would be read by Codex; keep the Claude Code module in mods/" >&2; exit 1; }
cat > "$tmp/list.md" <<'MD'
# target
## Acceptance
### [x] A1 one — a.feature — source: x
  - [x] [O] resolver: a — source: the parked D8 note
### [~] A2 two — a.feature
  - [x] [O] b: items parked D9 are listed — source: z
  - [~] [E] resolver: returns c — source: y
  - [ ] [O] d — parked D1
### [ ] A3 three — a.feature — 保留 D1
## Existing tests
- [change] a.test.ts:1 "x" — y
## Out of scope
- e — reason: f
MD
printf '## D1 parked — d\n- Doubt: x\n## D2 decided — e\n' > "$tmp/decisions.md"
cat > "$tmp/check.ts" <<EOF2
import { readFileSync } from 'node:fs'
import { parseList } from '$kit/mods/parse.ts'
import { wordsFor } from '$kit/mods/words.ts'
const p = parseList('b', readFileSync('$tmp/list.md', 'utf8'), readFileSync('$tmp/decisions.md', 'utf8'))
const got = JSON.stringify([p.done, p.total, p.parked, p.current, p.currentDetail, p.scenario,
  p.groups.map(g => [g.title, g.mark, g.done, g.total]), p.decisions, p.lastDecision])
// Parked is the note at the end of a line (an item or a scenario, new or old wording), not the words anywhere in it.
const want = JSON.stringify([2, 4, 2, 'resolver: returns c', 'source: y', 'A2 two',
  [['A1 one', 'x', 1, 1], ['A2 two', '~', 1, 3], ['A3 three', ' ', 0, 0]], 2, 'D2 decided — e'])
if (got !== want) { console.error('FAIL: progress parse\n got ' + got + '\nwant ' + want); process.exit(1) }
// The panel's words follow the profile's language; anything but ja falls back to English.
const left = [wordsFor('language: en').left(2), wordsFor(undefined).left(0), wordsFor('---\nlanguage: ja\n---').left(2) !== '2 left']
if (JSON.stringify(left) !== JSON.stringify(['2 left', 'All done', true])) { console.error('FAIL: panel words ' + JSON.stringify(left)); process.exit(1) }
console.log('progress-parse: ok')
EOF2
npx -y tsx@4.19.2 "$tmp/check.ts"
