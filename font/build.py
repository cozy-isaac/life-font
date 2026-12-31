import sys, math, os, pickle
from fontTools.fontBuilder import FontBuilder
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import GlyphComponent, Glyph
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from otlib import *
from life import *
import otlib
DEJAVU = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "third_party", "dejavu", "")
OUT = sys.argv[1]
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
PLACE = {}                                                            # where GPOS puts each piece
def show(g, h, color, f, x=0, y=0):
    if h not in helpers: helpers[h] = draw(f)
    gl[name(g)] = helpers[h]; layers[name(g)] = [(h, color)]; PLACE[name(g)] = (round(x), round(y))
# three squares, one above another
for i in range(K):
    y = (K - 1 - i) * CELL
    helpers["sq%d" % i] = draw(lambda p: rrect(p, 10, y + 10, 240, y + 240, 45)); helpers["gh%d" % i] = draw(lambda p: rrect(p, 70, y + 70, 180, y + 180, 40))
for (o, p_, row), g in R.items():
    now = [(i, o[i], p_[i]) for i in range(K) if o[i] or p_[i]]
    if not now: continue
    layers[name(g)] = [("sq%d" % i if a else "gh%d" % i, (OLD if b_ else NEW) if a else GHOST) for i, a, b_ in now]
    gl[name(g)] = draw(lambda p: [rrect(p, 10, (K - 1 - i) * CELL + 10, 240, (K - 1 - i) * CELL + 240, 45) for i, a, b_ in now]); PLACE[name(g)] = (0, Y(K * row + K - 1))
# the empty board. The pieces of the frame overlap, so that no gap shows between them; the tiles go on top
CW, RW = W // 9, H // 3
def frame(p, c, r):
    x0, y0, x1, y1 = -(PAD_ if c == 0 else 20), -(PAD_ if r == 2 else 20), CW * CELL + (PAD_ if c == 8 else 20), RW * CELL + (PAD_ if r == 0 else 20)
    q = lambda a, b: 120 if (c, r) == (a, b) else 0
    pts = [((x0, y0), q(0, 2), (1, 0), (0, 1)), ((x0, y1), q(0, 0), (0, -1), (1, 0)), ((x1, y1), q(8, 0), (-1, 0), (0, -1)), ((x1, y0), q(8, 2), (0, 1), (-1, 0))]
    for n, ((x, y), k, a, b) in enumerate(pts):
        (p.lineTo if n else p.moveTo)((x + a[0] * k, y + a[1] * k))
        if k: p.qCurveTo((x, y), (x + b[0] * k, y + b[1] * k))
    p.closePath()
for (kind, c, r), g in PANEL.items():
    x, y = LEFT + c * CW * CELL, Y((r + 1) * RW - 1)
    if kind == "frame": show(g, "frame%d%d" % (min(c, 1) + (c == 8), r), FRAME, lambda p: frame(p, c, r), x, y)
    else: show(g, "tiles", TILE, lambda p: [box(p, a * CELL + 10, b * CELL + 10, a * CELL + 240, b * CELL + 240) for a in range(CW) for b in range(RW)], x, y)
adv[COLUMN], adv[INDENT] = CELL, LEFT
# the rest is placed from the right side of the last column, so it reaches back to the left. All of it is color layers:
# browsers shift plain glyphs slightly to fit the pixels
SMALL = CWD * .7
def letter(g, c, color, size, x, y): show(g, "t%d_%d" % (ord(c), size * 10), color, lambda p: text(p, mono, c, 0, 0, size), x, y)
for (c,), g in LABEL.items():
    if c != " ": letter(g, c, INK, 1, -(5 * CELL + CWD) // 2, 0)
BACK = LEFT - PAD_ - RIGHT                                            # the left side of the board, seen from there
letter(MORE, "\u2026", INK, 1, PAD_ - CWD + 60, 0)
for (i, c), g in PROMPT.items(): letter(g, c, OLD, 1, BACK + i * CWD, 0)
for (i, c), g in SAY.items(): letter(g, c, INK, .7, BACK + i * SMALL, STATUS)
for (i, c), g in STEP.items(): letter(g, c, INK, .7, PAD_ - (8 - i) * SMALL, STATUS)
for (place, d), g in NUM.items(): letter(g, str(d), INK, .7, PAD_ - SMALL * {1: 1, 10: 2, 100: 3}[place], STATUS)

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
addOpenTypeFeaturesFromString(f, "languagesystem DFLT dflt; languagesystem latn dflt; feature dist {" + "".join("pos %s <%d %d 0 0>;" % (n, x, y) for n, (x, y) in PLACE.items()) + "} dist;", tables=["GPOS"])
write_tables(f, range(FIRST, LAST), pad=int(os.environ.get("PADDING", 1500000)))
print("glyphs", len(order)); assert len(order) < 65536
f.save(OUT + ".ttf"); h = f["head"]; print("largest drawing", h.xMax - h.xMin, "by", h.yMax - h.yMin); assert max(h.xMax - h.xMin, h.yMax - h.yMin) < 2400, "keep every drawing small, or Firefox runs out of memory on phones"; f.flavor = "woff2"; f.save(OUT + ".woff2")
print({e: os.path.getsize(OUT + e) for e in (".ttf", ".woff2")})
pickle.dump({v: k for k, v in G.items()}, open(OUT + ".pkl", "wb"))
# browsers refuse a WOFF2 that unpacks to more than 100 times its size
assert os.path.getsize(OUT + ".ttf") < 90 * os.path.getsize(OUT + ".woff2"), "compresses too well for browsers"
