"""Shared reading of auto-loaded rule files: where each one applies, and its Markdown blocks."""
import fnmatch, os, re

def front_matter_paths(text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m: return None
    globs, inside = [], False
    for line in m.group(1).splitlines():
        if re.match(r"paths\s*:", line): inside = True; continue
        if inside:
            g = re.match(r"\s*-\s*['\"]?([^'\"]+?)['\"]?\s*$", line)
            if g: globs.append(g.group(1)); continue
            if re.match(r"\S", line): inside = False
    return globs or None

def scope_of(root, rel):
    """None means always loaded; otherwise the list of globs it is loaded for."""
    text = open(os.path.join(root, rel), encoding="utf-8").read()
    globs = front_matter_paths(text)
    if globs: return globs
    folder = os.path.dirname(rel)
    if os.path.basename(rel) in ("AGENTS.md", "CLAUDE.md") and folder: return [folder + "/**"]
    return None

def glob_match(glob, path):
    """Path glob with ** across folders; a bare folder name matches everything under it."""
    if "*" not in glob and "?" not in glob:
        return path == glob or path.startswith(glob.rstrip("/") + "/")
    rx = ""
    i = 0
    while i < len(glob):
        if glob.startswith("**/", i): rx += "(?:.*/)?"; i += 3
        elif glob.startswith("**", i): rx += ".*"; i += 2
        elif glob[i] == "*": rx += "[^/]*"; i += 1
        elif glob[i] == "?": rx += "[^/]"; i += 1
        elif glob[i] == "{":
            j = glob.index("}", i); rx += "(?:" + "|".join(map(re.escape, glob[i+1:j].split(","))) + ")"; i = j + 1
        else: rx += re.escape(glob[i]); i += 1
    return re.fullmatch(rx, path) is not None

def in_scope(scope, path):
    return scope is None or any(glob_match(g, path) for g in scope)

def covers(wide, narrow):
    """Is every file `narrow` loads for also loaded for `wide`? (conservative)"""
    if wide is None: return True
    if narrow is None: return False
    def one(g):
        for h in wide:
            if h == g: return True
            if h.endswith("/**") and (g == h[:-3] or g.startswith(h[:-2])): return True
            if h == "**": return True
            if "*" not in h and (g == h or g.startswith(h.rstrip("/") + "/")): return True
        return False
    return all(one(g) for g in narrow)

def blocks(text):
    """Markdown blocks with the heading they sit under: paragraphs, whole lists, tables, code fences."""
    body = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)
    out, heading, cur, fence = [], "", [], False
    def flush():
        if cur: out.append((heading, "\n".join(l.rstrip() for l in cur).strip()))
        cur.clear()
    for line in body.splitlines():
        if line.lstrip().startswith("```"):
            if not fence: flush()
            cur.append(line); fence = not fence
            if not fence: flush()
            continue
        if fence: cur.append(line); continue
        h = re.match(r"(#+)\s+(.*)", line)
        if h: flush(); heading = h.group(2).strip(); continue
        if not line.strip(): flush(); continue
        cur.append(line)
    flush()
    return [b for b in out if b[1]]
