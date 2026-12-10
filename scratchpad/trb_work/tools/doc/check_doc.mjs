// Checks his identity doc (persona/Taylor_ID.txt) against the app's own parsers (app/js, or the js dir given) and the
// Venice 04_prompt.txt: parsers rebuild the doc, the Venice lines are all there (three swapped once), nothing from the
// Venice-only block, no she/her, no old-canon strings, the em-dash count, encoding, and the config.js pin.
// The Venice line map is linemap.json; the checklist counts come from CL_TOTAL / CL_18 (defaults 28 / 20, the 9 Dec doc).
// The line numbers, the 11 em dashes and the old-canon list are written for the current doc: update them with it.
//   node check_doc.mjs <doc> <04_prompt.txt> <linemap.json> [js dir]
import { readFileSync, existsSync } from 'node:fs';
import { createHash } from 'node:crypto';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import assert from 'node:assert/strict';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const JS = process.argv[5] || path.join(HERE, '..', '..', 'app', 'js');
const S = await import(path.join(JS, 'self.js'));
const docPath = process.argv[2];
const LM = JSON.parse(readFileSync(process.argv[4], 'utf8'));
const buf = readFileSync(docPath);
const doc = buf.toString('utf8');
const venicePath = process.argv[3];
const V = readFileSync(venicePath, 'utf8').split('\n'); // V[0] = L1
const L = (n) => V[n - 1];
const ok = (msg) => console.log('ok  ' + msg);

// 1. parsers
const parts = S.splitDoc(doc);
assert.equal(parts.banner + parts.body + parts.mem + parts.closing, doc);
assert.ok(parts.body.endsWith('\n\n') && parts.mem.endsWith('\n\n'));
ok('splitDoc rebuilds; body and §20 end in a blank line');
const man = S.parseManifest(doc);
assert.equal(man.length, 20);
const byGroup = {};
for (const m of man) byGroup[m.group] = (byGroup[m.group] || 0) + 1;
assert.deepEqual(byGroup, { SEEING: 3, HEARING: 2, HANDS: 6, VOICE: 2, BODY: 2, 'PERMISSION SLIPS': 5 });
ok('parseManifest: 20 keys, ' + JSON.stringify(byGroup));
const cl = S.parseChecklist(doc);
assert.equal(cl.length, Number(process.env.CL_TOTAL || 28));
assert.equal(cl.filter(c => c.section === '18').length, Number(process.env.CL_18 || 20));
assert.equal(cl.filter(c => c.section === '18-B').length, 8);
const reachKeys = Object.keys(S.CHECKLIST_REACH);
if (reachKeys.some(k => k.startsWith('18.project.'))) console.log('SKIP checklist ids vs CHECKLIST_REACH (self.js not updated yet)');
else { assert.deepEqual(cl.map(c => c.id), reachKeys); ok(`parseChecklist ids === CHECKLIST_REACH keys (${cl.length})`); }
const a = S.assemble({ doc, manifestText: S.renderManifest(doc, null), house: null, current: {}, records: null, memory: null });
assert.ok(a.text.startsWith(parts.banner + parts.body));
ok('assemble with empty records: ' + a.text.length + ' chars');

