# The Day, Drawn — Friday, 27 November 2026

An original illustrated world-news cover for [news-image-20261127](https://make.fun/bounty/news-image-20261127). The judged artifact is [`entry.png`](entry.png): **31 printed reports, 11 geographic chips (10 regions plus global coverage), 24 fields and 11 drawn scenes**. The complete original **38-story research archive** remains in [`stories.json`](stories.json).

This revision completes the breadth/evidence/legibility upgrade while preserving the user's single dominant lead. It is a **technically validated local checkpoint, not a demonstrated winner or a submission-ready visual upgrade**.

## What changed

- Sudan's attributed report of 14 deaths has the largest frame and a 36px headline at the native 1024px size. New Zealand and US stocks are the two supporting leads, with 24px headlines. The reported Sudan breakdown remains **12 + 2 = 14**.
- Every visible string is at least **13px at 1024×1024**; all lower editorial copy, legend rows and DATE CHECK text are now **14px**. Brief headlines use the actual Arial Narrow face, not scaled or shrunk Arial. Twenty briefs fit in three columns without clipping or changing any illustrated panel dimensions.
- The Hormuz account retains its **CLAIM** rail. Kyiv is now **CONFIRMED** from two distinct publishers. All six evidence categories have one unique neutral shape: square, diamond, cross, circle, strip and triangle. The six-row key prints actual story counts (**CONFIRMED 4, OFFICIAL 4, ON RECORD 8, REPORTED 10, FORECAST 4, CLAIM 1**) and a definition for each. Sudan remains explicitly **SUBSAHARA**.
- Every report prints a short **WHY IT MATTERS** clause and an attributed source. Repeated per-card “27 NOV” stamps are removed. The full date, UTC rail and date exclusions remain visible.
- New Zealand now uses **130 individually auditable seats: 65 coalition seats on the left, 65 others on the right**. The previous inside/outside-ring allocation is removed. Seats cannot overlap one another, labels or chart bounds. US market bars and the CSI 300 bar retain their honest percentage scales.
- The edition now prints **FOLIO 01 · FREE** and a countable **24 FIELDS** masthead. GLOBAL briefs explicitly say `GLOBAL`: OPEC+ hold, hunger risk and shelter closures cannot be mistaken for the headquarters' region.
- Brief wording is reconciled with the unchanged source archive: students, not Serbia's electorate, pick a chemist; the Philippine VP refuses to resign, rather than having a proved outcome; Niger's attack was Thursday, Nigeria's Wednesday; the Dutch seizure is disclosed as last week's. The incoming corroboration notes are retained. A live refresh retrieved BBC/DW pages, while AP returned 403 and Reuters 401; this session does not claim independently re-verifying every note.
- Eleven map pins link directly to the eleven illustrated story IDs. The printed guide explains that IDs navigate, rather than rank, and that lines connect nudged pin labels to the source locations.

The issue's **31 = 3 leads + 8 cards + 20 briefs**. The geographic chips sum to 31: North America 2, Latin America 1, North Africa 1, sub-Saharan Africa 5, Europe 6, Middle East 2, South Asia 1, East Asia 5, Southeast Asia 2, Oceania 3 and global coverage 3. The two added reports are already in the archive: Thailand's river-pollution mine investigation and South Africa's health-law process ruling. No new source IDs or invented facts were added.

The user's explicit request for a single dominant lead takes precedence over the general house preference for three equal leads. [`issue.json`](issue.json) records the source IDs, editorial selection and the lead rule. Its reach and surprise inputs are disclosed editorial judgments, not measured facts. The printed main headline sizes are 36px and 24px; the complete date is 45px, preserving space for the reading guide and the larger product name.

## Run offline

The competition runs [`main.ts`](main.ts) on **Node.js 22**, using standard libraries only. It validates the PNG signature, chunk boundaries, CRCs, dimensions, complete end chunk and a local limit stricter than the competition's: **less than 900,000 bytes**. It then copies the committed PNG to `/output/entry.png` without a network request.

```powershell
node main.ts
# Local output override:
$env:MAKEFUN_OUTPUT_DIR = '.makefun-kit/local-output'
node main.ts
```

## Rebuild the cover

[`build_cover.py`](build_cover.py) is the current renderer. It uses the original drawing primitives and font measurement in [`make_artwork.py`](make_artwork.py), renders an authored SVG at **2048×2048** in Chromium, and reduces it to **1024×1024** using Lanczos. Pillow, Playwright, Chromium/Edge, Georgia and Arial are local development dependencies, not competition runtime dependencies.

```powershell
python build_cover.py --pass-name C12-H3 --variant H3
```

`CHROMIUM_PATH` may specify another Chromium executable. Arial Narrow (regular and bold) is now also a local development dependency; the renderer fails explicitly if either required font is absent. `make_artwork.py` remains available for the earlier 38-story composition. Its unrelated incoming changes and those in `cartography.py` are preserved **unstaged**; the functions imported by this cover are unaffected.

## Measured verification

The selected PNG is **851,492 bytes**. SHA-256:

```text
18aad0575343ae635b6c51f47a20d5d04ecbadc1298196c7a7215e04f5c23cd2
```

Two fresh Chromium processes produce identical PNG bytes. The audit measures **209 visible text elements**, zero clipping/overlaps, zero console errors, at least 12px final card padding, an 8px minimum image/headline gap on the master, and a 14px minimum for lower copy. It verifies all 31 stories, 11 chip counts, 24 fields, coordinates, dates, four UTC clocks, sources, six status rows/counts/shapes, GLOBAL scope and the 130/65 seat identities. Independent browser checks observe **zero network requests**.

Final OCR attempts for the 31-story render encountered intermittent Gemini HTTP 503/timeouts; the previous 29-story checkpoint had 193/193 recovery. Browser geometry and authored-string audits cover the current 209 strings, while no OCR recovery is claimed for this render. The available thumbnail review still identifies the date/lead when it completes, but small lower copy remains difficult at 300px. Whole-image thumbnail readability is not claimed.

There are **43 passing checks in the Cycle 12 focused adversarial harness**, plus **eight offline image/runtime checks on Node v22.23.5**. Mutation tests cover typography, missing/forged sources, false event days and actors, map bounds, claim warnings, individual status shapes, status counts, duplicated publishers, GLOBAL scope, breadth additions and seat topology. **Anti-slop PASS: severity 0, advisories 0, external stylesheets 0.** These are local measurements, not make.fun scores. Linux execution remains unverified: the installed Docker client cannot connect to its Linux engine.

Workstation evidence and repeatable harnesses are in ignored `.makefun-kit/cycle12/`; master images, the 300px preview, glyph rectangles, candidate source archive and both PNGs are in `.makefun-kit/layout-audits/C12-H3-FINAL/`. [`upgrade-evidence.json`](upgrade-evidence.json) records the current checkpoint. Historical evidence remains in Git and the earlier ignored audit directories.

```powershell
python .makefun-kit/cycle12/stress.py C12-H3
python .makefun-kit/cycle7/runtime.py
```

## Critic results and limits

The public Top #1–#3 images were refreshed outside this repository under `G:\kits\news-image-20261127-samples\upgrade-cycle12\`. Their source code and images were not incorporated. Top #1's **99.2116%** is provisional house-image performance, not a final win rate and not comparable to our critic score; our official score remains unavailable.

Using the unchanged `vision-critic.py` rubric and the refreshed Top #1, Cycle 12 H0 scored **42/100**, H2 scored **35/100**, and H3 scored **40/100**; H1's request failed before scoring. The H3 review still identifies the real remaining limits: abstract illustrations, a small map, and dense lower copy despite the measured 14px floor. Geometry disproves literal collisions, but not perceived density. Tooltip recommendations are inapplicable to a static PNG.

In final order-swapped comparisons, Top #1 won both completed calls (margins 5 and 4); Top #2 won one completed call (margin 4), one returned HTTP 503. **No pairwise win, >90 critic result or two-provider victory is claimed.** The breadth/evidence repair is retained for correctness and readable type, not as a proved competitive upgrade. Further illustration/editorial work is still needed before submission.

Provider failures are unscored: Mistral has no matching priced live vision model, Groq returns HTTP 403, and the configured OpenAI credential returns HTTP 401. Gemini intermittently returned HTTP 503/timeouts. OCR and thumbnail attempts for the final render failed; no final OCR score is claimed. No key values are logged.

Cycle 12's H0 is the immediately preceding committed 29-report cover: **813,514 bytes, 193 strings, 13px brief headlines**. H1 adds the full six-row key and newspaper furniture; H2 moves all lower copy to14px while preserving frames; H3 adds two archived reports, explicit GLOBAL scopes and 24 fields. H2's critic score regressed to35, so it is not a perceptual win; H3's40 also remains below H0's42. Keep this checkpoint for the explicit requested factual/legibility changes, not competitive superiority. The 38-report/5.25px composition is historical, not this cycle's anchor.

Current status/requirements reads show `transcripts_witnessed.applies == false`; no live recording is required or claimed. Transcripts have not been bundled or submitted in this cycle. **Local commit only: no push, submission, official score or Linux result is claimed.**

## License

Original code, vector art and composition: MIT. See [`LICENSE`](LICENSE). Reported facts remain attributed to their original sources.
