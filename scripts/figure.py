#!/usr/bin/env python3
"""Draw boxes and arrows as text that lines up, full-width characters included. Reads stdin, writes stdout only.

    == heading            starts a figure; printed as it is
    id: a | b             a box and its lines, separated by " | "
    id > id: label        an arrow and what it carries (the label may be left out)
    - note                a line under the figure

Where each box stands is worked out here: arrows go to the right or down where they can, within MAX_WIDTH columns.
Exits 1 and says what to change when something cannot be drawn.
"""
import heapq
import itertools
import random
import re
import sys
import unicodedata

MAX_WIDTH = 120
MAX_LINE = 36  # a longer line of a box goes on in the next one
STEP = {"R": (1, 0), "L": (-1, 0), "D": (0, 1), "U": (0, -1)}
HEAD = {"R": "▶", "L": "◀", "D": "▼", "U": "▲"}
CORNER = {"RD": "┐", "UL": "┐", "RU": "┘", "DL": "┘", "LD": "┌", "UR": "┌", "LU": "└", "DR": "└"}


def char_width(c):
    if unicodedata.combining(c):
        return 0
    return 2 if unicodedata.east_asian_width(c) in "WF" else 1


def width(s):
    return sum(map(char_width, s))


def wrap(text, limit):
    """Break at a space where there is one, else between two characters; what goes on is set in by two."""
    lines = []
    while width(text) > limit:
        cut = n = 0
        while n + char_width(text[cut]) <= limit:
            n += char_width(text[cut])
            cut += 1
        space = text.rfind(" ", 1, cut + 1)
        if space > 2 and width(text[:space]) > limit // 2:
            cut = space
        else:  # not inside a name
            start = cut
            while start > 0 and all(c.isascii() and c != " " for c in text[start - 1 : start + 1]):
                start -= 1
            if width(text[:start]) > limit // 2:
                cut = start
        lines.append(text[:cut].rstrip())
        text = "  " + text[cut:].strip()
    return lines + [text]


def fail(message):
    sys.exit("figure.py: " + message)


def parse(text):
    figures = []
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        if line.startswith("=="):
            figures.append({"heading": line[2:].strip(), "boxes": {}, "arrows": [], "notes": []})
            continue
        if not figures:
            fail("the first line must be '== heading'")
        figure = figures[-1]
        if line.startswith("- "):
            figure["notes"].append(line[2:].strip())
            continue
        arrow = re.match(r"(\w+)\s*>\s*(\w+)\s*(?::\s*(.*))?$", line)
        if arrow:
            figure["arrows"].append((number, arrow[1], arrow[2], (arrow[3] or "").strip()))
            continue
        box = re.match(r"(\w+)\s*:\s*(.+)$", line)
        if box:
            if box[1] in figure["boxes"]:
                fail(f"line {number}: box '{box[1]}' is there twice")
            lines = [p.strip() for p in re.split(r"\s\|(?:\s|$)", box[2])]
            figure["boxes"][box[1]] = {"lines": [l for p in lines for l in wrap(p, MAX_LINE)]}
            continue
        fail(f"line {number} is not a heading, a box, an arrow or a note: {line}")
    if not figures:
        fail("nothing to draw")
    for figure in figures:
        if not figure["boxes"]:
            fail(f"no box under '{figure['heading']}'")
        for number, a, b, _ in figure["arrows"]:
            for name in (a, b):
                if name not in figure["boxes"]:
                    fail(f"line {number}: no box '{name}' under '{figure['heading']}'")
            if a == b:
                fail(f"line {number}: an arrow from '{a}' to itself cannot be drawn")
    return figures


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.cells = [[" "] * w for _ in range(h)]
        self.solid = [[False] * w for _ in range(h)]  # boxes, arrow heads, labels, corners
        self.line = {}  # (x, y) -> "h" or "v", a straight piece of an arrow

    def put(self, x, y, text, solid=True):
        for c in text:
            n = char_width(c)
            if n == 0:
                self.cells[y][x - 1] += c
                continue
            self.cells[y][x] = c
            self.solid[y][x] = solid
            if n == 2:
                self.cells[y][x + 1] = ""
                self.solid[y][x + 1] = solid
            x += n

    def free(self, x, y, n):
        return (
            0 <= y < self.h
            and x >= 0
            and x + n <= self.w
            and all(not self.solid[y][i] and (i, y) not in self.line for i in range(x, x + n))
        )


