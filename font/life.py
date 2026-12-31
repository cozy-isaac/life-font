"""Conway's Game of Life as OpenType GSUB rules. A word is the starting pattern, and every period after it is one step.

The board is written column by column. Three squares share one glyph, so a column is seven glyphs and an edge, and the
square to the left or right is always eight glyphs away. A glyph holds, for its three squares: alive now, alive one step
ago, and how many of the three squares above, at and below it were alive. Each step works out those counts, then adds up
the counts on the left, here and on the right: 3 is alive, and 4 stays as it was.
"""
from otlib import *
from letters import LETTERS

W, H, K, STEPS, ROOM = 45, 21, 3, 390, 7                              # squares across and down, squares in a glyph, steps, letters
PACKS, SPAN = H // K, H // K + 1
ABC = list(LETTERS)
V = lambda f: set(f.values())
BITS = [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]
SUMS = sorted({(u + a + b, a + b + c, b + c + d) for u in (0, 1) for a, b, c in BITS for d in (0, 1)})
MARGIN = lambda n: (W - 6 * n + 1) // 2                               # empty columns left of a word of n letters

alloc(".notdef")
TEXT = [chr(c) for c in range(32, 127)] + ["\u2026"]
CHR = {c: alloc("chr", c) for c in TEXT}
FIRST = len(G)
L, END_L = fam("L", ABC), fam("END_L", ABC)                           # a letter; the same as the last character of the text
P, END_P, DOTS, END_DOTS, JUNK, END_JUNK, END, PAD, ELL = (alloc(x) for x in "P END_P DOTS END_DOTS JUNK END_JUNK END PAD ELL".split())
FI, LA, ONE = fam("FI", ABC, range(2, ROOM + 1)), fam("LA", ABC, range(2, ROOM + 1)), fam("ONE", ABC)     # first, last and only letter
X = fam("X", SUMS, BITS, BITS, (0, 1))                                # counts; alive; alive one step ago; differs from two steps ago
EDGE, WALL, WALL0, TAIL, SETTLED = (alloc(x) for x in "EDGE WALL WALL0 TAIL SETTLED".split())
NAME = fam("NAME", ABC)                                               # an edge that remembers the letter above it
Z = fam("Z", BITS, BITS)                                              # frozen: the steps are over
ZEDGE, ZWALL, ZWALL0, ZTAIL, ZSETTLED = (alloc(x) for x in "ZEDGE ZWALL ZWALL0 ZTAIL ZSETTLED".split())
ZNAME = fam("ZNAME", ABC)
USED, LATE, GONE = alloc("USED"), alloc("LATE"), alloc("GONE")        # a period that made a step; one after the board settled; one not counted
ENDS = alloc("ENDS")
U, T, HU = fam("U", range(10)), fam("T", range(10)), fam("HU", range(1, 4))
SN, N1, N10, N100 = (alloc(x) for x in "SN N1 N10 N100".split())
STATES = ("TSTART", "TRUN", "TSETTLED", "TGONE", "TOUT")
S = {s: alloc(s) for s in STATES}
IDLE = alloc("IDLE")
LAST = len(G)
R = fam("R", BITS, BITS, range(PACKS))                                # what is drawn: three squares in their place
COLUMN, INDENT, MORE = (alloc(x) for x in "COLUMN INDENT MORE".split())
LABEL = fam("LABEL", ABC)
STAT = {s: alloc("STAT", s) for s in STATES + ("TIDLE",)}
NUM = fam("NUM", (1, 10, 100), range(10))
# Everything is drawn in small pieces that GPOS moves into place, because Firefox sets aside room for the font's largest drawing for every colored piece
PANEL = fam("PANEL", ("frame", "tiles"), range(9), range(3))          # the empty board, 5 squares by 7 each; the frame goes under the tiles
SAYS = {"TIDLE": "any word works", "TSTART": "now add periods", "TRUN": "keep going", "TSETTLED": "settled", "TGONE": "all gone", "TOUT": "out of steps"}
ASKS = "type a word"
SAY = {(i, c): alloc("SAY", i, c) for i, c in sorted({x for s in SAYS.values() for x in enumerate(s) if x[1] != " "})}     # letter c, i letters from the left
PROMPT = {(i, c): alloc("PROMPT", i, c) for i, c in enumerate(ASKS) if c != " "}
STEP = {(i, c): alloc("STEP", i, c) for i, c in enumerate("step")}    # the word before the count
say = lambda s: [SAY[x] for x in enumerate(SAYS[s]) if x[1] != " "]

lt = V(L)
def column(bits): return [X[SUMS[0], tuple(bits[i:i + K]), (0, 0, 0), 0] for i in range(0, H, K)]
BLANK = column([0] * H) + [EDGE]
def letter(c):
    top = (H - 7) // 2; out = []
    for x in range(5): out += column([0] * top + [int(r[x] == "#") for r in LETTERS[c]] + [0] * (H - 7 - top)) + [NAME[c,] if x == 4 else EDGE]
    return out
