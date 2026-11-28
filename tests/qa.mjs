// End-to-end QA for the portfolio, driven through a real browser.
//   node tests/qa.mjs [baseUrl] [--shots]
// Default base: http://localhost:4321/Portfolio/ (astro dev) — pass the preview
// URL to test a production build. Uses the installed Edge (or CHROME_PATH).
// Writes tests/out/report.json and, with --shots, screenshots to tests/out/.
import puppeteer from 'puppeteer-core';
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const axeSource = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');
const args = process.argv.slice(2);
const BASE = (args.find((a) => a.startsWith('http')) ?? 'http://localhost:4321/Portfolio/').replace(/\/?$/, '/');
const SHOTS = args.includes('--shots');
const OUT = path.resolve('tests/out');
fs.mkdirSync(OUT, { recursive: true });
const exe =
  process.env.CHROME_PATH ??
  ['C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Google/Chrome/Application/chrome.exe', '/usr/bin/google-chrome'].find((p) => fs.existsSync(p));

// Single page: About, Cybersecurity and Projects are sections of the homepage now.
const PAGES = ['', 'projects/kush/', 'projects/disc/', 'learning-log/'];
const report = { base: BASE, date: new Date().toISOString(), checks: [], axe: {}, failures: 0 };
const check = (name, pass, detail = '') => {
  report.checks.push({ name, pass: !!pass, detail: String(detail).slice(0, 600) });
  if (!pass) report.failures++;
  console.log(`${pass ? 'PASS' : 'FAIL'}  ${name}${detail ? '  — ' + String(detail).slice(0, 220) : ''}`);
};

const browser = await puppeteer.launch({ executablePath: exe, headless: 'new', args: ['--autoplay-policy=no-user-gesture-required', '--hide-scrollbars'] });

