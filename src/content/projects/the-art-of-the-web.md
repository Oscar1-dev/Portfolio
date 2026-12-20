---
title: "The Art of the Web"
description: "An eight-minute exhibition of 27 live artworks in one web page: every picture is drawn in real time by WebGL2 shaders I wrote by hand, with no framework, no 3D library and no build step. Each work has its own material, light, layout, transition, sound and gesture, and the exhibition ends with a Making-of that prints the real code behind every effect."
tagline: "What a website can become when it isn't trying to be a website: 27 live artworks you walk through by scrolling, each one drawn by the browser as you watch."
projectType: "Interactive Exhibition"
status: "Production"
statusNote: "Live on Vercel. Best on a desktop browser with a dedicated graphics card; it also runs on phones, with touch versions of each gesture."
year: 2026
featured: true
order: -20
cover: "/images/projects/aotw/cover.webp"
links:
  live: "https://the-art-of-the-web.vercel.app/"

flow:
  - "Scroll position drives one timeline: 27 works, each given its own length of scroll"
  - "Each work is a fragment shader (or a few passes) on one full-screen WebGL2 canvas"
  - "Between works, one of ten hand-overs (iris, shards, melt, fold, fall…) blends two live pictures"
  - "Pointer, hold, drag, sweep and typing feed each work's own uniforms"
  - "Web Audio synthesises each chapter's sound live, off until the visitor turns it on"
  - "The Making-of reads the exhibition's own source files and prints the code behind each effect"

technologies:
  graphics:
    - "WebGL2 (GLSL ES 3.00)"
    - "Hand-written fragment shaders"
    - "Ray marching and signed distance fields"
    - "Physically based shading, refraction, thin-film interference"
    - "Domain warping and procedural noise"
  web:
    - "Vanilla JavaScript (ES modules)"
    - "Canvas 2D (live typesetting)"
    - "Web Audio API (synthesised sound)"
    - "Pointer, touch and keyboard input"
  delivery:
    - "No framework, no dependencies, no build step"
    - "Vercel (static)"

competencies:
  - "Real-time graphics programming in GLSL, from first principles"
  - "Art direction: 27 works, each with its own palette, light and layout"
  - "Interaction design: a different gesture for each work, with touch alternatives"
  - "Performance: adaptive resolution that holds frame rate on slower machines"
  - "Motion design: ten transitions, chosen per work rather than cycled"
  - "Accessible fallbacks: reduced motion respected, sound off by default"

metrics:
  works: "27, in about 8 minutes"
  frame_rate: "165 fps at 1920 × 1200 on an RTX 4070 SUPER"
  page_weight: "1.2 MB in total, font included"
  dependencies: "0"
  code: "About 5,600 lines of JavaScript and GLSL"
  transitions: "10 hand-overs between works"

showcase:
  reel:
    name: "aotw/reel"
    title: "Showreel, 75 seconds: the opening, eleven works being used, and the Making-of. Recorded from the live site."
  loops:
    - name: "aotw/hold"
      title: "Type becomes matter"
      caption: "Type becomes matter: press and hold, and the fluted glass flattens until the words behind it can be read."
      alt: "A wall of fluted coloured glass with distorted white lettering behind it, flattening while the pointer is held down."
    - name: "aotw/type"
      title: "In motion"
      caption: "In motion: whatever you type becomes the lettering wrapped around the tunnel."
      alt: "A tunnel of glossy colour rings wrapped in black lettering, rushing towards the viewer while the words HELLO OSCAR are typed into it."
    - name: "aotw/glass"
      title: "Glass"
      caption: "Glass: an iridescent sculpture on a pink studio sweep. Drag to turn it."
      alt: "A translucent pink glass sculpture with rainbow edges, turning as the pointer drags across it."
    - name: "aotw/threads"
      title: "Threads"
      caption: "Threads: sweep across fast and the taut threads blur into their own vibration."
      alt: "Towers of thin light threads twisted into hourglass shapes, vibrating as the pointer sweeps across them."
    - name: "aotw/stairwell"
      title: "Stairwell"
      caption: "Stairwell: scroll to climb an impossible tower; click and every other storey swings round."
      alt: "A pastel isometric cutaway tower of stairs, rotating its storeys after a click."
    - name: "aotw/lasers"
      title: "Light, space & motion"
      caption: "Light, space & motion: every fan of lasers leans towards where you point."
      alt: "Magenta laser fans in a dark hall, following the pointer around the screen."
  stills:
    - src: "/images/projects/aotw/title.webp"
      alt: "The title screen: THE ART OF THE WEB in a colour-shifting gradient on black."
      caption: "The opening title."
    - src: "/images/projects/aotw/wall.webp"
      alt: "Three typographic posters on a mint wall, one listing all 27 works."
      caption: "The wall: posters typeset live on canvas."
    - src: "/images/projects/aotw/thin-film.webp"
      alt: "A soap-film sphere with swirling rainbow interference colours."
      caption: "Thin film: colour from thickness alone."
    - src: "/images/projects/aotw/chrome.webp"
      alt: "Liquid chrome drops merging above a lacquered floor under a pale sky."
      caption: "Liquid chrome."
    - src: "/images/projects/aotw/holographic.webp"
      alt: "Sheets of holographic foil folding in pastel colours beside the word HOLOGRAPHIC."
      caption: "Holographic."
    - src: "/images/projects/aotw/agate.webp"
      alt: "A cut agate with banded rings around a cave of violet crystal."
      caption: "Agate: and a cave of crystal inside."
    - src: "/images/projects/aotw/stairwell.webp"
      alt: "An impossible pastel stair tower drawn as an isometric cutaway."
      caption: "Stairwell."
    - src: "/images/projects/aotw/crystal.webp"
      alt: "A crystal lattice of glossy spheres and rods, seen up close."
      caption: "Crystal."
    - src: "/images/projects/aotw/breakdown.webp"
      alt: "A pixelated glitch image breaking into coloured bands beside the word BREAKDOWN."
      caption: "Breakdown."
    - src: "/images/projects/aotw/signals.webp"
      alt: "A framed rainbow spectrum plot on an orange wall with a museum label."
      caption: "Signals, as a framed print."
    - src: "/images/projects/aotw/prism.webp"
      alt: "A beam of white light passing through a glass prism."
      caption: "Prism."
    - src: "/images/projects/aotw/making-of.webp"
      alt: "The Making-of publication: a spread on Type becomes matter with its explanation and real code."
      caption: "The Making-of, with the real code."
  phone:
    - src: "/images/projects/aotw/phone-wall.webp"
      alt: "The wall on a phone: a lime poster listing the 27 works."
    - src: "/images/projects/aotw/phone-motion.webp"
      alt: "In motion on a phone: the lettered tunnel in yellow and cyan."
    - src: "/images/projects/aotw/phone-glass.webp"
      alt: "Glass on a phone: the iridescent sculpture on pink."
    - src: "/images/projects/aotw/phone-stairwell.webp"
      alt: "Stairwell on a phone: the pastel tower fitted to the width."
