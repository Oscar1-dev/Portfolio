---
title: "DISC Website Concept"
description: "An unofficial redesign of the DISC college website by Oscar, made to show what higher accessibility standards could look like: 30 statically generated pages for young people with SEND and their families, plus a staff portal prototype on Microsoft Entra ID. Not affiliated with or endorsed by DISC."
projectType: "Website Concept"
status: "Active"
statusNote: "An independent concept by Oscar. It is not the official DISC website and was not commissioned, endorsed or published by DISC. It runs locally only."
year: 2026
featured: true
order: -10
cover: "/images/projects/disc/home-desktop.webp"
tagline: "My own redesign of my college's website, built to higher accessibility standards: large type, plain language, no text below 16px, and zero axe violations across 19 pages."

technologies:
  framework:
    - "Next.js 16 (App Router, Turbopack)"
    - "React 19"
    - "TypeScript"
    - "Tailwind CSS 4"
  identity:
    - "Auth.js v5"
    - "Microsoft Entra ID (app roles)"
  type:
    - "Lexend (headings)"
    - "Atkinson Hyperlegible Next (body)"

competencies:
  - "Accessible design for SEND audiences (WCAG 2.2 AA)"
  - "Information architecture and content migration"
  - "Static generation and permanent redirects (308)"
  - "Role-based access control with Entra ID app roles"
  - "Security headers, session and CSRF hardening"
  - "Automated accessibility testing (axe-core)"
  - "Content governance: unconfirmed content held back automatically"

flow:
  - "Public content from the current DISC site reorganised around who is reading"
  - "Every fact held in one place (src/content), so it can be checked and changed once"
  - "30 pages statically generated; the current site's 22 blog URLs mapped to permanent redirects"
  - "Testimonials not yet confirmed are left out of production builds automatically"
  - "Staff portal prototype behind Entra ID roles, checked server-side on every page"

metrics:
  pages: "30 public pages, 41 routes"
  accessibility: "0 axe-core violations on 19 pages (WCAG 2.0/2.1/2.2 A and AA)"
  smallest_text: "No visible text below 16px; root size 18px"
  reflow: "No horizontal scrolling at 320px (400% zoom)"

recognition:
  - "Typecheck, lint and production build all passing (26 Nov 2026)"
  - "Portal prototype tested: forged cookies rejected, staff can't reach admin, no-role accounts refused"
---

## What this is

**An unofficial concept.** I study at DISC (Digital Independent Specialist College), which supports young people
aged 16 to 24 with Special Educational Needs and Disabilities as they prepare for adulthood and work. I designed and
built this redesign of the college's website **on my own initiative**, to show what a site built to higher
accessibility standards could look like for the people who actually read it: young people with SEND, their parents
and carers, referral partners, local authorities and employers.

It is **not the official DISC website**. DISC did not commission, endorse or publish it, and it runs only on my own
machine. The DISC name, logo, photography and films belong to the college; they appear here only to show the concept
in context.

## Designed for the reader

- **Type chosen for legibility.** Lexend for headings, designed for reading fluency, and Atkinson Hyperlegible
  Next for body text, from the Braille Institute. Both are self-hosted.
- **Nothing small.** The root text size is 18px, rising to 20px on large screens, and no visible text is below 16px.
- **Calm, predictable layout.** A sensory-friendly structure: who you are, what the college offers, how to apply,
  how to get there.
- **Motion only when welcome.** CSS transitions only, all switched off under `prefers-reduced-motion`.
- **The interns' own films** open the homepage: two campus walkthroughs made by DISC interns.

## Built properly

- 30 public pages, statically generated: programmes, admissions, support, careers, travel, about, news and more.
- The current site's URLs, including all 22 blog posts, are mapped to permanent (308) redirects, so the concept
  could replace it without breaking a single link.
- All copy and facts live in one content folder, so any fact can be checked and changed in one place.
- Testimonials and stories I couldn't confirm are labelled in development and **left out of production builds
  automatically**.

## Staff portal prototype

A staff area at `/portal` with sign-in, dashboard, announcements, tools and administration, designed to connect to
Microsoft Entra ID. Access comes from app roles (`Portal.Staff`, `Portal.Admin`); an email address alone never grants
access, and every protected page checks permissions on the server. It is not connected to any real accounts.

- Sessions are JWTs in `httpOnly`, `Secure` cookies with an 8-hour limit; access tokens are not stored.
- Sign-in and sign-out are Server Actions with an Origin check; redirects only allow portal paths.
- Every route sends `X-Frame-Options: DENY`, HSTS, `nosniff`, a referrer policy and a permissions policy.
- No student, EHCP or safeguarding data is stored or shown anywhere.

## Testing

- axe-core 4.10 on the production build: **0 violations on 19 pages** (WCAG 2.0, 2.1 and 2.2, A and AA).
- No horizontal scrolling at 320px, the same as 400% zoom.
- Keyboard: the skip link comes first, focus shows a 3px outline, menus close with Escape.
- Automated checks don't prove conformance on their own; screen-reader testing (NVDA, VoiceOver) and sessions with
  neurodivergent users would come next.

## Status

A working concept, built and tested locally. Not deployed, and not the official DISC website.
