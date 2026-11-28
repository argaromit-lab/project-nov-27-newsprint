# The Day, Drawn — Friday, 27 November 2026

An original illustrated world-news cover for [news-image-20261127](https://make.fun/bounty/news-image-20261127). The judged artifact is [`entry.png`](entry.png): **21 printed reports, 10 geographic bands, 17 fields and 11 drawn scenes**. The complete original **38-story research archive** remains in [`stories.json`](stories.json).

This revision implements the user's three priorities: one dominant lead, readable type and uncertainty expressed through layout. It is a local editorial checkpoint, **not a demonstrated winner against the current leaders**.

## What changed

- Sudan's attributed report of 14 deaths has the largest frame and a 36px headline at the native 1024px size. New Zealand and US stocks are the two supporting leads, with 24px headlines. The reported Sudan breakdown remains **12 + 2 = 14**.
- Every visible string is at least **13px at 1024×1024**, up from the previous image's 5.25px minimum. Eight supporting cards are arranged four across; ten briefs replace the previous 25-item microtype list.
- The Hormuz account has a dedicated **UNCONFIRMED** band. Every story prints an evidence word. Illustrated articles pair it with a neutral shape; the legend defines the same shape and word. Regional colors appear in the ten geographic chips and map pins.
- Every report prints a short **WHY IT MATTERS** clause and an attributed source. Repeated per-card “27 NOV” stamps are removed. The full date, UTC rail and date exclusions remain visible.
- New Zealand uses a true **130-seat hemicycle with 65 coalition seats**. US market bars share a zero-based percentage scale. The CSI 300 bar has labelled zero and +5% limits. Tokyo CPI is explicitly year-on-year and uses different visual language from the market chart.
- Eleven map pins link directly to the eleven illustrated story IDs. The printed guide explains that IDs navigate, rather than rank, and that lines connect nudged pin labels to the source locations.

The issue's **21 = 3 leads + 8 cards + 10 briefs**. The geographic chips sum to 21: North America 2, Latin America 1, North Africa 1, sub-Saharan Africa 2, Europe 4, Middle East 2, South Asia 1, East Asia 4, Southeast Asia 1 and Oceania 3. These are a finer geographic classification of the retained source ledger, not newly researched stories.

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
python build_cover.py --pass-name C7-BEST --variant H3
```

`CHROMIUM_PATH` may specify another Chromium executable. `make_artwork.py` remains available for the earlier 38-story composition and the pre-existing renderer experiments. The incoming uncommitted changes to it and `cartography.py` were preserved separately from this revision's commit.

## Measured verification

The selected PNG is **750,145 bytes**. SHA-256:

```text
a59faec1243632f4a4acbe7a1a6292c56dd07b1ec4464a65553696ed6b6fcae8
```

Two fresh Chromium processes produce identical PNG bytes. The audit measures **175 visible text elements**, zero text clipping, zero text overlaps, zero console errors, at least 12px card padding at the native output size, and an 8px minimum image-to-headline gap on the master. It verifies all story and chip counts, coordinates, dates, four UTC clocks, sources, evidence words and the lead hierarchy.

The final OCR test recovers **174 of 175 strings (99.43%)**, with case, punctuation and spacing normalized. The test sends only the image and a transcription request; it never supplies the ledger or expected text. The missed string is the final explanatory footer sentence. At **300px**, the blind vision test reads the complete date and identifies “Sudan: rights group reports 14 killed” as the dominant story; it also warns that smaller text is difficult at that size. Whole-image readability at 300px is not claimed.

There are **33 passing adversarial checks**, plus **eight offline image/runtime checks** on the actual Node 22 executable. Geometry mutations deliberately break text size, card insets, heading separation, source/date/evidence labels, map bounds, coordinates, pin separation, region totals and the claim rail. The detector reports **anti-slop PASS: severity 0, advisories 0, external stylesheets 0**. These are local measurements, not make.fun scores.

Workstation evidence and repeatable harnesses are in the ignored `.makefun-kit/cycle7/` folder; final master images, the 300px preview, all glyph rectangles, reproducible source archive and both PNGs are in `.makefun-kit/layout-audits/C7-BEST/`.

```powershell
python .makefun-kit/cycle7/stress.py C7-BEST
python .makefun-kit/cycle7/runtime.py
```

## Critic results and limits

The public Top #1–#3 images were refreshed outside this repository under `G:\kits\news-image-20261127-samples\upgrade-cycle7\`. The source code and images of other entrants were not incorporated into this deliverable.

The H3 candidate, before a four-character shortening of its Sudan explanation, received **42/100 from Gemini 3.1 Flash Lite** using the unchanged `vision-critic.py` rubric. Its review requests more breathing room, stronger representative illustrations and better thumbnail reading. The actual Chromium audit disproves literal text collision, but does not dismiss the critic's perceived density or illustration concerns.

In separate, order-swapped comparisons, Gemini preferred Top #1 in one completed verdict and Top #2 in both completed verdicts; the other Top #1 request failed. **No pairwise win is claimed.** The final artifact's shortened explanation does not establish a reversal of those results, and the >90 or two-provider victory targets remain unmet.

Provider failures are unscored: Mistral has no live vision model matching the official pricing filter, Groq's catalog returns HTTP 403, and the configured OpenAI credential returns HTTP 401. Gemini 3.5 timed out and Gemini 2.5 returned HTTP 404 during earlier OCR probes; the priced, live Gemini 3.1 Flash Lite completed the final OCR and thumbnail checks. No key values are logged.

H0 remains archived as a byte-identical baseline: 38 reports, 38 pins, 709,706 bytes and 5.25px minimum visible type. H1 tested the new readable layout; H2 added spatial uncertainty and per-brief evidence words; H3 added a data-labelled China chart and strengthened validation. This checkpoint prioritizes the user's readability and hierarchy requirements; it does not claim the lower story volume has won a breadth comparison.

The latest status/policy reads indicated standard transcripts, without strict recording. No recording ID, official make.fun score, Linux runtime result, push or submission is claimed. Historical cycle evidence remains in Git and the ignored local audit directories.

## License

Original code, vector art and composition: MIT. See [`LICENSE`](LICENSE). Reported facts remain attributed to their original sources.
