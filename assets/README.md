# Asset kit: how to re-render

The PNGs committed here were reduced to a 256-colour palette to keep the repo small. Everything here is generated from HTML + [rough.js](https://github.com/rough-stuff/rough) (seeded, so output is deterministic). Needs Node 22 and Playwright's Chromium.

```bash
cd assets
npm install                       # roughjs + playwright (local only)
npx playwright install chromium   # only if Playwright says the browser is missing

node render.mjs                   # all images
node render.mjs hero              # hero-light/dark + hero-zh-light/dark
node render.mjs flow icon ledger-demo
```

Names accepted by `render.mjs` are prefixes of: `hero-light`, `hero-dark`, `hero-zh-light`, `hero-zh-dark`, `flow`, `flow-dark`, `icon`, `ledger-demo`, `ledger-demo-dark`.

## Files

| File | Size (px) | Source |
|---|---|---|
| `hero-light.png`, `hero-dark.png`, `hero-zh-light.png`, `hero-zh-dark.png` | 1678 x 720 (839 x 360 design, x2) | `src/hero.html?lang=en/zh&theme=light/dark` |
| `flow.png`, `flow-dark.png` | 1678 x 600 (839 x 300, x2) | `src/flow.html?theme=...` |
| `icon.png` | 1024 x 1024 | `src/icon.html` |
| `ledger.png`, `ledger-dark.png` | 1678 x ~2270 | `node render-ledger.mjs src/ledger-excerpt.md` (6 real rows from the example run) |
| `ledger-demo*.png` (not committed) | 1678 x 1656 | `src/ledger.html` (DEMO rows) |

Shared code: `src/lib.js` (seeded rough.js helpers, characters, palette), `src/vendor/rough.js` (MIT), `src/fonts/` (see below). Tweak colours in `PAL` at the top of `src/lib.js`.

## Render a real ledger

```bash
node render-ledger.mjs path/to/ledger.md                   # -> path/to/ledger.png (light)
node render-ledger.mjs path/to/ledger.md out/ledger.png --dark
node render-ledger.mjs ledger.md out.png --title "EU battery rules" --subtitle "Run 2026-12-10"
```

The script reads the first markdown table that has a claim column. Recognised headers (case-insensitive, English or Chinese):

| Meaning | Header names |
|---|---|
| claim text (required) | `claim`, `statement`, `assertion`, `断言`, `声明` |
| verdict | `verdict`, `status`, `result`, `判定`, `结论`, `裁决`; values `KEEP` / `FIX` / `KILL` (also `留` `改` `毙`, check or cross emoji) |
| reason / correction | `reason`, `note`, `correction`, `fix`, `comment`, `原因`, `修正`, `说明`, `理由` |
| source | `source`, `url`, `link`, `出处`, `来源` (shown as host and path) |

If there is no verdict column, a claim wrapped in `~~strikethrough~~` is treated as KILL and everything else as KEEP. Pass `--demo` to stamp the "DEMO · placeholder rows" label; leave it off for real data.

The page grows with the number of rows. For a ledger longer than about 25 rows, render several pages or embed the PNG only as a preview and link to `ledger.md`.

## Fonts (vendored in `src/fonts/`)

| Font | Use | License | File |
|---|---|---|---|
| Excalifont (Excalidraw, based on Virgil/Klee-style hand) | all Latin text | SIL OFL 1.1 (notice and license text in `Excalifont-OFL-notice.txt`) | `Excalifont-Regular.woff2`, the Latin unicode-range slice from the Excalidraw repo, 212 glyphs |
| LXGW WenKai Medium (v1.530) | Chinese tagline, ledger rows with Chinese | SIL OFL 1.1 (`LXGWWenKai-OFL.txt`) | `LXGWWenKai-Medium-subset.woff2`, subset to GB2312 + ASCII + common punctuation (6,700+ chars, 1.6 MB) |

Both are real downloads; no fallback font was needed. Characters outside GB2312 (rare hanzi) would fall back to a system font. Re-subset from the full TTF if you need them.

## Using the images in the README

```html
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.png">
    <img alt="cite-or-die: research agents that cite, or die" src="assets/hero-light.png" width="100%">
  </picture>
</p>
```

Swap in `hero-zh-*.png` for the Chinese README.
