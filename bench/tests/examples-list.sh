#!/usr/bin/env bash
# The lenses review.md names as having examples must match the files in every language pack.
set -euo pipefail
root="$(cd "$(dirname "$0")/../.." && pwd)"
named=$(grep -o 'Examples exist only for .*\.' "$root/procedures/review.md" | grep -o '`[a-z]*`' | tr -d '`' | sort | tr '\n' ' ')
fail=0
for d in "$root"/examples/*/; do
  have=$(ls "$d" | sed -n 's/\.md$//p' | grep -v '^lint$' | sort | tr '\n' ' ')
  if [ "$have" != "$named" ]; then echo "FAIL $(basename "$d"): has [$have], review.md names [$named]"; fail=1; fi
done
[ "$fail" = 0 ] && echo "ok examples-list"
exit "$fail"
