# The Day, Drawn - Friday, 27 November 2026

**Current edition: cycle20 / H7 / requested copy repair.** The PNG and source
now contain **31 reports:11illustrated stories and20briefs**, with10region chips
covering28reports and3separately disclosed GLOBAL reports. The lower text stays
at **20px headlines /17px context, status and sources /20px footer**, in
normal-width Arial. These are font sizes at the native1024px image size.

The card stack releases **61px of native vertical space**: the lead row changes
from240to207px and each support row from140to126px. Complete brief blocks are
balanced into6/7/7entries. The redundant lower guide line is removed, and the
map/sidebar becomes slightly narrower to preserve complete20px headlines.
The eleven scenes, map-story links,65/130seats,12+2Sudan units and44/18score
ratio remain. No smaller brief font, condensed face or clipped headline is used.

Publisher count and evidence status are separate. **04prints2OUTLETS · CLAIM**;
**15prints1·OFFICIAL**, with **DW** visible. Counts name
distinct credited publishers; quoted agencies and syndicated mirrors are not
extra outlets. A primary publisher counts as a source. Counts do not prove a
claim. Evidence uses the first matching category in this order:
FORECAST, CLAIM, OFFICIAL, CONFIRMED, ON RECORD, REPORTED. Primary certification
requires an inspected record; independent reporting is distinct from merely
repeating an allegation. CONFIRMED now requires two independent outlets;
CLAIM may still have multiple outlets when the underlying allegation is unverified.
The census is4/3/5/3/6/10in that precedence order, which sums to31.

Visible copy now spells **Lusail, Qatar**, **12 E. Darfur** and **2 W. Kordofan**
in clear title case. Story12 credits **Al Jazeera**, and every brief uses the
same compact `count-STATUS` format. Story28 retains **Reported 27 Nov; seizure earlier**.
Exact-copy guards cover all five reported defects.

Costa Rica is now31and explicitly prints **COSTA RICA · LAT AMERICA**, the appeal
to let Francesca Albanese in, and her UN Palestine rapporteur role. The NHI
account is now19and reads **South Africa: court rejects NHI process challenges**,
with **Other constitutional suits remain**. It does not describe every
constitutional case as concluded.

The footer now restores a boxed **DATE CHECK · 27 NOV 2026** and an exclusion line.
The turtle account28prints **Reported 27 Nov; seizure earlier**. Incident-day
abbreviations have been removed from the source/status slot. REPORTED keeps
**#161616** source ink. Current raster samples were inspected; Windows LCD
antialiasing creates colored edge pixels, which are not represented as a new
status color or recolored. Source-ink checks and measured near-black raster
medians are retained in the evidence.

| Current local check | Result |
|---|---|
| PNG |1024×1024;896,558bytes; two identical render hashes|
| Geometry |210text elements; zero text overlaps/clipping;12px horizontal card padding|
| Census |31reports,20briefs,11scenes; status and publisher columns reconcile|
| Focused/adversarial suite |5/5 requested copy mutations rejected; clean render passes|
| Runtime |Two Node v24.15.0 outputs match the final PNG byte for byte|
| Offline renderer |Zero HTTP requests and browser errors|
| Blind OCR |Not rerun for this precision-only repair; no score is claimed|
|300px review |Full date and dominant Sudan lead read; complete small text at300px is not claimed|
| Local visual critic |Not rerun for this precision-only repair|
| Top1/Top2 comparison |Not rerun; no competitive win is claimed|

The cycle20 copy-guard, render and offline-output checks are reproducible with
`python .makefun-kit/cycle20/stress.py`.

OCR is a string-presence measurement, not a character-accuracy score or proof
that every repeated occurrence was independently located. The single full-page
OCR call timed out in the prior cycle. This repair makes no new OCR claim and
does not reuse the prior response.
Only Gemini could complete reviews: Mistral has no eligible live vision model,
Groq returns403and OpenAI401. **This is a verified local repair, not a demonstrated
competitive upgrade or a submission-ready entry.** The critic's advice to
shrink secondary text conflicts with the requested size floor and is not applied.

**Anti-slop verdict: PASS; severity0; zero gating findings;3advisories; zero
external stylesheets.**

| Guard | Hits | Action | Context |
|---|---|---|---|
|`row-kicker-eyebrow` (advisory)|3|Retained|The detector groups evidence labels and news headlines as list eyebrows; the requested editorial status/headline information is intentional.|

Rebuild with `python build_cover.py --pass-name C20-H3-FINAL`. H7is the default.
Development requires Pillow, Playwright, local Chromium/Edge, Georgia/Arial and
`zopfli`. Zopfli recompresses identical PNG scanlines without changing a pixel;
The 896,558-byte PNG is raster-identical to its precompression render.
The shipped `main.ts` still uses only Node22standard libraries and copies the
validated PNG offline; it does not need the development renderer dependencies.

Current PNG SHA-256:

```text
63969f00a895fd5541cd158d287b5a2887c358848b9ae143c40e91d2f66d1a27
```

