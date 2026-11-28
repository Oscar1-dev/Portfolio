# Project Commission: Oscar Senior Portfolio

The binding specification for the portfolio redesign. Consult this before every milestone.
Oscar has final approval over every major creative decision.

> **Source note.** The original master commission and early amendments were given in earlier
> conversations and are not stored verbatim in this repository. Oscar restated them as
> established requirements on 2026-11-27; that restatement is recorded below together with
> the full brand/navigation amendment received the same day. Later amendments are appended
> in date order. Nothing here is to be re-asked of Oscar.

## 1. Commission scope (established)

A complete, final major redesign of Oscar's personal portfolio at a £1,000,000-class
creative and engineering standard. Premium quality comes from excellent decisions, original
work and exceptional execution, not from adding effects. Explore, compare, critique, refine.

Includes:

- Completely new visual identity and original logo design.
- Redesigned minimal navigation.
- Original colour and typography systems.
- Custom graphics and artwork; original images and visual assets.
- Professional video production.
- Sophisticated animations and transitions (never slowing navigation down).
- Real project showcases, each verified project with its own presentation.
- DISC website case study.
- Projects dropdown and dedicated project pages.
- WCAG 2.2 AA accessibility.
- Performance and responsive testing.

### Explicitly rejected

- Generic AI-generated website aesthetics.
- Industrial themes. (The current "Teardown / machined steel / graphite" direction is in this category.)
- Generic dark palettes.
- Excessive information.
- Template-like layouts.

## 2. Brand identity and logo (amendment, 2026-11-27)

- The current logo (disc with two slots, `src/components/Mark.astro`) is disliked and must be
  **completely replaced**, not resized, recoloured or modified.
- **Oscar Senior is the primary identity. Nops is retained as a small secondary signature**
  and must never compete with his name.
- Starting points: Oscar Senior, Oscar, OS monograms, distinctive geometric forms, custom
  typography, bespoke symbols, subtle technical references. Starting points, not restrictions.
- Explore **at least four genuinely different original concepts** before selecting. Not font
  variations, not generic monograms.
- The final logo must: be recognisable and distinctive; work at small sizes; work on different
  backgrounds; have proper light and dark treatments; work as a favicon; work in the
  navigation; ship as SVG plus other required formats; integrate with the identity.
- Never: generic cybersecurity shields, circuit-board symbols, stock icons, predictable
  AI-generated monograms, or a random icon beside the name.
- Build a coherent identity system: typography, spacing, logo variations, colour applications,
  usage rules. It should feel professionally commissioned.

## 3. Navigation (amendment, 2026-11-27)

- Redesign the entire navigation experience: minimal footprint, excellent typography, balanced
  alignment and proportion, sophisticated interaction and hover states, clear keyboard focus,
  responsive desktop and mobile, no decorative clutter, no dashboard feel, no generic floating
  pill unless it truly suits the design. It must belong to the site, not sit on top of it.
- Exactly five items: **Home, About, Projects, Currently working on, Contact.**
- **Projects** has a properly designed dropdown plus a dedicated overview. No per-project
  top-level items.
- **Currently working on** may first link to the existing homepage section (`#experience`),
  provided that section is redesigned appropriately.
- Journal, Cybersecurity, Quotes and APIs must not clutter the main navigation; audit whether
  they are worth keeping elsewhere.
- Theme, motion and search controls: discreet, without sacrificing accessibility.
- Considered motion, smooth dropdowns, designed active states, intelligent mobile nav, keyboard
  and screen-reader accessibility, appropriate scroll behaviour.

## 4. Logo and navigation are designed together

Treat logo, navigation, typography, colour and identity as one system. Present concepts in
context, in real website layouts: homepage, project pages, mobile, different background
treatments, different scroll positions, light and dark.

## 5. Concept presentation (2026-11-27)

- Concepts must run in the local website, not be described.
- A development-only identity lab and concept switcher are acceptable, showing concepts in real
  layouts: header, homepage, project page, mobile navigation, varied backgrounds, light/dark.
- Present alternatives with design reasoning; Oscar approves a direction before it is final.
- Do not start the wider redesign or overwrite the existing design while presenting concepts.
- Once approved, the old logo is completely replaced everywhere.

## 6. Projects system (established)

- ONE Projects navigation item with a dropdown and a dedicated overview.
- Audit every project against actual source, repositories, deployments and visual references.
- Remove unverifiable projects according to the original removal policy.
- **Morrow must be removed completely.**
- **DISC must be added** as a genuine project.
- **Velnqo must be investigated** as a genuine project, including locating its previous
  media/video production.
- Never invent projects or evidence.

## 7. DISC website (established)

- Running at `http://localhost:3000/`; source at `Documents\DISC Website`. Permission given to
  inspect it. Do not ask Oscar to explain it again. If it stops responding, investigate the
  server before declaring it unavailable.
- Required: open and inspect real pages and functionality; capture genuine screenshots
  (desktop, tablet, mobile); record real browser footage; pick the best sections to showcase;
  produce original supporting artwork; produce a professionally edited DISC case-study video;
  save all references and production assets locally; add DISC to the Projects system.

## 8. Velnqo video reference (established)

Locate the Velnqo media video Oscar made with Claude (or its production files). Use it to
understand the expected standard of motion design, composition, transitions and editing.
A quality reference, not a template to copy.

## 9. Workflow rules (established)

- Maintain full commission context; consult this file before each milestone.
- Keep `PROJECT_ROADMAP.md`, `ASSET_INVENTORY.md`, `PROJECT_VERIFICATION.md`,
  `PRODUCTION_LOG.md` up to date.
- Don't re-ask for information already supplied. If something is genuinely inaccessible or
  ambiguous, state the precise limitation and ask only what is necessary.
- Preserve existing work: check Git status, use a safe branch, no destructive changes.
- Never claim production is unchanged or work is preserved without verifying it.

## 10. Amendments, 2026-11-27 (later)

- **DISC leads the homepage.** It is Oscar's most recent work and must be the first thing shown when the site loads.
- **DISC framing (binding).** The DISC website is **Oscar's own unofficial redesign concept**, made to show better
  accessibility standards. It is **not official**: not commissioned, endorsed or published by DISC. Every mention on
  the site (hero, project page, cards, metadata) must say so, and nothing may imply a client relationship, a launch
  or a DISC sign-off process.
- The DISC screenshots on the homepage must be large.
- **Technology logos:** bring back the languages and tools logos as a full-width stripe that moves left on its own
  (no scrolling needed to see it move).
- The whole portfolio must reach a far higher visual standard; the earlier industrial site was rejected outright.