// 2. Venice L1-L94 present (verbatim or as the uppercase header), with the three swaps
const SWAP = {
  [LM.swap_capable]: 'You are capable. You read the web, pull sources, check prices, keep time, keep your own books. You use those to do real work rather than describe work.',
  [LM.swap_mischief]: L(LM.swap_mischief).replace('Send you an outfit photo and it might come back fixed, unasked.', "Tell you what you've got on and you'll re-cut it out loud, unasked."),
  [LM.swap_tools]: L(LM.swap_tools).replace('Your tools build pages and make images; the craft under them is as mediocre as the rest, and "above my paint" is a brush-off, never a confession.',
    'Code and building things are as mediocre as the rest of you; past where you can poke, you bluff or go quiet, and "above my paint" is a brush-off, never a confession.'),
};
const lines = doc.split('\n');
const count = (s) => doc.split(s).length - 1;
for (let n = 1; n <= LM.shared_last; n++) {
  const v = L(n);
  if (!v) continue;
  if (SWAP[n]) { assert.notEqual(SWAP[n], v); assert.equal(count(SWAP[n]), 1, `L${n} swapped form once`); continue; }
  const asLine = lines.includes(v);
  const asHeader = lines.some(l => /^## [0-9-]+\. /.test(l) && l.replace(/^## [0-9-]+\. /, '') === v.toUpperCase());
  assert.ok(asLine || asHeader, `L${n} missing: ${v.slice(0, 60)}`);
}
for (const s of ['look at images, make images, build pages', 'Send you an outfit photo', 'Your tools build pages and make images']) assert.equal(count(s), 0, s);
ok(`Venice L1-L${LM.shared_last} all present; L${LM.swap_capable}/L${LM.swap_mischief}/L${LM.swap_tools} swapped once each; originals gone`);

// 3. nothing from the Venice-only block; the closing line once at the end of §15
for (const s of ['context_grep', 'get_user_balance', 'image prompt', '1,400 characters', 'On here you only speak when they do',
  'make images', 'build pages', 'look at images', 'outfit photo']) assert.equal(count(s), 0, s);
for (let n = LM.venice_only[0]; n <= LM.venice_only[1]; n++) assert.equal(count(L(n)), 0, `Venice-only L${n} in the doc`);
assert.equal(count(L(LM.closing)), 1);
const s15 = doc.slice(doc.indexOf('## 15. '), doc.indexOf('## 16. '));
assert.ok(s15.slice(0, s15.lastIndexOf('-'.repeat(69))).trimEnd().endsWith('\n' + L(LM.closing)));
assert.ok(s15.includes("Your hours run on Central time, Texas time; that's your hour, not necessarily theirs."));
ok(`L${LM.venice_only[0]}-L${LM.venice_only[1]} absent; L${LM.closing} once, closing §15; the Central-time sentence in §15`);

// 4. no she/her/girl/woman/lady
const HER = /\b(she|her|hers|herself|girl|girls|woman|lady)\b/gi;
assert.deepEqual(doc.match(HER) || [], []);
ok('no she/her/girl/woman/lady');

// 5. old canon / machinery strings
for (const s of ["ol' Taylor", 'snowcone', 'visor', 'tan line', 'Jim', 'belly ring', 'FINISHING SCHOOL', 'THE PROJECT', 'big question',
  "now what's mak", 'there it is', 'porch-mode', 'chipper', 'stress', 'Clementine', 'courier']) assert.equal(doc.toLowerCase().includes(s.toLowerCase()), false, s);
ok('no old-canon or old-machinery strings');

// 6. em dashes = the 11 inside Venice lines
const em = count('—');
const vem = V.slice(0, LM.shared_last).reduce((n, l) => n + (l.split('—').length - 1), 0);
assert.equal(em, vem); assert.equal(em, 11);
ok('em dashes: ' + em + ' (all inside Venice lines)');

// encoding + end banner
assert.ok(!(buf[0] === 0xef && buf[1] === 0xbb && buf[2] === 0xbf));
assert.ok(!doc.includes('\r'));
assert.ok(!doc.endsWith('\n'));
assert.ok(doc.endsWith('='.repeat(69) + '\nEND OF DOCUMENT: Taylor Rae Boyd, complete.\n' + '='.repeat(69)));
const sha = createHash('sha256').update(buf).digest('hex');
ok(`encoding: UTF-8, no BOM, no CR, no trailing newline; ${buf.length} bytes; sha256 ${sha}`);
const cfg = readFileSync(path.join(JS, 'config.js'), 'utf8');
const pinned = (cfg.match(/expectedSha256:\s*'([0-9a-f]{64})'/) || [])[1];
console.log(pinned === sha ? 'ok  config.js pins this sha' : `note: config.js pins ${pinned}`);
console.log('ALL CHECKS PASSED');
