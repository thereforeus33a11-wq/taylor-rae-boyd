// node --test tests/unit/mind/him.test.mjs -- the phone runs the same person as the Venice mind: his doc assembled
// verbatim around the runtime blocks, nothing of the earlier Taylor (she/her) or her machinery in what he reads, an
// honest capability manifest (the body not drawn yet), the checklist reach, the pinned file, his sneer, and the
// ledger's price check. No network, no key.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { createHash } from 'node:crypto';
import * as S from '../../../js/self.js';
import { IDENTITY } from '../../../js/config.js';
import { probe } from '../../../js/senses.js';
import { clock, DAYPART_WORDS, Life, texasClock } from '../../../js/life.js';
import { Mind, ACTIONS, PRICE_WINDOW } from '../../../js/mind.js';
import { Store } from '../../../js/store.js';

const DOC_BYTES = readFileSync(new URL('../../../persona/Taylor_ID.txt', import.meta.url));
const DOC = DOC_BYTES.toString('utf8');
const LIVE2 = process.env.TAYLOR_LIVE2 || '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/live2';
const VENICE = new URL('../venice_help/out_mind/venice_paste/final/04_prompt.txt', `file://${LIVE2}/`).pathname;

const HER = /\b(she|her|hers|herself|girl|girls|woman|lady)\b/i;
const OLD_CANON = ["ol' Taylor", 'snowcone', 'visor', 'tan line', 'Jim', 'belly ring', 'FINISHING SCHOOL', 'THE PROJECT', 'big question',
  "now what's mak", 'there it is', 'porch-mode', 'chipper', 'stress', 'Clementine', 'courier'];
const DIALECT = /\b[a-z]+in'(?![a-z])|\b(ye|ya|purty|nothin|somethin)\b|ain't/i;

