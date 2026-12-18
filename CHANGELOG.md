# Changelog

All notable changes to **plew-map** in this repo. Format loosely follows [Keep a Changelog](https://keepachangelog.com/).

## [Unreleased] — plewperint: scoring script copied out of the repository

### Fixed
- **`score-results.py` marked every square "unclear" when the script was copied out of the repository** (for example next to the participants' files). It looked for the picture and sound file names only relative to where the script sits, found none, and so the three answer sources never agreed: every page came out 0/8 with no explanation on screen. It now also looks by the scoring key and in the current folder, accepts `--repo path/to/plewperint`, and otherwise stops with a message saying what to do. The per-page lines now show wrong and unclear counts (`right 8/8 by cell (0 wrong, 0 unclear)`), so a page full of unclear squares cannot be mistaken for a page of wrong answers.

### Changed
- `score-results.py` no longer lists every `…-log.json` as skipped when it is given all files in a folder (`score-results.py *`): a log next to its `…-results.csv` is read with it. Any other skipped files are named in one line.

### Developer tooling
- `behaviour.js`: `STUDY-results-scripts` also runs a copy of the script outside the repository, as a researcher did, and checks that it stops, and that with `--repo` it gives the same answers (fails on the previous `score-results.py`, which printed 0/8).

## [Unreleased] — plewperint: scoring the participants' results

### Added
- `tools/study/score-results.py`: scores every participant's results (the downloaded `.json`, or the `.csv` + log pair from `results-to-csv.py`) against `scoring-key.csv`. For each square: the correct figure (checked in three sources: the results file, the scoring key and the file names), its windows, the final position, the figure it landed on by picture window and by cell window, and yes / no / unclear for each. Also plays, moves, recategorizations, times and checks per square, per participant and page, and per sound, and every event as a flat table. Repeat downloads: the latest is scored, the others are named. Described in `STUDY-LAYOUT.md`.

### Fixed
- `results-to-csv.py` skipped repeat downloads that the browser saves as `…-results (1).json` when given a folder (it looked only for names ending in `-results.json`). They are now converted, to `… (1)-results.csv` and `… (1)-log.json`.

### Developer tooling
- `behaviour.js`: `STUDY-results-scripts` downloads from g1-map1 twice, runs both scripts on the files and checks the scores (fails on the previous `results-to-csv.py`).

## [Unreleased] — plewperint: Finish back at the top right, new figures

### Fixed
- **Finish was at the top left on the study pages.** Since the instructions moved onto the map, the line above the map is hidden and **Finish / 終了** was the only thing left in the header, so it sat at the left, while the instructions say top right. The button bar now always keeps to the right (one CSS line in `plew-map.html`).

### Changed
- **New figures** from `blueprints-data/` in `static/<page>/figures/`, each with a circle in its upper right; the four boards were rebuilt with `make-study-boards.py`. The page CSVs, layout files and `scoring-key.csv` came out the same (same positions and answer key).

### Developer tooling
- `behaviour.js`: `PART-finish-top-right` checks Finish is at the right end of the header on a study page and on a page with the instruction line (fails on the previous version).

## [Unreleased] — plewperint: nothing saved, instructions on the map, scoring key

### Fixed
- **Earlier positions came back.** Reloading a map (seen on the live g2-map1) put the orange squares back where the participant had left them, because the page kept the work in the browser tab. Nothing is saved any more: every visit, reload or return starts with the squares at their start and an empty log. A copy left by an older version is deleted on load (`forgetSavedSessions()`). The browser's warning before a reload or leaving, while moves are not yet downloaded, is the guard against lost work (R6).

### Changed
- **Instructions on the map.** With `ui.instructionsArea` (and `ui.instructionsFontSize`) the instructions are shown as text in that box on the map instead of above it, and zoom with it. With `ui.fitHeight` the map fits the window's height, so the page does not scroll and scrolling never switches from the page to the map (R9).
- **Study boards:** the instructions sit in the grey middle box; the 8 squares are in one row along its bottom; the label 英語の音声 is gone (the instructions replace it).

### Added
- `scoring-key.csv`: every page's figures with the correct square, the picture window and the cell window, for the researchers to review by hand; written by `make-study-boards.py`. Described in `STUDY-LAYOUT.md`.

### Developer tooling
- `behaviour.js`: `PART-reload-starts-fresh`, `PART-study-reload-fresh` and `PART-instructions-on-map` (all fail on the previous version) and `STUDY-scoring-key`; `PART-reload-keeps-work` and `R6-reload-changed-data` removed with the saving they tested.

## [Unreleased] — plewperint: Finish check, required code, Japanese-only pages

### Added
- **Finish checks that every item was moved.** A setup file can give `ui.startArea`, the area where the movable items start. While any unlocked item is still inside it, **Finish** shows only a warning with the number left (`notMovedText`) and a button back to the map (`back`). The check runs only when Finish is pressed. The study pages' start area is the middle cell, written by `make-study-boards.py`.
- **The participant code is required.** The download button appears only after a code is typed and confirmed with **OK** (`codeOk`) or Enter; changing the code hides it until it is confirmed again.
- `ui` keys `noSound`, `playError` and `downloaded` for the notes beside items and the download confirmation (R12, partly).

### Changed
- **Study pages are Japanese only**, with the team's new OLD SCHOOL and NEW WAVE instructions and Finish texts. The English sentence and the Finish text follow the map (map 1 or map 2), so each page names the sentence it plays. "CSV" was dropped from the wording, because the page saves one JSON file. Most red review markers are gone; `STUDY-PAGES-TODO.md` lists what is left.
- **No padlock on locked items** (one CSS line; `lockGlyph()` still draws it, hidden).
- **No figure numbers on the boards**, and the middle cell is labelled 英語の音声 only. The numbers stay in the layout files for scoring.

### Developer tooling
- `behaviour.js`: `PART-code-required` and `PART-finish-not-moved` (both fail on the previous version); `PART-lock-column` checks no padlock is visible (fails on the previous version); `PART-finish-downloads` and `PART-finish-gate` confirm a code before downloading; `PART-study-pairs` checks the Japanese-only wording, the sentence per map and the start area.

### Documentation
- `README-plew-map.md`, `how-it-works.html`, `CODE-MAP.md`, `README.md`, `STUDY-LAYOUT.md`, R12 in `REVIEW-FINDINGS.md`. `STUDY-PAGES-TODO.md`: the next steps (scoring key, then new pictures and sounds from `static/blueprints/`).

## [Unreleased] — plewperint: one results file per page

### Changed
- **One download instead of two (R10, option A).** The **Finish** window has one button, **Download results**, which saves `<code>-<page>-results.json`: the final table (`headers`, `rows`, `calib`) and the session log in one JSON file. The **Download log** button is gone. The link to map 2, the completion keyword and the warning before leaving the page now wait for this one download. A setup file's `downloadLog` entry is ignored.
- **The setup files' wording is unchanged** and still speaks of a CSV, a log, "2 files", "4 files" and "both files"; it is listed for its owners in `STUDY-PAGES-TODO.md`.

### Added
- `tools/study/results-to-csv.py`: turns each `…-results.json` back into the results CSV (exactly what the page wrote before, calibration row included, so it opens in the full Maplew editor) and the log.

### Developer tooling
- `behaviour.js`: `PART-finish-downloads` checks the one button and the JSON file's parts; `PART-finish-gate` checks the gate opens after the one download. Both fail on the previous version.

### Documentation
- `README-plew-map.md` ("What the file holds", "Reading the results"), `STUDY-LAYOUT.md` (scoring reads the JSON), `CODE-MAP.md`, `how-it-works.html`, R7, R10 and R12 in `REVIEW-FINDINGS.md`.

## [Unreleased] — plewperint: completion keywords, no Undo button

### Changed
- **Completion keywords set.** After both downloads, g1-map2 shows **plewperint** and g2-map2 shows **blueprint**, in place of the red `[keyword]`.
- **No undo for participants.** The Undo button is hidden on every page by one CSS line in `plew-map.html` (it stays in the markup, which the label code still looks up), and the **Ctrl/Cmd+Z** and **Ctrl/Cmd+Shift+Z** shortcuts are commented out. To change a move, a participant drags the item again.

### Developer tooling
- `behaviour.js`: `PART-no-undo-button` checks the button is hidden and that Ctrl+Z and Ctrl+Shift+Z do nothing (fails on the previous version); `PART-drag-and-lock` calls `undo()` directly; `PART-study-pairs` checks the two keywords.

## [Unreleased] — plewperint: stale saved moves, hover hint

### Fixed
- **Old moves came back after the data changed.** On g1-map1, squares C and D appeared up among the top figures instead of in the middle: in a tab where the mock version had been tried, a reload put back the moves made on the mock board, because the real table has the same file name, row count and columns. The saved work now carries a fingerprint of the table, and is restored only onto the very same table (R6). Work saved before this fix is not restored.
- **The hover summary no longer says "Click to view · Shift+click edit · Alt+click compare B · Ctrl/Cmd+click mark".** None of that applies on the participant page. It now shows the item's ID and a 🎵 (R15).

### Developer tooling
- `behaviour.js`: `R6-reload-changed-data` and `R15-tooltip-hint`; both fail on the previous version.

### Documentation
- R16 (old-school dot colour wording) and R17 (hum loudness) closed by the team's decision and removed from `STUDY-PAGES-TODO.md`. `CODE-MAP.md`, `README-plew-map.md` and `how-it-works.html` describe the new restore rule and the hover summary.

## [Unreleased] — plewperint: real study data

### Changed
- **The four study pages now use the real recordings, hums and figures**, uploaded as `static/blueprints/` and moved into `static/g1-map1/` … `static/g2-map2/` (sounds under their uploaded names, figures in `figures/`). The mock copies were removed from those folders.
- **The design as intended:** map 1 of both groups uses sentence set A (Du5 and Ta1, Ta2, Ta4–Ta8), map 2 set B (Du5 and Tb3–Tb9); group 1 sees the old-school figures first, group 2 the new-wave ones. (The first version paired g1-map1 with g2-map2 instead.)
- **Boards built from the figures** by the new `tools/study/make-study-boards.py`: 2400 × 1670 px, the 8 figures numbered 1–8 clockwise from the top left around a middle cell with the orange squares, "Recordings / 英語の音声" in that cell, an empty band at the top so the zoom controls cover nothing. The order is random but fixed (`SEED`), the same for both pages of a set, and no square's letter matches its figure's number.
- **Item tables:** columns `ID` (A–H, `hum 1`–`hum 8`), `kind`, `x`, `y`, `desc::stimulus`, `desc::correct_figure`, `med::audio`, `lock::locked`. New `<page>-layout.csv` per page gives each figure's rectangle on the board, for scoring.
- **No title** above the board (it said "MOCK · …").

### Added
- `STUDY-LAYOUT.md`: the design, the coordinates, the files' columns and a tested Python example for scoring a participant's results.
- `.DS_Store` in `.gitignore`; the five committed `.DS_Store` files removed.

### Developer tooling
- `PART-study-pairs` rewritten for the real design: both pages of a set share items, order and sound files; styles alternate; the CSV, the layout file and the board agree; squares start in the middle cell; hum circles sit on their figure.

### Documentation
- `STUDY-PAGES-TODO.md` now lists what was left for later: the old-school dot colour wording (R16), hum loudness (R17), neutral file names and the published answer key (R18), and the wording still to review. `REVIEW-FINDINGS.md` gains R15–R18 and a note on R5. `README.md`, `CODE-MAP.md` (section 13) and `tools/README.md` updated.

## [Unreleased] — plewperint: four study pages

### Added
- **Four study pages**, `/g1-map1/`, `/g1-map2/`, `/g2-map1/` and `/g2-map2/`, each with its own folder under `static/`. Group 1 does g1-map1 then g1-map2; group 2 does g2-map1 then g2-map2. g1-map1 and g2-map2 hold the same data and picture, and so do g1-map2 and g2-map1. For now they are copies of the mock boards (old-school for g1-map1 and g2-map2, new-wave for the other two); `STUDY-PAGES-TODO.md` lists what to replace when the real files arrive.
- **Each page's CSV is named after the page** (`g1-map1.csv` …), so the downloaded files are too: `<code>-g1-map1-results.csv` and `<code>-g1-map1-log.json`.
- **English and Japanese instructions** above the map on the study pages, several lines long. The instruction line now keeps line breaks (`\n` in the setup file).
- **The page's wording comes from the setup file.** A new `ui` section sets the **Undo** and **Finish** labels, the Finish window's title and text, the code box's label and hint, and the two download buttons. On the study pages they are in English and Japanese: **Undo / 一つ前の作業に戻す**, **Finish / 終了**, **Your participant code / あなたの参加者ID**, **Download results (CSV) / 結果をダウンロードする (CSV)**, **Download log / logをダウンロードする**. Text written as `[[…]]` shows in red, to mark wording still to be reviewed.
- **What comes after Finish.** The setup can add a message below the download buttons that changes once both files are downloaded. On the map-1 pages it is then a link to the group's map 2; on the map-2 pages, the completion keyword (not set yet: the page shows a red **[keyword]**). A later move hides it again until both files are downloaded again. The state survives a reload.
- **Start page.** `/` now shows only the word "Plewperint": no tool, no dataset, no links.

### Fixed
- The mock boards' titles showed "MOCK �" instead of "MOCK ·": the setup files had been saved in a Windows encoding. Both files are fixed, and `tools/mock/make-mock-board.py` now writes UTF-8 (R14).

### Developer tooling
- `behaviour.js`: `SMOKE-page-*` loads every top-level page that names a dataset (study pages and mock boards); `PART-finish-gate` covers the `ui` wording and the download gate; `PART-study-pairs` checks that each pair holds the same data and that map 1 links to the right map 2.
- `code-health.js`: `examples-consistent` also checks the study and mock pages, and that the start page names no dataset.
- `links.js`: opens every study page, checks that each loads its dataset, and that the start page shows only "Plewperint" with no links.
- New layout `layouts/_default/study-map.html` for the study pages.

### Documentation
- `README.md`, `README-plew-map.md` (new section "The page's wording"), `how-it-works.html` and `CODE-MAP.md` (sections 4, 5.8, 13, 14 and 16) updated. `REVIEW-FINDINGS.md` gains R8–R14: renaming the tool file, a plan for an instructions window, options for one results file, the readable keyword, English-only messages, the participant code on map 2, and the title encoding fix.

## [Unreleased] — plewperint: participant page

The tool is now a page for study participants. The full editor stays in the original maplew repository.

### Changed
- **One pre-loaded dataset.** The start page loads the dataset named in `content/_index.md` (for now a 40-item test copy of the Bozen-Bolzano data in `static/dataset/`). Opened straight from disk, the page explains that it must be opened through its web link. If the dataset cannot be loaded, the page says so.
- **No sidebar.** The sidebar, its toggle, the **B** shortcut, the plot-size buttons and the legend's snapshot options are gone from view. Dropping a file on the page does nothing. The title and axis labels can no longer be edited, and the on-map legend is for reading only.
- **A click plays the item's sound** instead of opening the record window. Clicking the playing item stops it; clicking another switches to it. A yellow ring marks the playing item. Items without a sound show **No sound** beside them for two seconds; a sound that cannot be loaded shows **Sound could not be played**. Shift, Alt and Ctrl/Cmd clicks no longer do anything different.
- **Dragging is always on**, except for locked items. Adding points is gone.
- **Leaving the page** asks first only when there are moves not yet in both downloads.

### Added
- **Locked items.** A `lock::` column in the CSV (`TRUE`, `yes`, `1` or `x`) locks an item: it shows a padlock, plays when clicked, and cannot be dragged.
- **Instruction line** above the map. Its text comes from a new `instructions` field in the setup file, with a default when there is none.
- **Undo** and **Finish** buttons above the map. **Finish** asks for a participant code and offers **Download results (CSV)** (final positions plus the calibration row) and **Download log** (JSON: every play, move, undo, redo, reload and download, with times).
- **Work survives a reload.** Moves, the log and the participant code are kept in the browser tab.

- **Publishing.** `.github/workflows/hugo.yml` builds the site with Hugo 0.128.0 and deploys it to GitHub Pages on every push to `main` (fixes R1).

### Developer tooling
- `behaviour.js`: eleven `PART-*` checks for the participant page; `SMOKE-record-and-edit` now expects no record window on click.
- `links.js`: checks that the sidebar is hidden and that the start page loads its dataset, instead of looking for sidebar links.
- `code-health.js`: `examples-consistent` also checks the start page's manifest and setup.

### Documentation
- `README.md`, `README-plew-map.md` and `how-it-works.html` rewritten for the participant page; `CODE-MAP.md` updated, with a new section 16; `REVIEW-FINDINGS.md` gains R1–R7 (missing deploy workflow, touch dragging, examples and editor code to remove, unclickable points under the map controls, saved-work matching, emailing results).

## Earlier: `fs-maplew` branch (from maplew)

Work-in-progress on `plew-map.html`; not yet committed or merged to `main`.

### Changed
- **On-map legend can start minimized.** **Export setup** now saves whether the on-map legend is minimized, and **Import setup** (or an example page's setup file) restores it. Setup files saved before this change leave the legend as it is. The ISAPh PwPD IPUs and ISAPh PwPD Scatter examples now open with the legend shown but minimized, so it does not cover points; press **+** on it to open it.

### Fixed
- **Slow redraws with continuous colour or size.** One redraw of 20,000 rows went from about 21 s to about 0.25 s. Nothing looks different; the column's range is now worked out once per redraw instead of once per point.
- **Very large tables.** Tables above roughly 100,000 rows failed to load; 200,000 rows now load and draw.
- **Edge values after a new table or a change of X / Y.** Edge values that are still the automatic guess are guessed again when you load another table or pick a different X or Y column, so points no longer vanish. Edge values you typed or loaded are kept, except on a blank frame, where a new table starts from a fresh guess.
- **Example pages load faster.** Files are fetched six at a time instead of one after another.

### Developer tooling
- `CODE-MAP.md` (site: `/code-map/`, linked from the editor sidebar): a reference to the code.
- `tools/code-userguide-review.md`: the review procedure to run after every change, with `tools/checks/code-health.js`, `behaviour.js` and `links.js`.
- `CLAUDE.md`, `AGENTS.md`: point AI coding tools at that procedure.

### Documentation
- New **How it works** page (`how-it-works.html`, served at `/how-it-works/` and linked from the editor sidebar, the user guide and the example gallery): a six-step walkthrough for people bringing their own data, and a map of the internals for maintainers.
- `REVIEW-FINDINGS.md`: measured slow spots, reproducible bugs and streamlining ideas from a full read of the code. No change to `plew-map.html`.
- `README.md`: diagrams, a "Which document do I need?" table, corrected clone URL.
- `README-plew-map.md`: sections for filters and legend controls, multiple backgrounds, and transcripts; corrected the shape list and the Snapshot PNG description; known limits listed.

### Added

#### Sidebar & plot viewing usability
- **Snapshot PNG** export now has independent **Title / X-axis label / Y-axis label / Legend** checkboxes (Export section), all on by default. Label inclusion no longer depends on the attached/fixed label mode — labels are drawn into the exported canvas margins either way. The on-map legend (a separate HTML overlay, not part of the SVG points layer) is now rasterized via `html2canvas` and composited onto the exported PNG in its own buffer-zone margin to the right of the plot — the one side with no axis label — so it never overlaps plotted data, with a graceful fallback (legend skipped, status warning shown) if `html2canvas` fails to load. The **Legend** checkbox alone decides inclusion — the panel is captured fully expanded even when minimized on the map — and the per-category color-swatch `<input type=color>` (native OS chrome that `html2canvas` can't rasterize correctly) is excluded from the capture, since the adjacent color swatch already shows the same color as plain, capturable markup.
- **Plot display size** presets (1x / 1.5x / 2x / Fit) in the map's zoom bar — resizes the plot box on screen independently of the background image's native resolution and of the existing pan/zoom, useful on large monitors where a low-resolution basemap used to render small. "Fit" tracks window resizes.
- Sidebar sections are now collapsible (click a header to toggle, chevron indicates state); the open/closed state persists across reloads. Data input, Export, Edit positions, Edits, Column roles, and Calibration default open; Location columns, Background map, Encodings, Display, and Legend default collapsed.
- Encodings' **Filter categories** and **Explore speaker** blocks are now boxed as distinct sub-panels instead of a plain divider.

#### PLeW editor features on the map
- Undo / redo and a change log for moves, edits, adds, and deletes.
- Compare two records (Alt+click for slot B). Ctrl/Cmd+click marks points.
- Column roles: retag and hide fields; prefixes follow on CSV export.
- Visualization setup JSON (encodings, filters, calibration, roles).
- Record-window Dark / Light PNG snapshots.
- **B** hides the sidebar. JSON/JSONL upload. **Load media files…** as a second step (mixed drops unchanged).

#### Drag-to-reposition points
- New **Edit positions** sidebar section (visible after valid calibration).
- **Drag points to move them** checkbox — drag any plotted point on the map; location columns update live.
- Live coordinate readout in the edit status panel while dragging.
- **Save to CSV** persists repositioned coordinates.
- Inverse calibration transforms: `pixelToData()` and `invProjY()` for edges, three-point affine, and pixels modes (respects Web Mercator when enabled).
- Visual feedback: grab/grabbing cursors, dimmed non-dragged points, ring markers move with dragged points.

#### Click-to-add and annotate points
- **Click map to add a new point** checkbox — click empty map area to place a new record at that location.
- Crosshair cursor when add mode is on.
- Opens an **Edit record** / **New point** form immediately after placement.
- Auto-generated default name (`Point 1`, `Point 2`, …).
- **Delete** button in the editor for existing points.
- Cancel on a new point removes it from the dataset.

#### Record editor modal
- Click a point (without drag mode) → editable form for all non-reserved columns.
- **Shift+click** a point → read-only view modal (with **Edit** button).
- In drag mode, **Shift+click** without moving opens the editor.
- Location columns shown read-only (set by map click or drag).
- Long-text / description columns use textareas.
- Closing the modal on an unsaved new point discards it.

#### Editable plot title & axis labels
- Click the title or an axis label directly on the plot to edit it in place (plain-text `contenteditable`; Enter commits, Esc reverts).
- **Title & axis labels pan/zoom with the map** toggle in Display, on by default: labels sit on the map itself and move/scale with it as you zoom and pan (can go out of view). Off pins them around the plot frame instead, always visible at a constant size.
- Persisted through **Export setup** / **Import setup** JSON (`S.labels`).
- **Snapshot PNG** draws fixed-mode labels into expanded canvas margins; map-attached labels aren't captured in the export yet (screenshot the current view instead).

#### Categorical field picker
- Columns with known categories (e.g. `dim::type`: food, building, street) show a **pick or type new** control in the editor.
- Uses an HTML `<datalist>` — choose an existing value or type a new one.
- Applies to categorical encoding columns (color, size, shape) and any non-numeric column that already has category values in the data.
- New categories update the **legend** automatically on save (new color swatch, shape entry, etc.).
- `legendCategories()` helper keeps legend, color assignment, and shape assignment in sync.

### Changed
- Calibration success messages now mention **Edit positions** for fine-tuning.
- Point click behavior: default opens editor; Shift+click opens read-only modal.
- Categorical color/shape/size encoding uses `legendCategories()` instead of raw `uniq` lists, so custom legend colors and newly typed categories stay consistent.
- View modal includes an **Edit** button.

### Test data & examples (local, untracked)
- `neighborhood.png` — Mapbox-style screenshot of Cologne Niehl (Industriestraße area).
- `neighborhood.csv` — starter rows with approximate lon/lat for buildings, bakery, street.
- `neighborhood-calibrated.csv` — exported dataset with embedded `__PLEWMAP_CALIB__` row after manual calibration/drag adjustments.
- `iris.csv` — simple non-geographic test data.
- `demo-atlas-map.png` — atlas map image for Iran demo workflow.

---

## [0.1.0] — 2026-08-13

Initial public repo on `main` (`github.com/fsame/plew-map`).

### Added
- Single-file **plew-map** app: CSV + background image plotting with calibration and encodings.
- Location columns (Step 1), calibration modes — image edges, three-point affine, pixels (Step 2), color/size/shape encodings (Step 3).
- Embedded calibration via `__PLEWMAP_CALIB__` CSV row; **Save to CSV** and **Snapshot PNG** export.
- Record modal with media (audio, video, image, YouTube).
- Demo loaders: atlas map and TOEIC scatter.
- Documentation: `README-plew-map.md`, design and test-data guides.
- `.gitignore` (excludes nested `PLeW-NLG/` repo).

### Known limitations (documented in README at this version)
- No in-app point editing, undo, or change log.
- Background image not embedded in CSV export.
- Exactly three calibration reference points (no least-squares fit).

---

## Development notes

| Branch | Purpose |
|--------|---------|
| `main` | Initial prototype (v0.1.0) |
| `fs-maplew` | Image + annotation workflow improvements (this changelog's Unreleased section) |

When merging `fs-maplew`, move the Unreleased items into a dated release section and update `README-plew-map.md` limitations accordingly.
