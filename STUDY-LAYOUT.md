# Study pages: data layout and how to score the results

For whoever processes the participants' files. Everything here can be read with plain Python (the `csv` and `json` modules), or with a spreadsheet after `tools/study/results-to-csv.py`; no special tools are needed.

## The design

| Page | Group | Order | Figures | Sentence set | Items |
|---|---|---|---|---|---|
| `/g1-map1/` | 1 | first | old-school (spectrograms) | A | Du5, Ta1, Ta2, Ta4, Ta5, Ta6, Ta7, Ta8 |
| `/g1-map2/` | 1 | last | new-wave (periograms, with hums) | B | Du5, Tb3, Tb4, Tb5, Tb6, Tb7, Tb8, Tb9 |
| `/g2-map1/` | 2 | first | new-wave | A | as g1-map1 |
| `/g2-map2/` | 2 | last | old-school | B | as g1-map2 |

Set A is test sentence A by 7 speakers, set B test sentence B by 7 speakers; every page also has the dummy sentence D (`Du5`). Both pages that use the same set have **the same figure order and the same square letters**; only the style of the figures differs.

## The board

Each page shows one picture, `static/<page>/<page>-board.png`, **2400 × 1670 pixels**: an empty band 110 px high across the top (it keeps the map's zoom controls clear of the figures), then a 3 × 3 grid of 800 × 520 cells. The middle cell is a grey box holding the instructions (top) and the 8 orange squares, A to H from left to right in one row along its bottom (`y` = 1100); the other 8 cells hold the figures, numbered **1 to 8 clockwise from the top left**. The numbers are for scoring only: they are not drawn on the board, so participants do not see them.

```
 1  2  3
 8  ·  4        · = start area: instructions, and the orange squares A–H
 7  6  5
```

**Coordinates.** Every `x`, `y` in the study's files is in board pixels: `x` from the left edge, `y` from the top edge, downwards. The page's calibration is exactly that (`L 0, R 2400, T 0, B 1670`), so a value in the results is a position on the board picture, no conversion needed.

**Which figure is which** is random but fixed. It comes from `SEED` in `tools/study/make-study-boards.py`; running the script again gives the same boards. The script also makes sure no square's letter matches its figure's number (A is never on figure 1, B never on 2, and so on).

**The start area and Finish.** The script also writes the middle cell into each setup file as `ui.startArea` (`[800, 630, 1600, 1150]`). When the participant presses **終了** (Finish) while any orange square is still inside it, the page shows only a warning with the number of squares left and a button back to the map. The participant code box and the download appear once all 8 squares have left the middle. The page does not check that each figure has exactly one square; scoring shows that (see below).

**The instructions on the board.** They are not part of the picture: the page shows the setup file's `instructions` as text in `ui.instructionsArea` (`[848, 670, 1552, 1020]`, inside the middle cell, above the squares) at `ui.instructionsFontSize` 15 board pixels, and they zoom with the map. `ui.fitHeight` sizes the map to the window so the page does not scroll. All three are written by the script; edit the text in the setup file, the place and size in the script.

## The files, per page (`static/<page>/`)

| File | What it is |
|---|---|
| `<page>.csv` | The items the page loads. One row per orange square (and per blue hum circle on new-wave pages). |
| `<page>-layout.csv` | **The scoring key**: where each figure is on the board. Not loaded by the page. |
| `<page>-board.png`, `.calib.txt` | The board picture and its size. Made by the script. |
| `figures/` | The uploaded figure pictures the board is made from. Not loaded by the page. |
| `Ta1.wav` … | The recordings; `…_hum.wav` the hums (new-wave pages). Names as uploaded. |
| `manifest.json`, `plew-setup-<page>.json` | What the page fetches, and its look and wording. |

### `<page>.csv` columns

| Column | Meaning |
|---|---|
| `ID` | `A`–`H` for the orange squares, `hum 1`–`hum 8` for the hum circles. This is what participants see when they hover (so a hum circle's hover text shows its figure number). |
| `kind` | `recording` (orange square, movable) or `hum` (blue circle, locked) |
| `x`, `y` | Position on the board. In the page's own CSV: the starting position. In a participant's results: where they left it. |
| `desc::stimulus` | The stimulus: `Ta1`, `Du5`, … |
| `desc::correct_figure` | The figure (1–8) that shows this stimulus: the right answer |
| `med::audio` | The sound file |
| `lock::locked` | `TRUE` for the hum circles |

### `<page>-layout.csv` columns

One row per figure, plus a row with `figure` = `0` for the start area (the middle cell).

| Column | Meaning |
|---|---|
| `page`, `group`, `map`, `style`, `sentence_set` | Which page this is |
| `figure` | 1–8 (0 = start area) |
| `stimulus` | The stimulus the figure shows |
| `figure_file` | The uploaded picture it was made from |
| `x0`, `y0`, `x1`, `y1` | **The figure's rectangle** on the board: left, top, right, bottom (right and bottom not included) |
| `cell_x0` … `cell_y1` | The figure's whole grid cell, margins included. Use it to count a square dropped just outside the picture's frame; the cells touch, so every point on the board below the top band falls in exactly one cell. |
| `hum_audio` | The hum file for that figure (new-wave pages) |

## The scoring key: `scoring-key.csv`

At the repository root, written by `tools/study/make-study-boards.py` from the same data as the boards. **One row per figure per page, plus one row per page for the start area: 36 rows.** Open it in Excel to check it against the boards by hand.

| Column | Meaning |
|---|---|
| `page`, `group`, `map`, `style`, `sentence_set` | Which page |
| `figure` | 1–8, clockwise from the top left (not shown to participants); 0 = the start area |
| `stimulus` | The recording the figure shows (`(start area)` for figure 0) |
| `correct_square` | The orange square (A–H) whose recording matches this figure: the right answer |
| `square_start_x`, `square_start_y` | Where that square starts, in the middle cell |
| `picture_x0`, `picture_y0`, `picture_x1`, `picture_y1` | **Window 1, the picture:** left, top, right, bottom of the figure picture itself |
| `cell_x0`, `cell_y0`, `cell_x1`, `cell_y1` | **Window 2, the cell:** the figure's whole 800 × 520 cell, margins included. The cells touch, so every point below the top band is in exactly one cell |
| `figure_file`, `hum_audio` | The picture it was made from, and the hum (new-wave pages) |

All values are board pixels (`x` from the left, `y` from the top, downwards), the same units as the `x` and `y` in a participant's results file. A window includes its left and top edges and excludes its right and bottom edges.

**Which window to use is the researchers' decision.** The picture window counts a square dropped in the 20-pixel margin between pictures as on no figure; the cell window gives it to the nearest picture's cell. The two give the same answer for every square dropped on a picture. The instructions ask participants to drop each square on the white circle at the top right of a figure (on the new pictures, still to come), which will lie inside both windows.

**To score a square by hand:** take its final `x`, `y` from the results file, find the row of that page whose window contains it, and compare the row's `correct_square` with the square's `ID`.

## What a participant sends

From each page, one file: `<code>-<page>-results.json`. Its `results` part is the page's CSV with the final positions (`headers`, then `rows`, one per item with the same column names as `<page>.csv`, all values as text), plus `calib`, the calibration. Its `log` part is every play, move, undo and download with its time. See the user guide, "What the file holds".

`python tools/study/results-to-csv.py <folder>` turns each file into `<code>-<page>-results.csv` (with one last row whose `ID` is `__PLEWMAP_CALIB__`, holding the calibration) and `<code>-<page>-log.json`, for a spreadsheet or the full Maplew editor. The scoring below reads the `.json` file directly.

## Scoring, in plain Python

A square counts as placed on the figure whose rectangle contains its final `x`, `y`. Tested on a real download:

```python
import csv, json

def score(results_json, layout_csv, area=''):         # area='' : the figure itself; area='cell_' : its whole cell
    figs = [f for f in csv.DictReader(open(layout_csv, encoding='utf-8')) if f['figure'] != '0']
    def figure_at(x, y):
        for f in figs:
            if float(f[area + 'x0']) <= x < float(f[area + 'x1']) and float(f[area + 'y0']) <= y < float(f[area + 'y1']):
                return int(f['figure'])
        return None                                    # still in the start area, in a margin, or in the top band
    out = []
    for r in json.load(open(results_json, encoding='utf-8'))['results']['rows']:
        if r['kind'] != 'recording':
            continue
        placed = figure_at(float(r['x']), float(r['y']))
        out.append({'square': r['ID'], 'stimulus': r['desc::stimulus'], 'placed_on': placed,
                    'correct_figure': int(r['desc::correct_figure']), 'correct': placed == int(r['desc::correct_figure'])})
    return out

for row in score('P07-g2-map1-results.json', 'static/g2-map1/g2-map1-layout.csv'):
    print(row)
```

The results carry `desc::stimulus` and `desc::correct_figure` itself, so the layout file is only needed to turn a position into a figure number. Two squares on one figure, or a figure left empty, show up as repeated or missing `placed_on` values.

## Rebuilding the boards

If a figure or the order has to change: replace the file in `static/<page>/figures/`, or change `SETS`, `PAGES` or `SEED` in the script, then from the repository root:

```bash
python3 tools/study/make-study-boards.py
```

It rewrites the board, its `.calib.txt`, `<page>.csv`, `<page>-layout.csv` and `manifest.json` for all four pages, and the `calib` and `title` in each setup file (nothing else in it). **Changing `SEED` or the sets changes the answer key**: never do it once participants have started. Then run the checks in `tools/code-userguide-review.md`.
