// Turns a rendered Blender frame sequence into the WebP sets the homepage
// film scrubs on scroll (src/components/FilmHero.astro):
//   public/media/film/<name>/0001.avif …    1920 px wide, desktop
//   public/media/film/<name>-m/0001.avif …  960 px wide, phones
// AVIF keeps far more detail than WebP at the same size (WebP at ~20 KB a
// frame smeared the Skyward renders badly); 4:4:4 chroma keeps small lights
// their true colour.
// Run after rendering:  node media-src/encode-film.mjs <name> [part …]
//   node media-src/encode-film.mjs skyward skyward skyward-orbit
// joins several rendered parts (media-src/render/<part>/) into one sequence.
import sharp from 'sharp';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const name = process.argv[2] ?? 'silicon';
const parts = process.argv.length > 3 ? process.argv.slice(3) : [name];
const frames = parts.flatMap((part) => {
  const dir = path.join(root, 'media-src/render', part);
  const list = fs.readdirSync(dir).filter((f) => /^\d{4}\.png$/.test(f)).sort();
  if (!list.length) throw new Error(`no frames in ${dir}`);
  return list.map((f) => path.join(dir, f));
});

const sets = [
  { dir: path.join(root, 'public/media/film', name), width: 1920, quality: 62 },
  { dir: path.join(root, 'public/media/film', `${name}-m`), width: 960, quality: 58 },
];
for (const s of sets) {
  fs.rmSync(s.dir, { recursive: true, force: true });
  fs.mkdirSync(s.dir, { recursive: true });
}
// Renumber from 0001 so the player can assume a contiguous sequence.
let i = 0;
for (const f of frames) {
  i++;
  const out = `${String(i).padStart(4, '0')}.avif`;
  await Promise.all(
    sets.map((s) => sharp(f).removeAlpha().resize({ width: s.width, kernel: 'lanczos3' }).avif({ quality: s.quality, effort: 5, chromaSubsampling: '4:4:4' }).toFile(path.join(s.dir, out))),
  );
}
for (const s of sets) {
  const bytes = fs.readdirSync(s.dir).reduce((n, f) => n + fs.statSync(path.join(s.dir, f)).size, 0);
  console.log(`${path.relative(root, s.dir)}: ${i} frames, ${(bytes / 1e6).toFixed(1)} MB`);
}
