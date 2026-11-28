# The Day, Drawn — Friday, 27 November 2026

An original illustrated world-news cover for [news-image-20261127](https://make.fun/bounty/news-image-20261127). The judged artifact is [`entry.png`](entry.png): **29 printed reports, 11 geographic chips (10 regions plus global coverage) and 11 drawn scenes**. The complete original **38-story research archive** remains in [`stories.json`](stories.json).

This revision completes the interrupted typography/evidence repair while preserving the user's single dominant lead and all 29 reports. It is a **technically validated local checkpoint, not a demonstrated winner or a submission-ready visual upgrade**.

## What changed

- Sudan's attributed report of 14 deaths has the largest frame and a 36px headline at the native 1024px size. New Zealand and US stocks are the two supporting leads, with 24px headlines. The reported Sudan breakdown remains **12 + 2 = 14**.
- Every visible string is at least **13px at 1024×1024**. Brief headlines are now **14px**, using the actual Arial Narrow face, not scaled or shrunk Arial. Their source and WHY lines remain 13px. All 18 briefs fit in three columns without clipping or changing any illustrated panel dimensions.
- The Hormuz account retains its **UNCONFIRMED** band. All six evidence categories have distinct neutral shapes, including a checkmark for CONFIRMED and a hexagon for REPORTED. The audit checks every occurrence and each illustrated article's matching shape, not just the last shape of each type. Sudan remains explicitly **SUBSAHARA**.
- Every report prints a short **WHY IT MATTERS** clause and an attributed source. Repeated per-card “27 NOV” stamps are removed. The full date, UTC rail and date exclusions remain visible.
- New Zealand now uses **130 individually auditable seats: 65 coalition seats on the left, 65 others on the right**. The previous inside/outside-ring allocation is removed. Seats cannot overlap one another, labels or chart bounds. US market bars and the CSI 300 bar retain their honest percentage scales.
- Brief wording is reconciled with the unchanged source archive: students, not Serbia's electorate, pick a chemist; the Philippine VP refuses to resign, rather than having a proved outcome; Niger's attack was Thursday, Nigeria's Wednesday; the Dutch seizure is disclosed as last week's. The incoming corroboration notes are retained. A live refresh retrieved BBC/DW pages, while AP returned 403 and Reuters 401; this session does not claim independently re-verifying every note.
- Eleven map pins link directly to the eleven illustrated story IDs. The printed guide explains that IDs navigate, rather than rank, and that lines connect nudged pin labels to the source locations.

The issue's **29 = 3 leads + 8 cards + 18 briefs**. The geographic chips sum to 29: North America 2, Latin America 1, North Africa 1, sub-Saharan Africa 4, Europe 6, Middle East 2, South Asia 1, East Asia 5, Southeast Asia 1, Oceania 3 and global coverage 3. These are a finer geographic classification of the retained source ledger, not newly researched stories.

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
python build_cover.py --pass-name C11-H3 --variant H3
```

`CHROMIUM_PATH` may specify another Chromium executable. Arial Narrow (regular and bold) is now also a local development dependency; the renderer fails explicitly if either required font is absent. `make_artwork.py` remains available for the earlier 38-story composition. Its unrelated incoming changes and those in `cartography.py` are preserved **unstaged**; the functions imported by this cover are unaffected.

## Measured verification

The selected PNG is **813,514 bytes**, down from the immediately preceding 819,044-byte checkpoint. SHA-256:

```text
c62bbc42d40673ec2b1902150899d268e92cb243999fc760a5722a965b3345f0
```

Two fresh Chromium processes produce identical PNG bytes. The audit measures **193 visible text elements**, zero clipping/overlaps, zero console errors, at least 12px final card padding, and an 8px minimum image/headline gap on the master. It verifies all 29 stories, 11 chip counts, coordinates, dates, four UTC clocks, sources, evidence words, lead hierarchy and the 130/65 seat identities. Independent browser checks observe **zero network requests**.

Final blind OCR with live, officially priced **Gemini 3.5 Flash recovers 193/193 strings (100%)**, normalized for case, punctuation and spacing. The native image is unchanged and no expected text is sent. The generic critic's 4,096-token cap produced an incomplete transcription; the final OCR-only request allows 12,000 output tokens. This does **not** alter the visual critic's rubric or budget. H1 separately recovered 193/193 using Gemini 3.1 Flash Lite under the original cap. At 300px both models identify the complete date and the dominant Sudan headline; Gemini 3.5 still flags small-section text as pixelated. Whole-image thumbnail readability is not claimed.

There are **47 passing checks in the new focused adversarial harness**, plus **eight offline image/runtime checks on Node v22.23.5**. Mutation tests cover typography, missing/forged sources, false event days and actors, map bounds, claim warnings, individual status shapes, duplicated publishers and the seat topology. This is a new suite, not an expansion of the historical 50-case suite. **Anti-slop PASS: severity 0, advisories 0, external stylesheets 0.** These are local measurements, not make.fun scores. Linux execution remains unverified: the installed Docker client cannot connect to its Linux engine.

Workstation evidence and repeatable harnesses are in ignored `.makefun-kit/cycle11/`; master images, the 300px preview, glyph rectangles, candidate source archive and both PNGs are in `.makefun-kit/layout-audits/C11-H3/`. [`upgrade-evidence.json`](upgrade-evidence.json) records the current checkpoint. Historical evidence remains in Git and the earlier ignored audit directories.

```powershell
python .makefun-kit/cycle11/stress.py C11-H3
python .makefun-kit/cycle7/runtime.py
```

## Critic results and limits

The public Top #1–#3 images were refreshed outside this repository under `G:\kits\news-image-20261127-samples\upgrade-cycle11\`. Their source code and images were not incorporated. Top #1's **99.2116%** is provisional house-image performance, not a final win rate and not comparable to our critic score; our official score remains unavailable.

Using the unchanged `vision-critic.py` rubric and the same refreshed Top #1, **H0 scored 42/100, H1 40/100 and H3 42/100**. H2's critic request returned HTTP 503, not a score. The old cycle-9 score of 78 is historical and is not used as evidence of improvement. Geometry disproves literal collisions, but not the critic's density and overly abstract illustration concerns. The recommendation to add tooltips is inapplicable to a static PNG.

In final order-swapped comparisons, **Top #2 won both completed verdicts (margin 4 each)**; both Top #1 requests returned HTTP 503. **No pairwise win, >90 critic result or two-provider victory is claimed.** The technical repair is retained for correctness and readable type, not as a proved competitive upgrade. Further illustration/editorial work is still needed before submission.

Provider failures are unscored: Mistral has no matching priced live vision model, Groq returns HTTP 403, and the configured OpenAI credential returns HTTP 401. Gemini intermittently returned HTTP 503/timeouts. Failed first attempts remain archived; the bounded full-budget OCR completed successfully. No key values are logged.

Cycle 11's H0 is the immediately preceding committed 29-report cover: **819,044 bytes, 193 strings, 13px brief headlines**. H1 completes real 14px brief typography; H2 fixes the 65/65 seat representation; H3 combines those changes and restores archive-consistent event wording. Incoming work is archived before edits. The much older 38-report/5.25px composition is historical, not this cycle's anchor.

Current level-63 status/requirements reads show `transcripts_witnessed.applies == false`; no live recording is required or claimed. Transcripts have not been bundled or submitted in this cycle. **Local commit only: no push, submission, official score or Linux result is claimed.**

## License

Original code, vector art and composition: MIT. See [`LICENSE`](LICENSE). Reported facts remain attributed to their original sources.
