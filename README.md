# The Day, Drawn

An original one-page visual account of **Friday, 27 November 2026**, drawn from news reported that day. Run `node main.ts` in the make.fun sandbox; it copies the committed illustration to `/output/entry.png` without network access or third-party runtime dependencies. Locally, `MAKEFUN_OUTPUT_DIR=out node main.ts` writes `out/entry.png`.

The committed PNG is the judged artifact. `make_artwork.py` is its original, optional Pillow-based offline renderer; the sandbox does not run it. The entrypoint checks the PNG signature, dimensions, and 1 MiB size limit before writing the file.

## Date-checked story ledger

- **Kuwait:** Two Italian technicians were killed in a strike on an air-defence site; Kuwait blamed Iran and Tehran denied involvement. The attribution remains disputed. [Al Jazeera, 27 Nov](https://www.aljazeera.com/news/2026/11/27/iranians-killed-in-kuwait-why-is-iran-denying-responsibility).
- **Brussels:** EU leaders ended budget negotiations without agreement; AP reported that the proposed €45 billion Ukraine loan remained unresolved after more than 12 hours of talks. [Associated Press via PBS, 27 Nov](https://www.pbs.org/newshour/world/a-ukraine-loan-is-in-limbo-after-eu-budget-talks-stall-leaders-will-try-again).
- **U.S. East Coast:** Friday-morning nationwide outage reports put the number of electricity customers without power above 800,000. The cover dates the changing national outage tally, not the earlier announcement about moving the Macy’s parade. [PowerOutage.us tally reported by Sputnik, 27 Nov](https://sputnikglobe.com/20261127/power-outage-affects-over-800000-americans-after-storms-hit-on-thanksgiving-1125151953.html).
- **New Zealand:** The Electoral Commission’s Friday final count left the governing bloc on 65 seats in a 130-seat parliament, one short of a majority. [RNZ, official results, 27 Nov](https://www.rnz.co.nz/news/election-2026-results).
- **Shanghai:** Reuters reported a 4.2% rise in the Shanghai Composite on Friday, its biggest one-day gain since October 2024. That figure is the Composite’s, not the CSI 300’s. [Reuters, 27 Nov](https://www.reuters.com/markets/europe/china-stocks-shoot-up-after-beijing-vows-support-2026-11-27).

**Date check:** A Ukraine power-grid warning and Iran’s tanker-and-mines account were published on 26 November; news that the Macy’s parade would move to Saturday had already been published on 25 November. The image flags these as earlier reports rather than presenting them as fresh events on Friday the 27th. The full article and reporting times are in the linked sources above and [CBS News, 25 Nov](https://www.cbsnews.com/news/macys-thanksgiving-day-parade-postponed/).

## Rebuild and verify

`python make_artwork.py` renders the original vector-and-type cover to a deterministic PNG with Pillow. The entry itself requires only Node.js 22’s standard library. Confirm the program is deterministic with `node main.ts` in two clean output folders and compare the resulting PNG SHA-256 hashes.

## License

The original illustration and code are provided under the MIT License. See [`LICENSE`](LICENSE).
