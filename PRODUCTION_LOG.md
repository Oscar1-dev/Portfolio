# Production Log

Dated record of decisions and work.

## 2026-11-27

- Received the brand, logo and navigation amendment, plus Oscar's restatement of the full commission.
  Recorded in `PROJECT_COMMISSION.md`.
- Decision (Oscar): Oscar Senior is the primary identity; Nops stays as a small secondary signature.
- Audited the current header: 8 links, 4 utility buttons and a two-line name; overflows around 800px wide;
  the mark is squeezed out at mid widths.
- Created branch `identity/concepts` from `redesign/nops-reimagined`. Untracked `idk.gpr` and `idk.rep/`
  were present beforehand and are left untouched.
- Approach for concepts: dev-only concept header plus a `?identity=` switcher on real pages, and a dev-only
  `/identity-lab/` route, so the production build is unaffected (to be verified by comparing build output).
- Drafted abstract monogram concepts (offset ring, key, modular OS, one-line OS). **Rejected by Oscar.** He wants
  a single-letter "O" as a glossy app-icon badge (reference: vivid gradient disc, wave bands, glowing rim, white
  bevelled letter, sparkles).
- Drafted four O badges: Ultraviolet (round O), Electric (italic O), Sunset (squircle O), Aurora (slim O).
  **Oscar chose 1 · Ultraviolet.**
- Built `src/identity/badge.ts` (one SVG source, three detail levels: full ≥64px, mid 28–63px, tiny <28px for
  favicons), `src/identity/NewHeader.astro` (five items, Projects link + disclosure dropdown with hover intent,
  search + display-settings popover, mobile sheet, scroll-aware bar) and `src/identity/IdentityDev.astro`
  (switcher, `?identity=o`, favicon swap). Wired into `Layout.astro` behind `import.meta.env.DEV`.
- Checked in the browser: homepage, project page (FEEDBACK) scrolled, dark and light, dropdown, mobile 375px
  sheet (focus moves in, page inert).
- Verified production is unchanged: built before and after into separate folders; 0 served files differ
  (the existing `Mark.astro` uses random mask ids per build, so those were normalised; Astro's
  `data-store.json`/`settings.json` internals excluded).
- Oscar asked to refine the badge before approval ("richer badge", "just better"). v2 of `badge.ts`: chunkier,
  slightly squared O; stacked six-layer extrusion; lit face with edge shading clipped to the letter and a top-only
  highlight; tilted bands in light and dark purples (softer at mid sizes); gradient rim with a dark bezel; two-layer
  glow with a padded viewBox so it is never clipped; curved gloss; glowing four-point sparkles and dots. Compared v1
  and v2 side by side at 200/64/40/32/16px on dark and light, then removed the temporary comparison page.
  Production was not rebuilt this round: the change is confined to `src/identity/`, which only loads in dev.
- **Oscar approved the refined Ultraviolet O as final.** Made it final:
  - `media-src/brand/build.mjs` rewritten to generate every identity file from `badge.ts` (vectors, PNGs,
    deep-violet app-icon tile, 16/32/48 favicon.ico); deletes the retired mark files. Removed its step that would
    overwrite the human avatar with the old disc render.
  - `card.html` redrawn on an ultraviolet ground (no industrial render backgrounds); re-rendered `og.png`, banner and
    both lockups.
  - The new header replaced `SiteHeader.astro`; `nav.ts` is now the single source (`mainNav`, `moreNav`,
    `extraNav`) for header, footer and command palette. Deleted `Mark.astro`, `scripts/header.ts` and the dev-only
    preview files. The homepage contact link uses the badge.
  - Mobile breakpoint lowered to 820px (the five items fit at 800px).
  - Accessibility fixes found by QA: the transparent header now adapts to `.theme-dark` sections beneath it (was
    1.04:1 contrast over the KUSH hero in light theme); keyboard focus entering the header always reveals it
    (WCAG 2.2 focus not obscured); restored the `data-prefs-live` announcement region.
  - `tests/qa.mjs` updated for the new header and extended with Projects-dropdown keyboard checks.
  - Proof: `astro check` 0 errors; `npm run build` OK; no old-mark markup in `dist/`; `npm run qa` 78/78 passed.
  - Wrote `BRAND.md` (badge, detail levels, files, lockup, colour, usage rules, navigation).
