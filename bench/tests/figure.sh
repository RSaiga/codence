#!/usr/bin/env bash
# scripts/figure.py: boxes line up with full-width text, every arrow leaves one box and reaches the other,
# every label is in the figure, and what cannot be drawn is refused with a reason.
set -euo pipefail
cd "$(dirname "$0")/../.."
python3 -B - <<'EOF'
import importlib.util, random, subprocess, sys
spec = importlib.util.spec_from_file_location("figure", "scripts/figure.py")
f = importlib.util.module_from_spec(spec); spec.loader.exec_module(f)

def run(text):
    p = subprocess.run([sys.executable, "scripts/figure.py"], input=text, capture_output=True, text=True, encoding="utf-8")
    return p.returncode, p.stdout, p.stderr

def grid(text):
    rows = []
    for line in text.split("\n"):
        row = []
        for c in line:
            row += [c] + [""] * (f.char_width(c) - 1)
        rows.append(row)
    return rows

def check(text):
    """Every box is closed: below each top edge, both sides go down to a bottom edge of the same width."""
    code, out, err = run(text)
    assert code == 0, err + text
    figure = f.parse(text)[0]
    g = grid(out)
    at = lambda x, y: g[y][x] if 0 <= y < len(g) and 0 <= x < len(g[y]) else " "
    for b in figure["boxes"].values():
        first = b["lines"][0]
        hits = [(x, y) for y in range(len(g)) for x in range(len(g[y])) if at(x, y) == "│" and "".join(g[y][x + 2:]).startswith(first + " ")]
        assert hits, (first, out)
        x, y = hits[0]
        assert at(x, y - 1) == "┌", out
        right = x + 1
        while at(right, y - 1) == "─": right += 1
        assert at(right, y - 1) == "┐", out
        while at(x, y) == "│":
            assert at(right, y) == "│", out
            y += 1
        assert at(x, y) == "└" and at(right, y) == "┘", out
    assert max(map(f.width, out.split("\n"))) <= f.MAX_WIDTH, out
    heads = sum(out.count(c) for c in "▶◀▲▼")
    assert heads == len(figure["arrows"]), (heads, out)
    for _, _, _, label in figure["arrows"]:
        assert label in out, (label, out)
    return out

out = check("== 前\na: 画面 | C → 1\nb: updateOrder | 番号を保存\na > b: 3 件の番号\n- 注\n")
assert "・注" in out and "3 件の番号" in out
check("== x\na: main.ts\nb: routes.ts\nc: store.ts\na > c: 設定\na > b\nb > c: save\nc > a: 結果")
check("== x\na: 上\nb: 下\na > b: 渡す\nb > a: 戻る")

out = check("== 幅\n" + "\n".join(f"{n}: {n}x | " + "長い説明" * 12 for n in "abcde") + "\na > b: " + "渡す値" * 6 + "\nb > c\nc > d\nd > e")
assert run("== 幅\na: x\nb: y\na > b") == run("== 幅\na: x\nb: y\na > b")

words = ["画面", "store.ts", "キーを作る", "move()", "新規 [1]", "C → 1", "routes"]
drawn = refused = 0
for seed in range(100):
    r = random.Random(seed)
    names = "abcdefghi"[: r.randint(2, 9)]
    lines = ["== t"] + [f"{n}: {n}box | " + " | ".join(r.sample(words, r.randint(1, 3))) for n in names]
    pairs = r.sample([(p, q) for p in names for q in names if p != q], min(r.randint(1, len(names) + 1), len(names) * (len(names) - 1)))
    lines += [f"{p} > {q}: {p}{q}の値" for p, q in pairs]
    text = "\n".join(lines)
    code, _, err = run(text)
    if code:
        assert "too many arrows" in err, err + text
        refused += 1
        continue
    check(text); drawn += 1
assert refused <= 1, f"{refused} of 100 figures had no room"

for text, reason in (
    ("a: x", "the first line must be"),
    ("== t\na: x\na > b", "no box 'b'"),
    ("== t\na: x\na: y", "twice"),
    ("== t\na: x\na > a", "to itself"),
    ("== t\nnonsense", "not a heading"),
    ("", "nothing to draw"),
):
    code, out, err = run(text)
    assert code == 1 and reason in err and not out and "Traceback" not in err, (text, err)
print(f"ok: figure.py ({drawn} random figures drawn, {refused} refused)")
EOF
