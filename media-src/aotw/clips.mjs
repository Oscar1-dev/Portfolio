// Screen recordings of THE ART OF THE WEB being used, frame-perfect. The exhibition's own clock (performance.now and
// requestAnimationFrame, read only in lab/show/main.js) is replaced by a virtual one that advances 1/60 s per tick, so
// every output frame is rendered by the real site at full quality and the footage plays at true speed, however long a
// screenshot takes; page timers run on it too. CSS transitions are slowed to the same pace. Each clip is a timeline: for a time t in seconds it
// says where the visit is (chapter and progress), where the pointer is, whether it is pressed, and what is typed.
//   node media-src/aotw/clips.mjs URL OUTDIR [clip names...]   → OUTDIR/<clip>.mp4
import puppeteer from 'puppeteer-core';
import { mkdirSync, rmSync } from 'node:fs';
import { execFileSync } from 'node:child_process';

const [, , url, out, ...pick] = process.argv;
const W = +(process.env.W || 1600), H = +(process.env.H || 1000), FPS = 30;
const ease = (k) => (k < 0.5 ? 2 * k * k : 1 - (-2 * k + 2) ** 2 / 2);
const lerp = (a, b, k) => a + (b - a) * k;
/** Piecewise path through [t, x, y] keys, eased between keys. */
const track = (keys) => (t) => {
  if (t <= keys[0][0]) return keys[0].slice(1);
  for (let i = 1; i < keys.length; i++) if (t <= keys[i][0]) { const [t0, ...a] = keys[i - 1], [t1, ...b] = keys[i], k = ease((t - t0) / (t1 - t0)); return a.map((v, n) => lerp(v, b[n], k)); }
  return keys.at(-1).slice(1);
};
const span = (t, t0, t1) => Math.min(1, Math.max(0, (t - t0) / (t1 - t0)));

const CLIPS = {
  // The title, the doors opening on the first scroll, and the first chapter arriving.
  opening: { secs: 6.5, room: 'Type becomes matter', intro: true, plan: (t) => ({ f: t < 2 ? null : lerp(0, 0.28, ease(span(t, 2.6, 6.5))), wheel: t >= 2 && t < 2.05, mouse: [0.62, 0.45] }) },
  hold: { secs: 6.5, room: 'Type becomes matter', plan: (t) => ({ f: 0.36, mouse: [0.5, 0.5], down: t > 1 && t < 4.6 }) },
  type: { secs: 7, room: 'In motion', plan: (t) => ({ f: lerp(0.42, 0.62, span(t, 0, 7)), mouse: track([[0, 0.55, 0.5], [7, 0.45, 0.55]])(t), click: t > 0.6 && t < 0.65, text: t > 1 ? 'HELLO OSCAR'.slice(0, Math.floor((t - 1) / 0.16)) : '' }) },
  glass: { secs: 6, room: 'Glass', plan: (t) => ({ f: 0.5, mouse: track([[0.5, 0.35, 0.5], [2.2, 0.7, 0.45], [4, 0.4, 0.55], [5.6, 0.6, 0.5]])(t), down: t > 0.5 && t < 5.6 }) },
  caustics: { secs: 6.5, room: 'Caustics', plan: (t) => ({ f: 0.4, mouse: track([[0, 0.5, 0.5], [2, 0.5, 0.5], [2.6, 0.2, 0.3], [3.2, 0.8, 0.7], [3.8, 0.3, 0.7], [4.4, 0.7, 0.3], [5, 0.5, 0.5]])(t) }) },
  threads: { secs: 6.5, room: 'Threads', plan: (t) => ({ f: lerp(0.45, 0.58, span(t, 4, 6.5)), mouse: track([[0, 0.1, 0.5], [0.8, 0.1, 0.5], [1.3, 0.9, 0.55], [1.8, 0.1, 0.45], [2.3, 0.9, 0.55], [2.8, 0.1, 0.5], [3.4, 0.5, 0.5]])(t) }) },
  stairwell: { secs: 6.5, room: 'Stairwell', plan: (t) => ({ f: lerp(0.2, 0.5, ease(span(t, 0, 3))), mouse: track([[0, 0.5, 0.5], [4.5, 0.5, 0.5], [6.5, 0.62, 0.42]])(t), click: t > 3.2 && t < 3.25 }) },
  lasers: { secs: 6, room: 'Light, space & motion', plan: (t) => ({ f: 0.3, mouse: track([[0, 0.5, 0.5], [1.5, 0.2, 0.3], [3, 0.8, 0.35], [4.5, 0.5, 0.75], [6, 0.35, 0.5]])(t) }) },
  wall: { secs: 6, room: 'The wall', plan: (t) => ({ f: lerp(0.12, 0.78, ease(span(t, 0, 6))), mouse: [0.55, 0.45] }) },
  chrome: { secs: 5.5, room: 'Liquid chrome', plan: (t) => ({ f: lerp(0.2, 0.8, ease(span(t, 0, 5.5))), mouse: [0.6, 0.45] }) },
  agate: { secs: 5, room: 'Agate', plan: (t) => ({ f: lerp(0.25, 0.7, ease(span(t, 0, 5))), mouse: [0.55, 0.5] }) },
  making: { secs: 7, making: true, plan: (t) => ({ y: t < 1.5 ? -0.6 : lerp(-0.6, 3.2, ease(span(t, 1.5, 7))), mouse: [0.7, 0.5] }) },
};