LEFT = lambda n: [WALL0] + [WALL] * (SPAN - 1) + BLANK * MARGIN(n)
RIGHT = lambda n: BLANK * (W - MARGIN(n) - 6 * n + 1) + [WALL] * (SPAN - 1) + [TAIL, SN, N100, N10, N1]

def read():
    """tidy the text: a word, then periods, then END"""
    kind = lambda c: L[c.lower(),] if c.lower() in LETTERS else P if c == "." else DOTS if c == "\u2026" else JUNK
    single({g: kind(c) for c, g in CHR.items()})
    last = {L[c,]: END_L[c,] for c in ABC} | {P: END_P, DOTS: END_DOTS, JUNK: END_JUNK}
    rev([Rule({g: g for g in last}, ahead=[ALL]), Rule(last)], free=False)
    tail = [END] + [PAD] * 260
    multiple({e: [g] + tail for g, e in last.items() if g not in (DOTS, JUNK)} | {END_DOTS: [P] * 3 + tail, DOTS: [P] * 3, END_JUNK: tail, JUNK: []})
    sp = L[" ",]
    fwd([Rule({sp: JUNK, P: JUNK}, back=[{JUNK}]), Rule({sp: sp, P: P}, back=[ALL]), Rule({sp: JUNK, P: JUNK})])     # before the word
    multiple({JUNK: []})
    fwd([Rule({g: JUNK for g in lt}, back=[{P, JUNK}])])                                                            # letters after a period
    multiple({JUNK: []})
    rev([Rule({sp: sp}, ahead=[lt]), Rule({sp: JUNK})], free=False)                                                  # spaces at the end of the word
    multiple({JUNK: []})
    rev([Rule({g: ELL for g in lt}, back=[lt] * ROOM)], free=False)                                                  # too long: keep the start
    rev([Rule({ELL: JUNK}, back=[{ELL}])], free=False)
    multiple({JUNK: []})
    after = {P, ELL, END}
    rev([Rule({L[c,]: LA[c, n] for c in ABC}, back=[lt] * (n - 1), ahead=[after]) for n in range(ROOM, 1, -1)] + [Rule({L[c,]: ONE[c,] for c in ABC}, ahead=[after])], free=False)
    rev([Rule({g: g for g in lt}, back=[lt])] + [Rule({L[c,]: FI[c, n] for c in ABC}, ahead=[lt] * (n - 2) + [{LA[c, n] for c in ABC}]) for n in range(2, ROOM + 1)], free=False)
    rev([Rule({END: END}, back=[ALL]), Rule({END: IDLE})], free=False)
    multiple({L[c,]: letter(c) + BLANK for c in ABC} | {FI[c, n]: LEFT(n) + letter(c) + BLANK for c, n in FI} | {LA[c, n]: letter(c) + RIGHT(n) for c, n in LA} | {ONE[c,]: LEFT(1) + letter(c) + RIGHT(1) for c in ABC})

EDGES = {EDGE} | V(NAME)
FREEZE = {g: Z[o, p] for (s, o, p, d), g in X.items()} | {NAME[c,]: ZNAME[c,] for c in ABC} | {EDGE: ZEDGE, WALL: ZWALL, WALL0: ZWALL0, TAIL: ZTAIL, SETTLED: ZSETTLED}
SOLID = EDGES | {WALL, WALL0, TAIL, SETTLED}                          # counts as empty squares
TOP = [{g for (s, o, p, d), g in X.items() if o[0] == v} | (SOLID if v == 0 else set()) for v in (0, 1)]
LOW = [{g for (s, o, p, d), g in X.items() if o[2] == v} | (SOLID if v == 0 else set()) for v in (0, 1)]
SUM = [[{g for (s, o, p, d), g in X.items() if s[i] == v} | (SOLID if v == 0 else set()) for v in range(4)] for i in range(K)]
put = lambda t, i, v: t[:i] + (v,) + t[i + 1:]

