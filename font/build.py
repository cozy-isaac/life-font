import sys, math, os, pickle
from fontTools.fontBuilder import FontBuilder
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import GlyphComponent, Glyph
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.colorLib.builder import buildCOLR, buildCPAL
from otlib import *
from life import *
import otlib
DEJAVU = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "third_party", "dejavu", "")
OUT = sys.argv[1]
MSG = {"TIDLE": "any word works", "TSTART": "now add periods", "TRUN": "keep going", "TSETTLED": "settled", "TGONE": "all gone", "TOUT": "out of steps"}
program()

# ------------------------------------------------------------ outlines
mono = TTFont(DEJAVU + "DejaVuSansMono-Bold.ttf"); base = TTFont(DEJAVU + "DejaVuSansMono.ttf")
UPM, CELL, TOP, PAD_, LEFT = 1000, 250, -330, 110, 200               # LEFT is where the first column starts
def text(pen, font, t, x, y, sc):
    gs, cm = font.getGlyphSet(), font.getBestCmap(); s = sc * UPM / font["head"].unitsPerEm
    for c in t:
        r = DecomposingRecordingPen(gs); gs[cm[ord(c)]].draw(r); r.replay(TransformPen(pen, (s, 0, 0, s, x, y))); x += gs[cm[ord(c)]].width * s
def circle(p, x, y, r, cw=True):
    n = 8; k = r / math.cos(math.pi / n); q = [(x + (r if i % 2 == 0 else k) * math.cos(math.pi * i / n), y + (r if i % 2 == 0 else k) * math.sin(math.pi * i / n)) for i in range(2 * n)]
    if cw: q = [q[0]] + q[:0:-1]
    q = [(round(a), round(b)) for a, b in q]
    p.moveTo(q[0]); 
    for i in range(1, 2 * n, 2): p.qCurveTo(q[i], q[(i + 1) % (2 * n)])
    p.closePath()
def rrect(p, x0, y0, x1, y1, r):
    p.moveTo((x0 + r, y0)); p.lineTo((x0 + r, y0))
    p.qCurveTo((x0, y0), (x0, y0 + r)); p.lineTo((x0, y1 - r)); p.qCurveTo((x0, y1), (x0 + r, y1)); p.lineTo((x1 - r, y1))
    p.qCurveTo((x1, y1), (x1, y1 - r)); p.lineTo((x1, y0 + r)); p.qCurveTo((x1, y0), (x1 - r, y0)); p.closePath()
def draw(f):
    p = TTGlyphPen(None); f(p); return p.glyph()
RIGHT, BOTTOM = LEFT + W * CELL, TOP - 2 * PAD_ - H * CELL
STATUS = BOTTOM - 780
Y = lambda row: TOP - PAD_ - (row + 1) * CELL                         # the lower side of a square
gl, helpers, layers, adv = {}, {}, {}, {}
name = lambda g: "g%05d" % g
s = UPM / base["head"].unitsPerEm; CWD = round(base["hmtx"]["a"][0] * s)
for c, g in CHR.items(): gl[name(g)] = draw(lambda p: text(p, base, c, 0, 0, 1)); adv[g] = CWD
# Firefox skips the rules for a text of one single space, unless that space is wide. The width never shows: the rules replace every space.
adv[CHR[" "]] = 4 * UPM
PAL = ["#241A33", "#33264A", "#FFD23F", "#FF6F59", "#6B4F8A"]
FRAME, TILE, NEW, OLD, GHOST = range(5); INK = 0xFFFF
def box(p, x0, y0, x1, y1): p.moveTo((x0, y0)); p.lineTo((x0, y1)); p.lineTo((x1, y1)); p.lineTo((x1, y0)); p.closePath()
def show(g, h, color, f): helpers[h] = gl[name(g)] = draw(f); layers[name(g)] = [(h, color)]
for row in range(H):
    helpers["sq%d" % row] = draw(lambda p: rrect(p, 10, Y(row) + 10, 240, Y(row) + 240, 45))
    helpers["gh%d" % row] = draw(lambda p: rrect(p, 70, Y(row) + 70, 180, Y(row) + 180, 40))
