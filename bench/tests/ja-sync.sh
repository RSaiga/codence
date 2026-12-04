#!/usr/bin/env bash
# Every procedure and lens has a Japanese copy under ja/ (for people; the kit never reads it), with the same headings in the same order.
set -euo pipefail
root="$(cd "$(dirname "$0")/../.." && pwd)"
python3 - "$root" <<'PY'
import glob, os, re, sys
root = sys.argv[1]
def heads(path):
    out, code = [], False
    for l in open(path):
        if l.lstrip().startswith("```"): code = not code; continue
        if not code and re.match(r"#+ ", l): out.append(l.split(" ", 1)[0])
    return out
bad = []
for en in sorted(glob.glob(f"{root}/procedures/*.md") + glob.glob(f"{root}/lenses/*.md")):
    rel = os.path.relpath(en, root); ja = f"{root}/ja/{rel}"
    if not os.path.exists(ja): bad.append(f"{rel}: no ja/{rel}"); continue
    if heads(en) != heads(ja): bad.append(f"{rel}: headings {len(heads(en))} vs ja {len(heads(ja))}")
for ja in glob.glob(f"{root}/ja/*/*.md"):
    if not os.path.exists(f"{root}/{os.path.relpath(ja, root + '/ja')}"): bad.append(f"{os.path.relpath(ja, root)}: no English file")
if bad: sys.exit("FAIL ja-sync: " + "; ".join(bad))
print("ok ja-sync")
PY
