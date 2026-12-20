// Real captures of THE ART OF THE WEB for the case study: every work at two moments, the title, the finale and the
// Making-of, on desktop and phone. node media-src/aotw/stills.mjs URL OUTDIR
import puppeteer from 'puppeteer-core';
import { mkdirSync } from 'node:fs';
const [, , url, out] = process.argv;
mkdirSync(out, { recursive: true });
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const browser = await puppeteer.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: 'new',
  args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--hide-scrollbars'] });
const slug = (t) => t.toLowerCase().replace(/&/g, 'and').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
async function session(name, viewport, only) {
  const page = await browser.newPage();
  await page.setViewport(viewport);
  page.on('pageerror', (e) => console.log('PAGEERROR', e.message));
  page.on('console', (m) => m.type() === 'error' && console.log('console', m.text()));
  await page.goto(url, { waitUntil: 'networkidle0' });
  await wait(2200);
  await page.screenshot({ path: `${out}/${name}-00-title.png` });
  await page.mouse.move(viewport.width * 0.62, viewport.height * 0.42);
  await page.mouse.wheel({ deltaY: 30 });
  await wait(2500);
  const titles = await page.evaluate(() => __show.ROOMS.map((r) => r.title));
  for (const [j, t] of titles.entries()) {
    if (only && !only.includes(j)) continue;
    for (const f of [0.35, 0.6]) {
      await page.evaluate((j, f) => __show.at(j, f), j, f);
      await page.mouse.move(viewport.width * (0.55 + 0.1 * f), viewport.height * 0.45);
      await wait(2600);
      await page.screenshot({ path: `${out}/${name}-${String(j + 1).padStart(2, '0')}-${slug(t)}-${f}.png` });
    }
  }
  if (!only) {
    await page.evaluate(() => scrollTo(0, (__show.TOTAL_VH - 0.6) * innerHeight)); await wait(3500);
    await page.screenshot({ path: `${out}/${name}-28-finale.png` });
    await page.evaluate(() => scrollTo(0, (__show.TOTAL_VH + 1.2) * innerHeight)); await wait(3000);
    await page.screenshot({ path: `${out}/${name}-29-making-of.png` });
    await page.evaluate(() => scrollBy(0, innerHeight * 2.2)); await wait(2000);
    await page.screenshot({ path: `${out}/${name}-30-making-of-spread.png` });
    console.log(name, 'fps', await page.evaluate(() => __show.fps));
  }
  await page.close();
}
await session('desk', { width: 1920, height: 1200, deviceScaleFactor: 1 });
await session('phone', { width: 393, height: 852, deviceScaleFactor: 3, isMobile: true, hasTouch: true }, [0, 2, 4, 7, 12, 16, 17, 25]);
await browser.close();
