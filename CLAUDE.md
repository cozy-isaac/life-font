# The Game of Life in a font

A font that turns a word into a Game of Life pattern through OpenType GSUB rules, plus the demo page in `docs/`. See README.md for the commands. This folder is its own git repo and must work without anything outside it.

## Layout
- `font/life.py`: the rules. `font/letters.py`: the 5 by 7 starting patterns. `font/build.py`: drawings, colors, saving. `font/otlib.py`: the assembler, copied from Othello.
- `font/check.py`: a separate Python version of the game, compared with the font on random texts. Its `fate()` says how a word ends.
- `docs/`: static site. `Life.woff2` there is a build output that is kept on purpose. `preview.png` (1200×630) is the link preview and README picture: `life.` drawn with the font. Its address in the page's `og:image` tag must be a full URL.

## Rules for changes
- "How this works" on the page gives exact figures (steps, rules, symbols, file size). Check them again after changing the rules.
- Keep the demo page free of JavaScript.
- After changing `life.py`, change `check.py` to match and run `make test`. There is no acceptable mismatch rate.
- Changing `letters.py` or the size of the board changes how words end. Then the words and numbers on the page need checking again with `fate()`.
- `make` runs `tools/stamp.py`, which puts the font's fingerprint in its address on the page. Copy the font into `docs/` with `make`, not by hand.
- The text box starts empty, with one space as its placeholder (a text of only spaces draws the empty board that asks for a word), and ignores clicks so that the cursor stays at the end.
- Before finishing a change, type into the real page in Chrome (`tools/try_page.py`).

## How the rules work
- The board is stored column by column. Three squares share one glyph, so a column is seven glyphs and an edge, and the square to the left or right is always eight glyphs away. Packing three together made it about twice as fast as one glyph for each square.
- A glyph holds, for its three squares: alive now, alive one step ago, and the count of live squares above, at and below. It also holds a flag: differs from two steps ago.
- A step is seven lookups: freeze the board if no period is left, use up one period, count up and down, then one lookup for each of the three squares that adds the counts from both sides, then check if the board has settled. A total of 3 is alive, and 4 stays as it was.
- Squares that stay the same have no rule, so quiet parts of the board cost little.
- "Settled" means no glyph has the flag. That shows two steps late, so the counter takes two off. Patterns that repeat every three or six steps, as `river` does, never count as settled.
- Working glyphs do not know their row. They learn it from the glyph below, once, at the end.
- The end of each letter's fifth column remembers the letter, to draw it above the board.

## Limits
- HarfBuzz rejects a table past 16,384 subtable visits. A step costs 41, so 390 steps use 16,094.
- Table checking has a budget of 64 times the table's size, so the build adds zero padding. Between 0.6 and 1 MB is the least that works; it has 1.5 MB.
- Browsers refuse a WOFF2 that unpacks to more than 100 times its size. `build.py` stops at 90.
- HarfBuzz takes away the width of working glyphs (they are marks), so the glyph that moves on to the next column is an ordinary one.
- Filters can only skip working glyphs. A finished digit is an ordinary one, so the counter is filled in from the hundreds down.
- Firefox skips the rules for a text of one single space, unless that space is wide. That is why the plain space glyph is 4 em wide.
- Every piece of the board is drawn small, near the origin, and GPOS (the `dist` feature) moves it into place. For each colored glyph, Firefox sets aside room for the font's largest drawing, so a board-sized one costs gigabytes at a phone's sharpness. The empty board is 27 pieces of frame with 27 pieces of tiles on top. `build.py` stops if a drawing gets too large.
- When testing memory, cap it (`systemd-run --user --scope -p MemoryMax=3G -p MemorySwapMax=0 ...`), or a bad font can fill the whole computer.
- The last lookup touches every neighboring pair, which stops Chrome reusing old shaping while you type. Keep it last.
- A font over any limit fails silently, as plain letters.
