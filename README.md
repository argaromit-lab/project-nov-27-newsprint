# The Day, Drawn — Friday, 27 November 2026

An original illustrated news cover for [news-image-20261127](https://make.fun/bounty/news-image-20261127). The judged artifact is [`entry.png`](entry.png): **31 printed reports, 10 geographic region chips, 3 separately disclosed GLOBAL reports and 11 drawn scenes**. [`stories.json`](stories.json) retains the unchanged 38-story research archive. [`issue.json`](issue.json) records the exact printed census, source IDs, geography, status IDs and editorial choice.

Cycle 15 restores the user's preferred **31-report edition** while retaining the larger type from the 27-report checkpoint. It completes the challenged names and sentence, verifies the six status symbols and totals, and increases lower-list separation. It is a **validated local repair, with a measured preference over our 27-report baseline; it has not demonstrated superiority over the leading entries**.

## The requested repairs

- **CONFIRMED is 4**, attached to stories 03, 06, 12 and 15. The full legend is **4 CONFIRMED + 4 OFFICIAL + 8 ON RECORD + 10 REPORTED + 4 FORECAST + 1 CLAIM = 31**. Counts are generated from the selected reports. A deliberate reversion to CONFIRMED 2 is rejected by the audit.
- **Four briefs are restored:** the Friday campaign reports for Spain and Taiwan, and Friday reports of earlier attacks in Niger and Nigeria. Their timing remains explicit: Sun., Sat., Thu. and Wed. respectively. The ledger is **31 = 3 leads + 8 supporting cards + 20 briefs = 28 regional reports + 3 GLOBAL reports**. No new story or archive record is invented.
- **Brief titles remain 18px, context/status/source lines 16px, and DATE CHECK/KEY 17px**, all normal-width Arial at the final 1024px size. Minimum dark raster ink is independently measured at **13px / 11px / 15px**. Nominal font size and ink height are different measurements. Nothing on the image is below a nominal 13px.
- **Brief 17 now forms one sentence:** “UN urges Costa Rica / to admit Francesca Albanese”. UN News dated 27 November confirms the Friday appeal after Thursday's entry denial. The person is Francesca Albanese, and Costa Rica stays in **LAT AMERICA**. There is no change to Australia/Oceania.
- **Brief 12 uses Radomir Saičić**, the Serbian Latin spelling, with the student nominators and presidential office explicit. N1 Belgrade's full 27 November report uses the ASCII Saicic in its English body and Saičić in its photo alt text. N1 is added to the preserved corroboration and printed source line, alongside AJ. No election result is claimed.
- **OFFICIAL is a filled diamond; CONFIRMED is a filled square.** ON RECORD uses a cross, REPORTED a filled disc, FORECAST a horizontal strip, and CLAIM hollow double rings. Every card, brief and legend uses the same full-size primitive for its status. Every status is neutral ink; red remains a regional chip/pin color. The audit checks the actual diamond coordinates, not merely a four-point polygon.

The ten chips are North America 2, Latin America 1, North Africa 1, sub-Saharan Africa 5, Europe 6, Middle East 2, South Asia 1, East Asia 5, Southeast Asia 2 and Oceania 3: **28 in total**, plus 3 GLOBAL reports. Each global brief says GLOBAL. The uncheckable printed field count stays absent; 24 internal fields remain represented in the ledger.

The eleven illustrated panels, dominant attributed Sudan lead, map pins, honest market axes, 130-seat/65-coalition chart and Sudan's **12 + 2 = 14** units are unchanged. The established single-dominant-lead policy is preserved. `issue.json` discloses the lead rule's editorial assumptions. Pins 1–11 match the illustrated reports; brief IDs run 12–31.

## Rebuild and run offline

[`build_cover.py`](build_cover.py) renders the authored SVG in Chromium at **2048×2048** and downsamples with Lanczos to **1024×1024**. Pillow, Playwright, Chromium/Edge and local Georgia/Arial fonts are development dependencies only. It fetches no news, fonts or artwork while rendering.

```powershell
python build_cover.py --pass-name C15-H3-FINAL
```

The default renderer variant is **H4**, the cycle's H3 spacing fusion. `--variant H3` reproduces the tighter 31-report candidate; `--variant H2` selects the archived 27-report compact census. These historical renderer names are distinct from the cycle's H1/H2/H3 experiment labels. `CHROMIUM_PATH` can specify another Chromium executable.

The competition runs [`main.ts`](main.ts) with **Node.js 22 and standard libraries only**. It validates PNG structure, dimensions, checksums and the strict local size cap, then copies the committed image to `/output/entry.png` without networking.

```powershell
node main.ts
# Local output override:
$env:MAKEFUN_OUTPUT_DIR = '.makefun-kit/local-output'
node main.ts
```

## Measured evidence

The final PNG is **855,875 bytes**, below the local 900,000-byte limit. SHA-256:

```text
39c122f2d2c96e0fd7b0ee750bab2e45a1b9f4b61877c832842cacdc6a110573
```

Two fresh Chromium processes yield identical bytes. The promoted root image is byte-identical to the reviewed/OCR H3 candidate. The audit covers **199 text elements**, with zero text overlaps, clipping or browser errors, at least 12px final card padding, and zero browser network requests. The lower-list adjustment doubles minimum inter-report separation from **1px to 2px** at 1024px, without reducing type or moving any illustrated card. It does not make the lower text readable at 300px.

The final **43-check adversarial suite** passes. It includes independent region/status partitions, exact symbol primitives and paints, raster sizes and disc/ring centers, full names, malformed and oversized copy, and deliberate mutations of the legend, OFFICIAL geometry, source attribution, geography, names, global labels and font floors. All **8 offline runtime cases** pass on actual Node **v22.23.5**, including two exact output hashes and six corrupt-image rejections. Linux execution remains unverified because Docker cannot connect to its Linux engine.

Blind native-size **Gemini 3.1 Flash Lite OCR recovers 199/199 normalized authored text elements**, with no expected transcript or ledger supplied. An independent sampled-symbol response recognizes all seven requested marks/status families, explicitly distinguishing story 02's diamond from story 03's square, reads briefs 12/17, and returns all six correct legend totals summing to 31. It recognizes CLAIM as hollow but does not count its two rings; the native/raster checks establish those separately. The 300px-only response reads the full date and Sudan lead; whole-image thumbnail readability is not claimed.

**Anti-slop verdict: PASS, severity 0, four advisories, zero external stylesheets.** This checks the authored HTML/SVG wrapper, not news accuracy.

| Guard | Hits | Action | Why it matters |
| --- | --- | --- | --- |
| `row-kicker-eyebrow` | 4 advisory | Retained factual status/headline groups | Required editorial evidence labels; no gating finding or automatic rewrite applies |

Repeatable tests and unedited review responses are in ignored `.makefun-kit/cycle15/`. The final HTML, two PNGs, masters, 300px preview, geometry, manifest and source archive are in `.makefun-kit/layout-audits/C15-H3-FINAL/`. [`upgrade-evidence.json`](upgrade-evidence.json) records the measurements and limits.

```powershell
python .makefun-kit/cycle15/stress.py C15-H3-FINAL
python .makefun-kit/cycle7/runtime.py
```

## Experiment outcome and competitive limits

| Candidate | Reports | Brief type / context / footer | Minimum brief gap | Bytes | Same-rubric local critic |
| --- | --- | --- | --- | --- | --- |
| H0, commit d56c542 | 27 | 18 / 16 / 17px | 8px | 811,277 | 42, preserved identical-image/reference verdict |
| H1, names and complete sentence | 27 | 18 / 16 / 17px | 8px | 812,309 | 65 |
| H2, restored breadth | 31 | 18 / 16 / 17px | 1px | 855,155 | 48 |
| **H3, selected spacing fusion** | **31** | **18 / 16 / 17px** | **2px** | **855,875** | **68** |

The critic uses the unchanged `vision-critic.py` rubric and the same Top #1 image; H0's verdict is reused only after both image/reference hashes match. The selected H3's initial critic call failed 503; its single failed-call retry completed at 68. These scores are local subjective observations, not make.fun rates or proof of a statistically reliable gain.

H3 wins **both order-swapped comparisons against our H0 27-report baseline**, at margin 3 each, on one provider. It loses all four Top #1/#2 comparisons: Top #1 margins 4/4, Top #2 margins 5/4. The H2/H3 spacing preference splits one call each; one response misidentifies the requested last briefs and calls the images identical. **No blind spacing-preference win is claimed**; selection relies on the measured gap increase, complete OCR, corrected copy, broader census and baseline preference. Critic concerns about schematic art/map and information density remain. A few generic critic claims contradict measured features, such as saying there is no date-check or no headline-size distinction; those are not treated as verified defects.

Top #1–#3 were refreshed outside the repository under `G:/kits/news-image-20261127-samples/upgrade-cycle15/`. Their images/code were not incorporated. Their displayed house-image rates are provisional and cannot be compared with our local critic score. Our official score remains unavailable. **The >90 target, two-provider victory and submission-readiness gates are not met.**

Only Gemini completed image reviews. Mistral has no eligible live vision model matching the official pricing filter; Groq returned 403; OpenAI returned 401. Gemini 3.5 requests returned 503/429. Default-model fallback completed H1 and H3 OCR; H2's fallback returned unusable OCR JSON. Failed calls remain unscored. Two Gemini models are one provider.

Current requirements show `transcripts_witnessed.applies == false`; no live recording is required or claimed. The local status read allows submissions, but no bundle, push or submission is made in this cycle. Incoming `make_artwork.py`, `cartography.py` and `opencode-images/` are preserved; their source hashes are checked, and imported rendering helpers match HEAD's AST. **Local commit only.**

## License

Original code, vector art and composition: MIT. See [`LICENSE`](LICENSE). Reported facts remain attributed to their original sources.
