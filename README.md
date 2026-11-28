# The Day, Drawn — Friday, 27 November 2026

An original illustrated world-news cover for [news-image-20261127](https://make.fun/bounty/news-image-20261127). The judged artifact is [`entry.png`](entry.png): **31 printed reports, 10 geographic region chips, 3 separately disclosed cross-border reports and 11 drawn scenes**. The complete original **38-story research archive** remains in [`stories.json`](stories.json). The internal taxonomy has 24 fields; that count is no longer printed as a reader-verifiable claim.

Cycle 13 completes the pending lower-text and status-audit repair while preserving the single dominant lead. It is a **technically validated local checkpoint, not a demonstrated winner or a submission-ready visual upgrade**.

## What changed

- Sudan's attributed report of 14 deaths has the largest frame and a 36px headline at the native 1024px size. New Zealand and US stocks are the two supporting leads, with 24px headlines. The reported Sudan breakdown remains **12 + 2 = 14**.
- Every visible string is at least **13px at 1024×1024**. Twenty brief headlines now use **16px normal-width Arial**, with **14px normal-width status/context/source lines**. The footer uses **15px normal-width Arial**. The enlarged lower map and the larger type use height reclaimed from the redundant metric strip; illustrated panels keep their dimensions.
- The Hormuz account retains its **CLAIM** rail. Kyiv is now **CONFIRMED** from two distinct publishers. All six evidence categories have one unique neutral shape: square, diamond, cross, circle, strip and triangle. The six-row key prints actual story counts (**CONFIRMED 4, OFFICIAL 4, ON RECORD 8, REPORTED 10, FORECAST 4, CLAIM 1**) and a definition for each. Sudan remains explicitly **SUBSAHARA**.
- Every report retains an attributed source and a short context clause. Illustrated cards label **WHY IT MATTERS**; the brief-section guide explains that line 2 carries status, why and source. The full date, UTC rail and date exclusions remain visible.
- New Zealand now uses **130 individually auditable seats: 65 coalition seats on the left, 65 others on the right**. The previous inside/outside-ring allocation is removed. Seats cannot overlap one another, labels or chart bounds. US market bars and the CSI 300 bar retain their honest percentage scales.
- The edition retains **FOLIO 01 · FREE**. The uncheckable printed field count and duplicate six-number strip are removed. `GLOBAL: 3 CROSS-BORDER REPORTS` is separate from the ten region chips. OPEC+ hold, hunger risk and shelter closures also explicitly say `GLOBAL` in their own headlines.
- Brief 12 explicitly links the students' selection of Saičić to Serbia's presidency. The Philippine VP's refusal to quit, the pending verdict, the Thursday/Wednesday attack dates and the Dutch seizure's earlier date remain qualified. No new news or corroboration has been invented; this cycle does not claim a fresh independent verification of the source archive.
- Eleven map pins link directly to the eleven illustrated story IDs. The printed guide links pins to stories and discloses that the schematic map's pins are nudged.
- The source ledger, printed status words, shapes, six legend totals and exact per-status story IDs must agree. Removing or forging that ledger, swapping two labels while preserving aggregate totals, and reducing the promised type sizes are detected by the focused harness.

The issue's **31 = 3 leads + 8 cards + 20 briefs**. Ten geographic chips sum to 28: North America 2, Latin America 1, North Africa 1, sub-Saharan Africa 5, Europe 6, Middle East 2, South Asia 1, East Asia 5, Southeast Asia 2 and Oceania 3. The separately disclosed global count is 3, bringing the total to 31. All source IDs come from the unchanged archive.

The established single-dominant-lead policy takes precedence over the general house preference for three equal leads. [`issue.json`](issue.json) records the source IDs, editorial selection and the lead rule. Its reach and surprise inputs are disclosed editorial judgments, not measured facts. The main headline sizes remain 36px and 24px; the complete date is 42px.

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
python build_cover.py --pass-name C13-H3 --variant H3
```

`CHROMIUM_PATH` may specify another Chromium executable. Arial Narrow remains a development dependency for condensed card context and the retained H1 comparison variant; the final briefs, legend and footer use normal-width Arial. `make_artwork.py` remains available for the earlier 38-story composition. Its unrelated incoming changes and those in `cartography.py` are preserved **unstaged**; the functions imported by this cover are unaffected.

## Measured verification

The selected PNG is **827,168 bytes**, down from Cycle 13 H0's 851,492 bytes. SHA-256:

```text
80a20772d5015c0e335df37e0863d53cdf85145f851bc225edf47c21cc40feda
```

Two fresh Chromium processes produce identical PNG bytes. The audit measures **197 visible text elements**, zero clipping/overlaps, zero console errors, at least 12px final card padding, an 8px minimum image/headline gap on the master, and a 14px minimum for lower copy. It verifies all 31 stories, ten chips plus the global count, the internal field taxonomy, coordinates, dates, four UTC clocks, sources, six status rows/counts/shapes and exact story IDs, GLOBAL scope and the 130/65 seat identities. Independent browser checks observe **zero network requests**.

Blind native-size Gemini OCR recovers **197/197 authored text elements after normalization**, with no expected transcript or ledger sent to the model. The 300px-only review identifies the date and Sudan lead, while still reporting difficult small lower copy. Whole-image thumbnail readability is not claimed. A separate H0-versus-H3 review preferred the new lower text but transcribed brief 14 when asked for brief 12; its targeted transcription therefore does not count as a clean pass.

There are **47 passing checks in the Cycle 13 focused adversarial harness**, plus **eight offline image/runtime checks on Node v22.23.5**. Mutations cover the source/visible status ledgers, totals, shapes, font promises, missing sources, map bounds, toll/seat identities, GLOBAL scope and unsupported mine attribution. **Anti-slop PASS: severity 0, advisories 0, external stylesheets 0.** These are local measurements, not make.fun scores. Linux execution remains unverified: the current Docker check cannot connect to its Linux engine.

Workstation evidence and repeatable harnesses are in ignored `.makefun-kit/cycle13/`; master images, the 300px preview, glyph rectangles, candidate source archive and both PNGs are in `.makefun-kit/layout-audits/C13-H3/`. [`upgrade-evidence.json`](upgrade-evidence.json) records the current checkpoint. Historical evidence remains in Git and earlier audit directories.

```powershell
python .makefun-kit/cycle13/stress.py C13-H3
python .makefun-kit/cycle7/runtime.py
```

## Critic results and limits

The public Top #1–#3 references for this cycle are outside this repository under `G:\kits\news-image-20261127-samples\upgrade-cycle13\`. Their source code and images were not incorporated. Public provisional rates are not final field win rates and are not comparable to our local critic score; our official score remains unavailable.

Using the unchanged `vision-critic.py` rubric and the same Top #1 reference, Cycle 13 H0 scored **40/100**, H1 **48/100**, and H2 **42/100**. H3 has byte-identical pixels to H2 and adds six passing audit checks; its extra critic request returned HTTP 503 and supplies no new score. The selected repair prioritizes the promised larger normal-width type and exact status invariants, not the highest noisy critic point estimate. Abstract illustrations, a small schematic map and perceived density remain real competitive limits. Geometry disproves literal collisions, not perceived density.

In final order-swapped comparisons, Top #1 won both calls (margins 4 and 5); Top #2 won one call (margin 4), and the other timed out. **No pairwise win, >90 critic result or two-provider victory is claimed.** Further illustration/editorial work is needed before submission.

Provider failures are unscored: Mistral has no matching priced live vision model, Groq returns HTTP 403, and the configured OpenAI credential returns HTTP 401. Gemini returned HTTP 503 for the extra critic and a timeout for one comparison, but completed final OCR and thumbnail checks. No key values are logged.

Cycle 13's H0 is committed cover `dab0465`: **851,492 bytes, 209 strings, 14px condensed brief headlines**. H1 removes misleading/redundant masthead associations and clarifies the Serbia brief. H2 reclaims height for larger normal-width lower type. H3 preserves H2's pixels while enforcing source-ledger IDs and hardening mutation detection. H0/H1/H2/H3 focused check totals are 8/34/41/47 respectively. The selected image is 24,324 bytes smaller than H0; that saving and the larger type are measured, while competitive superiority is not established.

Current status/requirements reads show `can_submit == true` and `transcripts_witnessed.applies == false`; no live recording is required or claimed. Transcripts have not been bundled or submitted in this cycle. **Local commit only: no push, submission, official score or Linux result is claimed.**

## License

Original code, vector art and composition: MIT. See [`LICENSE`](LICENSE). Reported facts remain attributed to their original sources.
