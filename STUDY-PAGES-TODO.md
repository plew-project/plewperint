# Study pages: what to update when the real files arrive

The four study pages run on **copies of the mock boards** for now. This file lists every place that has to change when the real recordings, hums and pictures are uploaded, and every piece of wording still waiting for review. Tick items off as they are done, and delete this file (or mark it complete) once nothing is left.

| Page (address) | Folder | Group, order | Data now (mock copy of) | Must match |
|---|---|---|---|---|
| `/g1-map1/` | `static/g1-map1/` | group 1, first | old-school (`static/mock/old-school/`) | g2-map2 |
| `/g1-map2/` | `static/g1-map2/` | group 1, last | new-wave (`static/mock/new-wave/`) | g2-map1 |
| `/g2-map1/` | `static/g2-map1/` | group 2, first | new-wave | g1-map2 |
| `/g2-map2/` | `static/g2-map2/` | group 2, last | old-school | g1-map1 |

"Must match": the two pages share exactly the same data and pictures, under their own file names. The check `PART-study-pairs` in `tools/checks/behaviour.js` fails if the CSV, the board picture or any sound differs between them, so update both folders of a pair together.

## 1. Files to replace, in each folder

| File | Now | Replace with |
|---|---|---|
| `<page>-board.png` | Mock board, 1500 × 960 px, with "Recordings / 英語の音声" painted into the middle cell | The real board picture. It must carry the "Recordings" / 「英語の音声」 label itself: the page cannot write on the picture. Keep the file name, or change it in the manifest and the `.calib.txt` name too. |
| `<page>-board.png.calib.txt` | Edges L 0, R 1500, T 0, B 960 (the mock's pixel size) | The real picture's size in pixels: `R` = width, `B` = height. Also the `size:` comment line. |
| `rec-A.wav` … `rec-H.wav` | Synthetic voices (8 per page) | The 8 real English recordings. File names can change; the CSV's `med::audio` column and the manifest must use the same names. |
| `hum-1.wav` … `hum-8.wav` (g1-map2, g2-map1 only) | Synthetic hums | The 8 real hums, one per figure. |

## 2. The CSV (`<page>.csv`)

Columns now: `ID, kind, x, y, desc::speaker, desc::sentence, desc::correct_picture, med::audio, lock::locked`.

- [ ] `x`, `y`: in the real picture's pixels (0,0 = top left). The orange squares' starting places (now a 4 × 2 grid in the middle cell) and, on the new-wave pages, each blue hum circle at the top right of its figure.
- [ ] `ID`: the recording labels (now `A`–`H`) and hum labels (`hum 1`–`hum 8`).
- [ ] `desc::speaker`, `desc::sentence`, `desc::correct_picture`: the real answer key. **`correct_picture` must match the figure numbers drawn on the real picture.** These columns are not shown to participants but are in the downloaded results.
- [ ] `med::audio`: the real sound file names.
- [ ] `lock::locked`: `TRUE` for the hum circles (they must not move), blank for the recordings.
- [ ] Same rows, same values in both pages of a pair (g1-map1 = g2-map2, g1-map2 = g2-map1).

## 3. The manifest (`manifest.json`)

- [ ] List exactly the files in the folder that the page needs: the CSV, the board picture, its `.calib.txt`, and every sound file. A missing or misspelled name stops the page from loading ("Could not load the dataset").

## 4. The setup file (`plew-setup-<page>.json`)

- [ ] `calib`: `R` and `B` to the real picture's width and height (same as the `.calib.txt`).
- [ ] `labels.title`: now `MOCK · g1-map1 (old-school data)` and so on, shown at the top of the picture. Set it to `""` (no title) or the real title.
- [ ] `display.baseSize`: the size of the squares and circles (now 16). Check it looks right on the real picture.
- [ ] `instructions`: the English and Japanese instructions as given. If the real boards change (number of figures, colours), update the text.

## 5. Wording still to review

Text between `[[` and `]]` in the setup files shows **in red** on the page, marking it for review. When a piece is approved, remove the brackets (the text then shows normally). Everything below was written for this change and has not been checked yet; the rest of the text is yours, copied as given, except that "Please attached" was corrected to "Please attach".

All four pages:
- [ ] `participantPlaceholder`: "Crowdworks ID" (the grey hint inside the empty code box).
- [ ] Button labels are shown on two lines, English above Japanese: "Undo / 一つ前の作業に戻す", "Finish / 終了", and the two download buttons.

Map 1 pages (g1-map1, g2-map1), Finish window:
- [ ] "This is the end of part 1 of 2." / 「これで2つのうち1つ目の作業が終了しました。」
- [ ] "Download these 2 files FIRST, before you go on to part 2. Keep them: you will attach them on Crowdworks at the end, together with the 2 files from part 2." and its Japanese.
- [ ] Shown below the buttons until both files are downloaded: "The link to part 2 appears here after you have downloaded both files." and its Japanese.
- [ ] Shown after both downloads: "Thank you. Now go on to part 2:" and its Japanese, then the link **Part 2 / 2つ目の作業へ →** (`nextLabel`).
- [ ] `nextUrl`: `../g1-map2/` and `../g2-map2/`. These are the real addresses of the map-2 pages and work on the published site. The link text is not in red; the sentence above it is. Decide whether to keep the link.

Map 2 pages (g1-map2, g2-map2), Finish window:
- [ ] "That is 4 files in total: 2 from part 1 and 2 from this part." / 「1つ目の作業の2つと、この作業の2つ、合計4つのファイルです。」 Highlighted on purpose: **if the results are ever combined into one file per page (finding R10 in `REVIEW-FINDINGS.md`), this sentence and the "2 files" sentences on all four pages must change.**
- [ ] Shown until both files are downloaded: "Your completion keyword appears here after you have downloaded both files." and its Japanese.
- [ ] Shown after both downloads: "Your completion keyword:" / 「完了キーワード：」 then the keyword.
- [ ] **`keyword`: empty for now, so the page shows a red `[keyword]`.** Set it in `static/g1-map2/plew-setup-g1-map2.json` and `static/g2-map2/plew-setup-g2-map2.json` (the same word in both, or one per group). Anyone who opens the page's files can read it (finding R11).

## 6. After any change here

```bash
node tools/checks/code-health.js        # every manifest lists files that exist
node tools/checks/behaviour.js --only SMOKE-page
node tools/checks/behaviour.js --only PART-study-pairs
```

Then open each page with `hugo server` (`http://localhost:1313/g1-map1/` …), listen to a few items, drag one, press **Finish**, download both files, and follow the link from map 1 to map 2. Follow the review procedure in `tools/code-userguide-review.md` before opening the pull request.

## How the mock copies were made

Copied from `static/mock/old-school/` and `static/mock/new-wave/` (themselves made by `tools/mock/make-mock-board.py`), with the CSV, board picture and `.calib.txt` renamed after the page, so that the downloaded files are named after the page (`<code>-g1-map1-results.csv`) and each page keeps its own saved work in the browser tab. The middle cell's "Recordings" label in the four board pictures was repainted as "Recordings" over "英語の音声". The mock folders themselves are unchanged apart from the title-character fix.