def measure(figure, at):
    """Widths of the columns and of the gaps between them, when box `id` stands at at[id] = (column, row)."""
    boxes = figure["boxes"]
    columns = [4] * (max(c for c, _ in at.values()) + 1)
    for name, (c, _) in at.items():
        columns[c] = max(columns[c], boxes[name]["width"])
    gaps = [5] * (len(columns) - 1)
    for _, a, b, label in figure["arrows"]:
        low, high = sorted((at[a][0], at[b][0]))
        if high == low + 1:
            gaps[low] = max(gaps[low], width(label) + 5)
    return columns, gaps


def effort(figure, at):
    """How hard the figure is to follow with the boxes at these places (smaller is better)."""
    taken = {place: name for name, place in at.items()}
    entered = {b for _, _, b, _ in figure["arrows"]}
    total = 2.0 * sum(at[next(iter(at))]) + sum(2.0 * c for name, (c, _) in at.items() if name not in entered)
    for _, a, b, _ in figure["arrows"]:
        (ac, ar), (bc, br) = at[a], at[b]
        dc, dr = bc - ac, br - ar
        if dc == 1 and dr == 0:
            total += 1
        elif dc == 0 and dr == 1:
            total += 2
        elif dc == 1:
            total += 3 + 1.5 * abs(dr)
        elif dc > 1:
            total += 4 + 2 * dc + abs(dr)
        elif dc == 0 and dr > 0:
            total += 4 + 2 * dr
        else:
            total += 9 - 2 * dc + abs(dr)
        if dr == 0 or dc == 0:
            steps = max(abs(dc), abs(dr))
            total += 5 * sum((ac + dc * k // steps, ar + dr * k // steps) in taken for k in range(1, steps))
    columns, gaps = measure(figure, at)
    over = sum(columns) + sum(gaps) - MAX_WIDTH
    return total + 1.5 * max(r for _, r in at.values()) + (100 + over if over > 0 else 0)


def close_up(at):
    cols, rows = sorted({c for c, _ in at.values()}), sorted({r for _, r in at.values()})
    return {name: (cols.index(c), rows.index(r)) for name, (c, r) in at.items()}


def arrangements(figure):
    """A few good places for the boxes, best first. The same input always gives the same answer."""
    names = list(figure["boxes"])
    found = {}
    for seed in range(6):
        rng = random.Random(seed)
        at = {name: (0, i) for i, name in enumerate(names)}
        cost = effort(figure, at)
        found[tuple(at.values())] = cost
        heat, rounds = 6.0, 400 * len(names) if len(names) > 1 else 0
        for _ in range(rounds):
            heat *= 0.1 ** (2 / rounds)
            name = rng.choice(names)
            spot = (rng.randrange(min(len(names), 6)), rng.randrange(len(names)))
            new = dict(at)
            for other, place in at.items():
                if place == spot:
                    new[other] = at[name]
            new[name] = spot
            new = close_up(new)
            c = effort(figure, new)
            if c <= cost or rng.random() < 2.718 ** ((cost - c) / heat):
                at, cost = new, c
                found[tuple(at.values())] = c
    best = sorted(found.items(), key=lambda f: (f[1], f[0]))[:6]
    return [dict(zip(names, places)) for places, _ in best]


def place(figure, at):
    boxes = figure["boxes"]
    columns, gaps = measure(figure, at)
    rows = max(r for _, r in at.values()) + 1
    heights = [max(len(boxes[n]["lines"]) for n in at if at[n][1] == r) + 2 for r in range(rows)]
    rises, margin = [1] * (rows - 1), 0
    for _, a, b, _ in figure["arrows"]:
        (ac, ar), (bc, br) = at[a], at[b]
        if abs(ac - bc) != 1 or ar != br:
            margin = 2
        for r in range(min(ar, br), max(ar, br)):
            rises[r] = max(rises[r], 2)
        if ar == br and abs(ac - bc) > 1:  # goes round the boxes in between
            if ar < len(rises):
                rises[ar] = 3
            else:
                margin = 3
    side = max([width(l) for _, a, b, l in figure["arrows"] if at[a][0] == at[b][0]] or [0])
    for name, (c, r) in at.items():
        boxes[name].update(
            c=c, r=r, w=columns[c], h=heights[r],
            x=sum(columns[:c]) + sum(gaps[:c]), y=margin + sum(heights[:r]) + sum(rises[:r]),
        )
    return Canvas(sum(columns) + sum(gaps) + (side + 4 if margin else 0), margin * 2 + sum(heights) + sum(rises))


def draw_box(canvas, b):
    x, y, inner = b["x"], b["y"], b["w"] - 4
    canvas.put(x, y, "┌" + "─" * (inner + 2) + "┐")
    for i in range(b["h"] - 2):
        text = b["lines"][i] if i < len(b["lines"]) else ""
        canvas.put(x, y + 1 + i, "│ " + text + " " * (inner - width(text)) + " │")
    canvas.put(x, y + b["h"] - 1, "└" + "─" * (inner + 2) + "┘")


def ports(b):
    """The cells just outside a box, with the direction that leaves it and how far each is from the middle."""
    middle_x, middle_y = b["x"] + b["w"] // 2, b["y"] + (b["h"] - 1) // 2
    for y in range(b["y"] + 1, b["y"] + b["h"] - 1):
        yield (b["x"] + b["w"], y), "R", abs(y - middle_y) * 2
        yield (b["x"] - 1, y), "L", abs(y - middle_y) * 2
    for x in range(b["x"] + 2, b["x"] + b["w"] - 2):
        yield (x, b["y"] - 1), "U", abs(x - middle_x) / 4
        yield (x, b["y"] + b["h"]), "D", abs(x - middle_x) / 4


def route(canvas, a, b):
    back = {"R": "L", "L": "R", "U": "D", "D": "U"}
    goals = {}
    for cell, side, off in ports(b):
        goals[(cell, back[side])] = off + (0 if side == "L" else 4)
    queue, best, came, order = [], {}, {}, itertools.count()
    inside = lambda x, y: 0 <= x < canvas.w and 0 <= y < canvas.h
    for (x, y), side, off in ports(a):
        if inside(x, y) and not canvas.solid[y][x] and (x, y) not in canvas.line:
            state, cost = ((x, y), side), off + (0 if side == "R" else 4)
            best[state] = cost
            heapq.heappush(queue, (cost, next(order), state))
    while queue:
        cost, _, state = heapq.heappop(queue)
        if state == "end":
            path, state = [], came["end"]
            while state:
                path.append(state)
                state = came.get(state)
            return path[::-1]
        if cost > best.get(state, 1e9):
            continue
        (x, y), d = state
        crossing = (x, y) in canvas.line
        moved = state in came and came[state][0] != (x, y)  # neither the first cell nor one just turned in
        if state in goals and moved and not crossing and cost + goals[state] < best.get("end", 1e9):
            best["end"], came["end"] = cost + goals[state], state
            heapq.heappush(queue, (best["end"], next(order), "end"))
        for turn, (dx, dy) in STEP.items():
            if turn == back[d] or (crossing and turn != d):
                continue
            # A state holds the cell and the direction the line leaves it by.
            nx, ny = (x + STEP[d][0], y + STEP[d][1]) if turn == d else (x, y)
            if turn != d:
                new, step = ((x, y), turn), 7
                if not moved:
                    continue
            else:
                if not inside(nx, ny) or canvas.solid[ny][nx]:
                    continue
                step = 1 if dx else 2
                over = canvas.line.get((nx, ny))
                if over:
                    if (over == "h") == bool(dx):
                        continue
                    step += 10
                for sx, sy in ((0, 1), (0, -1)) if dx else ((1, 0), (-1, 0)):  # keep away from lines and boxes alongside
                    if inside(nx + sx, ny + sy) and (canvas.line.get((nx + sx, ny + sy)) == ("h" if dx else "v") or canvas.solid[ny + sy][nx + sx]):
                        step += 1
                new = ((nx, ny), d)
            if cost + step < best.get(new, 1e9):
                best[new], came[new] = cost + step, state
                heapq.heappush(queue, (cost + step, next(order), new))
    return None


def draw_arrow(canvas, path):
    cells = []
    for cell, d in path:
        if cells and cells[-1][0] == cell:
            cells[-1][2] = d
        else:
            cells.append([cell, cells[-1][2] if cells else d, d])
    for (x, y), came_by, leaves_by in cells[:-1]:
        if came_by != leaves_by:
            canvas.put(x, y, CORNER[came_by + leaves_by])
        elif (x, y) in canvas.line:
            canvas.put(x, y, "┼")
        else:
            canvas.put(x, y, "─" if leaves_by in "RL" else "│", solid=False)
            canvas.line[(x, y)] = "h" if leaves_by in "RL" else "v"
    (x, y), _, d = cells[-1]
    canvas.put(x, y, HEAD[d])
    return [cell for cell, _, _ in cells]


def put_label(canvas, cells, label):
    n = width(label)
    runs, run = [], [cells[0]]
    for cell in cells[1:] + [None]:
        if cell and cell[1] == run[-1][1]:
            run.append(cell)
            continue
        if len(run) > 1:
            runs.append(sorted(run))
        run = [cell]
    for run in sorted(runs, key=len, reverse=True):
        if len(run) < n:
            continue
        start = run[0][0] + (len(run) - n) // 2
        room = len(run) - n
        for shift in sorted(range(-(room // 2), room - room // 2 + 1), key=abs):
            for y in (run[0][1] - 1, run[0][1] + 1):
                if canvas.free(start + shift - 1, y, n + 2) or (shift == 0 and canvas.free(start, y, n)):
                    canvas.put(start + shift, y, label)
                    return True
    upright = [c for i, c in enumerate(cells) if 0 < i < len(cells) - 1 and cells[i - 1][0] == c[0] == cells[i + 1][0]]
    upright = upright or [c for i, c in enumerate(cells) if i and cells[i - 1][0] == c[0]] or cells
    for x, y in sorted(upright, key=lambda c: abs(c[1] - upright[len(upright) // 2][1])):
        for start in (x + 2, x - 1 - n):
            if canvas.free(start, y, n):
                canvas.put(start, y, label)
                return True
    return False


def attempt(figure, at):
    canvas = place(figure, at)
    boxes = figure["boxes"]
    for b in boxes.values():
        draw_box(canvas, b)

    def distance(arrow):
        a, b = boxes[arrow[1]], boxes[arrow[2]]
        return (a["r"] != b["r"]) + abs(a["r"] - b["r"]) + abs(a["c"] - b["c"])

    drawn, below, trouble = [], [], 0
    for arrow in sorted(figure["arrows"], key=distance):
        path = route(canvas, boxes[arrow[1]], boxes[arrow[2]])
        if path is None:
            return None
        cells = draw_arrow(canvas, path)
        drawn.append((cells, arrow))
        trouble += len(cells) / 12 + 3 * (len(path) - len(cells))
    for cells, (_, a, b, label) in sorted(drawn, key=lambda d: len(d[0])):
        if label and not put_label(canvas, cells, label):
            below.append(f"{boxes[a]['lines'][0]} → {boxes[b]['lines'][0]}: {label}")
    rows = ["".join(row).rstrip() for row in canvas.cells]
    while rows and not rows[0]:
        rows.pop(0)
    while rows and not rows[-1]:
        rows.pop()
    trouble += 8 * sum(row.count("┼") for row in rows) + 15 * len(below) + len(rows) / 4
    return trouble + 100 * (max(map(width, rows)) > MAX_WIDTH), rows, below


def parts(figure):
    """The groups of boxes that arrows join, in the order they were written."""
    group = {name: name for name in figure["boxes"]}
    for _, a, b, _ in figure["arrows"]:
        old, new = group[b], group[a]
        group = {name: new if g == old else g for name, g in group.items()}
    for g in dict.fromkeys(group.values()):
        yield {
            "boxes": {name: b for name, b in figure["boxes"].items() if group[name] == g},
            "arrows": [arrow for arrow in figure["arrows"] if group[arrow[1]] == g],
        }


def draw(figure):
    for b in figure["boxes"].values():
        b["width"] = max(map(width, b["lines"])) + 4
    out, notes = [figure["heading"]] * bool(figure["heading"]), []
    for number, part in enumerate(parts(figure)):
        results = [r for r in (attempt(part, at) for at in arrangements(part)) if r]
        if not results:
            fail(f"too many arrows to draw under '{figure['heading']}': leave some out, or use fewer boxes")
        _, rows, below = min(results, key=lambda r: r[0])
        out += [""] * bool(number) + rows
        notes += below
    return "\n".join(out + ["  " + l for n in notes + figure["notes"] for l in wrap("・" + n, MAX_WIDTH - 2)])


if __name__ == "__main__":
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(encoding="utf-8")
        sys.stdout.reconfigure(encoding="utf-8")
    print("\n\n".join([draw(f) for f in parse(sys.stdin.read())]))