- Dropped the separate `/identity-lab/` route: the switcher shows the concept on the real pages, which is what
  Oscar asked for.
- Oscar: "the entire portfolio looks awful". Diagnosed: everything below the header was still the industrial
  Teardown site (graphite, floating logo cloud, grain, seven dense homepage sections).
- Oscar: DISC must be the first thing on the homepage. Read the DISC project's HANDOVER.md and CONTENT-REVIEW.md;
  captured 37 screenshots with `media-src/disc/capture.mjs` (dev overlays and unconfirmed testimonials removed so
  shots match a production build); added `src/content/projects/disc.md`.
- New direction, "Ultraviolet", from the badge: violet-black night and lilac-white day tokens (same token names, so
  every page follows), backdrop reduced to three slow glow fields (logo cloud and grain removed).
- New homepage: `DiscHero` (headline, three verified facts, real desktop + phone screenshots), one-line intro,
  `SelectedWork` (KUSH, NOPS, MINDHOUSE, FEEDBACK, large), "Currently working on" (Experience rewritten: Oscar
  flagged overlapping sticky cards), centred contact card.
- Oscar: logos back as a moving stripe; DISC images too small. Added `LogoStripe` (32 brand-coloured logos with
  names, auto-scrolls left, pause button for WCAG 2.2.2, pauses on hover/focus, still in reduced motion; contrast
  fallback per theme). Hero freed from the 1360px cap: narrow text column, screenshots fill the rest and run off the
  right edge; stripe visible on the first screen at 1800 × 1000.
- Oscar: DISC is **an unofficial concept** by him for better accessibility, not official. Rewrote the hero, homepage
  metadata and `disc.md` accordingly; replaced the "disc.ac.uk" address bar with "Concept redesign"; removed every
  "waiting for DISC sign-off" line. Recorded as a binding rule in PROJECT_COMMISSION.md §10.