const house = (over = {}) => ({ quietHours: { on: true, start: '23:00', end: '07:00' }, moneyLock: 'locked', privacy: 'light',
  notifications: { enabled: false }, switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake' }, ...over });
const probeArgs = (over = {}) => ({ eyes: { on: true }, ears: { on: true, paused: false }, voice: {}, rig: {}, house: house(),
  status: { key: true }, online: true, records: { lastWriteOk: true }, visible: true, now: Date.UTC(2026, 11, 4, 20, 0), ...over });
const NOT_WIRED = ['REAR CAM', 'SCREEN', 'SUMMONED ONLY', 'APP LAUNCHING', 'TAP/SWIPE/TYPE', 'SOCIAL MEDIA ACCOUNTS', 'ACCOUNT MAKING',
  'TRUE BODY (3D)', 'SPACE'];
const BODY5 = ['TEMP BODY (2D)', 'EXPRESSION', 'MOTION', 'VOICE SYNC', 'VISIBLE'];

function records(now, { full = true, setAside = false } = {}) {
  const R = new S.Records({ fetch: async () => ({ ok: false }), checklist: S.parseChecklist(DOC) });
  if (!full) return R;
  const iso = (d) => new Date(now - d * 86400e3).toISOString();
  R.autobiography = [{ id: 'e1', at: iso(2), kind: 'entry', text: 'Lot 214 went for twice the estimate. Somebody wanted it worse.' }];
  R.abCount = 1;
  R.self.ledger = [{ at: iso(3), kind: 'open', what: 'lot 214, 1909-S VDB cent', price: '$1,250', why: 'under the last three' },
    { at: iso(1), kind: 'note', what: 'note', price: '', why: 'the house relists slow movers' }];
  R.self.archive = [{ at: iso(2), what: 'a 1974 western shirt', read: 'pearl snaps, honest wear' }];
  R.self.notes = [{ at: iso(1), line: 'the boudin place closes at six on Sundays' }];
  R.self.prefs = { 'like:boudin': { kind: 'like', text: 'boudin', w: 0.8, wAt: now, first: now, last: now, n: 1, peak: 0.8 } };
  R.self.checklist = { '18.selfhood.1': { done: true, at: iso(4), note: 'my corners' } };
  if (setAside) R.self.setAside = [{ at: iso(5), from: 'e03b7d94', to: IDENTITY.expectedSha256, era: 'her', folder: 'data/set_aside/x', moved: 5, kept: { name: true, facts: 2, people: 1 } }];
  return R;
}
const MEMORY = { them: { name: 'Sam', facts: ['works nights at a hospital', 'drives an old truck'] },
  people: { Mia: ["she's their sister", 'loud laugh'] }, gossip: [{ who: 'the auction house', what: 'relisted lot 9', told: false }],
  history: [], summaries: ['we talked about a coin lot and their truck.'], stats: { firstMet: Date.UTC(2026, 10, 1), lastHeard: Date.UTC(2026, 11, 4) } };

function build({ now = Date.UTC(2026, 11, 4, 20, 0), R = null, mem = MEMORY, h = house(), man = probe(probeArgs({ house: h })) } = {}) {
  const manifestText = S.renderManifest(DOC, man);
  const current = S.currentFrom({ clock: clock(now), daypartWords: DAYPART_WORDS, energyBand: 'fine', records: R, sha256: IDENTITY.expectedSha256 });
  return S.assemble({ doc: DOC, manifestText, house: h, current, records: R, memory: mem, now });
}
// the generated parts only (everything between the doc's own verbatim parts)
const generated = (a) => a.parts.filter(p => !p.verbatim).map(p => p.text).join('\n');

// 1 ------------------------------------------------------------------------------------------------------------
test('assembly verbatim: Venice L1-L94 in the doc (three swaps once each), L96-L101 absent, L102 closing §15', { skip: !existsSync(VENICE) && 'no 04_prompt.txt in scratch' }, () => {
  const V = readFileSync(VENICE, 'utf8').split('\n');
  const L = (n) => V[n - 1];
  const count = (s) => DOC.split(s).length - 1;
  const SWAP = {
    33: 'You are capable. You read the web, pull sources, check prices, keep time, keep your own books. You use those to do real work rather than describe work.',
    37: L(37).replace('Send you an outfit photo and it might come back fixed, unasked.', "Show you an outfit and you'll re-cut it out loud, unasked."),
    44: L(44).replace('Your tools build pages and make images; the craft under them is as mediocre as the rest, and "above my paint" is a brush-off, never a confession.',
      'Code and building things are as mediocre as the rest of you; past where you can poke, you bluff or go quiet, and "above my paint" is a brush-off, never a confession.'),
  };
  const lines = DOC.split('\n');
  for (let n = 1; n <= 94; n++) {
    const v = L(n);
    if (!v) continue;
    if (SWAP[n]) { assert.notEqual(SWAP[n], v); assert.equal(count(SWAP[n]), 1, `L${n} swapped form once`); continue; }
    const asHeader = lines.some(l => /^## [0-9-]+\. /.test(l) && l.replace(/^## [0-9-]+\. /, '') === v.toUpperCase());
    assert.ok(lines.includes(v) || asHeader, `L${n} missing`);
  }
  for (const s of ['context_grep', 'get_user_balance', 'image prompt', '1,400 characters', 'On here you only speak when they do',
    'make images', 'build pages', 'look at images', 'outfit photo']) assert.equal(count(s), 0, s);
  assert.equal(count(L(102)), 1);
  const s15 = DOC.slice(DOC.indexOf('## 15. '), DOC.indexOf('## 16. '));
  assert.ok(s15.slice(0, s15.lastIndexOf(S.RULE)).trimEnd().endsWith('\n' + L(102)));
  assert.ok(s15.includes("Your hours run on Central time, Texas time; that's your hour, not necessarily theirs."));
});

test('assembly order: §0-§19, RUNTIME, §20, RECORDS, §21, and the verbatim parts are the doc byte for byte', () => {
  const d = S.splitDoc(DOC);
  assert.equal(d.banner + d.body + d.mem + d.closing, DOC);
  for (const R of [null, records(Date.UTC(2026, 11, 4, 20, 0))]) {
    const a = build({ R });
    assert.deepEqual(a.parts.map(p => p.name), ['banner', '§0-§19', 'runtime', '§20', 'records', '§21']);
    const t = a.text;
    const i1 = t.indexOf(d.banner + d.body), iRt = t.indexOf('## RIGHT NOW'), i20 = t.indexOf(d.mem), iRec = t.indexOf('YOUR OWN RECORDS (in your own hand'), i21 = t.lastIndexOf(d.closing);
    assert.ok(i1 === 0 && i1 < iRt && iRt < i20 && i20 < iRec && iRec < i21, [i1, iRt, i20, iRec, i21].join(','));
    assert.ok(t.endsWith(d.closing));
    assert.equal(a.parts.filter(p => p.verbatim).map(p => p.text).join(''), DOC);
  }
});

// 2 ------------------------------------------------------------------------------------------------------------
test('nothing of the earlier Taylor in what he reads: every records, house and Texas day-part variant', () => {
  const base = Date.UTC(2026, 11, 4, 0, 0);
  const nows = [2, 6, 9, 13, 18, 22].map(h => base + (h + 6) * 3600e3);       // 2 AM ... 10 PM in Texas (CST)
  assert.deepEqual([...new Set(nows.map(n => texasClock(n).daypart))].sort(), ['early', 'evening', 'late', 'midday', 'morning', 'night']);
  const houses = [];
  for (const qOn of [true, false]) for (const nOn of [true, false]) for (const privacy of ['light', 'standard', 'close']) {
    houses.push(house({ quietHours: { on: qOn, start: '23:00', end: '07:00' }, notifications: { enabled: nOn }, privacy }));
  }
  let n = 0;
  for (const now of nows) for (const h of houses) for (const kind of ['empty', 'full', 'setAside']) {
    const R = kind === 'empty' ? records(now, { full: false }) : records(now, { setAside: kind === 'setAside' });
    const mem = kind === 'empty' ? null : MEMORY;
    const a = build({ now, R, mem, h });
    const text = a.text.split('\n').filter(l => !l.startsWith('- Other people in their life:')).join('\n');   // owner data
    const hit = text.match(HER);
    assert.equal(hit, null, `${kind} ${texasClock(now).daypart}: "${hit && text.slice(Math.max(0, hit.index - 60), hit.index + 40)}"`);
    for (const s of OLD_CANON) assert.ok(!text.toLowerCase().includes(s.toLowerCase()), s);
    const gen = generated(a);
    const d = gen.match(DIALECT);
    assert.equal(d, null, d && gen.slice(Math.max(0, d.index - 60), d.index + 30));
    if (kind === 'setAside') assert.match(a.text, /came with the phone, from before you woke in it/);
    else assert.doesNotMatch(a.text, /came with the phone/);
    n++;
  }
  assert.equal(n, 6 * 12 * 3);
});

// 3 ------------------------------------------------------------------------------------------------------------
test('capability manifest honesty: 20 keys in 6 groups, the hands list is ACTIONS, no Venice-only ability', () => {
  const man = S.parseManifest(DOC);
  assert.equal(man.length, 20);
  const groups = {};
  for (const m of man) groups[m.group] = (groups[m.group] || 0) + 1;
  assert.deepEqual(groups, { SEEING: 3, HEARING: 2, HANDS: 6, VOICE: 2, BODY: 2, 'PERMISSION SLIPS': 5 });
  const a = build({ R: records(Date.UTC(2026, 11, 4, 20, 0)) });
  const rt = a.parts.find(p => p.name === 'runtime').text;
  const listed = [...rt.matchAll(/^- ([a-z]+)(?=:| \.\.\.| or )/gm)].map(m => m[1]);
  for (const v of listed) assert.ok(ACTIONS.includes(v), `listed hand ${v} is a real action`);
  for (const v of ACTIONS) if (v !== 'told') assert.ok(listed.includes(v), `action ${v} is in the list`);
  assert.match(rt, /told: WHO once you've told it/);
  assert.ok(!listed.includes('project'));
  for (const re of [/make images/i, /build pages/i, /look at images/i, /context_grep/, /get_user_balance/, /\bupscale\b/i, /\bhtml\b/i,
    /^- edit\b/m]) assert.doesNotMatch(a.text, re, String(re));
});

test('capability manifest honesty: a body not drawn yet is five false lines, said so; the not-wired lines never light', () => {
  const variants = [probeArgs(), probeArgs({ rig: { loaded: false, notDrawn: true } }), probeArgs({ rig: null }),
    probeArgs({ house: house({ switches: { eyes: 'off', ears: 'off', voice: 'off', mind: 'awake' } }) }),
    probeArgs({ eyes: null, ears: null, voice: null, status: null, online: false, visible: false })];
  for (const v of variants) {
    const m = probe(v);
    for (const k of NOT_WIRED) assert.equal(m.lines[k].on, false, k);
    const txt = S.renderManifest(DOC, m);
    for (const k of S.MANIFEST_KEYS) {
      const line = txt.split('\n').find(l => l.startsWith(`[x] ${k}`) || l.startsWith(`[ ] ${k}`));
      assert.ok(line, k);
      assert.equal(line.trimStart().startsWith('[x]'), m.lines[k].on, `${k}: ${line}`);
    }
  }
  const nd = probe(variants[1]);
  for (const k of BODY5) assert.deepEqual([nd.lines[k].on, /your body isn't drawn yet/.test(nd.lines[k].why)], [false, true], k);
  const txt = S.renderManifest(DOC, nd);
  assert.match(txt, /\[ \] TEMP BODY \(2D\): .*\(your body isn't drawn yet\)/);
});

// 4 ------------------------------------------------------------------------------------------------------------
test('checklist: the doc\'s ids are CHECKLIST_REACH, in order; body items count only with TEMP BODY on', () => {
  assert.deepEqual(S.parseChecklist(DOC).map(c => c.id), Object.keys(S.CHECKLIST_REACH));
  assert.equal(S.reachNow('18B.temp.1', false), false);
  assert.equal(S.reachNow('18B.temp.1', true), true);
  assert.ok(!Object.keys(S.CHECKLIST_REACH).some(k => /^18\.(project|competence)\./.test(k)));
});

// 5 ------------------------------------------------------------------------------------------------------------
test('pinned: the sha is config.js\'s, plain UTF-8, no CR, no trailing newline, ends with the end banner', () => {
  assert.equal(createHash('sha256').update(DOC_BYTES).digest('hex'), IDENTITY.expectedSha256);
  assert.ok(!(DOC_BYTES[0] === 0xef && DOC_BYTES[1] === 0xbb && DOC_BYTES[2] === 0xbf));
  assert.ok(!DOC.includes('\r') && !DOC.endsWith('\n'));
  assert.ok(DOC.endsWith('='.repeat(69) + '\nEND OF DOCUMENT: Taylor Rae Boyd, complete.\n' + '='.repeat(69)));
  assert.equal(DOC.match(HER), null, 'no she/her anywhere in his doc');
});

// a Mind on stubs (no network): enough for his face and his hands
function mindOn({ manifestOn = ['BROWSING', 'FILES/MEDIA', 'AUDIBLE SPEECH'] } = {}) {
  const f = async () => new Response('{}', { status: 200, headers: { 'content-type': 'application/json' } });
  const store = new Store({ fetch: f });
  const R = new S.Records({ fetch: f, checklist: S.parseChecklist(DOC) });
  const h = house({ quietHours: { on: false } });
  const life = new Life(null, { house: () => h });
  const body = { log: [] };
  for (const m of ['feel', 'look', 'setThinking', 'setListening', 'setAsleep', 'setTired', 'phrase', 'setWall', 'beat', 'setState']) body[m] = (...x) => body.log.push([m, ...x]);
  body.features = () => [];
  body.mirror = () => null;
  const ui = { log: [] };
  for (const m of ['caption', 'heard', 'toast', 'error', 'thought', 'action', 'speech', 'alert', 'refresh']) ui[m] = (...x) => ui.log.push([m, ...x]);
  const voice = { said: [], speedMul: 1, speaking: false, say(t) { voice.said.push(t); return Promise.resolve(); }, stop() { return { heard: '', rest: '' }; } };
  const manifest = { at: Date.now(), lines: Object.fromEntries(S.MANIFEST_KEYS.map(k => [k, { on: manifestOn.includes(k), why: 'x' }])) };
  const mind = new Mind({ store, records: R, life, voice, body, ui, doc: { text: DOC, sha256: IDENTITY.expectedSha256 }, house: () => h,
    manifest: () => manifest, fetch: f, rand: () => 0.5 });
  return { mind, R, body, ui, store };
}

// 6 ------------------------------------------------------------------------------------------------------------
test('his sneer: smug, or annoyed when he was angry within the minute', () => {
  const t = mindOn();
  t.mind._act('feel', 'sneer 0.6');
  assert.deepEqual(t.body.log.filter(x => x[0] === 'feel').at(-1), ['feel', 'smug', 0.6]);
  t.mind._act('feel', 'angry 0.7');
  t.mind._act('feel', 'sneer 0.6');
  assert.deepEqual(t.body.log.filter(x => x[0] === 'feel').at(-1), ['feel', 'annoyed', 0.6]);
  t.mind.mood.at = Date.now() - 61e3;
  t.mind._act('feel', 'smirk 0.5');
  assert.deepEqual(t.body.log.filter(x => x[0] === 'feel').at(-1), ['feel', 'smug', 0.5]);
});

// 7 ------------------------------------------------------------------------------------------------------------
test('ledger: a price counts only if a search or a page gave it to him in the last half hour; a note needs none', () => {
  const t = mindOn();
  const now = Date.now();
  const pending = () => t.mind.pending.map(p => p.live).join('\n');
  t.mind._found('- Lot 214, 1909-S VDB cent: current bid $1,250 (example.org)', now - 10 * 60e3);
  assert.notEqual(t.mind._do('ledger: open: lot 214 | $1,250 | cheap'), false);
  assert.equal(t.R.self.ledger.length, 1);
  assert.deepEqual([t.R.self.ledger[0].kind, t.R.self.ledger[0].what, t.R.self.ledger[0].price], ['open', 'lot 214', '$1,250']);
  assert.match(pending(), /\[On paper: open lot 214 at \$1,250\.\]/);
  t.mind.pending.length = 0;
  t.mind._do('ledger: open: lot 214 | $1,300 | cheaper still');
  assert.equal(t.R.self.ledger.length, 1, 'a price nobody showed him is refused');
  assert.match(pending(), /\[Nothing written: that price didn't come back to you/);
  assert.ok(t.ui.log.some(x => x[0] === 'action' && x[1] === 'ledger' && x[3] && x[3].blocked === 'no price behind it'));
  t.mind._finds = [];
  t.mind._found('- Lot 214: $1,250', now - PRICE_WINDOW - 10 * 60e3);
  t.mind.pending.length = 0;
  t.mind._do('ledger: close: lot 214 | $1,250 | sold it on paper');
  assert.equal(t.R.self.ledger.length, 1, 'a 40-minute-old price is stale');
  assert.match(pending(), /Nothing written/);
  t.mind._do('ledger: note: the house relists slow movers');
  assert.equal(t.R.self.ledger.length, 2);
  assert.equal(t.R.self.ledger[1].kind, 'note');
  assert.equal(S.ledgerOpenOf(t.R.self.ledger).length, 1, 'lot 214 is still open');
});