Local logs/tests/reviews are in `.makefun-kit/cycle18/` and `.makefun-kit/cycle20/`;
the current render, geometry, masters and source archive are in
`.makefun-kit/layout-audits/C20-H3-FINAL/`.
The live requirements show `transcripts_witnessed.applies=false`; no recording
is required or claimed. Incoming `make_artwork.py`, `cartography.py` and
`opencode-images/` are preserved and excluded from the repair commit. Imported
helper ASTs match their committed versions. No push, bundle or submission occurs.

## Archived cycle16 notes (superseded by the current edition above)

Original illustrated news cover for [news-image-20261127](https://make.fun/bounty/news-image-20261127). [`entry.png`](entry.png) now prints **27 reports: 11 illustrated stories and 16 briefs**, across **10 region chips plus 3 separately disclosed GLOBAL reports**. The unchanged 38-story research archive is [`stories.json`](stories.json); [`issue.json`](issue.json) records the printed selection, IDs, counts, source checks and archived editions.

Cycle16 implements the user's requested larger lower text, uniform CONFIRMED mark, explicit Costa Rica/NHI accounts and labelled North Melbourne score. It uses the expressly authorized16-brief fallback. **The type and raster measurements improve, but the local reading/editorial reviews prefer the prior31-report image. This is a requested repair, not a demonstrated competitive upgrade or a submission-ready entry.**

## Changes and measured type

| Native1024px measure | Baseline448b995 | Current image |
| --- | --- | --- |
| Printed stories / briefs |31 /20|27 /16|
| Brief heading font |18px|**20px**|
| Context/status/source font |16px|**17px**|
| DATE CHECK / KEY font |17px|**20px**|
| Minimum dark ink: heading / context / footer |13 /11 /15px|**14 /12 /16px**|
| Minimum inter-report gap |2px|**4.5px**|
| CONFIRMED filled square |10px|**12px**|

Font size is the SVG type size after the2048px master is reduced to1024px. Raster ink height is measured separately by occupied dark rows inside each text box. These figures concern the actual image, not an application's display zoom. Briefs, status lines and footer use normal-width Arial. Other page text retains the existing13px minimum; the rest of the page is not globally enlarged.

- **CONFIRMED:** one shared, fully filled square primitive is used in the legend, cards03/06 and briefs12/15. The baseline source already used a filled rectangle; a ticked checkbox was not reproduced. This cycle enlarges that square from10px to12px in every zone and explicitly rejects hollow/ticked substitutions. Every sampled raster interior is entirely neutral dark ink. OFFICIAL remains a diamond, ON RECORD a cross, REPORTED a disc, FORECAST a strip and CLAIM hollow double rings.
- **Costa Rica, now brief23:** “UN urges Costa Rica / to let Francesca Albanese in”, followed by **UN Palestine rapporteur** and the status/source. UN News's full27November report confirms the Friday appeal to permit her entry after Thursday's denial. The printed meaning is physical entry permission. Costa Rica remains the sole **LAT AMERICA** report.
- **South Africa, now brief16:** “SA court rejects pleas / NHI process; others remain”. The expanded key defines **National Health Insurance**. eNCA's noon article and evening roundup confirm rejection of the process/public-consultation challenges while broader constitutional cases remain. The item does not assert a comprehensive endorsement of the law. This replaces the former brief31's unexplained “process win”.
- **North Melbourne, card10:** two bars share a zero origin and have the actual44:18 length ratio, with separate visible **44** and **18** labels. The unrelated goal-post decoration is removed. The existing44–18 score and third-title headline remain.
- **Selection:** the four extra Spain/Taiwan campaign and Niger/Nigeria conflict briefs are removed, as authorized. All ten geographic bands, three GLOBAL reports and24internal fields remain. Brief reading order is rebalanced into5/6/5 entries so the complete Serbia/NHI accounts and Costa Rica role have room. The eleven illustrated card rectangles and map-pin IDs are unchanged.

The six status totals are **CONFIRMED4 + OFFICIAL4 + ON RECORD6 + REPORTED8 + FORECAST4 + CLAIM1 =27**. The ten region chips sum to24: North America2, Latin America1, North Africa1, sub-Saharan Africa3, Europe5, Middle East2, South Asia1, East Asia4, Southeast Asia2 and Oceania3. Three separately labelled GLOBAL reports bring the census to27. No reader-uncheckable field count is printed.

The dominant attributed Sudan lead, its12+2=14 units, the130/65 New Zealand chamber, honest market scales, full date and UTC links are preserved. Lead-priority assumptions remain disclosed in `issue.json`.

## Rebuild and offline runtime

```powershell
python build_cover.py --pass-name C16-H2-FINAL
```

[`build_cover.py`](build_cover.py) defaults to renderer variant **H5**, the selected20/17/20px fallback. H4 is the earlier31-report layout with the common copy/glyph/score repairs; H2/H3 retain their earlier edition layouts. The H6 typography trial is retained only as a rejected preflight experiment: it cannot fit complete headlines and must not be treated as a valid deliverable.

The renderer draws an authored SVG in Chromium at2048×2048 and downsamples with Lanczos to1024×1024. Pillow, Playwright, local Chromium/Edge and Georgia/Arial fonts are development dependencies only. No network request occurs while rendering. `CHROMIUM_PATH` can select another local browser.

[`main.ts`](main.ts) runs on **Node22, standard libraries only**. It validates the committed PNG's dimensions, chunk boundaries, checksums and end marker, then copies it without networking to `/output/entry.png`.

```powershell
node main.ts
# Optional local output:
$env:MAKEFUN_OUTPUT_DIR = '.makefun-kit/local-output'
node main.ts
```

The PNG is **861,881 bytes**, below the local900,000-byte cap, with SHA-256:

```text
04293d239be116357e69ea72b9f3d45bbc456ef23ad202ed017650733c0b4f62
```

## Verification and limits

The final image is byte-identical to the reviewed H2 image and to both fresh Chromium renders. **195 text elements** pass geometry checks with zero text overlaps/clipping, at least12px final card padding, zero browser errors and zero browser network requests. All **43 focused adversarial checks** and **8 runtime cases** pass on Node **v22.23.5**, including two identical output hashes and six corrupt-image rejections. Checks cover real raster sizes and filled glyph interiors, exact census, source IDs, entry meaning, remaining NHI cases, score ratio/labels, deliberate mutations and malformed/oversized copy without shrinking type. Docker's Linux engine is unavailable; Linux execution is unverified.

Blind Gemini3.1 review identifies **all five sampled CONFIRMED marks as filled squares**, reads44/18 and picks44 as the longer bar, transcribes both clarified accounts including Albanese's role, and returns the six correct legend counts summing to27. A300px-only response reads the full date and Sudan lead. Complete small-text readability at300px is not claimed.

**Full-page OCR remains unverified.** The195 expected text elements are a geometry count, not an OCR recovery score. Gemini3.1 and3.5 full transcription calls returned503; a catalog-listed, officially priced2.5 fallback returned404. Failed calls are unscored and no195/195 result is invented. The prior image's199/199 result is not reused for this changed image.

**Anti-slop verdict: PASS, severity0, zero findings/advisories, zero external stylesheets.** This scans the authored HTML/SVG wrapper; it does not establish news accuracy or visual superiority.

| Pass | Result | Bytes | Same-rubric local critic |
| --- | --- | --- | --- |
| H0,448b995 |31reports;18/16/17px; exact anchor |855,875|68, preserved identical-image/reference verdict|
| H1 |31reports; clarified accounts, larger solid glyph and labelled score |855,704|42|
| **H2, selected** |**27reports;20/17/20px; larger actual ink and4.5px minimum gap** |**861,881**|**48**|
| H3 |22/18/20px trial rejected before rendering:14complete lines exceed their fixed widths |No valid PNG|Unscored|

The unchanged `vision-critic.py` rubric gives the selected image48/100. The H0 verdict is reused only after matching both candidate and Top1 image hashes. Local scores are subjective observations, not make.fun rates or a statistically reliable improvement. The selected image loses all four Top1/Top2 comparisons, both editorial comparisons against H0, and both lower-reading comparisons against H0. The last two responses still transcribe the repaired accounts but prefer H0's perceived sharpness. Their overlap, upscaling and incorrect-story-count assertions are not reproduced: native geometry has no text overlaps, both images use the same2048-to1024 pipeline, and the actual census is27. These negative preferences remain recorded; no readability-preference win is claimed.

Only Gemini completes image reviews. Mistral has no eligible live vision model matching the official pricing filter; Groq returns403 and OpenAI401. Two or three Gemini models are one provider. **The>90 critic target, full OCR gate and two-provider victory are not met.** Top1–3 were refreshed outside the repo under `G:/kits/news-image-20261127-samples/upgrade-cycle16/`; none of their images/code is incorporated. Their displayed house-image rates are provisional, not final field win rates. Our official score remains unavailable.

Repeatable tests, unedited review responses, unscaled lower-zone crops and gate/status reads are in ignored `.makefun-kit/cycle16/`. Final HTML, masters, both PNGs, geometry, manifest and source archive are in `.makefun-kit/layout-audits/C16-H2-FINAL/`. [`upgrade-evidence.json`](upgrade-evidence.json) records the measurements and failures.

```powershell
python .makefun-kit/cycle16/stress.py C16-H2-FINAL
python .makefun-kit/cycle7/runtime.py
```

Live requirements show `transcripts_witnessed.applies=false`; no recording is required or claimed. Incoming `make_artwork.py`, `cartography.py` and `opencode-images/` are preserved. Source hashes and imported-helper AST parity are checked. No transcript bundle, push or submission is made. **Local repair commit only.**

## License

Original code, vector art and composition: MIT. See [`LICENSE`](LICENSE). Reported facts remain attributed to their sources.