- QA: tests updated for the new homepage (DISC first, four selected cards) and made more accurate (focus "obscured"
  now uses hit-testing; Astro's dev toolbar excluded). Selected-work focus ring moved onto the link itself.
- Dev server had to be restarted twice after production builds rewrote `.astro/` while it ran.
- Logo stripe: 58 logos in two rows moving in opposite directions; bigger, bolder names.
- Colour exploration with a dev-only palette picker (Ultraviolet, Midnight, Noir, Plum, Cream, Lavender, then
  Gold Rush, Black on Gold, Neon Night, Electric White). Oscar: gold too yellow (moved to metallic #D4AF37), loved
  Electric White, then said "nvm, we need a genuinely better background overall". Kept Neon Night (dark) and
  Electric White (light) as the token sets for now; palette picker removed. Hard-coded purple accents now come from
  `--brand-grad` / `--glow-*` / `--cta-*` tokens. Fixed the hard edge at the hero's top right (caused by clipping).
- Backgrounds: replaced the blurred blobs with selectable treatments in `Backdrop.astro`: Waves (from the badge's
  wave motif, default), Dot grid with pointer spotlight, Horizon arc, Plain black; dev-only picker `BgDev.astro`.
- Oscar: "a genuinely better logo… just a simple O". Replaced the glossy badge with a bold gradient ring (same
  `oBadgeSvg` API), regenerated favicon, app icons, social card, banner and lockups (cards moved to the neon black
  look). Display-settings button now shows the Linux (Tux) logo.
- QA 76/76; `astro check` 0 errors.
- Studied Oscar's first two reference recordings (editorial site: paper ground with registration dots, particle
  portrait, text scramble, mono annotations, dotted cursor trail, blur-to-focus skills, boot sequence). Proposed a
  translation; Oscar approved: Paper default + Ink toggle; keep only DISC and KUSH; no rebrand ("Ruby.dev" was a slip).
- Removed 13 projects completely (content, images, dead components); the projects page now says there used to be
  more and names the retired projects in small print. Skills frozen in `src/data/skills.json` so every language and
  tool stays listed; capability lines keep their text but only link to live projects.
- New mark: a soft black cat head with white eyes and an iridescent rim (Oscar's reference), in `badge.ts`; all brand
  files regenerated on paper. Header settings button shows Tux.
- Paper & Ink token sets; dot-grid backdrop; serif tried and rejected by Oscar ("make it more readable") -> Inter
  headlines. Boot intro (glyphs assemble into the cat, once per session, skippable, never in reduced motion),
  decode headline, figure annotations, cursor trail with live coordinates.
- QA updated (Paper default, boot intro tests, DISC routes); paper accent colours darkened for 4.5:1 on all paper
  surfaces. QA 71/71; astro check 0 errors.
- Oscar sent two more references (Birkar: WebGL black hole, lens-warped text, walkable 3D letters, bento grid,
  heavy condensed sans, black and cream). Next phase proposed; awaiting Oscar's choices.
- WebGL phase, step 1: built a gravity-lens background (raw WebGL2 shader: magnified dots, warped fine grid,
  iridescent rim ring following the pointer). Oscar: "you gotta remove this". Removed; background back to the CSS
  dot grid. Step 2 kept: section and page titles in heavy condensed capitals (Archivo, wdth 72, weight 800);
  PageIntro now inherits it.
- Oscar: "kinda buggy" (recording) and "put everything on one single page". Bugs found: headline decode re-wrapped
  lines while scrambling; page crossfade showed a ghost copy; hero content faded in late. Fixes: decode moved to
  monospace labels only (no reflow); view-transition crossfade disabled; hero copy no longer waits for a reveal.
- Single page: homepage now holds Hero, logo stripe, intro, 01 About (former About page body, word for word, in
  `AboutBody.astro`), 02 Projects (DISC + KUSH, retired names), 03 Currently working on, 04 Security record (former
  page body in `SecurityBody.astro`), 05 Stack (`SkillsWall`: blurred drifting words that snap into focus with a
  note card), 06 Contact. `SectionHead` gives numbered mono labels with leader lines. Old /about/, /credentials/
  and /projects/ redirect to their sections (`Redirect.astro`). Case studies stay as pages.
- Header: links scroll to sections; at the top of the homepage only the name and tools show, the links fade in
  once you scroll (still in the tab order; focus reveals them). Hide-on-scroll removed.
- QA updated (pages, redirects test, palette test). QA 51/51; astro check 0 errors.
- Oscar: wants Cosmic-level (cosmicenterprises.co) cinematic scroll; free to use Blender. Removed the 3D avatar from
  "Off the clock" (component and files deleted) and the "not affiliated…" clause from the DISC status line.
- Blender film, iterations: (1) "Descent" (cat sculpture, eye, neon tunnel) rejected by me and Oscar as generic.
  (2-3) procedural moorland: sky good, terrain/fog/cat poor. Oscar approved downloading CC0 Poly Haven assets
  (`media-src/fetch-assets.sh`, git-ignored, 44 MB: kloppenheim_06_puresky HDRI, boulder_01, rock_09,
  aerial_grass_rock). (4) `moors.py`: real sky, scanned ground, height fog in valleys, inflated pillow-soft cat
  with thin-film iridescence and glowing eyes. Opening frame sent to Oscar for direction before the full render.
- `FilmHero.astro` built (scroll-scrubbed frame sequence, coarse-to-fine loading, captions with existing wording,
  reduced-motion still frame); not yet wired in, waiting for the final frames.
- Oscar: "not very realistic; mountains not appealing; cat border blurry and badly textured". Fixes in `moors.py`:
  cat rebuilt (edge points snapped exactly onto the outline, quarter-circle profile, Chaikin-rounded ear tips, no
  voxel remesh, subdivision 2, f/8 deep focus, cleaner gloss); terrain gets a ridged-multifractal layer (legacy
  Musgrave) over the broad hills with light smoothing and a slope-based rock/grass material; fog lowered and
  thinned into a cloud inversion with ridgelines rising out. Full 240-frame render (1600x900, ~4 s/frame on the
  RTX 4070 Super), encoded by `media-src/encode-film.mjs` (3.7 MB desktop, 1.4 MB phone).
- `FilmHero` wired in as the homepage opening (h1 "Oscar Senior", intro line, hand-off to DISC); captions moved
  into the open sky; DISC images lazy-load below it. QA updated; 51/51.

## 2026-11-28

- **Film direction reset (Oscar):** the moors film was judged low quality and not jaw-dropping; studied the Cosmic reference frame by frame (calm sunset world → dive through a surface → a second world full of life). Oscar chose **"Into orbit"**: the cat on a rock breaking through a golden sea of cloud, the camera climbs through a high deck into the upper atmosphere, Earth's curve, sunrise line, stars, plus a **live layer** so the picture never freezes. New scene `media-src/blender/skyward.py` (procedural cloud volumes, multiple-scattering sky with animated altitude, scanned rock at mountain scale for distant peaks with aerial-perspective haze). Cat sculpture moved to shared `media-src/blender/cat.py`.
- **Orbit textures:** NASA's eoimages host is unreachable from this machine; candidate source is Solar System Scope's Earth maps (CC BY 4.0, from NASA data). Not downloaded; awaiting Oscar's OK.
- **DISC hero:** browser and phone screenshots now sit side by side (grid) and never overlap.
- **Off the clock:** heading and copy share one centred 44rem reading column; paragraphs stay left-aligned for readability.
- **Cinematic scroll zone:** Skills breakdown, Projects, Currently working on and Security record (`[data-cinema]`) start hidden and assemble with scroll-linked animations (`animation-timeline: view()`): headings clear from blur through a mask, split words rise in sequence, rules draw, cards lift out of depth in staggered order, project images open from a rounded window and settle from zoom. Reverses on scroll up. Technical capabilities and Tools I've used are untouched. Unsupported browsers and reduced motion keep the one-off reveals. QA 51/51.
- **Skyward film approved (Oscar, from seven full-quality stills).** Iterations on the way: camera clip distance (default 1 km hid the whole sea and the far peaks), sun azimuth convention, cloud density shape, volume step limit, camera-only glow shell instead of a volume atmosphere (volume gave blocky artifacts and lit the night side), city-light isolation, planet turned so the camera is over Europe at night facing an eastern sunrise. Cat rebuilt as a curve badge (exact outline, flat face, round rim) after Oscar flagged the inflated version looked broken side-on; the star-shaped glare was a Blender 5.3 default (Streaks) and is now Bloom.
- **Final render settings:** both parts 1600×900, 96 samples, no motion blur, AgX Medium High Contrast. Part one `skyward` 140 frames (ends in an exposure bloom to white), part two `skyward-orbit` 100 frames (opens from white). Joined by `node media-src/encode-film.mjs skyward skyward skyward-orbit`.
- **Skyward live on the homepage.** Full render finished (140 + 100 frames, 1600×900); encoded to 240 WebP frames (5.1 MB desktop, 2.0 MB phone); `FilmHero` now plays `/media/film/skyward`. Captions retimed to the new journey: name over the cat (0–0.2), intro line over the climb (0.24–0.48), the whiteout and the orbit reveal left clear, "Latest work" over the sunrise (0.7–1). Footer credits the Earth textures (Solar System Scope, CC BY 4.0). Old moors frames deleted. Checked in the browser at four scroll points (no failed requests on a clean load); `astro check` 0 errors; QA 51/51.
- **Film quality review (Oscar: washed out, soft, not cohesive).** Diagnosed across the whole pipeline: (1) Blender: shooting into a low sun through thick air washed every frame and turned the glossy black cat yellow; OptiX denoising at 96 samples smeared clouds; 8K whole-globe Earth maps are magnified about 8x at 500 km. (2) Encoding: 1.7 MB renders squeezed to about 24 KB WebP each (70x), which wiped terrain detail, blocked edges and dulled small lights. (3) Browser: 1280 px frames stretched 1.5-3x to fill the screen, plus a 3.5% parallax zoom, plus additive warm motes lifting the haze.
- **Pipeline fixed:** frames now 1920 px AVIF (4:4:4, Lanczos) for desktop and 960 px for phones; zoom cut to 1.5% and parallax halved; the live dots layer removed at Oscar's request (pointer parallax kept). New scenes render with OpenImageDenoise plus albedo and normal guides, 384 adaptive samples, no motion blur.
- **New concept 'Silicon City' (Oscar chose it over 'Light as Data').** Design: `docs/superpowers/specs/2026-11-28-silicon-city-design.md`. Part one `media-src/blender/silicon_chip.py`: macro product shot at true scale, matte-black chip with Oscar's cat laser-etched on the lid (reads as the logo: black cat, lit eyes), silver leads, traces under the mask with faint signal pulses, push into the eye, bloom to white. Part two `media-src/blender/silicon_city.py`: the die as a night city (memory banks, logic districts, stepped core towers with layered facades, trace avenues with pulse traffic), rising to reveal the die ringed by bond pads and gold bond wires. Test stills sent for approval (`silicon-city-stills.jpg`, working file).
- **Silicon City live on the homepage (Oscar approved the stills).** Full render 90 + 150 frames at 1920x1080 (about 9 s a frame). Fixed before rendering: Blender 5 removed `action.fcurves`, so pulse keys were silently easing; new `common.linear_material_keys()` walks the layered action API. Encoded to 240 AVIF frames: 11.2 MB desktop, 4.7 MB phone (a 2x crop is near identical to the raw render). Captions retimed (name over the chip 0-0.18, intro over the avenue 0.42-0.66, 'Latest work' over the reveal 0.84-1). New `focus` prop on FilmHero: on narrow screens the crop follows the subject (the chip sits right of centre), keyed per frame. Earth credit removed (no third-party textures now); Skyward frames deleted (still in git history). Checked at 1600x900 and 375x812, no failed requests; `astro check` 0 errors; QA 51/51.

## 2026-11-29

- **Direction (Oscar):** replace the film with a real-time 3D walkthrough of his own PC: the tower opens, breaks into its parts, a chapter per part with a hover/tap spec card, then reassembles. Models built by Claude (Oscar left the call; licensed models would have needed his purchases and logo removal). Cat boot intro now plays on every page load (QA uses a test-only `boot-skip` flag).
- **Why the film had to go:** each scroll step decoded a new 1920 px AVIF (12-22 ms first draw, ~8 ms cached, against a 16.7 ms frame budget), so scrolling stuttered.
- **Quality checkpoint (approved by Oscar):** motherboard, CPU and GPU shown in the real three.js renderer at 1920x1080. Root causes found and fixed on the way: AgX tone mapping lifted black to ~13% grey (now Khronos PBR Neutral); Blender's anisotropy export rendered brushed metal as white sheets (removed); flat softboxes made hard white reflections (now graded); overlapping boolean cutters collapsed meshes (exact solver now runs with self-intersection); glass base colour is the transmission tint (0.06 rendered opaque, now 0.4).
- **Walkthrough built:** `src/components/PcShowcase.astro` with `src/pc/stage.ts` (renderer: native pixel ratio up to 2, MSAA through the composer, N8AO, PBR Neutral, studio PMREM environment, on-demand rendering, paused off screen, adaptive resolution only when frames run slow), `src/pc/timeline.ts` (pure scroll timeline, tested for continuity), `src/pc/interact.ts` (hover, tap, keyboard list, chapter cards), `src/pc/parts.ts` (Oscar's specs; unknowns marked not confirmed). Portrait screens keep the 16:9 horizontal framing. Fallbacks: reduced motion, no WebGL, model load failure, lost GPU context.
- **Verification:** `npm run test:pc` 26/26; `astro check` 0 errors; `npm run qa` 63/63 (12 new walkthrough checks). Plan: `docs/superpowers/plans/2026-11-29-pc-walkthrough.md`; design: `docs/superpowers/specs/2026-11-29-pc-walkthrough-design.md`.
- **Independent review + fixes:** a fresh reviewer found the fallback parts list showed no specs (now a static spec list), the renderer leaked on client navigation (now fully disposed), adaptive resolution never engaged (now real frame timing, steps 2/1.5/1.25), list buttons announced only numbers (now named), and a late fallback could throw the reader down the page (now anchored). Also: both RAM sticks pick as RAM, context loss during download is caught, sharper fallback still. `npm run qa` 68/68, `npm run test:pc` 27/27.
- **Walkthrough removed (Oscar):** the homepage now opens straight on the DISC latest-work section after the cat boot intro (which plays on every load). No 3D or film on the homepage; `three`, `postprocessing` and `n8ao` are not dependencies. The name stays the page's h1 (visually hidden). The full PC walkthrough (models, renderer, tests) is kept on the local branch `archive/pc-walkthrough` (commit c5fc0eb), not pushed.

## 2026-12-19

- **New flagship project: The Art of the Web (Oscar's request).** The finished exhibition is `lab/show/` in `Desktop\THE ART OF THE WEB` (27 live WebGL2 works, about 8 minutes, no framework or build step); the Next.js app in the same folder is an earlier version and is not what was deployed.
- **Deployment:** pushed to a new private repo `Oscar1-dev/the-art-of-the-web` (branch `exhibition` → `main`); added `vercel.json` (framework off, `node lab/build-show.mjs` copies `lab/show` and its one outside file, the Archivo font, into `dist/`) and imported it into Vercel (team nopsfr's projects) as `the-art-of-the-web`. Local uncommitted film frames in that folder were left untouched.
- **Captures, all from the real site:** `media-src/aotw/stills.mjs` (all 27 works at two moments, title, finale, Making-of; desktop 1920×1200 and phone 393×852 @3x) and `media-src/aotw/clips.mjs` (frame-perfect recordings: the exhibition's clock and timers are stepped 1/60 s per tick so every frame renders at full quality and plays at true speed). Headless Chrome on the RTX 4070 SUPER through ANGLE/D3D11, 165 fps, quality 1.0 throughout.
- **Integration:** a content entry (`src/content/projects/the-art-of-the-web.md`, order -20 so it leads Projects) and one optional `showcase` field in the schema, rendered by `[slug].astro` as an "In use" section (75 s showreel in the cover's window frame, six interaction loops through the existing `SceneMedia`, twelve stills, four phone shots). On the homepage the first card spans the row when there is an odd number of projects (the grid's existing `sw-wide` style). No other component, style or section changed.
- **Verification:** `astro check` 0 errors; QA 51/51; case study scrolled at 1440×900 and 390×844: 22/22 images load, all six loops play, no failed requests, no horizontal overflow.
- **Live and verified (2026-12-20):** the import's first deploy stopped at Vercel's 2FA prompt; the next push to `main` (a README note on what is live) deployed it. `https://the-art-of-the-web.vercel.app/` checked in headless Chrome at 1600×1000 and 393×852: all 27 works render, the Making-of builds 27 spreads, no failed requests or errors, every file served from that host (nothing local). Font cached immutable, files Brotli-compressed, security headers present. It takes about 11 s to become interactive (shader compilation; the same build takes 14 s locally), behind the title screen.
