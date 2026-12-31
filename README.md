# Life.ttf

A font that plays Conway's Game of Life. Type a word and it becomes a pattern of squares. Every period after it moves the pattern one step. It does this with ordinary OpenType rules (GSUB). The demo page has no JavaScript.

**[Try it in your browser](https://cozy-isaac.github.io/life-font/)**

[![The word life drawn by the font as yellow and coral squares, one step into the Game of Life](docs/preview.png)](https://cozy-isaac.github.io/life-font/)

## What you can type
- **Letters and digits**, up to seven. Capitals count as small letters, and spaces leave a gap.
- **`-`** for the smallest pattern that moves, and **`>`** for a glider.
- **`.`** for one step, up to 390.

The board is 45 by 21 squares, and nothing lives outside it. Yellow squares have just come to life, coral ones have survived a step, and small purple ones have just died. When a board is the same as two steps before, the word has settled and the counter stops.

A keystroke replays every step from the start, so it gets slower as you go: on a desktop computer, about 0.1 seconds at 100 steps.

## Use it
Set a text box in the font with `white-space: pre`. It needs no OpenType features turned on.

## Build it
```
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
make PY=$PWD/.venv/bin/python
make test PY=$PWD/.venv/bin/python    # 5,000 random texts against a separate Python version
make serve                              # the page, on port 8000
```

<!--more-->
## More fonts like this
- [ConnectFour.ttf](https://cozy-isaac.github.io/connect-four-font/): plays Connect Four
- [Garden.ttf](https://cozy-isaac.github.io/garden-font/): turns writing into a garden
- [Othello.ttf](https://cozy-isaac.github.io/othello-font/): plays Othello
- [Minesweeper.ttf](https://cozy-isaac.github.io/minesweeper-font/): turns words into minefields
- [Chess.ttf](https://cozy-isaac.github.io/chess-font/): plays chess, as well as you like
- [Broadside.ttf](https://cozy-isaac.github.io/broadside-font/): sinks battleships
<!--/more-->

## License and credits
The code is under the [MIT License](LICENSE). The fonts it builds on keep their own licenses. The letters come from DejaVu Sans Mono; see `third_party/dejavu/LICENSE.txt`. The page's text is set in Rubik, under the SIL Open Font License; see `docs/Rubik-OFL.txt`. John Conway invented the Game of Life.
