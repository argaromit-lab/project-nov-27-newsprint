# The Day, Drawn — Friday, 27 November 2026

An original illustrated world-news cover for [news-image-20261127](https://make.fun/bounty/news-image-20261127). The judged artifact is [`entry.png`](entry.png): **27 printed reports, 10 geographic region chips, 3 separately disclosed cross-border reports and 11 drawn scenes**. The complete original **38-story research archive** remains in [`stories.json`](stories.json). All 24 internal fields remain represented; that count is not printed as a reader-verifiable claim.

Cycle 14 selects the user's **16-brief readability fallback** while preserving the single dominant lead and every illustrated panel. The 31-report experiment remains archived. This is a **technically validated local checkpoint, not a demonstrated winner or a submission-ready visual upgrade**.

## What changed

- Sudan's attributed report of 14 deaths has the largest frame and a 36px headline at the native 1024px size. New Zealand and US stocks are the two supporting leads, with 24px headlines. The reported Sudan breakdown remains **12 + 2 = 14**.
- Every visible string remains at least **13px at 1024×1024**. Sixteen brief headlines use **18px normal-width Arial**, with **16px context/status/source lines**. DATE CHECK and KEY use **17px normal-width Arial**. Independent raster measurements give minimum dark-ink heights of **13px / 11px / 15px**, versus H0's **11px / 10px / 14px**. Font size and visible ink height are measured separately.
- All six statuses use identical vector primitives and scale in cards, briefs and legend: square, diamond, cross, filled disc, strip and **hollow double ring for CLAIM**. Brief marks use the full12px coordinate slot instead of9px. Computed paints and raster REPORTED disc centers are neutral dark ink. The six totals are **CONFIRMED 4, OFFICIAL 4, ON RECORD 6, REPORTED 8, FORECAST 4, CLAIM 1**. Sudan remains explicitly **SUBSAHARA**.
- Every report retains an attributed source and a short context clause. Cards retain **WHY IT MATTERS**. Briefs place their full-size symbol beside the status word; Serbia and Costa Rica receive a separate third status/source line. The full date, UTC rail and date exclusions remain visible.
- New Zealand now uses **130 individually auditable seats: 65 coalition seats on the left, 65 others on the right**. The previous inside/outside-ring allocation is removed. Seats cannot overlap one another, labels or chart bounds. US market bars and the CSI 300 bar retain their honest percentage scales.
- The edition retains **FOLIO 01 · FREE**. The uncheckable printed field count and duplicate six-number strip are removed. `GLOBAL: 3 CROSS-BORDER REPORTS` is separate from the ten region chips. OPEC+ hold, hunger risk and shelter closures also explicitly say `GLOBAL` in their own headlines.
- Brief12 reads **Serb students nominate / Radomir Saicic for president**. The archive's Saičić uses the wire-compatible ASCII spelling, not the guessed Said. Brief17 reads **UN urges Costa Rica / Admit Francesca Albanese**, foregrounding the selected Friday appeal. Costa Rica was already correct in the source. Existing corroboration is retained; direct AP/Reuters retrieval returned403, so no fresh full-page verification of every record is claimed.
- Eleven map pins link directly to the eleven illustrated story IDs. The printed guide links pins to stories and discloses that the schematic map's pins are nudged.
- The source ledger, visible status words, shapes and legend totals must agree. Focused tests reject substituted crosses/discs, triangular CLAIM, shrunken marks, maroon paint, misspelled names, missing sources/ledgers and malformed/oversized copy without shrinking fonts.

The selected issue's **27 = 3 leads + 8 cards + 16 briefs**. Ten chips sum to24: North America2, Latin America1, North Africa1, sub-Saharan Africa3, Europe5, Middle East2, South Asia1, East Asia4, Southeast Asia2 and Oceania3. Three global reports bring the total to27. Spain/Taiwan campaign previews and the extra Niger/Nigeria conflict briefs are omitted; no region or internal field is lost. [`issue.json`](issue.json) makes H2 and27 source IDs authoritative; `full_edition` preserves the31-report trial census. Pins1–11 are unchanged; selected brief IDs run12–27.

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
python build_cover.py --pass-name C14-H2-FINAL --variant H2
```

H2 is also the CLI default. `CHROMIUM_PATH` may specify another Chromium executable. Arial Narrow remains a development dependency for condensed card context; final briefs, legend and footer use normal-width Arial. The unrelated incoming `make_artwork.py`/`cartography.py` changes remain **unstaged**. AST checks confirm every imported rendering/font helper matches the committed dependency.

## Measured verification

The selected PNG is **811,277 bytes**, down from Cycle14 H0's827,168 bytes. SHA-256:

```text
03952172fabb5e54d229382a62ac649ab851a604423642cfb76ba1927805d551
```

Two fresh Chromium processes produce identical PNG bytes; final promotion reproduces the reviewed/OCR image exactly. The audit measures **191 text elements**, zero clipping/overlaps/errors, at least12px final card padding and the unchanged8px master image/headline gap. It verifies27 stories, ten chips plus global coverage,24 internal fields, dates, four UTC links, sources, status words/shapes/IDs and the130/65 seat identity. Browser checks observe **zero network requests**. All11 illustrated rectangles match H0 exactly.

Blind native-size **Gemini3.5 Flash OCR recovers191/191 authored text elements after normalization**. The initial Gemini3.1 request returned503; a different live officially priced model completed the fallback. No expected transcript or ledger was sent. Blind review identifies all eight sampled status/shape families, including cross17, disc18 and hollow CLAIM04, all black. It does not count both CLAIM rings; vector/raster checks establish that geometry. The300px-only review reads the date and Sudan lead; whole-image thumbnail readability is not claimed. The selected H0-versus-H2 preference request returned503, so no blind preference win over H0 is claimed.

There are **42 passing checks in the Cycle14 focused adversarial harness**, plus **eight offline image/runtime checks on Node v22.23.5**. Tests cover raster ink/paint, canonical shapes, full names, malformed/long copy and deliberate DOM mutations. These are local measurements, not make.fun scores. Linux execution remains unverified: Docker cannot connect to its Linux engine.

**Anti-slop verdict: PASS, severity0, four advisories, external stylesheets0.**

| Guard | Hits | Action | Why it matters |
| --- | --- | --- | --- |
| `row-kicker-eyebrow` |4 advisory|Retained: factual SVG status/headline groups|These are required editorial evidence labels. No gating finding or auto-fix applies.|

Evidence and repeatable harnesses are in ignored `.makefun-kit/cycle14/`; final masters,300px preview, glyph rectangles, candidate source archive and both PNGs are in `.makefun-kit/layout-audits/C14-H2-FINAL/`. [`upgrade-evidence.json`](upgrade-evidence.json) records this checkpoint. All three trial images and unedited review responses remain archived locally.

```powershell
python .makefun-kit/cycle14/stress.py C14-H2-FINAL
python .makefun-kit/cycle7/runtime.py
```

## Critic results and limits

Refreshed Top#1–#3 references are outside this repository under `G:\kits\news-image-20261127-samples\upgrade-cycle14\`. Their source code/images were not incorporated. Public provisional rates are not final field win rates and are not comparable to local critic scores; our official score remains unavailable.

With the unchanged `vision-critic.py` rubric, H0 is **42/100**, reusing the existing verdict only after verifying both image and reference are byte-identical. H1/H2 score **42/100**; H3 scores **35/100**. H2 has the required larger type and more row space while preserving every region/field. H3's31 reports fit geometry and achieve199/199 fallback OCR, but the density penalty rejects the fusion. Abstract illustrations, the small schematic map and weak thumbnail detail remain competitive limits.

Selected H2 loses both orders to Top#1 (margins4/5) and Top#2 (5/4): **zero wins in four completed calls**. The rejected H3 also loses all four. **No pairwise win, >90 result or two-provider victory is claimed.** The requested type/symbol/editorial repairs are complete; competitive superiority remains unproved and further illustration/editorial work is needed before submission.

Failures are unscored: Mistral has no matching priced live vision model, Groq returns403, and OpenAI returns401. Gemini3.1 returns503 for both initial OCR requests and selected baseline preference; Gemini3.5 completes both OCR fallbacks. Two Gemini models do not constitute two independent providers. No keys are logged.

Cycle14 H0 is commit `d2a6d0c`: **827,168 bytes,197 strings,16px brief headlines/14px body/15px footer**. H1 standardizes symbols/names; H2 selects16 briefs at18px/16px plus17px footer; H3 restores20 briefs at those sizes but is rejected for density. The selected image saves15,891 bytes. File/type/raster measurements are real; the unchanged critic42 is not a leaderboard improvement.

Current status/requirements reads show `can_submit == true` and `transcripts_witnessed.applies == false`; no live recording is required or claimed. Transcripts have not been bundled or submitted in this cycle. **Local commit only: no push, submission, official score or Linux result is claimed.**

## License

Original code, vector art and composition: MIT. See [`LICENSE`](LICENSE). Reported facts remain attributed to their original sources.
