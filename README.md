# The Day, Drawn — Friday, 27 November 2026

An original illustrated world-news cover for [news-image-20261127](https://make.fun/bounty/news-image-20261127). The judged artifact is [`entry.png`](entry.png): **29 printed reports, 11 geographic chips (10 regions plus global coverage) and 11 drawn scenes**. The complete original **38-story research archive** remains in [`stories.json`](stories.json).

This revision implements the user's breadth, evidence and readability priorities: one dominant lead, 18 compact briefs, readable type and uncertainty expressed through layout. It is a local editorial checkpoint, **not a demonstrated winner against the current leaders**.

## What changed

- Sudan's attributed report of 14 deaths has the largest frame and a 36px headline at the native 1024px size. New Zealand and US stocks are the two supporting leads, with 24px headlines. The reported Sudan breakdown remains **12 + 2 = 14**.
- Every visible string is at least **13px at 1024×1024**, up from the previous image's 5.25px minimum. Eight supporting cards are arranged four across; 18 briefs occupy a third column without changing the 11 illustrated panels.
- The Hormuz account has a dedicated **UNCONFIRMED** band. The US market close is **CONFIRMED** from two distinct publishers. Every story prints an evidence word. Illustrated articles pair it with a neutral shape; the legend defines the same shape and word. Sudan carries an explicit **SUBSAHARA** tag.
- Every report prints a short **WHY IT MATTERS** clause and an attributed source. Repeated per-card “27 NOV” stamps are removed. The full date, UTC rail and date exclusions remain visible.
- New Zealand uses a true **130-seat hemicycle with 65 coalition seats**. US market bars share a zero-based percentage scale. The CSI 300 bar has labelled zero and +5% limits. Tokyo CPI is explicitly year-on-year and uses different visual language from the market chart.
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
python build_cover.py --pass-name C9-H3 --variant H3
```

`CHROMIUM_PATH` may specify another Chromium executable. `make_artwork.py` remains available for the earlier 38-story composition and the pre-existing renderer experiments. The incoming uncommitted changes to it and `cartography.py` were preserved separately from this revision's commit.

## Measured verification

The selected PNG is **819,044 bytes**. SHA-256:

```text
40ef49754d36a7cafd706949753bd9031fbf228e66ea66c98e877aca890de8fe
```

Two fresh Chromium processes produce identical PNG bytes. The audit measures **193 visible text elements**, zero text clipping, zero text overlaps, zero console errors, at least 12px card padding at the native output size, and an 8px minimum image-to-headline gap on the master. It verifies all 29 story and 11 chip counts, coordinates, dates, four UTC clocks, sources, evidence words and the lead hierarchy.

The final OCR test recovers **190 of 193 strings (98.45%)**, with case, punctuation and spacing normalized. The test sends only the image and a transcription request; it never supplies the ledger or expected text. The three misses are brief-list strings at the smallest permitted type. At **300px**, the blind vision test reads the complete date and identifies “Sudan: rights group reports 14 killed” as the dominant story; it reports no visible defect in the thumbnail. Whole-image readability at 300px is not claimed.

There are **50 passing adversarial checks**, plus **eight offline image/runtime checks** on the actual Node 22 executable. Geometry mutations deliberately break text size, card insets, heading separation, source/date/evidence labels, map bounds, coordinates, pin separation, region totals and the claim rail. The detector reports **anti-slop PASS: severity 0, advisories 0, external stylesheets 0**. These are local measurements, not make.fun scores.

Workstation evidence and repeatable harnesses are in the ignored `.makefun-kit/cycle9/` folder; final master images, the 300px preview, all glyph rectangles, reproducible source archive and both PNGs are in `.makefun-kit/layout-audits/C9-H3/`.

```powershell
python .makefun-kit/cycle8/stress.py C9-H3
python .makefun-kit/cycle7/runtime.py
```

## Critic results and limits

The public Top #1–#3 images were refreshed outside this repository under `G:\kits\news-image-20261127-samples\upgrade-cycle8\`. The source code and images of other entrants were not incorporated into this deliverable.

The current H3 candidate received **78/100 from Gemini 3.1 Flash Lite** using the unchanged `vision-critic.py` rubric. Its review still requests more breathing room, stronger representative illustrations and better thumbnail reading. The actual Chromium audit disproves literal text collision, but does not dismiss the critic's perceived density or illustration concerns.

In order-swapped comparisons, Gemini preferred Top #1 in both completed verdicts; both Top #2 requests timed out. **No pairwise win is claimed.** The >90 or two-provider victory targets remain unmet.

Provider failures are unscored: Mistral has no live vision model matching the official pricing filter, Groq's catalog returns HTTP 403, and the configured OpenAI credential returns HTTP 401. Gemini 3.5 timed out and Gemini 2.5 returned HTTP 404 during earlier OCR probes; the priced, live Gemini 3.1 Flash Lite completed the final OCR and thumbnail checks. No key values are logged.

H0 remains archived as the previous byte-identical baseline: 38 reports, 38 pins, 709,706 bytes and 5.25px minimum visible type. The current H3 retains the readable 11-panel layout, expands the briefs to 29 total reports, adds explicit Sudan geography, corroborated CONFIRMED status and explanatory Kyiv copy, and strengthens validation. This checkpoint prioritizes the user's breadth, readability and hierarchy requirements; it does not claim a leaderboard win.

The latest status/policy reads indicated standard transcripts, without strict recording. No recording ID, official make.fun score, Linux runtime result, push or submission is claimed. Historical cycle evidence remains in Git and the ignored local audit directories.

## License

Original code, vector art and composition: MIT. See [`LICENSE`](LICENSE). Reported facts remain attributed to their original sources.
