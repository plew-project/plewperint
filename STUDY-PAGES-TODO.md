# Study pages: what is left to do

The four study pages now run on the real recordings, hums and figures (uploaded as `static/blueprints/`, moved into `static/g1-map1/` … `static/g2-map2/`). How the data are laid out, and how to score the results, is in `STUDY-LAYOUT.md`. This file lists what was **deliberately left for later**. Tick items off as they are done; delete this file once nothing is left.

## Saved for the next pull request

1. **Old-school wording: dot colour.** The old-school figures show the pitch track as **black dots with a white outline**, and the word boundaries as black dashed lines. The old-school instructions (g1-map1, g2-map2) say "The blue lines and dots…" / 「青い線や点は…」. Either change the text (for example "The black dots…" / 「黒い点は…」) or re-export the figures with blue dots. **Waiting for the team's decision.** Text is in the `instructions` field of `static/g1-map1/plew-setup-g1-map1.json` and `static/g2-map2/plew-setup-g2-map2.json`; figures in their `figures/` folders (then rebuild the boards, see `STUDY-LAYOUT.md`).
2. **Hum loudness.** Every hum is normalised to full scale (peak −0.1 dBFS), about 5–9 dB louder than its sentence (speech averages about −22 dBFS while sounding, hums −12 to −18 dBFS). Left as uploaded; lower the hums if the team finds the jump too much.
3. **Neutral file names.** A participant who opens the browser's developer tools sees which sound each square and each circle plays. With the uploaded names, the square playing `Ta1.wav` and the circle playing `Ta1_hum.wav` give the answer away. Suggested names, if the team agrees:
   - orange squares: `rec-A.wav` … `rec-H.wav`, by the square's letter;
   - hum circles: `hum-1.wav` … `hum-8.wav`, by the figure's number;
   - `figures/` and the answer key (`desc::` columns, `<page>-layout.csv`) moved out of `static/`, which is published, into a folder the site does not serve.

   The renaming is a change to `tools/study/make-study-boards.py` (write the copies under the new names) plus one key file mapping old to new names. Suggested key, using the current order: see the table in section "Suggested key" below. **Not done: the file names stay as uploaded for now.**
4. **The answer is also in the published CSV.** `desc::correct_figure` is not shown on the page (not even on hover), but anyone who opens `/g1-map1/g1-map1.csv` can read it, and the repository is public. Goes with item 3.

## Wording still to review

Text between `[[` and `]]` in the setup files shows **in red** on the page. When a piece is approved, remove the brackets.

All four pages:
- [ ] `participantPlaceholder`: "Crowdworks ID" (the grey hint inside the empty code box).
- [ ] Button labels on two lines, English above Japanese.

Map 1 pages (g1-map1, g2-map1), Finish window:
- [ ] "This is the end of part 1 of 2." / 「これで2つのうち1つ目の作業が終了しました。」
- [ ] "Download these 2 files FIRST, before you go on to part 2. …" and its Japanese.
- [ ] "The link to part 2 appears here after you have downloaded both files." and its Japanese.
- [ ] "Thank you. Now go on to part 2:" and its Japanese, then the link **Part 2 / 2つ目の作業へ →**.
- [ ] `nextUrl`: `../g1-map2/` and `../g2-map2/`. Decide whether to keep the link.

Map 2 pages (g1-map2, g2-map2), Finish window:
- [ ] "That is 4 files in total: 2 from part 1 and 2 from this part." and its Japanese. **If the results are ever combined into one file per page (R10 in `REVIEW-FINDINGS.md`), this sentence and the "2 files" sentences on all four pages must change.**
- [ ] "Your completion keyword appears here after you have downloaded both files." and its Japanese.
- [ ] "Your completion keyword:" / 「完了キーワード：」
- [ ] **`keyword`: still empty, so the page shows a red `[keyword]`.** Set it in `static/g1-map2/plew-setup-g1-map2.json` and `static/g2-map2/plew-setup-g2-map2.json`.

## Suggested key for neutral names (item 3, not applied)

Both pages of a set use the same letters and numbers, so one table per set covers two pages.

| Set (pages) | Square → stimulus | Figure → stimulus |
|---|---|---|
| A (g1-map1, g2-map1) | A Ta5 · B Ta1 · C Ta4 · D Ta2 · E Ta6 · F Du5 · G Ta8 · H Ta7 | 1 Ta7 · 2 Ta4 · 3 Ta6 · 4 Ta1 · 5 Du5 · 6 Ta8 · 7 Ta2 · 8 Ta5 |
| B (g1-map2, g2-map2) | A Tb5 · B Tb3 · C Tb4 · D Tb6 · E Tb8 · F Du5 · G Tb9 · H Tb7 | 1 Du5 · 2 Tb8 · 3 Tb9 · 4 Tb7 · 5 Tb3 · 6 Tb4 · 7 Tb5 · 8 Tb6 |

The same information is in each page's `<page>.csv` (`ID`, `desc::stimulus`) and `<page>-layout.csv` (`figure`, `stimulus`); those files are the source, this table is a copy.

## After any change here

```bash
python3 tools/study/make-study-boards.py   # only if figures, sets or order changed
node tools/checks/code-health.js
node tools/checks/behaviour.js --only SMOKE-page
node tools/checks/behaviour.js --only PART-study-pairs
```

Then open each page with `hugo server` (`http://localhost:1313/g1-map1/` …), listen to a few items, drag one, press **Finish**, download both files, and follow the link from map 1 to map 2. Follow `tools/code-userguide-review.md` before opening the pull request.
