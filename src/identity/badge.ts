// Oscar Senior's mark: a soft black cat head, tilted, with two white dot eyes
// and an iridescent rim of light (pink → violet → cyan) along its lower edge.
// Generated as an SVG string so the header, favicon and exported files all
// come from one drawing. (`oBadgeSvg` keeps its old name so callers still work.)
//
// Detail levels:
//   full  (>= 64px)  soft edge, halo, blurred iridescent rim
//   mid   (28-63px)  lighter blur so the silhouette stays crisp
//   tiny  (< 28px)   no blur; bigger eyes; solid rim, for favicons
export type BadgeDetail = 'full' | 'mid' | 'tiny';
export const detailFor = (size: number): BadgeDetail => (size >= 64 ? 'full' : size >= 28 ? 'mid' : 'tiny');

// Head with two ears, drawn upright on a 100 grid, then tilted -14°.
const HEAD =
  'M17 47C15 37 16 28 20 19C27 24 33 29 40 32C48 30 56 30 63 32C67 26 72 20 78 15C83 25 87 37 88 49C90 66 84 81 68 87C56 92 41 92 30 86C19 80 14 63 17 47Z';

let seq = 0;

export function oBadgeSvg(opts: { size: number; detail?: BadgeDetail; id?: string; title?: string; className?: string }): string {
  const { size, title, className } = opts;
  const detail = opts.detail ?? detailFor(size);
  const id = opts.id ?? `cat${(seq++).toString(36)}`;
  const full = detail === 'full';
  const tiny = detail === 'tiny';
  const eyeR = tiny ? 8 : 6.2;
  const a11y = title ? `role="img" aria-label="${title}"` : 'aria-hidden="true" focusable="false"';
  const soft = full ? 1.1 : 0.5;
  return `<svg ${a11y}${className ? ` class="${className}"` : ''} width="${size}" height="${size}" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
<defs>
<linearGradient id="${id}i" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ff5fd2"/><stop offset=".5" stop-color="#9a6bff"/><stop offset="1" stop-color="#36d2ff"/></linearGradient>
${tiny ? '' : `<filter id="${id}r" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="${full ? 2.4 : 1.2}"/></filter>
<filter id="${id}s" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="${soft}"/></filter>`}
${full ? `<filter id="${id}h" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="7"/></filter>` : ''}
</defs>
<g transform="rotate(-14 52 56)">
${full ? `<path d="${HEAD}" fill="#000" opacity=".28" filter="url(#${id}h)" transform="translate(0 3)"/>` : ''}
<path d="${HEAD}" fill="url(#${id}i)" transform="translate(${tiny ? '2.2 2.6' : '3 3.4'})"${tiny ? '' : ` filter="url(#${id}r)"`}/>
<path d="${HEAD}" fill="#0b0a0d"${tiny ? '' : ` filter="url(#${id}s)"`}/>
<path d="${HEAD}" fill="none" stroke="#fff" stroke-opacity=".16" stroke-width="1.2" transform="translate(-0.6 -0.8)"${tiny ? '' : ` filter="url(#${id}s)"`}/>
<circle cx="40" cy="64" r="${eyeR}" fill="#fff"/>
<circle cx="66" cy="57" r="${eyeR}" fill="#fff"/>
</g>
</svg>`;
}
