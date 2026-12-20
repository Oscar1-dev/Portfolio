# Project Verification

Each project is checked against source, repositories, deployments and visual references before it
stays on the site. Full audit runs in milestone 4; this records what is known so far.

| Project | Evidence | Status |
|---------|----------|--------|
| DISC Website Concept | Running at localhost:3000; source at `Documents\DISC Website` (Next.js 16); facts from its HANDOVER.md test record | **Added** 2026-11-27 as Oscar's unofficial concept, not an official DISC site. Screenshots show DISC's logo, photos of interns and intern-made films: confirm DISC is comfortable before the portfolio is published. |
| Velnqo | Mentioned in `src/data/experience.ts`, hero and about copy as Oscar's CSO role | Investigate as a project |
| Morrow | No reference in `src/` on branch `identity/concepts` (grep, 2026-11-27) | Remove completely; confirm nothing remains in content, media or public assets |
| Existing 14 entries in `src/content/projects/` | Not yet audited | Milestone 4 |

## Secondary pages audit (2026-11-27)

| Page | What it is | Decision |
|------|-----------|----------|
| Cybersecurity (`/credentials/`) | Oscar's TryHackMe record, badges, learning goals | **Keep**: real evidence of skill. Footer + command palette. |
| Journal (`/learning-log/`) | Dated milestones built from each project's own timeline | **Keep**: supports project claims. Footer + command palette. |
| Quotes (`/quotes/`) | Third-party daily quote (API Ninjas) | Palette only. **Recommend retiring**: not Oscar's work; brief rejects excessive information. Awaiting Oscar's call. |
| APIs (`/apis/`) | Snapshot of the community Public API Lists catalogue (220 KB JSON) | Palette only. **Recommend retiring**: not Oscar's work. Awaiting Oscar's call. |

## The Art of the Web (2026-12-19)

| Claim | Evidence |
|-------|----------|
| 27 works, about 8 minutes | `ROOMS` in `lab/show/rooms/index.js`: 27 entries, `secs` sum to 487 |
| 165 fps at 1920×1200, RTX 4070 SUPER | `__show.fps` read in headless Chrome (ANGLE D3D11) during capture |
| 1.2 MB in total | Size of the built `dist/` (font 644 KB) |
| About 5,600 lines of JS and GLSL | `wc -l` over `lab/show/*.js`, `rooms/*.js`, `rooms/mirror/*.js`: 5,599 |
| 10 transitions | Distinct values in `MOVE` / `MOVES` in `rooms/index.js` |
| Sound synthesised, off by default | `lab/show/sound.js` header; no audio files in the build |
| Not tested in Safari, Firefox or on real iPhones | Stated on the case study |
