// R23: appetite.test.mjs is edited in the lane, so its fixed-line blocks must be byte-identical to W's: the 'flirt is 0
// with a minor flag…' test, the M20 test, and every test block that names a minor or a kid window.
// node fixed_blocks.mjs <W app root> <lane app root>
import { readFileSync } from 'node:fs';
const [w, l] = process.argv.slice(2);
const F = 'tests/unit/mind/appetite.test.mjs';
const blocks = (src) => {
  const out = [];
  const re = /^test\(/gm;
  const idx = [];
  let m;
  while ((m = re.exec(src))) idx.push(m.index);
  for (let i = 0; i < idx.length; i++) {
    let end = i + 1 < idx.length ? idx[i + 1] : src.length;
    // a block ends at its own closing "});" line before any comment banner
    const body = src.slice(idx[i], end);
    const close = body.search(/^\}\);\s*$/m);
    out.push(close >= 0 ? body.slice(0, close + 3) : body);
  }
  return out;
};
const W = blocks(readFileSync(`${w}/${F}`, 'utf8')), L = readFileSync(`${l}/${F}`, 'utf8');
const fixed = W.filter(b => /^test\('flirt is 0 with a minor flag/.test(b) || /^test\('M20: every lust topic names adults'/.test(b) || /minor|kid/i.test(b));
let bad = 0;
for (const b of fixed) {
  const name = b.split('\n')[0].slice(0, 100);
  const ok = L.includes(b);
  if (!ok) bad++;
  console.log(`${ok ? 'same' : 'CHANGED'}: ${name}`);
}
console.log(bad ? `FAIL: ${bad} fixed block(s) changed` : `OK: ${fixed.length} fixed block(s) byte-identical`);
process.exit(bad ? 1 : 0);
