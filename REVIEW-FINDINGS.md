# Maplew review: speedups, streamlining and bugs

A read-through of the whole repository (all 4,458 lines of `plew-map.html`, the Hugo layouts, the example manifests and every doc), with the suspected slow spots measured in headless Chromium. The review itself changed nothing in `plew-map.html`. Fixes made since are marked **Fixed** below and keep their original description as the record of what was wrong; everything else is still a proposal to pick from.

**Status, November 2026:** P1, B1 and B3 are fixed. P2 is partly fixed (files are fetched six at a time; fetching media on demand is still open). Each fix is guarded by checks of the same name in `tools/checks/behaviour.js`.

**December 2026, this repository (plewperint):** the tool became a participant page (pre-loaded dataset, click to play, locked items, no sidebar, Finish downloads). That work added the findings R1–R7 under [Participant page](#participant-page-plewperint) (and the study pages added R8–R14 under [Study pages](#study-pages-g1-map1--g2-map2)), and it changes how some older findings matter: B2 no longer affects participants (the legend is read-only and the filter chips are hidden), and B4 now matters for the study page (see its note).

For a picture of how the pieces fit together, see the [How it works](how-it-works.html) page (also on the site at `/how-it-works/`) or the diagrams in [README.md](README.md#how-it-works).

## Summary

| # | Finding | Kind | Effect today | Effort |
|---|---------|------|--------------|--------|
| [P1](#p1-continuous-colour-or-size-makes-every-redraw-quadratic) | Continuous colour or size rescans the whole table once per point | Speed | **Fixed.** Was 5,000 rows: 5 s per redraw; 20,000 rows: 73 s | Small |
| [B1](#b1-a-second-dataset-inherits-the-first-ones-edge-values) | Loading a second dataset, or changing the X or Y column, keeps the old calibration edges | Bug | **Fixed.** New data plotted with 0 points visible | Small |
| [P2](#p2-example-pages-download-every-file-one-at-a-time-before-showing-anything) | Example pages fetch every media file, one at a time, before the plot appears | Speed | **Partly fixed** (parallel fetch). ISAPh: 108 requests, 16.7 MB before first paint | Medium |
| [B2](#b2-apostrophes-in-a-category-or-column-name-break-filters) | An apostrophe in a category value breaks its filter chip and legend click | Bug | `Valle d'Aosta` cannot be filtered | Small |
| [B3](#b3-tables-above-roughly-100000-rows-fail-to-load) | Tables above roughly 100,000 rows throw on load | Bug | **Fixed.** Was 200,000 rows: `RangeError`, nothing loads | Small |
| [P3](#p3-every-change-rebuilds-everything) | Every change rebuilds every point, both legends and both filter panels | Speed | Linear cost per click, wheel step and slider tick | Medium |
| [B4](#b4-the-colour-ramp-does-not-survive-export-setup--import-setup) | Colour ramp is lost on Export setup → Import setup | Bug | Imported view falls back to the dropdown's current ramp | Small |
| [B5](#b5-a-line-break-inside-a-cell-corrupts-the-next-save--reload) | A line break typed into a long-text field corrupts the next save and reload | Bug | One record becomes two broken rows | Medium |
| [P4](#p4-media-and-basemaps-are-copied-in-memory-on-load) | Media and basemap files are copied in memory when loaded | Speed | Roughly double the memory per media file | Small |
| [P5](#p5-the-only-external-script-blocks-the-first-paint) | `html2canvas` is loaded as a blocking script in `<head>` | Speed | Slow or offline network delays the whole page | Small |
| [P6](#p6-loading-triggers-many-redundant-redraws) | Loading an example runs the full redraw 13 times | Speed | Invisible at 1,000 rows, multiplies P1 and P3 | Medium |
| [P7](#p7-transcript-playback-touches-every-segment-on-every-frame) | Transcript playback re-checks every segment on every animation frame | Speed | 1,268 class toggles per frame on the DoReCo sample | Small |
| [S1–S8](#streamlining) | Duplicated or dataset-specific code, three calibration carriers, no-op handlers | Streamlining | Harder to maintain and to explain | Varies |
| [D1–D9](#documentation-mismatches) | Docs that disagree with the code | Docs | Fixed in this PR where the code settles it, listed where it needs your call | Done or flagged |
| [R1](#r1-no-deploy-workflow) | The GitHub Pages deploy workflow was not in this repository | Setup | Nothing was published | Fixed |
| [R2](#r2-no-touch-dragging) | Points cannot be dragged on a touch screen | Planned | Tablet and phone participants can listen but not move | Medium |
| [R3](#r3-copied-examples-still-in-the-repository) | The seven copied example pages and their files are still in the repository | Clean-up | About 150 files, unlinked | Small |
| [R4](#r4-unreachable-editor-code) | The record window, transcript viewer, sidebar and demos are unreachable but still in `plew-map.html` | Clean-up | A larger file to read and maintain | Large |
| [R5](#r5-points-under-the-zoom-bar-or-legend-cannot-be-clicked) | Points under the zoom controls or the on-map legend cannot be clicked | Bug | A participant must zoom, pan or move the legend first | Small |
| [R6](#r6-saved-work-is-matched-by-file-name-and-row-count) | Saved work in a tab could bring back old positions | Bug | **Fixed: nothing is saved any more.** A participant reloading a map saw their earlier squares | Small |
| [R7](#r7-results-are-sent-by-hand) | Results reach the researcher only by the participant sending their files | Planned | Depends on participants; email delivery is planned | Medium |
| [R8](#r8-the-tool-file-is-still-called-plew-maphtml) | The tool file could be renamed `plewperint.html` | Possible | Name only; 55 mentions in 15 files | Small |
| [R9](#r9-long-instructions-push-the-map-down) | The study pages' long instructions pushed the map below the fold | Planned | **Fixed:** the instructions are on the map, and the map fits the window | Small |
| [R10](#r10-two-files-per-page-four-per-participant) | Two files per page, four per participant | Planned | **Fixed** (one JSON file per page; the wording was brought in line in December 2026) | Small to medium |
| [R11](#r11-the-completion-keyword-can-be-read-from-the-pages-files) | The completion keyword can be read from the page's files | Note | A light check, not proof | — |
| [R12](#r12-some-messages-are-english-only) | A few short messages are English only | Partly fixed | Only the loading messages remain | Small |
| [R13](#r13-the-participant-code-is-typed-on-each-page) | The participant code is typed again on map 2 | Note | One more step for the participant | Small |
| [R14](#r14-mock-boards-titles-showed-a-broken-character) | The mock boards' titles showed "MOCK �" | Bug | **Fixed** | Small |
| [R15](#r15-the-hover-hint-lists-editor-clicks) | The hover summary still said "Click to view · Shift+click edit …" | Bug | **Fixed** | Small |
| [R16](#r16-old-school-instructions-say-blue-the-figures-are-black) | Old-school instructions say "blue lines and dots" | Content | **Closed:** the team keeps the wording | — |
| [R17](#r17-hums-are-louder-than-the-recordings) | Hums are 5–9 dB louder than the recordings | Content | **Closed:** the team finds it fine | — |
| [R18](#r18-sound-file-names-and-the-published-csv-give-the-answer-away) | Sound file names and the published CSV give the answer away | Note | Renaming deferred | Small |

Suggested order for what remains: B2 (apostrophes), then on-demand media (the rest of P2), then B4 and B5.

## How the numbers were taken

Headless Chromium against `plew-map.html` served from the repo root, on the session's container. Timings are single runs and will differ on other machines; the ratios between rows are what matter. Synthetic tables have three numeric columns and one 8-value category column, plotted on the built-in blank frame.

Time for one `renderAll()` call:

| Rows | No encodings | Categorical colour + shape | Continuous colour + size |
|-----:|-------------:|---------------------------:|-------------------------:|
| 1,000 | 17 ms | 31 ms | 197 ms |
| 5,000 | 68 ms | 73 ms | 5,114 ms |
| 20,000 | 347 ms | 341 ms | 72,828 ms |

Files an example page fetches before the plot appears (sizes from disk):

| Example | Files in manifest | Size | `renderAll()` calls during load |
|---------|------------------:|-----:|--------------------------------:|
| ISAPh PwPD (either page) | 108 | 16.7 MB | 13 |
| DoReCo Africa | 9 | 12.2 MB | 6 |
| ALLSSTAR | 7 | 4.0 MB | not measured |
| AlpiLinK | 16 | 2.8 MB | 6 |
| Ecological World Englishes | 2 | 0.6 MB | not measured |
| Bozen-Bolzano | 1 | 0.1 MB | 13 |

Network time was not measured: the test server was local, so latency was near zero. On a real connection the request count and megabytes above are what a visitor waits for.

## Speed

### P1. Continuous colour or size makes every redraw quadratic

> **Fixed.** `colRange()` and `legendCategories()` now remember their answer per column for the duration of the point loop in `renderAll()` (the `renderMemo` variable), and nowhere else, so no edit path can see a stale value. Measured on the same synthetic table: 5,000 rows 1,639 ms → 51 ms; 20,000 rows 21,185 ms → 240 ms (same machine, same day; the figures in the table below are from the original review run). Drawing output is byte-identical on both demos and all seven example pages. The other per-row work listed in the last paragraph of this section (DOM reads inside the loop) was left alone. Checks: `P1-*`.

`colorFor(row)` and `sizeFor(row)` are called once per point. In continuous mode each call runs `colRange(col)`, which converts and scans the entire column to find its min and max. So a redraw of *n* rows does *n* full scans per channel.

```js
function colorFor(row){
  ...
  if (S.enc.color.type==='continuous'){
    const [mn,mx] = colRange(col);          // scans all rows, for every row
```

The categorical path has the same shape on a smaller scale: `colorFor`, `shapeFor` and `defaultSizeForCategory` each call `legendCategories(col)`, which builds a `Set` and sorts it, once per row.

**Fix.** Compute the range and the category list once at the top of `renderAll()` (or cache them on `S.cols[h]` inside `classifyColumns()`, which already walks every column) and pass them in. The table above suggests continuous mode would then cost about the same as the other two columns.

Related per-row work inside the same loop that can move out of it: `sizeFor` reads three DOM inputs per row; `dragModeOn()` and `jitterOn()` read a checkbox per row; `rowPassesSpeakerFilter` re-finds the speaker column per row; `shapeFor(row)` is called twice per point when drag mode is on.

### P2. Example pages download every file one at a time before showing anything

> **Partly fixed.** Fix 1 below is done: `loadRemoteExample()` fetches `EXAMPLE_FETCH_CONCURRENCY` (6) files at a time and hands `handleFiles()` the same list in the same order. A failed file still fails the whole load with the same message. Fix 2 (media on demand) is **open** and is where most of the remaining wait is. Checks: `P2-*`.

`loadRemoteExample()` walks the manifest with `await fetch()` inside a `for` loop, so files arrive strictly one after another, and `handleFiles()` runs only after the last one. The ISAPh example fetches 107 WAV and PNG files a visitor may never open before the 356 points appear.

Two fixes, independent of each other:

1. **Fetch in parallel.** Replace the loop with `Promise.all` over a small pool (4–6 at a time). No behaviour change.
2. **Fetch media on demand.** Fetch only the table, basemap images and `.calib.txt` sidecars up front. For everything else, record `S.media[name] = base + name` so `resolveMediaUrl()` hands the browser a plain URL, and the audio, image or transcript loads when its record is opened. The plot then appears after the CSV and basemap alone. `loadAlignBundle()` already knows how to fetch an ELAN or TextGrid file by URL.

Fix 2 changes what the manifest means (a list of files that exist, rather than files to preload), so it deserves its own PR and a line in the README.

### P3. Every change rebuilds everything

`renderAll()` is the single redraw path. It clears the SVG and recreates every point with three or four event listeners each, then rebuilds the sidebar legend, the on-map legend, the filter chips and the speaker panel. It runs for every change, including ones that touch one element:

| Action | What actually changed | What gets rebuilt |
|--------|-----------------------|-------------------|
| Click a point | One point gains the `compare-a` outline | Everything |
| Ctrl/Cmd+click to mark | One point gains a dashed outline | Everything |
| Mouse-wheel zoom (default fixed-size markers) | Marker radius | Everything, once per frame |
| Drag the opacity or point-size slider | One attribute on each point | Everything, once per input event |
| Window resize | Layout | Everything, once per resize event |

At 1,000 rows this is 14–24 ms per action and unnoticeable. It grows linearly, and it multiplies P1.

**Options, smallest first.**
- Update classes in place for click, mark and compare instead of calling `renderAll()`.
- Debounce the resize handler the way zoom already is (`scheduleZoomRerender`).
- Attach tooltip and click handlers once on the `<svg>` (event delegation, looking up the row from a `data-i` attribute) instead of per point.
- Split `renderAll()` into `renderPoints()` and `renderPanels()` so a zoom step does not rebuild legends and filters.
- For fixed-size markers on zoom, set the radius through a CSS variable or `vector-effect` rather than recreating elements.

Also inside the panels: `buildLegendHtml()` calls `legendCategories(cc)` again for every category it loops over, and `syncFilters()` does the same inside `includes()`. Both are harmless at 10 categories and quadratic at 500. `renderFilters()` runs twice per encoding change (once from `syncEncControls()`, once from `renderAll()`).

### P4. Media and basemaps are copied in memory on load

- `fileToMediaUrl()` reads the whole file into an `ArrayBuffer` and wraps it in a new `Blob` just to attach a MIME type. `f.slice(0, f.size, mime)` gives the same typed blob without copying. Files from example pages always take the copying path, because `new File([blob], name)` is created without a type.
- Every basemap in a drop is converted to a base64 `data:` URL up front, including the ones not shown. AlpiLinK's five basemaps hold 1.8 million characters; DoReCo's one holds 2.0 million. The comment in the code explains why (`blob:` URLs are blocked in some sandboxed iframes). A middle path is to convert a basemap only when it is first selected.
- `downloadCSV()` builds a `data:` URL with `encodeURIComponent`, which roughly triples the text and can exceed browser URL limits for large tables. The setup JSON and change-log downloads already use a `Blob` URL; the CSV can do the same.
- `triggerDownload(URL.createObjectURL(blob), …)` never revokes the URL. Small, but it accumulates across exports.

### P5. The only external script blocks the first paint

`<script src="…/html2canvas.min.js">` sits in `<head>` without `defer`, so the browser waits for the CDN before rendering anything. It is used only for the legend in Snapshot PNG and for the record-window snapshots. Add `defer`, or inject the script the first time one of those buttons is pressed. The code already handles the library being absent.

This is also the one thing that stops the file from working fully offline; worth a line in the user guide either way (added in this PR).

### P6. Loading triggers many redundant redraws

Several handlers both call `renderAll()` themselves and call another handler that does too. `onLocChange()` always renders twice (once through `applyCalibration()`, once directly). `ingestCSV()` reaches `renderAll()` through `populateLocSelectors()` and again through `applyEmbeddedCalib()`. `applyVisualizationConfig()` chains `onLocChange` → `applyEmbeddedCalib` → `onEncChange` → `applyDisplaySnapshot` → `renderAll`, each of which redraws.

Measured: 13 full redraws while loading an example that has a setup file, 6 without one.

**Fix.** A one-line guard covers all of it: make `renderAll()` schedule itself with `requestAnimationFrame` (the pattern `scheduleZoomRerender()` already uses) so any number of calls in one tick produce one redraw. The few places that read the DOM straight after rendering (Snapshot PNG clones the overlay) would call a synchronous `renderNow()`.

### P7. Transcript playback touches every segment on every frame

In `bindAlignViewer()`, the `onTime` callback loops over every `.align-seg` element toggling a class, then `syncEafPlayButtons()` loops over every play button. It runs on both `timeupdate` and a `requestAnimationFrame` loop while audio plays. The DoReCo Beja sample has 1,268 segments.

**Fix.** Segments are sorted by start time. Keep the index of the current one and only look at its neighbours, or binary-search on seek.

`eafChunksHTML()` filters the full segment list once per chunk (and recomputes `of('tx')` inside the loop). It measured 2.7 ms on the 868-segment sample, so it is not a problem at this size; noting it for hour-long recordings.

## Bugs found along the way

Each of these was reproduced in the browser.

### B1. A second dataset inherits the first one's edge values

> **Fixed**, with a narrower rule than the one first proposed below. While fixing it, one case turned out to be relied on: loading an updated table onto the same map should keep the map's calibration. The rule now is:
>
> - Edges that are still the automatic prefill are guessed again when the X or Y column changes or a new table loads.
> - Edges that were typed, or came from a CSV row, sidecar or setup file, are kept when a column changes. They are kept across a new table only when a background image the user supplied is showing; on a blank frame or a demo canvas they are cleared and guessed again.
> - A prefill is no longer stored on a basemap when you switch away from it, so it stays a prefill when you come back.
>
> Saving a record, toggling Mercator and re-applying a basemap do not re-guess, so a plot does not rescale under the user. One visible change: on a blank frame, re-dropping a table after typing axis ranges now re-guesses them (a CSV saved with **Save to CSV** carries its ranges and is unaffected). Still open and unrelated to edges: the calibration *mode* is not reset by a new table, so a table loaded while in three-point mode needs its three points placed again. Checks: `B1-*`.

`ingestCSV()` resets `S.calib.valid`, `affine`, `pts` and `placing`, but not `S.calib.edges` or the four edge inputs. `prefillEdges()` then sees `E.L !== null` and declines to overwrite ("don't clobber user input").

Reproduce: load a CSV with x, y in 1–4 and press **No background**; then load a CSV with x, y in 1000–4000. The edges stay at `[0.88, 3.12] × [1.88, 4.12]`, zero points are drawn, and the status still says *"Prefilled from the data range (approximate)"*.

The same guard bites within one dataset: once the first calibration has run, `E.L` is never null again, so choosing a different X or Y column in Step 1 also keeps the old edges. Reproduced: switching X from a 1–3 column to a 1000–3000 column drops the plot from 2 points to 0.

**Fix.** Let `prefillEdges()` overwrite whenever `S.calib.prefilled` is still true (the user has not typed a value), and in `ingestCSV()` reset `S.calib.edges` to nulls and `S.calib.prefilled` to true before `populateLocSelectors()`. **Reset to defaults** is the current workaround (noted in the user guide in this PR).

### B2. Apostrophes in a category or column name break filters

Several inline handlers build a JavaScript string from data:

```js
onchange="setFilter('${escAttr(col)}','${escAttr(v)}',this.checked)"
```

`escAttr` turns `'` into `&#39;`, but the HTML parser turns it back into `'` before the handler is compiled, so `Valle d'Aosta` yields `setFilter('dim::region','Valle d'Aosta',…)` and a syntax error. The checkbox ticks but nothing is filtered.

Affected: filter chips, legend click-to-filter, All/None buttons, column-role eye and dropdown, speaker chips, "Show all on map", transcript Download.

The legend's colour, size and shape inputs already use the safe pattern (`data-v="…"` plus `this.dataset.v`). Applying it everywhere fixes the bug and also closes the door on a CSV cell injecting script into a hosted example page.

### B3. Tables above roughly 100,000 rows fail to load

> **Fixed** by the same change as P1: `colRange()` uses a plain loop. A 200,000-row table loads in about half a second and draws in about two. Check: `B3-200k-rows` (run with `--big`).

`colRange()` uses `Math.min(...nums)`. Spreading a very large array overflows the call stack. A 200,000-row table throws `RangeError: Maximum call stack size exceeded` during `ingestCSV()` and nothing appears.

**Fix.** A plain loop for min and max. This is the same function as P1, so one change addresses both.

### B4. The colour ramp does not survive Export setup → Import setup

`applyVisualizationConfig()` copies `cfg.enc` into `S.enc` and then calls `onEncChange()`, which immediately overwrites `S.enc.color.ramp` with whatever the ramp dropdown currently shows. The dropdown is never set from the config. Exported `"greens"`, imported, result `"viridis"`.

The two custom-ramp colour pickers (`rampA`, `rampB`) are not in the export at all.

**Fix.** Set `rampSel.value` from `cfg.enc.color.ramp` before `onEncChange()`, and add the two custom colours to `buildVisualizationConfig()`.

None of the four setup files shipped in `static/examples/` uses a non-default ramp, so no current example is affected.

**Matters more now (plewperint).** The study page applies its setup file automatically. A study setup with a continuous colour column and a non-default ramp would show participants the default (viridis) instead. The test dataset uses categorical colour, so it is not affected.

### B5. A line break inside a cell corrupts the next save and reload

`parseCSV()` splits the text on newlines before it looks at quotes. `generateCSV()` correctly quotes cells that contain newlines. The record editor uses a `<textarea>` for long-text columns, so pressing Enter in a note, saving to CSV and reloading splits that record in two.

Reproduced: 2 rows in, 3 rows out, the middle one named `line two`.

**Fix.** Make the splitter quote-aware across lines (walk the text once, tracking the in-quotes state), or replace line breaks with spaces in `saveRecordEditor()` as a stopgap.

### Smaller observations (not reproduced as failures)

- The two demo loaders set their calibration inside `setTimeout(…, 60)` while the background image loads asynchronously. It works because either order ends in a valid state, but it depends on timing rather than sequence.
- `rowByIndex(i)` uses `S.data.find()`. After `reindexData()` the index always equals the array position, so `S.data[i]` is equivalent.
- Snapshot PNG clones the overlay as currently drawn. With the default fixed-size markers, radii are divided by the zoom level, so a snapshot taken while zoomed in to 400% has markers a quarter of the size of one taken at 100%, although both show the whole image. Read from the code, not measured.
- Decimal commas (`3,14`), common in spreadsheets saved with Italian or German regional settings, are read as text, so such a column cannot be chosen as a coordinate or continuous encoding. Now noted in the user guide.

## Streamlining

**S1. Two copies of the drag-a-panel code.** The zoom bar and the on-map legend each have their own `apply…Pos`, `clamp…Pos`, `reset…Pos` and `init…Drag` (about 70 lines each, identical apart from names). One `makeDraggable(panelEl, gripEl, stateKey)` replaces both.

**S2. Three places a calibration can live.** The reserved `__PLEWMAP_CALIB__` CSV row, a `<image>.calib.txt` sidecar, and the `calib` block of a setup JSON. They are applied in that order, so each later one wins; switching basemap afterwards re-applies that basemap's sidecar. Each has a reason to exist (self-calibrating CSV, several basemaps for one table, a curated view), but the precedence is not written anywhere a user would find it. It is now in the How it works page. If you want fewer, the sidecar is the only one the app cannot write itself.

**S3. Dataset-specific names in general code.**
- `handleFiles()` prefers a basemap named `alps-default`.
- `speakerColumn()` and `stimulusKeyCol()` switch on the whole "Explore speaker" panel when a column is called `speaker`, `speaker_id`, `image`, `task` or `stimulus`.
- `alignSourcesForRow()` looks for transcripts next to the literal column `med::audio`.

These work for the shipped examples and are invisible to anyone else. Options: document the trigger names (done in the user guide in this PR), or make them choices in Column roles and the manifest (`"defaultBasemap": "…"`).

**S4. Leftovers.** `onSnapshotOptsChange()` is an empty function called by four checkboxes. `shapePathD()` has the triangle path twice (once named, once as the fallback). `isAlignPause()` tests the same string three ways. `handleFiles()` has an empty `else if` branch. The inner `finish` wrapper in `handleFiles()` is called once and could be the function body.

**S5. Six elements for three labels.** Title and both axis labels each exist twice (fixed and map-attached) and are kept in sync by `renderLabels()`. One set moved between two containers would halve the markup and the sync code.

**S6. Setup export covers some view state and not other.** Saved: location columns, Mercator, calibration, encodings, filters, speaker filter, display toggles, column roles and visibility, active basemap, labels. Not saved: colour ramp choice in practice (B4), custom ramp colours, plot size preset (1x/1.5x/2x/Fit), zoom and pan, legend position, snapshot legend layout and theme, the four "Snapshot PNG includes" checkboxes. Either extend the export or list what it holds in the UI hint.

**S7. Section visibility and sidebar state are spread across `renderAll()`.** The first ten lines of `renderAll()` decide which sidebar sections show. Moving that to its own `updateSidebarVisibility()` makes the gating rules (table loaded → image set → calibration valid) readable in one place. The rules themselves are now drawn on the How it works page.

**S8. Docs sprawl.** Four user-facing documents overlap (`README.md`, `README-plew-map.md`, `TESTDATA-README.md`, `plew-map-integration-guide.md`). You asked to keep the structure, so this PR adds a "Which document do I need?" table to the README instead of merging them. `plew-map-integration-guide.md` describes a one-time setup on the PLeW site with a layout approach this repo no longer uses; consider moving it to that repo or marking it historical.

## Documentation mismatches

Fixed in this PR because the code settles the question:

| # | Where | Was | Now |
|---|-------|-----|-----|
| D1 | `README.md` quick start | `git clone https://github.com/fsame/plew-map.git` | Clones `len-sprague/maplew` |
| D2 | `README-plew-map.md` Encodings table | Four shapes, "repeats above 4 values" | Eight shapes (`SHAPES` in the source), repeats above 8 |
| D3 | `README-plew-map.md` Display options and Exporting | Snapshot PNG "only bakes in fixed-mode labels" | Labels are drawn in either mode, per the four checkboxes (`downloadSnapshot()`) |
| D4 | `README-plew-map.md` Exporting | Snapshot is rendered without `html2canvas` | Points are native; the legend uses `html2canvas` and is skipped with a warning when it cannot load |
| D5 | `layouts/examples/list.html` | "Tiny slices of three corpora" | Seven example pages exist; wording no longer counts them |
| D6 | `TESTDATA-README.md` | Lists five files as present | Notes that only `demo-atlas-calibrated.csv` is in the repo and how to regenerate the rest |

Left for you to decide, because the right answer is not in the code:

| # | Where | Issue |
|---|-------|-------|
| D7 | `README.md`, `DATA-SOURCES.md` | Dataset zip links point at `github.com/fsame/plew-map/releases/tag/datasets-1.0`. Left as is, since the files may only exist there. If they have moved, these four links need updating. |
| D8 | `README-plew-map.md`, `TESTDATA-README.md`, sidebar hints | References to `MERCATOR-PROJECTIONS.md`, a "design doc §4" and `make-basemap.py`. None of the three is in this repository. The user guide now says so next to the first reference; the sidebar hints live in `plew-map.html` and were not touched. |
| D9 | `CHANGELOG.md` | The top section is still titled "Unreleased — `fs-maplew` branch … not yet committed or merged to `main`", and one line under *Changed* says a plain click opens the editor and Shift+click the viewer, which is the reverse of the current code and user guide. History was left alone apart from one new entry describing this PR. |

## Participant page (plewperint)

Found while turning the tool into a participant page, December 2026. The checks named `PART-*` in `tools/checks/behaviour.js` cover the new behaviour.

### R1. No deploy workflow

`README.md` (as copied from maplew) and `CODE-MAP.md` described `.github/workflows/hugo.yml`, which builds the site with Hugo 0.128.0 and deploys it to GitHub Pages. The file is not in this repository; the copy did not include `.github/`. Until it is added, and Pages is set to "GitHub Actions" in the repository settings, nothing is published. **Fixed, December 2026:** `.github/workflows/hugo.yml` added (Hugo 0.128.0 extended, official Pages actions, runs on push to `main` and by hand). Pages is set to "GitHub Actions".

### R2. No touch dragging

`startPointDrag()` and the map pan in `initMapNavigation` listen for mouse events only. On a touch screen a tap does reach `onPointClick()` (the browser sends a click), so the sound plays (check `PART-touch-tap`), but a drag scrolls the page instead of moving the point.

**Plan.** Move both to Pointer Events (`pointerdown`, `pointermove`, `pointerup`, with `setPointerCapture`), set `touch-action:none` on `#overlay` so the browser does not scroll, and keep the "press without movement is a click" rule with a few pixels of tolerance, since fingers wobble. Consider a larger invisible hit circle around small points. Pinch-to-zoom would be a separate step. **Planned, not built.**

### R3. Copied examples still in the repository

`content/examples/` (seven pages), `static/examples/` (about 150 files, mostly audio), `layouts/examples/list.html`, `layouts/_default/example-map.html` and the `/plew-map/` page (`content/plew-map.md`, `layouts/_default/plew-map.html`) came from maplew. Nothing links to them any more. `TESTDATA-README.md`, `plew-map-integration-guide.md` and `DATA-SOURCES.md` describe the editor or those corpora.

**Still to delete later**, but not before the study pages have their real data (the study pages use `layouts/_default/study-map.html`, not `example-map.html`; the mock boards `/mock-old-school/` and `/mock-new-wave/` still use `example-map.html`). In one change: the example folders and pages, the two layouts, `/plew-map/`, and the three documents (or move them to maplew). Keep `static/examples/bozen-bolzano/` only if the test dataset should still be regenerable from it. The `SMOKE-example-*` and `LEGMIN-example-*` checks loop over `content/examples/` and will drop away by themselves; `examples-consistent` in `code-health.js` will then check only the start page. **Open.**

### R4. Unreachable editor code

The record window, editor and comparison, the ELAN and TextGrid viewer, the sidebar (column roles, calibration controls, encodings, filters, speaker panel, exports, change log), the demos and the snapshot export are still in `plew-map.html`, hidden or no longer called from the page. The sidebar has to stay in some form, because the redraw reads its inputs (item 14 of "Things that bite" in `CODE-MAP.md`).

**Proposal.** Remove in steps, each with the before/after diff of `behaviour.js`: first the transcript viewer and record window (the largest part; `getRowMedia()` and `resolveMediaUrl()` must stay), then the demos (and their two checks), then replace the hidden sidebar inputs with values read straight from the setup file. Many existing checks drive the sidebar inputs and would need rewriting at that last step. **Open.**

### R5. Points under the zoom bar or legend cannot be clicked

The zoom controls sit over the top-right corner of the map and the on-map legend over the bottom-left; both are above the points. With the default 6% padding a point at the edge of the data range can sit under either. The participant has to zoom or pan, minimise the legend, or drag the legend or the zoom bar (both have a ⋮⋮ handle) aside. Found by the first version of `PART-no-sound-note`, whose test point sat under the zoom bar. **Undo** and **Finish** were moved into the header above the map for the same reason.

**Possible fix.** Give the study's setup file enough padding (edge values) that no point sits in those corners, or start the legend minimised (the setup file can say so). **Open** in the tool. **Avoided on the study pages (December 2026):** their boards start with an empty band 110 px high, so the zoom controls sit over blank space (the first real board put figure 3's hum circle under them); the on-map legend is off. See `TOP` in `tools/study/make-study-boards.py`.

### R6. Saved work is matched by file name and row count

`restoreSession()` puts moves back by row position if the save in `sessionStorage` has the same file name, row count and X and Y columns. If the researcher replaced the CSV with a different one of the same name and length while a participant's tab stayed open, a reload in that tab would put the old moves onto the new rows. A new tab is not affected. **Note;** a hash of the original rows in the save would close it.

**Fixed, December 2026.** It happened for real: g1-map1 kept its file name (`g1-map1.csv`), its 8 rows and its `x`/`y` columns when the mock data were replaced by the real data, so in a tab used for testing the mock version, a reload put squares C and D at their old mock-board positions (946, 209 and 1051, 209), up among the top figures of the new, larger board. The save now carries `dataFingerprint()`, a hash of the table as loaded (`S.dataFingerprint`), and `restoreSession()` restores only onto a table with the same fingerprint. Saves written before the fix have no fingerprint and are not restored. Check: `R6-reload-changed-data` (rows 1 and 2 swapped under the same name: nothing restored; unchanged table: restored).

**Superseded, December 2026: nothing is saved any more.** Even with the fingerprint, a reload of the same map put the participant's squares back where they had left them (seen on the live g2-map1), and the team does not want a participant ever to see earlier positions. `saveSession()`, `restoreSession()` and the fingerprint were removed; `forgetSavedSessions()` deletes any copy an older version left in the tab. The browser's warning before a reload or leaving, with moves not yet downloaded, is the only guard against lost work. Checks: `PART-reload-starts-fresh`, `PART-study-reload-fresh` (both fail on the previous version).

### R7. Results are sent by hand

The participant downloads the results file (final table and log in one JSON file, see R10) and sends it. Planned: send it to an email address (or another collection point) from the **Finish** window. That needs a server or a form service, and decisions about consent and storage, so it was left out of this change. `buildResultsFile()` already produces the payload. **Planned.**

## Study pages (g1-map1 … g2-map2)

Found or planned while adding the four study pages, December 2026. The checks `PART-finish-gate`, `PART-study-pairs` and `SMOKE-page-*` in `tools/checks/behaviour.js` cover the new behaviour. What has to change when the real recordings and pictures arrive is listed separately, in `STUDY-PAGES-TODO.md`.

### R8. The tool file is still called `plew-map.html`

The file has been adapted substantially for this study (participant page, locked items, the session log, the Finish window and its wording). Renaming it `plewperint.html` would make that clear. **Possible, not necessary.** It is named in 55 places in 15 files: the four layouts (`readFile "plew-map.html"`), `TOOL` in `tools/checks/code-health.js` and `behaviour.js` (and the `/__tool.html` mapping), `CLAUDE.md`, `AGENTS.md`, the review procedure, `CODE-MAP.md`, `README.md`, `how-it-works.html`, `content/code-map.md`, this file and the changelog. Do it in a change of its own, with `git mv` so history follows the file, then `grep -rn "plew-map\.html"` until only history entries remain; the verification stamp is unaffected (it is a hash of the content). The site address `/plew-map/` and the setup files' `plew-setup-` prefix are separate names and can stay. **Open.**

### R9. Long instructions push the map down

The study pages' instructions are 11 to 13 lines (English, a blank line, Japanese). At 1440 × 900 they take about 300 px above the map, and the bottom row of figures is below the fold, so the participant has to scroll. Kept as a line above the map for now, to see how it works in practice.

**Plan if a window is preferred**, with the smallest change to the interface code:

1. Setup: a new `ui` key `instructionsMode`, `"line"` (default, today's behaviour) or `"window"`, plus `instructionsButton` (label, for example "Instructions / 説明") and `instructionsShort` (the one line kept above the map). Pages without them stay exactly as now.
2. Markup: one more `div.modal-overlay#instructionsOverlay` after `#finishOverlay`, reusing the modal styles, with `p.finish-text#instructionsBody` and a close button; one more button in `#participantBar`, hidden unless the mode is `"window"`.
3. Script, under PARTICIPANT SESSION: `openInstructions()` and `closeInstructions()` (each with a `logSession('instructions')`), written into the page by `applyUiText()` with `renderUiText()`. Open it automatically after `restoreSession()` returns false (a fresh start, not a reload). Add `closeInstructions()` to the `Esc` branch of the `keydown` listener.
4. `renderAll()` writes `instructionsShort` instead of `S.instructions` into `#instructionLine` when the mode is `"window"`.

Possible conflicts: none with the map, legend or zoom bar (the overlay sits above them like the Finish window, outside the SVG, so the `SMOKE` hashes do not change). `PART-page-chrome` reads the instruction line and needs no change for `"line"` pages. Two overlays must never be open together: `openFinishPanel()` should call `closeInstructions()`. About 40 lines plus two checks. **Planned, not built.**

**Fixed, December 2026, another way.** The instructions are shown on the map itself, in the grey middle cell above the orange squares (`ui.instructionsArea`, `ui.instructionsFontSize`), and zoom with the map; the squares are in one row along the bottom of that cell. With `ui.fitHeight` the whole map fits the window's height, so the page never scrolls, which also ends the awkward switch from scrolling the page to zooming the map. The text is small at the normal view; participants zoom in to read it. The window plan above was not used. Check: `PART-instructions-on-map`.

### R10. Two files per page, four per participant

Each page gives a results CSV and a JSON log, so a participant sends four files. Ways to make it one file per page, or one per participant, for reading with Python or similar:

| Option | One file holds | Reading it in Python | Cost and risks |
|---|---|---|---|
| **A. One JSON file** (recommended) | `{ "results": { "headers": [...], "rows": [{...}, ...], "calib": {...} }, "log": { ... the current log ... } }` | `d = json.load(f)`; `pandas.DataFrame(d["results"]["rows"])` and `pandas.DataFrame(d["log"]["events"])` | Small: `buildSessionLog()` gains a `results` key built from `S.data`; one download button instead of two. Not opened by double-click in Excel. |
| B. CSV with the log appended | The results table, then marker rows (`__PLEWMAP_EVENT__,time,type,…`) the way the calibration row is stored now | `pandas.read_csv`, then split rows on the first column | Opens in Excel, but mixes two tables with different columns; easy to mis-parse. |
| C. A ZIP of both files | Today's two files, unchanged | `zipfile.ZipFile(f).read("…-results.csv")` | Needs a small hand-written ZIP writer (no new library is allowed in the tool, about 50 lines); some participants may not know what to do with a ZIP, or may unpack it and send the parts. |
| D. One file per participant | Map 1's and map 2's results and logs, in one file (A's format, two entries) | As A, one level deeper | Map 2 reads map 1's work from the tab's saved copy (`sessionStorage`), which works only if the link is followed in the same tab. Map 1 must still offer its own download as a fall-back, so this sits on top of A. |

Whichever is chosen, the "2 files" and "4 files" sentences on all four pages (marked in red on map 2) must change with it.

**Fixed, December 2026, with option A.** **Finish** now has one button, **Download results**, which saves `<code>-<page>-results.json`: `{ "version": 2, "results": { headers, rows, calib }, "log": { … } }` (`downloadResultsFile()`, `buildResultsFile()`, `buildResultsTable()`; the log is unchanged). The link to map 2 and the keyword wait for that one download. `tools/study/results-to-csv.py` turns each file back into the results CSV (byte for byte what the page wrote before, calibration row included, so it opens in the full Maplew editor) and the log. Check: `PART-finish-downloads`, `PART-finish-gate`. **Still open:** the four setup files' wording was left for its owners and still says "Download results (CSV)", "Download log", "2 files", "4 files" and "both files"; their `downloadLog` key is now ignored. See `STUDY-PAGES-TODO.md`.

### R11. The completion keyword can be read from the page's files

The keyword is in each map-2 setup file and in the page once it is loaded (hidden until the results file is downloaded). Anyone who opens the browser's developer tools or the setup file's address can read it. A page with no server cannot hide it. It works as a light check that a participant reached the end; for proof, compare the participant's uploaded log (its `download` events and times) with the keyword. A keyword per group, or changed per batch, limits sharing. The keywords are now one per group: **plewperint** (g1-map2) and **blueprint** (g2-map2). **Note.**

### R12. Some messages are English only

The setup file's `ui` covers the buttons and the Finish window's text, but not: **No sound**, **Sound could not be played**, the download confirmation in the Finish window ("Results downloaded."), the loading banner, "Could not load the dataset…", and the browser's own question when leaving the page (that one cannot be changed by any page). Adding them would mean more `ui` keys read where those messages are made (`showItemNote()` callers, `downloadResultsFile()`, `showDatasetLoading()`). **Partly fixed, December 2026:** `noSound`, `playError` and `downloaded` are now `ui` keys, and the study pages give them in Japanese. Still English: the loading banner and "Could not load the dataset…" (shown before the setup file's wording is read); the browser's leaving question cannot be changed. **Open** for the loading messages.

### R13. The participant code is typed on each page

The code is kept per page, so a participant types it again on map 2. Since nothing is saved in the browser any more (R6), map 2 cannot fill it in from map 1. **Note.**

### R14. Mock boards' titles showed a broken character

`tools/mock/make-mock-board.py` wrote the setup files without naming an encoding, so on Windows the `·` in "MOCK · …" was saved as a single Windows-1252 byte, which is not valid UTF-8; the page showed "MOCK � …". **Fixed, December 2026:** the byte replaced in both mock setup files, the script now writes UTF-8, and `SMOKE-page-*` fails on a title containing the replacement character.

### R15. The hover hint lists editor clicks

`showTooltip()` ends every hover summary with "Click to view · Shift+click edit · Alt+click compare B · Ctrl/Cmd+click mark", left from the editor. On the participant page a click plays the sound and the modifier clicks do nothing, so the hint is wrong, and it is English only. Found while checking that the hover summary does not show the answer columns (it does not: `excludeFromTooltip()` hides every `desc::` column; it shows `ID` and `kind`). **Fixed, December 2026:** the click instructions are gone; the hint line keeps only the media icon and the "N records here" note for stacked rows, and is left out when empty. Check: `R15-tooltip-hint`.

### R16. Old-school instructions say blue; the figures are black

The uploaded old-school figures (`*_old.png`) draw the pitch track as black dots with a white outline and word boundaries as black dashed lines; the old-school instructions say "The blue lines and dots…" / 「青い線や点は…」. **Closed, December 2026:** the team confirmed the figures are meant as blue-dot figures and keeps the wording as it is. (A colour sample of the uploaded `*_old.png` files, taken in this review, found the dots near-black with a white outline; if they are re-exported, the wording already fits.)

### R17. Hums are louder than the recordings

Every `*_hum.wav` is normalised to a peak of −0.1 dBFS; while sounding they average −12 to −18 dBFS against about −22 dBFS for the recordings. Participants switching between a square and a circle hear a jump of 5–9 dB. **Closed, December 2026:** the team finds the loudness fine; no change.

### R18. Sound file names and the published CSV give the answer away

The sounds keep their uploaded names: a square plays `Ta1.wav` and the circle on its figure plays `Ta1_hum.wav`, which anyone watching the browser's network panel can match. The page's CSV (`desc::correct_figure`) and `<page>-layout.csv` are published with the site, and the repository is public. Nothing of this shows on the page itself. **Deferred:** a suggested renaming (squares by letter, hums by figure number) and moving the key out of `static/` are in `STUDY-PAGES-TODO.md`. Related: R11 (the keyword).

