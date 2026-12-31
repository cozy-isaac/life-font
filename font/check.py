"""Grow random words through HarfBuzz and compare every board with a separate Python version of the game.
usage: python3 check.py Life.ttf 3000"""
import collections, concurrent.futures as cf, multiprocessing as mp, os, pickle, random, re, sys, time
import uharfbuzz as hb
from letters import LETTERS
FONT, N = sys.argv[1], int(sys.argv[2]); W, H, STEPS, ROOM = 45, 21, 390, 7
KEY = pickle.load(open(FONT.replace(".ttf", ".pkl"), "rb")); FACE = hb.Font(hb.Face(hb.Blob.from_file_path(FONT)))
def step(live):
    n = collections.Counter((x + a, y + b) for x, y in live for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b)
    return {(x, y) for (x, y), k in n.items() if (k == 3 or k == 2 and (x, y) in live) and 0 <= x < W and 0 <= y < H}
def plant(word):
    x0 = (W - 6 * len(word) + 1) // 2
    return {(x0 + 6 * i + x, 7 + y) for i, c in enumerate(word) for y, row in enumerate(LETTERS[c]) for x, v in enumerate(row) if v == "#"}
def fate(word, most=STEPS):
    """the steps a word takes to settle, and whether anything is left; None if it is still going"""
    a, b = None, plant(word)
    for k in range(most):
        a, b, old = b, step(b), a
        if b == old: return k - 1, bool(b)
    return None, bool(b)
def model(text):
    t = "".join(c for c in text.lower().replace("\u2026", "...") if c in LETTERS or c == ".").lstrip(" .")
    word, rest = re.match(r"([^.]*)(.*)", t).groups(); word = word.rstrip(" "); periods = rest.count(".")
    if not word: return frozenset(), (), False, "TIDLE", None
    more, word = len(word) > ROOM, word[:ROOM]
    before, now, settled, k = set(), plant(word), None, 0; last = [None, now]
    for k in range(1, min(periods, STEPS) + 1):
        before, now = now, step(now); last.append(now)
        if settled is None and k > 1 and last[k + 1] == last[k - 1]: settled = k - 2
    look = frozenset([(x, y, "old" if (x, y) in before else "new") for x, y in now] + [(x, y, "ghost") for x, y in before - now])
    x0 = (W - 6 * len(word) + 1) // 2; labels = tuple((x0 + 6 * i + 5, c) for i, c in enumerate(word))
    say = ("TSETTLED" if now else "TGONE") if settled is not None else "TOUT" if periods > STEPS else "TRUN" if periods else "TSTART"
    return look, labels, more, say, k if settled is None else settled
SAYS = {"any word works": "TIDLE", "now add periods": "TSTART", "keep going": "TRUN", "settled": "TSETTLED", "all gone": "TGONE", "out of steps": "TOUT"}
def shape(text):
    b = hb.Buffer(); b.add_str(text); b.guess_segment_properties(); s = time.perf_counter(); hb.shape(FACE, b); ms = 1000 * (time.perf_counter() - s)
    look, labels, more, say, num, junk, seen, row, panels, asked, step = set(), [], False, [" "] * 16, {}, [], 0, 0, [], "", ""; x = 0
    for i in b.glyph_infos:
        k = KEY[i.codepoint]
        if k[0] == "R":
            seen += k[3] == row; row += 1
            for j in range(3):
                if k[1][j] or k[2][j]: look.add((x, 3 * k[3] + j, "ghost" if not k[1][j] else "old" if k[2][j] else "new"))
        elif k[0] == "COLUMN": x += 1; row = 0
        elif k[0] == "LABEL": labels.append((x, k[1]))
        elif k[0] == "MORE": more = True
        elif k[0] == "SAY": say[k[1]] = k[2]
        elif k[0] == "PANEL": panels.append(k[1:])
        elif k[0] == "PROMPT": asked += k[2]
        elif k[0] == "STEP": step += k[2]
        elif k[0] == "NUM": num[k[1]] = k[2]
        elif k[0] != "INDENT": junk.append(k)
    say = SAYS.get("".join(say).rstrip())
    if panels != [(a, b, c) for a in ("frame", "tiles") for b in range(9) for c in range(3)] or asked != ("typeaword" if say == "TIDLE" else "") or step != ("" if say == "TIDLE" else "step"): junk.append("board or words")
    if x != W or seen != (0 if say == "TIDLE" else W * H // 3): junk.append(("columns", x, "glyphs in place", seen))
    return (frozenset(look), tuple(labels), more, say, num[100] * 100 + num[10] * 10 + num[1] if num else None), junk, ms
def job(seed):
    r = random.Random(seed); said = collections.Counter(); bad = []; slow = []
    for i in range(N // JOBS):
        word = "".join(r.choice("abcdefghijklmnopqrstuvwxyz" * 3 + "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789->- ") for _ in range(r.choice((1, 1, 2, 3, 4, 5, 6, 7, 7, 8, 12))))
        text = word + "." * r.choice((0, 1, 2, 3, r.randrange(20), r.randrange(100), r.randrange(100), r.randrange(395)))
        if r.random() < .25:                                          # untidy typing
            for _ in range(r.randrange(1, 5)): j = r.randrange(len(text) + 1); text = text[:j] + r.choice((" ", "  ", ".", "!", ",", "\u2026", "x", "A", " .", "?")) + text[j:]
        if r.random() < .02: text = r.choice((" ", "   ", ".", " . .", "!", "...", "?!", " ,"))
        got, junk, ms = shape(text); want = model(text); slow.append((text.count("."), ms)); said[want[3]] += 1
        if got != want or junk: bad.append((text, got[1:], want[1:], len(got[0] ^ want[0]), junk[:2]))
    return said, bad, slow
JOBS = min(10, os.cpu_count() or 1, N)
if __name__ == "__main__":
    with cf.ProcessPoolExecutor(JOBS, mp.get_context("spawn")) as pool: out = list(pool.map(job, range(JOBS)))
    said = collections.Counter(); bad = []; slow = []
    for s, b, m in out: said += s; bad += b; slow += m
    for x in sorted(bad, key=lambda x: len(x[0]))[:4]: print(repr(x[0]), "\n font", x[1], "\n want", x[2], "squares that differ", x[3], x[4])
    print("texts", sum(said.values()), dict(said), "mismatched", len(bad))
    print("ms by periods typed:", " ".join("%d-%d: %.0f" % (a, b, sum(v) / len(v)) for a, b in ((0, 5), (20, 30), (90, 110), (180, 220), (280, 320), (380, 395)) if (v := [m for n, m in slow if a <= n <= b])))
    sys.exit(bool(bad))
