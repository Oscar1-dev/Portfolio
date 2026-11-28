// Cipher-style text decode: [data-decode] elements resolve from random glyphs
// into their real text, left to right. Only the text changes (nested markup
// such as the headline's accent span is kept), and only in Full motion.
// Elements using this must carry their real text separately for assistive
// technology (see DiscHero: an sr-only copy plus aria-hidden on the visual).
const GLYPHS = '!<>-_\\/[]{}=+*^?#$%01ABCDEF';
const DURATION = 1100; // ms for the whole string

function run(el: HTMLElement) {
  if (el.dataset.decoded) return;
  el.dataset.decoded = 'true';
  const nodes: { node: Text; text: string; start: number }[] = [];
  const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
  let total = 0;
  for (let n = walker.nextNode(); n; n = walker.nextNode()) {
    const text = n.nodeValue ?? '';
    nodes.push({ node: n as Text, text, start: total });
    total += text.length;
  }
  if (!total) return;
  const t0 = performance.now();
  const frame = (now: number) => {
    const p = Math.min(1, (now - t0) / DURATION);
    const resolved = Math.floor(p * total);
    for (const { node, text, start } of nodes) {
      let out = '';
      for (let i = 0; i < text.length; i++) {
        const ch = text[i];
        // Spaces stay spaces so the layout never jumps.
        out += start + i < resolved || ch === ' ' || ch === '\n' ? ch : GLYPHS[(Math.random() * GLYPHS.length) | 0];
      }
      node.nodeValue = out;
    }
    if (p < 1) requestAnimationFrame(frame);
  };
  requestAnimationFrame(frame);
}

export function mountDecode(): void {
  if (!document.documentElement.classList.contains('motion-ok')) return;
  const els = [...document.querySelectorAll<HTMLElement>('[data-decode]')];
  if (!els.length) return;
  // Wait for the boot intro to finish, if it is playing.
  const go = () => els.forEach(run);
  if (document.documentElement.dataset.booting === 'true') document.addEventListener('boot:done', go, { once: true });
  else go();
}