async function open(route, { w = 1440, h = 900, theme, motion, media = [], mobile = false, boot = false } = {}) {
  const ctx = await browser.createBrowserContext();
  const page = await ctx.newPage();
  await page.setViewport({ width: w, height: h, isMobile: mobile, hasTouch: mobile });
  if (media.length) await page.emulateMediaFeatures(media);
  await page.evaluateOnNewDocument(
    (t, m, b) => {
      try {
        if (t) localStorage.setItem('theme', t);
        if (m) localStorage.setItem('motion', m);
        // The boot intro plays once per session; skip it unless a test asks.
        if (!b) sessionStorage.setItem('boot-seen', '1');
      } catch {}
    },
    theme,
    motion,
    boot,
  );
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  page.on('console', (m) => m.type() === 'error' && errors.push(m.text()));
  page.on('requestfailed', (r) => !/\/videos\//.test(r.url()) && errors.push(`request failed: ${r.url()}`));
  page.on('response', (r) => r.status() >= 400 && errors.push(`${r.status()} ${r.url()}`));
  await page.goto(BASE + route, { waitUntil: 'networkidle2', timeout: 60000 });
  return { page, ctx, errors };
}
const settle = (page, ms = 600) => new Promise((r) => setTimeout(r, ms));
/** Scroll through the page once so every reveal has fired, then return to the top. */
async function walk(page) {
  await page.evaluate(async () => {
    const step = innerHeight * 0.8;
    for (let y = 0; y < document.documentElement.scrollHeight; y += step) {
      scrollTo(0, y);
      await new Promise((r) => setTimeout(r, 120));
    }
    scrollTo(0, 0);
  });
  await settle(page, 400);
}

// ------------------------------------------------------------ 1. axe, both themes
for (const theme of ['dark', 'light']) {
  for (const route of PAGES) {
    const { page, ctx, errors } = await open(route, { theme, motion: 'reduced' });
    await walk(page);
    await page.evaluate(axeSource);
    const res = await page.evaluate(() => axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa', 'best-practice'] } }));
    const v = res.violations.map((x) => ({ id: x.id, impact: x.impact, help: x.help, nodes: x.nodes.length, sample: x.nodes.slice(0, 3).map((n) => `${n.target.join(' ')} :: ${(n.any[0]?.message ?? n.failureSummary ?? '').slice(0, 160)}`) }));
    report.axe[`${theme}:/${route}`] = { violations: v, incomplete: res.incomplete.map((x) => `${x.id} (${x.nodes.length})`) };
    check(`axe ${theme} /${route}`, v.length === 0, v.map((x) => `${x.id}×${x.nodes} [${x.sample[0]}]`).join(' | '));
    if (theme === 'dark') check(`no console/network errors /${route}`, errors.length === 0, errors.slice(0, 3).join(' | '));
    await ctx.close();
  }
}

// ------------------------------------------------------------ 2. reflow, target size, headings, landmarks
for (const route of PAGES) {
  const { page, ctx } = await open(route, { w: 320, h: 720, motion: 'reduced', mobile: true });
  await walk(page);
  const r = await page.evaluate(() => {
    const overflow = document.documentElement.scrollWidth - innerWidth;
    const wide = [...document.querySelectorAll('main *, header *, footer *')]
      .filter((el) => el.getBoundingClientRect().right > innerWidth + 1 && getComputedStyle(el).position !== 'fixed' && !el.closest('[data-scene-media], .kscreens, [style*="overflow"]'))
      .slice(0, 4)
      .map((el) => el.tagName + '.' + el.className);
    return { overflow, wide };
  });
  check(`reflow at 320px (400% zoom) /${route}`, r.overflow <= 0, `overflow ${r.overflow}px ${r.wide.join(', ')}`);
  await ctx.close();
}
for (const route of PAGES) {
  const { page, ctx } = await open(route, { motion: 'reduced' });
  await walk(page);
  const r = await page.evaluate(() => {
    const vis = (el) => {
      const b = el.getBoundingClientRect();
      const s = getComputedStyle(el);
      return b.width > 0 && b.height > 0 && s.visibility !== 'hidden' && s.display !== 'none';
    };
    const small = [];
    for (const el of document.querySelectorAll('a[href], button, input, select, summary, [role="button"]')) {
      if (!vis(el)) continue;
      const b = el.getBoundingClientRect();
      // WCAG 2.5.8: 24×24 minimum; links inside a sentence are exempt.
      const inline = el.tagName === 'A' && getComputedStyle(el).display.startsWith('inline') && el.closest('p, li, dd, .prose, figcaption, .event, .eng-what');
      if ((b.width < 24 || b.height < 24) && !inline) small.push(`${el.tagName}.${String(el.className).slice(0, 40)} ${Math.round(b.width)}×${Math.round(b.height)} "${(el.textContent || el.getAttribute('aria-label') || '').trim().slice(0, 24)}"`);
    }
    const hs = [...document.querySelectorAll('h1,h2,h3,h4,h5,h6')].filter(vis).map((h) => +h.tagName[1]);
    const skips = hs.filter((l, i) => i && l - hs[i - 1] > 1).length;
    return {
      small,
      h1: hs.filter((l) => l === 1).length,
      skips,
      landmarks: ['header', 'main', 'footer', 'nav'].filter((t) => !document.querySelector(t)),
      unnamed: [...document.querySelectorAll('a[href], button')].filter((el) => vis(el) && !(el.textContent.trim() || el.getAttribute('aria-label') || el.getAttribute('aria-labelledby') || el.querySelector('img[alt]:not([alt=""])'))).length,
      imgNoAlt: document.querySelectorAll('img:not([alt])').length,
      lang: document.documentElement.lang,
    };
  });
  check(`target size ≥ 24px /${route}`, r.small.length === 0, r.small.slice(0, 6).join(' | '));
  check(`one h1, no skipped heading levels /${route}`, r.h1 === 1 && r.skips === 0, `h1=${r.h1} skips=${r.skips}`);
  check(`landmarks, names, alt, lang /${route}`, !r.landmarks.length && !r.unnamed && !r.imgNoAlt && r.lang, JSON.stringify(r).slice(0, 200));
  await ctx.close();
}

// ------------------------------------------------------------ 3. keyboard, palette, menu
{
  const { page, ctx } = await open('', { motion: 'reduced' });
  await page.keyboard.press('Tab');
  let f = await page.evaluate(() => ({ cls: document.activeElement.className, top: document.activeElement.getBoundingClientRect().top, text: document.activeElement.textContent.trim() }));
  check('first Tab lands on a visible skip link', f.cls.includes('skip-link') && f.top >= 0, JSON.stringify(f));
  await page.keyboard.press('Enter');
  await settle(page, 200);
  check('skip link moves focus to main', await page.evaluate(() => document.activeElement.id === 'main' || location.hash === '#main'));
  // Every focus stop has a visible indicator and is not hidden under the sticky header.
  await page.evaluate(() => scrollTo(0, 0));
  await page.focus('body');
  const bad = [];
  for (let i = 0; i < 60; i++) {
    await page.keyboard.press('Tab');
    const r = await page.evaluate(() => {
      const el = document.activeElement;
      // Astro's dev toolbar exists only on the dev server, never in a build.
      if (!el || el === document.body || el.tagName === 'ASTRO-DEV-TOOLBAR') return null;
      const b = el.getBoundingClientRect();
      const s = getComputedStyle(el);
      const header = document.querySelector('.site-header-inner').getBoundingClientRect();
      const inHeader = !!el.closest('.site-header');
      // Obscured = under the header's area AND the header is what's actually drawn there (hit test).
      const underHeader = !inHeader && b.bottom > 0 && b.top < header.bottom - 2 && b.bottom <= header.bottom + 2;
      const hit = underHeader ? document.elementFromPoint(b.left + b.width / 2, b.top + b.height / 2) : null;
      const obscured = underHeader && !!hit && !el.contains(hit) && !!hit.closest('.site-header');
      return { tag: el.tagName, text: (el.textContent || el.getAttribute('aria-label') || '').trim().slice(0, 30), outline: s.outlineStyle !== 'none' && parseFloat(s.outlineWidth) >= 2, obscured, offscreen: b.bottom < 0 || b.top > innerHeight };
    });
    if (r && (!r.outline || r.obscured || r.offscreen)) bad.push(JSON.stringify(r));
  }
  check('60 Tab stops: visible focus ring, not obscured by header', bad.length === 0, bad.slice(0, 4).join(' | '));

  // Command palette
  await page.keyboard.down('Control');
  await page.keyboard.press('k');
  await page.keyboard.up('Control');
  await settle(page, 300);
  check('Ctrl+K opens the palette with focus in the search field', await page.evaluate(() => document.querySelector('[data-palette]').open && document.activeElement.id === 'palette-input'));
  await page.keyboard.type('next');
  await settle(page, 200);
  const res = await page.evaluate(() => ({ n: document.querySelectorAll('[role=option]:not([hidden])').length, active: document.querySelector('#palette-input').getAttribute('aria-activedescendant'), status: document.querySelector('[data-palette-status]').textContent }));
  check('palette filters and announces results', res.n > 0 && res.n < 12 && res.active && /result/.test(res.status), JSON.stringify(res));
  await page.keyboard.press('Escape');
  await settle(page, 200);
  check('Esc closes the palette', await page.evaluate(() => !document.querySelector('[data-palette]').open));
  await page.click('[data-palette-open]');
  await page.keyboard.type('business platform');
  await page.keyboard.press('Enter');
  await page.waitForFunction(() => location.pathname.includes('/projects/kush'), { timeout: 8000 }).catch(() => {});
  check('palette Enter navigates to the project', (await page.url()).includes('/projects/kush/'), await page.url());
  await ctx.close();
}
{
  const { page, ctx } = await open('', { w: 390, h: 844, motion: 'reduced', mobile: true });
  await page.click('[data-sheet-btn]');
  await settle(page, 900);
  const m = await page.evaluate(() => ({ open: !document.querySelector('[data-sheet]').hidden, expanded: document.querySelector('[data-sheet-btn]').getAttribute('aria-expanded'), focusInMenu: !!document.activeElement.closest('[data-sheet]'), inert: document.querySelector('main').inert, links: document.querySelectorAll('[data-sheet] a').length }));
  check('mobile menu opens, moves focus in, makes the page inert', m.open && m.expanded === 'true' && m.focusInMenu && m.inert && m.links >= 5, JSON.stringify(m));
  if (SHOTS) await page.screenshot({ path: path.join(OUT, 'mobile-menu.png') });
  await page.keyboard.press('Escape');
  await settle(page, 300);
  const c = await page.evaluate(() => ({ open: !document.querySelector('[data-sheet]').hidden, focusOnToggle: document.activeElement.matches('[data-sheet-btn]'), inert: document.querySelector('main').inert }));
  check('Esc closes the menu and returns focus to its button', !c.open && c.focusOnToggle && !c.inert, JSON.stringify(c));
  await ctx.close();
}
{
  // Projects dropdown: keyboard-operable disclosure.
  const { page, ctx } = await open('', { w: 1280, h: 800, motion: 'reduced' });
  await page.focus('[data-drop-btn]');
  await page.keyboard.press('Enter');
  await settle(page, 300);
  const d = await page.evaluate(() => ({ open: !document.querySelector('[data-drop-panel]').hidden, expanded: document.querySelector('[data-drop-btn]').getAttribute('aria-expanded'), links: document.querySelectorAll('[data-drop-panel] a').length }));
  check('Projects dropdown opens from the keyboard', d.open && d.expanded === 'true' && d.links >= 2, JSON.stringify(d));
  await page.keyboard.press('Escape');
  await settle(page, 200);
  const e = await page.evaluate(() => ({ open: !document.querySelector('[data-drop-panel]').hidden, focusOnButton: document.activeElement.matches('[data-drop-btn]') }));
  check('Esc closes the dropdown and returns focus to its button', !e.open && e.focusOnButton, JSON.stringify(e));
  await ctx.close();
}

// ------------------------------------------------------------ boot intro
{
  const { page, ctx } = await open('', { boot: true });
  const shown = await page.evaluate(() => !document.querySelector('[data-boot]').hidden);
  await settle(page, 3200);
  const after = await page.evaluate(() => ({ hidden: document.querySelector('[data-boot]').hidden, booting: document.documentElement.dataset.booting ?? null }));
  check('boot intro plays on the first visit and clears itself', shown && after.hidden && after.booting === null, JSON.stringify({ shown, ...after }));
  await ctx.close();
}
{
  const { page, ctx } = await open('', { boot: true, motion: 'reduced' });
  const shown = await page.evaluate(() => !document.querySelector('[data-boot]').hidden);
  check('boot intro never shows in Reduced motion', !shown);
  await ctx.close();
}

// ------------------------------------------------------------ 4. homepage, preferences
{
  const { page, ctx } = await open('', { media: [{ name: 'prefers-color-scheme', value: 'dark' }] });
  await settle(page, 1500);
  // DISC sits below the film and its screenshots lazy-load: bring it into view first.
  await page.evaluate(() => document.getElementById('dh-title').scrollIntoView());
  await page.waitForFunction(() => [...document.querySelectorAll('main > section')[1].querySelectorAll('img')].every((i) => i.complete && i.naturalWidth > 0), { timeout: 8000 }).catch(() => {});
  await page.evaluate(() => scrollTo(0, 0));
  await settle(page, 400);
  const h = await page.evaluate(() => {
    const [film, disc] = document.querySelectorAll('main > section');
    const imgs = [...disc.querySelectorAll('img')];
    return {
      filmFirst: film.hasAttribute('data-film'),
      filmFrame: !!film.querySelector('img.film-poster') && film.querySelector('img.film-poster').naturalWidth > 0,
      discSecond: disc.getAttribute('aria-labelledby') === 'dh-title' && /every reader/.test(disc.querySelector('#dh-title').textContent),
      h1: document.querySelector('h1')?.textContent.replace(/\s+/g, ' ').trim(),
      caseStudy: !!disc.querySelector('a[href$="/projects/disc/"]'),
      imgs: imgs.length,
      loaded: imgs.every((i) => i.complete && i.naturalWidth > 0),
      selected: document.querySelectorAll('#projects .sw-card[href*="/projects/"]').length,
      kush: !!document.querySelector('#projects .sw-card[href$="/projects/kush/"]'),
      theme: document.documentElement.dataset.theme,
      motion: document.documentElement.dataset.motion,
    };
  });
  check('homepage opens on the film (first frame shows, h1 is the name), then DISC with case-study link and screenshots', h.filmFirst && h.filmFrame && h.h1 === 'Oscar Senior' && h.discSecond && h.caseStudy && h.imgs >= 2 && h.loaded, JSON.stringify(h));
  check('showcased work below the hero: KUSH card links to its page', h.selected >= 1 && h.kush, JSON.stringify(h));
  check('default with no saved choice: Paper (light) theme, full motion', h.theme === 'light' && h.motion === 'full');
  await page.click('[data-prefs-btn]'); // the toggles live in the display-settings popover
  await page.click('[data-prefs-panel] [data-motion-toggle]');
  await settle(page, 300);
  await page.reload({ waitUntil: 'networkidle2' });
  await settle(page, 800);
  const r = await page.evaluate(() => ({ motion: document.documentElement.dataset.motion, ok: document.documentElement.classList.contains('motion-ok'), pressed: document.querySelector('[data-prefs-panel] [data-motion-toggle]').getAttribute('aria-pressed'), hidden: [...document.querySelectorAll('[data-reveal]')].filter((el) => getComputedStyle(el).opacity === '0').length }));
  check('Reduced motion persists and nothing is left hidden', r.motion === 'reduced' && !r.ok && r.pressed === 'true' && r.hidden === 0, JSON.stringify(r));
  await page.click('[data-prefs-btn]');
  await page.click('[data-prefs-panel] [data-theme-toggle]');
  await settle(page, 300);
  await page.reload({ waitUntil: 'networkidle2' });
  const t = await page.evaluate(() => ({ theme: document.documentElement.dataset.theme, bg: getComputedStyle(document.body).backgroundColor }));
  check('Ink (dark) theme persists across reload', t.theme === 'dark' && t.bg === 'rgb(11, 11, 12)', JSON.stringify(t));
  await ctx.close();
}
{
  const { page, ctx } = await open('', { media: [{ name: 'prefers-reduced-motion', value: 'reduce' }, { name: 'prefers-color-scheme', value: 'light' }] });
  await settle(page, 800);
  const r = await page.evaluate(() => ({ motion: document.documentElement.dataset.motion, theme: document.documentElement.dataset.theme }));
  check('OS reduced-motion and light-scheme settings are honoured by default', r.motion === 'reduced' && r.theme === 'light', JSON.stringify(r));
  if (SHOTS) await page.screenshot({ path: path.join(OUT, 'os-reduced-light.png') });
  await ctx.close();
}
{
  // No JavaScript: the content must still be there and readable.
  const ctx = await browser.createBrowserContext();
  const page = await ctx.newPage();
  await page.setJavaScriptEnabled(false);
  await page.setViewport({ width: 1440, height: 900 });
  await page.goto(BASE, { waitUntil: 'networkidle2' });
  const r = await page.evaluate(() => ({ h1: document.querySelector('h1')?.offsetHeight > 0, hidden: [...document.querySelectorAll('[data-reveal], [data-hero-in]')].filter((el) => getComputedStyle(el).opacity === '0').length, cards: document.querySelectorAll('#projects .sw-card').length }));
  check('without JavaScript the hero, cards and sections are visible', r.h1 && r.hidden === 0 && r.cards >= 1, JSON.stringify(r));
  await ctx.close();
}
{
  const { page, ctx } = await open('', {});
  await walk(page);
  const r = await page.evaluate(() => {
    const clips = [...document.querySelectorAll('.clip video, [data-clip] video')];
    return { clips: clips.length, allMuted: clips.every((v) => v.muted) };
  });
  check('About section: all 43 clips are present and start muted', r.clips === 43 && r.allMuted, JSON.stringify(r));
  await ctx.close();
}

{
  // Old page URLs now redirect to their homepage sections.
  const { page, ctx } = await open('', { motion: 'reduced' });
  const results = [];
  for (const [route, hash] of [['about/', '#about'], ['credentials/', '#security'], ['projects/', '#projects']]) {
    await page.goto(BASE + route, { waitUntil: 'networkidle2' });
    await page.waitForFunction((h) => location.hash === h, { timeout: 6000 }, hash).catch(() => {});
    results.push(`${route}->${new URL(page.url()).hash}`);
  }
  check('old About, Cybersecurity and Projects URLs land on their sections', results.join() === 'about/->#about,credentials/->#security,projects/->#projects', results.join(' '));
  await ctx.close();
}

// ------------------------------------------------------------ 5. links
{
  const { page, ctx } = await open('', { motion: 'reduced' });
  const internal = new Set();
  const external = new Set();
  for (const route of PAGES) {
    await page.goto(BASE + route, { waitUntil: 'domcontentloaded' });
    const hrefs = await page.evaluate(() => [...document.querySelectorAll('a[href]')].map((a) => a.href));
    for (const h of hrefs) (h.startsWith(new URL(BASE).origin) ? internal : /^https?:/.test(h) ? external : new Set()).add(h);
  }
  const broken = [];
  for (const h of internal) {
    const u = new URL(h);
    const res = await fetch(u.origin + u.pathname).catch(() => null);
    if (!res || res.status !== 200) broken.push(`${res?.status} ${h}`);
    else if (u.hash) {
      const html = await res.text();
      if (!html.includes(`id="${u.hash.slice(1)}"`)) broken.push(`missing anchor ${h}`);
    }
  }
  check(`${internal.size} internal links resolve (and their #anchors exist)`, broken.length === 0, broken.slice(0, 5).join(' | '));
  report.externalLinks = [];
  for (const h of external) {
    const res = await fetch(h, { method: 'GET', redirect: 'follow', signal: AbortSignal.timeout(12000) }).catch((e) => ({ status: e.name }));
    report.externalLinks.push({ url: h, status: res.status });
  }
  console.log('INFO  external links:', report.externalLinks.map((l) => `${l.status} ${l.url}`).join('\n      '));
  await ctx.close();
}

// ------------------------------------------------------------ 6. screenshots
if (SHOTS) {
  const sizes = { desktop: [1440, 900, false], tablet: [820, 1180, true], mobile: [390, 844, true] };
  for (const [name, [w, h, mobile]] of Object.entries(sizes)) {
    for (const theme of ['dark', 'light']) {
      const { page, ctx } = await open('', { w, h, theme, mobile });
      await settle(page, 3500);
      await page.screenshot({ path: path.join(OUT, `home-${name}-${theme}-full-motion.png`) });
      await ctx.close();
      const s = await open('', { w, h, theme, motion: 'reduced', mobile });
      await walk(s.page);
      await s.page.screenshot({ path: path.join(OUT, `home-${name}-${theme}-reduced-fullpage.jpg`), fullPage: true, type: 'jpeg', quality: 70 });
      await s.ctx.close();
    }
  }
  for (const route of ['learning-log/', 'projects/kush/', 'projects/disc/', 'missing-page/']) {
    for (const theme of ['dark', 'light']) {
      const { page, ctx } = await open(route, { theme, motion: 'reduced' });
      await walk(page);
      await page.screenshot({ path: path.join(OUT, `${route.replace(/\W+/g, '-') || 'x'}${theme}.png`) });
      await ctx.close();
    }
  }
  const fc = await open('', { media: [{ name: 'forced-colors', value: 'active' }], motion: 'reduced' });
  await walk(fc.page);
  await fc.page.screenshot({ path: path.join(OUT, 'home-forced-colors.png') });
  await fc.page.evaluate(() => document.querySelector('#security').scrollIntoView());
  await fc.page.screenshot({ path: path.join(OUT, 'security-forced-colors.png') });
  await fc.ctx.close();
}

await browser.close();
fs.writeFileSync(path.join(OUT, 'report.json'), JSON.stringify(report, null, 2));
const passed = report.checks.filter((c) => c.pass).length;
console.log(`\n${passed}/${report.checks.length} checks passed. Report: tests/out/report.json`);
process.exit(report.failures ? 1 : 0);
