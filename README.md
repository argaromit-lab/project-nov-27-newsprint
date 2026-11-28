# The Day, Drawn: Friday, 27 November 2026

An original illustrated world-news cover for [news-image-20261127](https://make.fun/bounty/news-image-20261127). The PNG contains **38 sourced stories across seven regional groups**: three leads, ten supporting scenes, and 25 numbered briefs. East Asia includes Southeast Asia; global agency reports are mapped to their reporting headquarters.

The judged artifact is [`entry.png`](entry.png). The offline entrypoint, [`main.ts`](main.ts), validates its PNG signature, complete chunk stream, CRCs, exact 1024×1024 dimensions, and the stricter local size limit of **less than 900,000 bytes**, then writes it to `/output/entry.png`. It uses Node.js 22 standard libraries only and makes no network request.

```powershell
node main.ts
$env:MAKEFUN_OUTPUT_DIR = '.makefun-kit/local-output'
node main.ts
```

## The five fixed zones

The optional local renderer, [`make_artwork.py`](make_artwork.py), authors SVG in an HTML page, renders it in Chromium at **2048×2048**, and downsamples it with Pillow's Lanczos filter. The default `edited-geographic` design uses explicit lead headlines and a world overview with enlarged Europe and East Asia views, implemented in [`cartography.py`](cartography.py). All pictures and simplified map outlines are original vector work; no competitor artwork or source is incorporated.

| Master Y | Content |
| --- | --- |
| 0–340 | Edition date, one-line dek, seven regional pills, six KPI cells, UTC chronology |
| 350–930 | Three leads, each with a 260px dark illustration and a separate text zone |
| 940–1490 | Two rows of five supporting cards, each with a 125px dark illustration |
| 1500–1940 | 38% navy-and-green world map; 62% three-column brief list, #14–#38 |
| 1950–2048 | Date exclusions and the five epistemic labels |

Text has explicit, measured containers. Oversized words and paragraphs fail instead of being silently truncated. Chromium checks every text's `getBBox()` and `getBoundingClientRect()`, compares every pair of text rectangles, enforces card insets of at least 12px, and checks image heights, vertical zones, and a minimum 8px gap before headlines. The render runs in two fresh browser processes and requires identical final PNG SHA-256 hashes.

## The dated source ledger

[`stories.json`](stories.json) is the complete 38-item ledger. Every item carries its ID, regional group, source URL, report date, evidence note, epistemic label and map coordinate. The original thirteen verified selections are retained:

| # | Place | Friday's news |
| --- | --- | --- |
| 1 | Wellington | Official final count: National 40 + ACT 13 + NZ First 12 = 65 of 130; majority needs 66 |
| 2 | New York | S&P 500 +1.60%, Nasdaq +2.31% in Friday's shortened trading session |
| 3 | Hormuz | IRGC tanker-mine account near Ghanem Island, explicitly **unverified** |
| 4 | Shanghai | **CSI 300** +4.2%; this is not the Shanghai Composite's +3.7% |
| 5 | Sudan | Rights-group report: **12 in East Darfur plus 2 in West Kordofan**, 14 total |
| 6 | Kyiv | Zelenskyy's reported response to Trump's “my friend” description of Putin |
| 7 | Tokyo | November core CPI +2.9% year on year; Friday in Japan despite Thursday UTC URL |
| 8 | Mumbai | Sensex down 990 points; Nifty 50 down 277 |
| 9 | Seoul | Six North Korean fishers returned; one chose to stay |
| 10 | North Melbourne | 44–18 AFLW grand-final win and third consecutive premiership |
| 11 | Lusail | Antonelli fastest in Qatar FP1, 0.507s ahead of Russell; not a race result |
| 12 | Belgrade | Student-backed nomination of Radomir Saičić for December 27 |
| 13 | Sydney | ACCC's Black Friday advice to check AI shopping recommendations and sellers |

The 25 briefs cover Taiwan's growth forecast and local campaigns; Germany's budget; the OPEC+ outlook; hunger warnings; the UN's Costa Rica appeal; the Air Force Cloud One report; Spain's campaign; Poland's Palantir deal; Lan Tianli's sentence; Islamabad defence talks; previously unreported US pressure on OPEC members; Sara Duterte; Nigeria; refugee shelters; protected turtles; India's proposed quota bill; river pollution; Niger; South African health-law procedure; Tripura polling; Zimbabwe's proposed cargo hub; the Cairo crash arrest; Durban's mayor; and Cape Town's new committee. Each is traceable to the linked ledger, rather than a rival image.

**Date discipline:** the Kuwait strike, Brussels summit, Thanksgiving storm onset and Khasab mine account are excluded as November 26 events. Ghanem is a distinct Friday report. Later Taiwan and Spanish election results are excluded. Reports or Friday statements about an older incident are written as reports, disclosures, arrests or statements, not as an assertion that the underlying event occurred Friday. Forecasts are visibly labelled; neither a proposed project nor a possible OPEC+ decision is presented as completed.

**UTC chronology:** 14:00 NZDT = 01:00 UTC for New Zealand's official count; Yonhap's 11:21 KST report = 02:21 UTC; the 15:30 Israel-time Hormuz report = 13:30 UTC; NYSE's 13:00 Eastern early close = 18:00 UTC. These distinguish publication times from market-close times. See [New Zealand daylight saving](https://www.govt.nz/browse/recreation-and-the-environment/daylight-saving) and [NYSE holiday hours](https://www.nyse.com/trade/hours-calendars).

## Local build and evidence

For the optional renderer, install Pillow and Playwright in the local Python environment and have Chromium available. On this workstation it uses Microsoft Edge's Chromium executable and the installed Georgia and Arial fonts. `CHROMIUM_PATH` can name another Chromium executable. No local rendering dependency is installed or run in the competition sandbox.

```powershell
python make_artwork.py --pass-name BEST
python .makefun-kit/layout_stress.py BEST
python G:\bounties\vision-critic.py G:\kits\news-image-20261127-top1.png entry.png
```

Each pass stores both master images, both PNGs, a 300px preview, HTML/SVG, all glyph rectangles, geometry results, the stress report and full critic output under the ignored `.makefun-kit/layout-audits/` directory. The stress harness injects missing evidence, invalid dates and coordinates, changed claim status, overflowing copy, clipping and colliding headlines, and verifies rejection.

The public #1–#3 development references are stored outside this repository under `G:\kits\news-image-20261127-samples\`; the #1 critic reference is `G:\kits\news-image-20261127-top1.png`. Their provisional ranking is not a score for this local artifact. External critic feedback is a local design check; provider errors are unscored and the final checkpoint records the actual outcomes, including any unmet >90 target. The current competition uses standard transcripts, without strict recording. No push or make.fun submission is performed in this upgrade.

Four image candidates were compared against the same #1 reference with the unchanged critic prompt and threshold:

| Pass | Groq | Gemini | Mistral | Decision |
| --- | --- | --- | --- | --- |
| H0: coordinate rebuild | 68 | 78 | HTTP 402, unscored | **Selected: highest minimum critic score** |
| H1: larger data type | 58 | 88 | HTTP 402, unscored | Rejected on minimum score |
| H2: scene and map details | 58 | 88 | HTTP 402, unscored | Rejected on minimum score |
| H3: dominant date and map context | 58 | 42 | HTTP 402, unscored | Rejected |

**The >90-per-critic target was not achieved.** The iteration limit was reached; no official make.fun score is claimed. Several reviews incorrectly alleged a cropped date or missing UTC rail; the actual Chromium boxes and screenshots were checked before deciding whether to change those elements. The final renderer and PNG reproduce H0 byte for byte, including its score-linked image. Full reviews and dispositions are saved beside each candidate.

The selected artifact is **690,906 bytes**, SHA-256 `383efac4c7c4ecc552e386aed0480583a7ce25ba78e6e3a87f31edc7ba8b32b8`. Two independent renders match. Chromium audited **297 text elements**, with **zero clipping, zero overlaps, zero console errors**, a **13px minimum illustration-to-headline gap**, and the prescribed five zones. All **17 adversarial layout/data probes** and **8 offline Node image checks** pass. The anti-slop detector reports **PASS**, severity 0, no advisories, no external stylesheets. Evidence for the latest reproduction is in `.makefun-kit/layout-audits/C2-BEST/` and `.makefun-kit/runtime-audit/`.

### Second upgrade cycle

The working tree began at `6121e45`. Live #1–#3 references and the competition's transcript/status metadata were refreshed. The #1 comparison image remained the same. Four additional candidates tested custom news illustrations, a 20px condensed briefing font, stronger map hierarchy, and more vertical map space. The exact critic models, comparison prompt, reference and >90 threshold were retained.

| Candidate | Groq | Gemini | Minimum | Result |
| --- | --- | --- | --- | --- |
| C2-H1: custom scenes and condensed briefs | 62 | 82 | 62 | Rejected |
| C2-H2: larger pins and stronger card labels | 58 | 78 | 58 | Rejected |
| C2-H3: hybrid with original composition | 58 | 88 | 58 | Rejected |
| C2-H4: larger map viewport | 58 | 72 | 58 | Rejected |
| Existing H0 anchor | 68 | 78 | **68** | **Retained** |

**No new visual candidate improved the declared minimum-critic objective; `entry.png` remains byte-identical to the selected anchor. The >90 goal remains unmet.** Every candidate passed the geometry checks; all candidate images, 300px previews, source archives, complete reviews and selection rationale remain under `.makefun-kit/layout-audits/C2-H1/` through `C2-H4/` and `.makefun-kit/cycle2/`. Mistral currently has no live vision model that matches make.fun's current official pricing table; its earlier calls returned HTTP 402. It is unscored. The external critic now checks current pricing eligibility before calling a model.

The retained code change strengthens verification: it audits all 38 marker numbers, circle-to-circle clearance, the complete edition date and all four UTC rail clocks, and records each text's font/size. The final reproduction proves **38 markers**, **4.094px minimum marker clearance**, a complete date and UTC rail, and **17.5px minimum briefing font** at the 2048px master size. Three new stress probes deliberately collide map circles, remove the UTC rail, and remove a marker; each is rejected. This is an audit improvement, not a claimed image-score improvement. The compact machine-readable record is [`upgrade-evidence.json`](upgrade-evidence.json).

The compact briefing text is intended for the native 1024px image. At 300px the date, leads and dominant figures retain priority; all 38 stories cannot be comfortably read at that size within the prescribed zone budget.

The follow-up request to continue until the critics exceeded 90 used the full four-pass limit again. The strongest new candidate scored 62/82, below the retained anchor's 68/78 minimum comparison. The anchor remains the selected image and the repository is clean at the local checkpoint; no push or submission was made.

### Fourth upgrade cycle

Three further measured passes tested larger briefing text (H1), original story-explaining illustrations (H2), and larger metric/headline/summary type with gold lead-story pins (H3). Each candidate was rendered twice and checked against the same refreshed Top #1 image. The comparison image is pixel-identical to the previous reference. Pre-existing uncommitted work was preserved before editing.

| Candidate | Groq Qwen3.8 | Gemini 3.1 Flash Lite | Gemini 3.5 Flash | Decision |
| --- | --- | --- | --- | --- |
| H0 anchor | 88 | 65 | **92** | **Retained** |
| H1: larger briefs | 62 | HTTP 503 | Not called | Rejected |
| H2: explanatory scenes | 58 | 42 | Not called | Rejected |
| H3: hierarchy hardening | 88 | Timeout, then HTTP 503 | 78 | Rejected |

H3 used the critic's existing eligible Gemini fallback after the primary call timed out. H0 was then calibrated once on that exact fallback to obtain a fair comparison: **88/92 for H0 versus 88/78 for H3**. These local model ratings are variable; historical scores from a different model are not an improvement measurement. **The >90-per-critic goal remains unmet.** Mistral has no eligible live vision model matching make.fun's current pricing table and is unscored. The three mutation passes are complete; the selected image remains byte-identical to H0.

The retained upgrade strengthens correctness checks: the SVG carries non-visible dated source evidence, and Chromium verifies all 38 attributions and marker coordinates, brief numbering, evidence badges and ten reporting/uncertainty qualifiers. New probes deliberately remove evidence, replace a source, falsify a marker coordinate, remove a reporting qualifier and remove the unverified-claim badge. The existing working-tree briefing experiment and the new illustrations remain available through `--design large-briefs`, `--design explanatory` and `--design hardened`; the default `--design anchor` reproduces the selected artifact.

Plans, preserved work, every full review and its disposition, renders, profiling and adversarial evidence are in `.makefun-kit/cycle4/` and `.makefun-kit/layout-audits/C4-H0/` through `C4-H3/`. The final reproduction is `C4-BEST`. Runtime checks cover Node **22.23.5** on Windows; Docker's Linux daemon was unavailable, so this cycle makes no Linux execution claim. The image still has 38 stories in seven regions and is 690,906 bytes. No push or submission was performed.

The final checkpoint requires **44 adversarial checks**, **8 offline Node 22 checks**, identical render/output hashes and zero source/geometry errors. Repeat it with `python .makefun-kit/cycle4/verify_final.py` in this development workspace. Final anti-slop verdict: **PASS, severity 0, no advisories, no external stylesheets**. Its initial metadata finding and resolution are recorded explicitly:

| Guard | Hits | Action | Why it matters |
| --- | --- | --- | --- |
| `oversized-number` | 23 | Ran the deterministic fixer; moved machine-readable source evidence into a metadata attribute in the renderer | Numeric article IDs are provenance, so full URLs must survive without being interpreted as displayed copy |

### Fifth upgrade cycle: a clearer geographic overview

The selected image now changes: each lead headline names its setting directly (**NZ coalition**, **US stocks**, **Hormuz**), while enlarged **Europe** and **East Asia** views separate the dense reporting clusters. All **38 markers** appear once, preserving the source ledger's coordinates, alongside the same 38 stories and seven regions. This remains within the fixed 748×440px map allocation at master size.

| Candidate | Groq Qwen3.8 | Gemini 3.5 Flash | Result |
| --- | --- | --- | --- |
| H0: previous image | 62 | 42 | Anchor reproduced exactly |
| H1: explicit headlines | 58 | 88 | Promoted within this cycle |
| **H2: enlarged geographic views** | **88** | **94** | **Selected** |
| H3: larger descriptions and microtype | 88 | 92 | Rejected on lower mean score |

The critics used the same exact preferred models and unchanged comparison prompt for every candidate. **Scores vary:** H0 had scored 88/92 in cycle 4 despite being byte-identical. The cycle-5 scores are local observations, not official leaderboard results or a reliable estimate of winning probability. **The >90-per-critic target remains unmet because Groq scored 88.** Mistral again had no eligible live vision model matching the official pricing table and is unscored. The three planned mutation passes are complete.

The map improvement is independently measurable: minimum marker type rises **13px → 15.5px**, minimum circle clearance **4.094px → 6.015px**, and mean label displacement in the European/East Asian clusters falls **19.765px → 7.297px (63.1%)**. Actual source coordinates are unchanged. The audit checks every marker against its real SVG view rectangle and rejects forged bounds, out-of-frame circles, coordinate changes and incorrect regional placement.

The selected PNG is **709,706 bytes**, SHA-256 `594095bb22e4de5199bfd8d3c0f5979adc50a6ed7777b502f5812f1e255db94c`. Final verification requires **50 adversarial checks**, **8 offline Node 22.23.5 checks**, matching fresh render/output hashes, zero clipping/overlaps/console errors and anti-slop **PASS, severity 0, advisories 0, external stylesheets 0**. Docker's Linux daemon remains unavailable; these runtime checks run on Windows.

Reproduce the selected image with `python make_artwork.py --pass-name C5-BEST`; reproduce this workstation's final verification with `python .makefun-kit/cycle5/verify_final.py`. Use `--design anchor` for the earlier image and `--design refined-geographic` for the rejected H3 experiment. Every full critic review, disposition, hypothesis, source checkpoint and measurement remains in `.makefun-kit/cycle5/` and `.makefun-kit/layout-audits/C5-H0/` through `C5-H3/`; final evidence is in `C5-BEST/`. No push or submission is performed in this upgrade.

## License

Original code, map, illustrations and composition: MIT. See [`LICENSE`](LICENSE). Reported facts remain attributed to their sources.
