// Captures reference screenshots of Oscar's DISC website (running locally) for
// the portfolio case study. Run with the DISC dev server up on :3000:
//   node media-src/disc/capture.mjs [baseUrl]
// Raw PNGs -> media-src/disc/shots/ ; optimised WebP -> public/images/projects/disc/
//
// The dev server shows things production never does: the Next.js dev badge,
// and testimonials still awaiting DISC approval (production builds drop them).
// Both are removed before capture so the shots match what would go live.
import puppeteer from 'puppeteer-core';
import sharp from 'sharp';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const BASE = (process.argv[2] ?? 'http://localhost:3000').replace(/\/$/, '');
const RAW = path.join(root, 'media-src/disc/shots');
const WEB = path.join(root, 'public/images/projects/disc');
fs.mkdirSync(RAW, { recursive: true });
fs.mkdirSync(WEB, { recursive: true });

const exe =
  process.env.CHROME_PATH ??
  ['C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Google/Chrome/Application/chrome.exe'].find((p) => fs.existsSync(p));

const pages = [
  ['home', '/'],
  ['programmes', '/programmes'],
  ['admissions', '/admissions'],
  ['accessibility', '/support/accessibility'],
  ['travel', '/how-to-get-to-us'],
  ['portal', '/portal'],
];
const viewports = {
  desktop: { width: 1440, height: 900, deviceScaleFactor: 2 },
  tablet: { width: 834, height: 1112, deviceScaleFactor: 2, isMobile: true, hasTouch: true },
  mobile: { width: 390, height: 844, deviceScaleFactor: 3, isMobile: true, hasTouch: true },
};

// The Next.js dev indicator re-renders, so hide it with a style rule rather
// than removing nodes.
const hideDevUi = (page) => page.addStyleTag({ content: 'nextjs-portal, [data-nextjs-dev-tools-button], [data-next-badge-root] { display: none !important; }' });

const browser = await puppeteer.launch({ executablePath: exe, headless: 'new', args: ['--hide-scrollbars'] });
const written = [];
try {
  for (const [vpName, vp] of Object.entries(viewports)) {
    const page = await browser.newPage();
    await page.setViewport(vp);
    await page.emulateMediaFeatures([{ name: 'prefers-reduced-motion', value: 'reduce' }]);
    for (const [name, route] of pages) {
      await page.goto(BASE + route, { waitUntil: 'networkidle2', timeout: 60000 });
      await hideDevUi(page);
      await page.evaluate(() => {
        document.querySelectorAll('nextjs-portal, [data-nextjs-toast], [data-next-badge-root]').forEach((el) => el.remove());
        for (const p of document.querySelectorAll('p')) {
          if (!/Awaiting DISC approval/.test(p.textContent ?? '')) continue;
          const fig = p.closest('figure, article, li') ?? p;
          const section = fig.closest('section');
          fig.remove();
          if (section && !section.querySelector('figure, blockquote')) section.remove();
        }
      });
      await new Promise((r) => setTimeout(r, 600));
      for (const full of [false, true]) {
        const file = `${name}-${vpName}${full ? '-full' : ''}`;
        const png = path.join(RAW, `${file}.png`);
        await page.screenshot({ path: png, fullPage: full });
        // Web copies: cap width so retina shots stay light.
        const width = vpName === 'desktop' ? 1600 : vpName === 'tablet' ? 1000 : 780;
        // Full-page shots can exceed WebP's 16383px height limit: JPEG for those.
        const img = sharp(png).resize({ width, withoutEnlargement: true });
        if (full) await img.jpeg({ quality: 80, mozjpeg: true }).toFile(path.join(WEB, `${file}.jpg`));
        else await img.webp({ quality: 82 }).toFile(path.join(WEB, `${file}.webp`));
        written.push(file);
      }
    }
    // Mobile navigation open, a key part of the design.
    if (vpName === 'mobile') {
      await page.goto(BASE + '/', { waitUntil: 'networkidle2' });
      await hideDevUi(page);
      const opened = await page.evaluate(() => {
        const b = [...document.querySelectorAll('button')].find((x) => /menu/i.test(x.textContent ?? '') || /menu/i.test(x.getAttribute('aria-label') ?? ''));
        b?.click();
        return !!b;
      });
      if (opened) {
        await new Promise((r) => setTimeout(r, 800));
        const png = path.join(RAW, 'menu-mobile.png');
        await page.screenshot({ path: png });
        await sharp(png).resize({ width: 780 }).webp({ quality: 82 }).toFile(path.join(WEB, 'menu-mobile.webp'));
        written.push('menu-mobile');
      }
    }
    await page.close();
  }
} finally {
  await browser.close();
}
console.log(`captured ${written.length} shots:`, written.join(', '));
