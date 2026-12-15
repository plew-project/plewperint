# plew-map — User guide

In this repository **plew-map** is a **participant page**. Everyone who opens the study link sees the same pre-loaded dataset: items placed on a background, such as sounds on a vowel chart or recordings on a map. Participants click an item to hear it and drag items to where they think they belong. When they are done they press **Finish** and download two files for the researcher.

This guide has two parts. [What participants see and do](#what-participants-see-and-do) describes the page from the participant's side. [Preparing a study](#preparing-a-study) is for the researcher who sets it up. For the overall picture, see the **How it works** page: `how-it-works.html` in this folder, or `/how-it-works/` on the site.

This repository has no editor. The look of the plot (axes, calibration, colours, shapes, legend, labels) is prepared in the full Maplew editor, which lives in the original maplew repository, and saved there as a setup file.

---

## What participants see and do

### The page

- **An instruction line** above the map. The researcher can change its text (see [The instruction line](#the-instruction-line)). The default is: "Click an item to hear it. Drag items to where you think they belong. Press Finish when you're done."
- **The map**, with the items, a title and axis labels, and a legend at the bottom left. The legend is for reading only. Press **−** on it to make it smaller, and drag its handle (⋮⋮) to move it.
- **Zoom controls** at the top right of the map: **+**, **−** and **⌂** (back to the whole map). The mouse wheel also zooms, and dragging the background pans. Zooming and panning never move an item.
- **Undo** and **Finish** at the top right of the page.

There is no sidebar, no file drop and no record window.

### Listening

| Do this | What happens |
|---|---|
| **Click** an item | Its sound plays, and a yellow ring marks it. |
| **Click** the same item again | The sound stops. |
| **Click** another item | That item's sound plays instead. Only one sound plays at a time. |

An item with no sound shows **No sound** beside it for two seconds. If a sound file cannot be loaded (a broken link, for example), the note says **Sound could not be played**. Locked items play like any other.

Hovering over an item shows a short summary of it.

### Moving items

| Do this | What happens |
|---|---|
| **Drag** an item | It moves. Its new position is written into the data. |
| Press **Undo**, or **Ctrl+Z** (**Cmd+Z** on a Mac) | The last move is taken back. |
| **Ctrl+Shift+Z** (**Cmd+Shift+Z**) | The move is made again. |

Items with a **padlock** are locked. They cannot be dragged; only the researcher can unlock them, by changing the CSV.

The work is kept in the browser tab as it happens. If the page is reloaded, the moves are still there. Closing the tab ends the session, so participants should download their files first. If they try to close or leave the page with moves that are not yet in both downloads, the browser asks first.

Dragging needs a mouse or a trackpad. On a touch screen a tap plays the sound, but items cannot be dragged yet.

### Finishing

Press **Finish**. A small window opens:

1. Type your participant code into **Your participant code**.
2. Press **Download results (CSV)**.
3. Press **Download log**.
4. Send both files to the researcher.

Both files are named after the code: with the code `P07` and the test dataset they are `P07-study-results.csv` and `P07-study-log.json`. Characters other than letters, digits, `-` and `_` become `_` in the file names. The window can be closed (**×** or **Esc**) and the work continued; download both files again at the end.

### What the two files hold

**Results CSV.** The full table with each item's final position, every other column unchanged (prefixes such as `lock::` included), and one extra row at the end, starting `__PLEWMAP_CALIB__`, that holds the calibration. The full Maplew editor reads that row, so the results file loads straight back into it with everything in the right place.

**Log (JSON).** The participant code, when the session started, when the file was saved, the names of the X and Y columns, and a list of events in the order they happened. Each event has a `time` and a `type`; events about an item also have `row` (its row number in the CSV, counting from 1 below the header) and `item` (its name, taken from a `name`, `title` or `ID` column).

| `type` | When | Extra fields |
|---|---|---|
| `play` | A sound started | |
| `no-sound` | An item without a sound was clicked | |
| `play-error` | A sound could not be played | `error`, when the browser gave a reason |
| `move` | An item was dragged | `from` and `to`, each with `x` and `y` |
| `undo`, `redo` | A move was taken back or made again | `label` |
| `reload` | The page was reloaded and the earlier work restored | |
| `download` | A file was downloaded | `file`: `results` or `log` |

---

## Preparing a study

### 1. The CSV

One row per item. Column headers use prefixes that say what each column is for:

| Prefix | Meaning | Example |
|---|---|---|
| `loc::` | A position coordinate. Two of these give X and Y. | `loc::F2`, `loc::lon` |
| `dim::` | Something to colour, size or shape by | `dim::vowel`, `dim::language` |
| `med::` | A media file name or link. The first audio column is the sound an item plays. | `med::audio` |
| `desc::` | Longer text, kept in the files and not shown to participants | `desc::word` |
| `res::` | Bookkeeping, hidden everywhere and kept in the results | `res::batch` |
| `lock::` | Whether an item is locked | `lock::locked` |

Prefixes are optional; without one, the tool guesses from the column name (`lat`/`lon`/`x`/`y` for position, `audio_url` and similar for media). Prefixed columns always win over guesses. `LOCK::` in capitals works too.

**Coordinates** must be numbers written with a decimal point (`0.29`), not a decimal comma.

**Sounds.** Each row names one sound file: either a full `https://` link, or a file name for a file kept next to the CSV (see step 3). A row with an empty sound cell is allowed: clicking it shows **No sound**.

**Locked items.** In the `lock::` column, `TRUE`, `yes`, `1` or `x` locks the item (capitals do not matter). A blank cell, `FALSE`, `no` or `0` leaves it movable. The lock column is never used for colour, size or shape, and is not shown in the hover summary.

Avoid line breaks inside a cell: they split the row in two when the file is loaded.

### 2. The setup file

Load the CSV (and a background image, if you use one) into the full Maplew editor from the original maplew repository. Choose X and Y, calibrate, set colours, sizes, shapes, labels and point size, and press **Export setup**. That saves a small JSON file holding the look of the plot. In this repository, use only the setup file; do not edit settings by hand, except for the instruction line below.

#### The instruction line

Open the setup file in a text editor and add one line after the opening `{`:

```json
"instructions": "Click an item to hear it. Drag items to where you think they belong. Press Finish when you're done.",
```

Without it, the page shows the default text quoted at the top of this guide.

### 3. The files in the repository

Put the study files in one folder under `static/`. The test dataset is in `static/dataset/`:

| File | What it is |
|---|---|
| `study.csv` | The items |
| `plew-setup-study.json` | The setup file, with an instruction line |
| `manifest.json` | The list of files the page fetches |

The manifest lists the CSV, and any background image or sound files you keep in the folder:

```json
{ "files": ["study.csv", "background.png", "item01.wav", "item02.wav"] }
```

Sounds given as full `https://` links in the CSV are not listed; they are played straight from that address. Without a background image the page draws a plain frame.

### 4. Point the start page at them

The start page is `content/_index.md`. Its two lines name the manifest and the setup file, relative to `static/`:

```toml
manifest = "dataset/manifest.json"
setup = "dataset/plew-setup-study.json"
```

Change them to use another folder. To change the items later, edit the CSV, commit it, and the site serves the new version after its next build.

### Trying it before participants do

The page fetches its dataset, and browsers do not allow that for a page opened straight from disk. On your own computer, run `hugo server` in this folder and open http://localhost:1313/. Opened from disk, the page shows "No dataset loaded" and says why.

Saved work lives in the browser tab. To start again from the original positions, open the page in a new tab.

---

## Keyboard

| Key | Action |
|---|---|
| **Ctrl/Cmd+Z** | Undo the last move |
| **Ctrl/Cmd+Shift+Z** | Make it again |
| **Esc** | Close the Finish window |

---

## Current limitations

- Items cannot be dragged on a touch screen yet; a tap plays the sound.
- Items under the zoom controls (top right of the map) or under the legend cannot be clicked until the map is zoomed or panned, or the legend is minimised or moved.
- Saved work is kept only in the browser tab. Closing the tab loses anything not downloaded.
- The results and log are downloaded by the participant; nothing is sent anywhere automatically.
- A category value or column name containing an apostrophe (`Valle d'Aosta`) plots normally, but is best avoided.
- A line break inside a cell splits the row in two when the CSV is loaded.

Details are in `REVIEW-FINDINGS.md`.
