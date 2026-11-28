// Builds the identity files in public/ from the one badge definition in
// src/identity/badge.ts. Run: node media-src/brand/build.mjs
// (The social card, banner and lockups are rendered from card.html with the
// real fonts: see render-cards.sh.)
import sharp from 'sharp';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { oBadgeSvg } from '../../src/identity/badge.ts';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const pub = (...p) => path.join(root, 'public', ...p);

// Vector masters, one per detail level, plus the favicon.
const svgs = {
  'brand/o-badge.svg': oBadgeSvg({ size: 512, detail: 'full', id: 'b', title: 'Oscar Senior' }),
  'brand/o-badge-mid.svg': oBadgeSvg({ size: 256, detail: 'mid', id: 'b', title: 'Oscar Senior' }),
  'brand/o-badge-tiny.svg': oBadgeSvg({ size: 64, detail: 'tiny', id: 'b', title: 'Oscar Senior' }),
  'favicon.svg': oBadgeSvg({ size: 32, detail: 'tiny', id: 'f', title: 'Oscar Senior' }),
};
for (const [name, body] of Object.entries(svgs)) fs.writeFileSync(pub(name), body + '\n');

const raster = (svg, size) => sharp(Buffer.from(svg), { density: 400 }).resize(size, size).png().toBuffer();

// Transparent PNGs of the full badge for documents and slides.
fs.writeFileSync(pub('brand/o-badge-512.png'), await raster(svgs['brand/o-badge.svg'], 512));
fs.writeFileSync(pub('brand/o-badge-1024.png'), await raster(svgs['brand/o-badge.svg'], 1024));

// Home-screen icon: iOS fills transparency with black and rounds the corners,
// so the cat sits on its own paper tile with breathing room.
const tile = (size) =>
  `<svg xmlns="http://www.w3.org/2000/svg" width="${size}" height="${size}" viewBox="0 0 256 256">` +
  `<rect width="256" height="256" fill="#f4f2ed"/>` +
  // The 100-unit cat drawn at 196 px, centred, with room for iOS's rounding.
  `<g transform="translate(30 30) scale(1.96)">${oBadgeSvg({ size: 256, detail: 'full', id: 'i' }).replace(/^<svg[^>]*>/, '').replace(/<\/svg>$/, '')}</g></svg>`;
fs.writeFileSync(pub('brand/apple-touch-icon.png'), await raster(tile(180), 180));
fs.writeFileSync(pub('brand/icon-512.png'), await raster(tile(512), 512));

// favicon.ico: 16 and 32 px from the tiny drawing, 48 px from the mid one.
const icoSizes = [16, 32, 48];
const imgs = await Promise.all(icoSizes.map((s) => raster(s < 48 ? svgs['favicon.svg'] : svgs['brand/o-badge-mid.svg'], s)));
const head = Buffer.alloc(6 + 16 * imgs.length);
head.writeUInt16LE(0, 0);
head.writeUInt16LE(1, 2);
head.writeUInt16LE(imgs.length, 4);
let offset = head.length;
imgs.forEach((b, i) => {
  const o = 6 + 16 * i;
  head.writeUInt8(icoSizes[i], o);
  head.writeUInt8(icoSizes[i], o + 1);
  head.writeUInt16LE(1, o + 4);
  head.writeUInt16LE(32, o + 6);
  head.writeUInt32LE(b.length, o + 8);
  head.writeUInt32LE(offset, o + 12);
  offset += b.length;
});
fs.writeFileSync(pub('favicon.ico'), Buffer.concat([head, ...imgs]));

// Retired identity files (the disc-and-slots mark).
for (const old of ['brand/mark.svg', 'brand/mark-on-dark.svg', 'brand/mark-on-light.svg', 'brand/icon-dark.svg', 'brand/icon-light.svg', 'brand/icon-light-512.png', 'brand/mark-loop.webm', 'brand/mark-loop.mp4']) {
  fs.rmSync(pub(old), { force: true });
}

console.log('brand files:', fs.readdirSync(pub('brand')).join(', '));