def step(k):
    rev([Rule(FREEZE, ahead=[set(FREEZE.values()) | {END}])], set(FREEZE) | set(FREEZE.values()) | {P, END})        # no period left
    rev([Rule({P: USED}, back=[{TAIL}]), Rule({P: LATE}, back=[{SETTLED}])], {TAIL, SETTLED, P})                    # use one up
    count = lambda u, o, d: (u + o[0] + o[1], sum(o), o[1] + o[2] + d)
    rev([Rule({g: X[count(u, o, d), o, p, c] for (s, o, p, c), g in X.items() if s != count(u, o, d)}, back=[LOW[u]], ahead=[TOP[d]]) for u in (0, 1) for d in (0, 1)])
    far = [ALL] * (SPAN - 1)
    for i in range(K):
        def new(alive, others):
            m = {}
            for (s, o, p, c), g in X.items():
                if alive and not (s[i] + others == 3 or o[i] and s[i] + others == 4): continue
                t = X[s, put(o, i, alive), put(p, i, o[i]), int((i and c) or alive != p[i])]
                if alive or t != g: m[g] = t                          # a square that stays empty needs no rule
            return m
        rev([Rule(new(1, a + b), back=far + [SUM[i][a]], ahead=far + [SUM[i][b]]) for a in range(4) for b in range(4 - a)] + [Rule(new(0, 0))])
    if k:                                                             # the same as two steps ago: settled
        differs = {g for (s, o, p, c), g in X.items() if c}
        rev([Rule({TAIL: SETTLED}, back=[{WALL0}])], differs | {WALL0, TAIL})

def finish():
    single(FREEZE)
    # what to say
    rev([Rule({SN: S["TSETTLED"]}, back=[{ZSETTLED}])], free=False)
    rev([Rule({S["TSETTLED"]: S["TGONE"]}, back=[{ZWALL0}])], {g for (o, p), g in Z.items() if any(o)} | {ZWALL0, S["TSETTLED"]})
    rev([Rule({SN: S["TOUT"]}, ahead=[{P}])], {SN, P}); rev([Rule({SN: S["TRUN"]}, ahead=[{USED}])], {SN, USED}); single({SN: S["TSTART"]})
    # count the steps. The board settled two steps before that shows
    done = {S["TSETTLED"], S["TGONE"]}
    rev([Rule({END: ENDS}, back=[done])], done | {END})
    rev([Rule({USED: GONE}, ahead=[{ENDS}]), Rule({USED: GONE}, ahead=[{GONE}, {ENDS}])], {USED, GONE, ENDS})
    rev([Rule({USED: U[(d + 1) % 10,]}, ahead=[{U[d,]}]) for d in range(10)] + [Rule({USED: U[1,]})], {USED} | V(U))
    rev([Rule({U[0,]: T[(d + 1) % 10,]}, ahead=[{T[d,]}]) for d in range(10)] + [Rule({U[0,]: T[1,]})], {U[0,]} | V(T))
    rev([Rule({T[0,]: HU[d + 1,]}, ahead=[{HU[d,]}]) for d in (1, 2)] + [Rule({T[0,]: HU[1,]})], {T[0,]} | V(HU))
    # hundreds first: a finished digit is not a working glyph, so nothing can look past it
    rev([Rule({N100: NUM[100, d]}, ahead=[{HU[d,]}]) for d in (1, 2, 3)], {N100} | V(HU))
    rev([Rule({N10: NUM[10, d]}, ahead=[{T[d,]} | (V(HU) if d == 0 else set())]) for d in range(10)], {N10} | V(T) | V(HU))
    rev([Rule({N1: NUM[1, d]}, ahead=[{U[d,]} | (V(T) | V(HU) if d == 0 else set())]) for d in range(10)], {N1} | V(U) | V(T) | V(HU))
    # every glyph learns its row from the one below
    rev([Rule({g: R[o, p, PACKS - 1] for (o, p), g in Z.items()}, ahead=[{ZEDGE} | V(ZNAME)])] + [Rule({g: R[o, p, r] for (o, p), g in Z.items()}, ahead=[{g for (o, p, q), g in R.items() if q == r + 1}]) for r in range(PACKS - 2, -1, -1)])
    single({S[s]: STAT[s] for s in STATES} | {N1: NUM[1, 0], N10: NUM[10, 0], N100: NUM[100, 0], ELL: MORE})
    drop = {P, END, ENDS, PAD, USED, LATE, GONE, ZWALL, ZTAIL, ZSETTLED} | V(U) | V(T) | V(HU)
    multiple({g: [] for g in drop} | {ZWALL0: [*PANEL.values(), INDENT], ZEDGE: [COLUMN]} | {ZNAME[c,]: [COLUMN, LABEL[c,]] for c in ABC} | {IDLE: [*PANEL.values(), INDENT] + [COLUMN] * W + [*PROMPT.values(), *say("TIDLE")]} |
             {STAT[s]: say(s) for s in STATES} | {NUM[100, d]: [*STEP.values(), NUM[100, d]] for d in range(10)})

def program():
    read()
    step(0); start = len(PROGRAM); step(1); same = PROGRAM[start:]     # every later step is the same rules again
    for k in range(2, STEPS): PROGRAM.extend(same)
    finish()
    # Browsers decide what to reuse while you type from "unsafe to break" flags; make sure the whole run is flagged.
    out = {g for g in G.values() if not FIRST <= g < LAST}
    rev([Rule({g: g for g in out}, back=[out])], free=False)