---

## What this is

**An exhibition, not a portfolio.** The Art of the Web is one web page about one question: what can a website become?
You scroll, and you walk through 27 works, about eight minutes in all. Each work is a different form of digital art:
liquid chrome, thin film, holographic foil, marbling, caustics, an impossible stairwell, light threads, a laser hall,
editorial posters, a kinetic type tunnel. Nothing is a video or a pre-rendered image. Every frame is drawn live by
the browser's graphics card as you watch, so every work reacts to you.

## Why it's different

A conventional site arranges content in a template. This one treats the page itself as the material.

- **Every work has its own presentation.** A framed print on a coloured wall with a museum label, a letterboxed film
  with subtitles, a porthole your hand carries, a triptych that closes into one picture, a split page with a giant
  title. The order never repeats a format twice in a row.
- **Every work asks for its own gesture.** Hold to clear the glass, type your own words into the tunnel, keep still to
  calm the water, sweep fast to strum the threads, or just point and the lasers follow.
- **Every hand-over is chosen.** Ten transitions (iris, shards, melt, fold, fall, push and more), each picked for the
  work it introduces.
- **It explains itself.** The exhibition ends in a Making-of: for every work, how it is made and how it moves in plain
  English, with the real lines of code that make the effect, read live from the site's own files.

## How it's built

- **No framework, no libraries, no build step.** About 5,600 lines of JavaScript and GLSL, served as plain ES modules.
  The whole site is 1.2 MB, and half of that is the typeface.
- **One canvas, one timeline.** Scroll position is the clock. Each work gets a length of scroll, and the renderer
  draws the current work, the next, and the transition between them into one full-screen WebGL2 canvas.
- **Shaders written by hand.** Ray-marched signed distance fields for the chrome, glass and crystal; thin-film
  interference for the soap film; domain warping for the liquid ink; per-pixel solved thread geometry for the
  installation hall.
- **Type set live.** The posters on The wall are typeset in a variable font on a canvas and uploaded as textures, so
  the words are real text, not images.
- **Sound made live.** Each chapter has its own synthesised voice in the Web Audio API, with no recordings. It stays off
  until the visitor turns it on.
- **Adaptive quality.** The renderer measures its own frame time and lowers or restores resolution to keep motion
  smooth on slower machines.

## Testing

- Measured at 165 fps at 1920 × 1200 on an RTX 4070 SUPER in Chrome, with no console errors across all 27 works.
- Phone layouts checked at 393 × 852, with touch alternatives where a gesture needs a keyboard or a mouse.
- Every screenshot and recording on this page was captured from the real site. The recordings were made frame by frame
  at full quality, so they play at true speed.
- Not yet tested on real iPhones, or in Safari or Firefox.

## Status

Live on Vercel and finished as an exhibition. The source is in a private repository.