const browser = await puppeteer.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: 'new',
  args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--hide-scrollbars'] });

for (const [name, clip] of Object.entries(CLIPS)) {
  if (pick.length && !pick.includes(name)) continue;
  const page = await browser.newPage();
  await page.setViewport({ width: W, height: H });
  page.on('pageerror', (e) => console.log(name, 'PAGEERROR', e.message));
  await page.evaluateOnNewDocument(() => {
    let vt = 1000, id = 0; const queue = new Map();
    performance.now = () => vt;
    window.requestAnimationFrame = (cb) => (queue.set(++id, cb), id);
    window.cancelAnimationFrame = (i) => queue.delete(i);
    const timers = new Map(); let tid = 0;
    window.setTimeout = (cb, ms = 0, ...a) => (timers.set(++tid, [vt + ms, () => cb(...a)]), tid);
    window.clearTimeout = (i) => timers.delete(i);
    window.__tick = (ms) => {
      vt += ms;
      for (const [i, [due, run]] of [...timers]) if (due <= vt) { timers.delete(i); run(); }
      const cbs = [...queue.values()]; queue.clear(); for (const cb of cbs) cb(vt);
    };
  });
  await page.goto(url, { waitUntil: 'networkidle0' });
  const cdp = await page.createCDPSession();
  await cdp.send('Animation.enable');
  const tick = (n) => page.evaluate((n) => { for (let i = 0; i < n; i++) __tick(1000 / 60); }, n);
  for (let i = 0; i < 400 && !(await page.evaluate(() => !!window.__show)); i++) { await tick(6); await new Promise((r) => setTimeout(r, 25)); }
  await tick(90);
  const j = clip.room ? await page.evaluate((t) => __show.ROOMS.findIndex((r) => r.title === t), clip.room) : -1;
  if (!clip.intro) {
    await page.mouse.move(W * 0.6, H * 0.45); await page.mouse.wheel({ deltaY: 30 });
    await tick(150); await new Promise((r) => setTimeout(r, 1800)); // the intro's timers run on the virtual clock, its CSS in real time
    const first = clip.making ? null : clip.plan(0).f;
    if (clip.making) await page.evaluate(() => scrollTo(0, (__show.TOTAL_VH - 0.6) * innerHeight));
    else await page.evaluate((j, f) => __show.at(j, f), j, first);
    await tick(150);
  }
  // Pace CSS to the capture: measure how long a captured frame takes, and slow transitions to match.
  const t0 = Date.now(); for (let i = 0; i < 6; i++) { await tick(2); await page.screenshot({ type: 'jpeg', quality: 92 }); }
  const rate = Math.min(1, (1000 / FPS) / ((Date.now() - t0) / 6));
  await cdp.send('Animation.setPlaybackRate', { playbackRate: rate });

  const dir = `${out}/${name}`; rmSync(dir, { recursive: true, force: true }); mkdirSync(dir, { recursive: true });
  let down = false, typed = '', last = null;
  const frames = Math.round(clip.secs * FPS);
  for (let i = 0; i < frames; i++) {
    const s = clip.plan(i / FPS);
    if (s.f != null && j >= 0) await page.evaluate((j, f) => __show.at(j, f), j, s.f);
    if (s.y != null) await page.evaluate((y) => scrollTo(0, (__show.TOTAL_VH + y) * innerHeight), s.y);
    const [mx, my] = s.mouse.map((v, n) => v * (n ? H : W));
    if (!last || last[0] !== mx || last[1] !== my) { await page.mouse.move(mx, my); last = [mx, my]; }
    if (s.wheel) await page.mouse.wheel({ deltaY: 30 });
    if (s.click) await page.mouse.click(mx, my);
    if (s.down && !down) { await page.mouse.down(); down = true; }
    if (!s.down && down) { await page.mouse.up(); down = false; }
    if (s.text && s.text.length > typed.length) { await page.keyboard.type(s.text.slice(typed.length)); typed = s.text; }
    await tick(2);
    await page.screenshot({ path: `${dir}/${String(i).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 94 });
  }
  execFileSync('ffmpeg', ['-y', '-v', 'error', '-framerate', String(FPS), '-i', `${dir}/%04d.jpg`, '-c:v', 'libx264', '-preset', 'slow', '-crf', '20',
    '-pix_fmt', 'yuv420p', '-movflags', '+faststart', `${out}/${name}.mp4`]);
  console.log(name, `${frames} frames, css rate ${rate.toFixed(2)}, site fps ${await page.evaluate(() => __show.fps)}, q ${await page.evaluate(() => __show.q)}`);
  await page.close();
}
await browser.close();