for (o, p_, r), g in R.items():
    now = [(K * r + i, o[i], p_[i]) for i in range(K) if o[i] or p_[i]]
    if not now: continue
    layers[name(g)] = [("sq%d" % row if a else "gh%d" % row, (OLD if b_ else NEW) if a else GHOST) for row, a, b_ in now]
    gl[name(g)] = draw(lambda p: [rrect(p, 10, Y(row) + 10, 240, Y(row) + 240, 45) for row, a, b_ in now])
helpers["frame"] = draw(lambda p: rrect(p, LEFT - PAD_, BOTTOM, RIGHT + PAD_, TOP, 120))
helpers["tiles"] = draw(lambda p: [box(p, LEFT + c * CELL + 10, Y(r) + 10, LEFT + c * CELL + 240, Y(r) + 240) for c in range(W) for r in range(H)])
layers[name(BOARD)] = [("frame", FRAME), ("tiles", TILE)]; gl[name(BOARD)] = helpers["frame"]     # Firefox measures this outline, so it has to be the full size of the board
adv[COLUMN], adv[INDENT] = CELL, LEFT
# the rest is drawn from the right side of the last column, so it reaches back to the left. All of it is color layers:
# browsers shift plain glyphs slightly to fit the pixels
for c, g in LABEL.items():
    if c != " ": show(g, "label%d" % g, INK, lambda p: text(p, mono, c, -(5 * CELL + CWD) // 2, 0, 1))
BACK = LEFT - PAD_ - RIGHT                                            # the left side of the board, seen from there
show(PROMPT, "prompt", OLD, lambda p: text(p, mono, "type a word", BACK, 0, 1))
show(MORE, "more", INK, lambda p: text(p, mono, "\u2026", PAD_ - CWD + 60, 0, 1))
for st, g in STAT.items():
    show(g, "say" + st, INK, lambda p: text(p, mono, MSG[st], BACK, STATUS, .7))
SMALL = CWD * .7
for (place, d), g in NUM.items():
    at = PAD_ - SMALL * {1: 1, 10: 2, 100: 3}[place]
    show(g, "num%d_%d" % (place, d), INK, lambda p: (text(p, mono, "step", at - 5 * SMALL, STATUS, .7) if place == 100 else None, text(p, mono, str(d), at, STATUS, .7)))

order = [name(i) for i in range(len(G))] + sorted(helpers)
empty = TTGlyphPen(None).glyph(); full = {n: empty for n in order}; full.update(gl); full.update(helpers)
fb = FontBuilder(UPM, isTTF=True); fb.setupGlyphOrder(order); fb.setupCharacterMap({ord(c): name(g) for c, g in CHR.items()}); fb.setupGlyf(full)
ASC, DESC = 960, STATUS - 330
fb.setupHorizontalMetrics({n: (adv.get(i, 0), getattr(full[n], "xMin", 0) or 0) for i, n in enumerate(order)})
fb.setupHorizontalHeader(ascent=ASC, descent=DESC)
fb.setupNameTable({"familyName": "Life", "styleName": "Regular", "copyright": "Letter outlines derived from DejaVu Sans Mono (Bitstream Vera license)."})
fb.setupOS2(sTypoAscender=ASC, sTypoDescender=DESC, sTypoLineGap=0, usWinAscent=ASC, usWinDescent=-DESC, fsSelection=0xC0, version=4); fb.setupPost(keepGlyphNames=False)
f = fb.font
f["COLR"] = buildCOLR(layers, version=0, glyphMap=f.getReverseGlyphMap())
f["CPAL"] = buildCPAL([[tuple(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)) + (1,) for c in PAL]])
write_tables(f, range(FIRST, LAST), pad=int(os.environ.get("PADDING", 1500000)))
print("glyphs", len(order)); assert len(order) < 65536
f.save(OUT + ".ttf"); f.flavor = "woff2"; f.save(OUT + ".woff2")
print({e: os.path.getsize(OUT + e) for e in (".ttf", ".woff2")})
pickle.dump({v: k for k, v in G.items()}, open(OUT + ".pkl", "wb"))
# browsers refuse a WOFF2 that unpacks to more than 100 times its size
assert os.path.getsize(OUT + ".ttf") < 90 * os.path.getsize(OUT + ".woff2"), "compresses too well for browsers"
