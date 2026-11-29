# Silicon City: homepage opening film (design)

Replaces "Skyward". Oscar chose this concept on 2026-11-28 from two options
(Silicon City, Light as Data).

## Intent
A premium, art-directed 3D opening that feels like one directed film, not a set
of backgrounds. The cyber theme comes through real computer architecture
(chip, die, traces, signal), never on-screen code. It must stay in the site's
identity: black, charcoal, white light and one restrained accent.

**Anti-goals:** Matrix rain, binary walls, terminal text, neon overload,
floating code, generic sci-fi, AI-wallpaper look, haze that washes out blacks.

## The film (240 frames, scroll-scrubbed)
1. **The mark (part 1, about 90 frames).** Macro product shot in a dark studio.
   A matte-black chip on a near-black board, with silver pins. Oscar's cat is
   laser-etched on the lid (frosted, lighter than the gloss), and its eyes are
   two pinholes with light inside. One soft key and a strip light whose
   highlight sweeps across the lid as the camera glides in. Shallow depth of
   field. The camera pushes into one eye and the light blooms.
2. **The city (part 2, frames 1-110).** Out of the bloom, the same forward
   motion carries on low over the die. Silicon with a thin-film sheen, copper
   and aluminium blocks for buildings (memory banks are uniform, cores more
   complex), traces for streets, with pulses of white light running along
   them like traffic. Night, deep shadows, real depth of field for scale.
3. **The reveal (part 2, about the last 40 frames).** The camera rises: the
   city resolves into a die edged with bond pads and gold bond wires, then
   settles into a calm wide frame for the "Latest work" caption.

Continuity: one direction of travel throughout, the same white light
(eye → pulses), the same palette in both parts.

## Pipeline (fixes from the diagnosis of Skyward)
- Render 1920x1080, enough samples for clean hard surfaces, OpenImageDenoise
  with albedo and normal passes (OptiX smeared detail), no motion blur.
- AgX with a neutral look, exposure set so black stays black; no veiling haze.
- Encode AVIF (much better than WebP at the same size) at 1920 px for desktop
  and 960 px for phones, about 12-15 MB for the desktop set. WebP is no longer
  used (AVIF is supported by every current browser).
- In the browser: drop the extra 3.5% zoom; the live layer stays crisp
  (no warm haze motes).

## Approval
Test stills from both parts go to Oscar before the full render.
