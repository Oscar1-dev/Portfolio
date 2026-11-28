# Oscar Senior: Identity System

## The mark (2026-11-27)

**A simple, bold O:** one ring filled with the neon gradient (pink `#ff2ea6` → orange `#ff7a1a` → gold
`#ffc21a`). Oscar replaced the glossy Ultraviolet badge with this: "just a simple O logo". One source of truth:
[`src/identity/badge.ts`](src/identity/badge.ts) (`oBadgeSvg`, kept under its old name so every caller still works).
Every file below is generated from it by `node media-src/brand/build.mjs`.

- Geometry: 64-unit grid, ring centre 32/32, stroke 12 (14 at favicon sizes so it stays crisp at 16px).
- It keeps its gradient on every background; never recolour, outline or add effects to it.
- Minimum size: 16px.

### Files

| File | Use |
|------|-----|
| `public/brand/o-badge.svg`, `o-badge-mid.svg`, `o-badge-tiny.svg` | Vector mark |
| `public/brand/o-badge-512.png`, `o-badge-1024.png` | Transparent PNGs |
| `public/brand/icon-512.png`, `apple-touch-icon.png` | App icons (ring on a near-black tile) |
| `public/favicon.svg`, `public/favicon.ico` | Browser tab |
| `public/og.png`, `public/brand/banner.png`, `logo-dark.png`, `logo-light.png` | Social card, banner, lockups (`media-src/brand/card.html` via `render-cards.sh`) |

## Header icon

The display-settings button (top right) shows the **Linux (Tux) logo** from simple-icons, at Oscar's request. Its
accessible name stays "Display settings".

## The lockup

**Badge + "Oscar Senior" + "nops".**

- **Name:** Archivo, weight 750, width 105, letter-spacing −0.015em to −0.025em, sentence case.
- **Signature:** "nops" in IBM Plex Mono, lower case, about 0.6× the name's size, muted
  (`--text-3` on the site). It sits top-right of the name in the header and below it on cards.
  **Nops never competes with the name:** never larger, never the same weight, never on its own as the brand.
- **Spacing:** the gap between badge and name is about 0.3× the badge's diameter (12px at 40px).
- **Clear space:** keep at least half the badge's diameter free on every side of the lockup.

## Colour

Night (default when the visitor's system is dark): **Neon Night**, near-black `#08060a` with neon pink, orange and
yellow light. Day: white with the same neon accents (Oscar later said Electric White wasn't the direction; the light
theme stays available through the toggle until the final palette is settled).

| Token | Night | Role |
|-------|-------|------|
| `--ink-0` | `#08060a` | Ground |
| `--brand-grad` | pink → orange | Small accents (current page, "now" markers) |
| `--cta-bg` / `--cta-fg` | `#ff2ea6` / `#12000a` | Primary buttons |
| `--foil` | pink → orange → yellow | The one headline accent |

**Background treatment: being chosen.** `Backdrop.astro` offers Waves (default), Dot grid, Horizon and Plain black;
a dev-only picker (`src/identity/BgDev.astro`, `?bg=`) switches between them on the real pages.

## Usage rules

Do:
- Use the generated files or `oBadgeSvg`; regenerate with `build.mjs` after any change.
- Give the O clear space of at least half its diameter.

Don't:
- Stretch, outline, recolour or add effects to the O.
- Put any other icon beside the name, or set "Nops" as the primary name.
- Revive the retired disc-and-slots mark or the glossy Ultraviolet badge.

## Navigation

Five items, one source: [`src/data/nav.ts`](src/data/nav.ts) (`mainNav`). Projects is a link plus
a separate disclosure button for the featured-projects dropdown. Cybersecurity and Journal live in
the footer and command palette (`moreNav`); Quotes and APIs are palette-only (`extraNav`).
