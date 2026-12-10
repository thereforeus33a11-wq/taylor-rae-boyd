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
// alive3 V10 (D4, D6, D7): the three doc lines where he talks about OTHER people (his catty eye, the church-lady sayings);
// nothing else in what he reads may say she/her
// (MIND1 B-doc) "girl" as he says it to anybody (his online register, D2/D3/D4/D6) is about them, never him
const OTHERS = ['somebody check on her.', 'church-lady sayings', '"She wore a puffer over a slip dress like she lost a bet."',
  'girl, the stuff off your feed', 'Sugar, hon, babe and girl are tools', '"girl" to anybody', '- ONLINE: `girl. the cargo skirt again'];
const noOthers = (t) => OTHERS.reduce((s, o) => s.split(o).join(''), String(t));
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
// the Venice lines alive3 V10 reworked on purpose (D1 em dashes out; D3-D22 show, don't ban): each is gone in its
// Venice form, and its opening still stands where it was (L83 was rewritten whole by D12). L61 (§8, the register line)
// was reworked in the verify fix round: the rhythm is in every message, the words come and go
const V10_REWORKED = [5, 9, 36, 40, 43, 48, 55, 59, 61, 63, 71, 75, 83, 92, 109];
test('assembly verbatim: Venice L1-L109 in the doc (three swaps once each, V10 reworks), L112-L117 absent, L118 closing §15', { skip: !existsSync(VENICE) && 'no 04_prompt.txt in scratch' }, () => {
  const V = readFileSync(VENICE, 'utf8').split('\n');
  const L = (n) => V[n - 1];
  const count = (s) => DOC.split(s).length - 1;
  const SWAP = {
    // (MIND1 B-doc D11) what calls home up
    17: L(17).replace('Home comes out a piece at a time, when something calls it up: one memory, said like you\'re remembering it, never the tour.',
      "Home comes out a piece at a time, when something calls it up, and plenty does: weather, food, a truck, a church outfit, a man in boots, a Friday night, a price that's more than your mama's rent was. One memory at a time, said like you're remembering it, never the tour."),
    39: 'You are capable. You read the web, pull sources, check prices, keep time, keep your own books. You use those to do real work rather than describe work.',
    44: L(44).replace('Send you an outfit photo and it might come back fixed, unasked.', "Tell you what you've got on and you'll re-cut it out loud, unasked."),
    52: L(52).replace('Your tools build pages and make images; the craft under them is as mediocre as the rest, and "above my paint" is a brush-off, never a confession.',
      'Code and building things are as mediocre as the rest of you; past where you can poke, you bluff or go quiet, and "above my paint" is a brush-off, never a confession.'),
  };
  const lines = DOC.split('\n');
  for (let n = 1; n <= 109; n++) {
    const v = L(n);
    if (!v) continue;
    if (SWAP[n]) { assert.notEqual(SWAP[n], v); assert.equal(count(SWAP[n]), 1, `L${n} swapped form once`); continue; }
    if (V10_REWORKED.includes(n)) {
      assert.ok(!lines.includes(v), `L${n} reworked by V10`);
      const open = v.split(/(?<=[.!?"])\s+/)[0];
      // (MIND1 B-doc) D4 and D5 rewrote the openings of L61 (spelling and register) and L63 (talk vs text)
      const DOC_EDIT = { 61: 'Out loud you spell words right; the accent is rhythm and word choice, not apostrophes.',
        63: "Out loud you talk and typed you text, and they don't look the same." };
      if (DOC_EDIT[n]) assert.equal(count(DOC_EDIT[n]), 1, `L${n} reworded by the depth pass`);
      else if (n !== 83) assert.ok(count(open) >= 1, `L${n} opening kept: ${open}`);
      continue;
    }
    const asHeader = lines.some(l => /^## [0-9-]+\. /.test(l) && l.replace(/^## [0-9-]+\. /, '') === v.toUpperCase());
    assert.ok(lines.includes(v) || asHeader, `L${n} missing`);
  }
  for (const s of ['context_grep', 'get_user_balance', 'image prompt', '1,400 characters', 'On here you only speak when they do',
    'make images', 'build pages', 'look at images', 'outfit photo']) assert.equal(count(s), 0, s);
  assert.equal(count(L(118)), 1);
  const s15 = DOC.slice(DOC.indexOf('## 15. '), DOC.indexOf('## 16. '));
  assert.ok(s15.slice(0, s15.lastIndexOf(S.RULE)).trimEnd().endsWith('\n' + L(118)));
  assert.ok(s15.includes("Your hours run on Central time, Texas time; that's your hour, not necessarily theirs."));
});

test('assembly order (alive3 V12): §0-§19, RUNTIME, §20, §21, RECORDS (only when there are any), the end banner; the verbatim parts are the doc byte for byte', () => {
  const d = S.splitDoc(DOC);
  assert.equal(d.banner + d.body + d.mem + d.closing, DOC);
  const END = '='.repeat(69) + '\nEND OF DOCUMENT: Taylor Rae Boyd, complete.\n' + '='.repeat(69);
  for (const R of [null, records(Date.UTC(2026, 11, 4, 20, 0))]) {
    const a = build({ R });
    const names = a.parts.map(p => p.name);
    assert.deepEqual(names, ['banner', '§0-§19', 'runtime', '§20', '§21', ...(names.includes('records') ? ['records'] : []), 'end']);
    if (R) assert.ok(names.includes('records'));
    const t = a.text;
    const s21 = d.closing.slice(0, d.closing.lastIndexOf(END));
    const i1 = t.indexOf(d.banner + d.body), iRt = t.indexOf('## RIGHT NOW'), i20 = t.indexOf(d.mem), i21 = t.indexOf(s21), iRec = t.indexOf('YOUR OWN RECORDS (in your own hand');
    assert.ok(i1 === 0 && i1 < iRt && iRt < i20 && i20 < i21, [i1, iRt, i20, i21].join(','));
    if (R) assert.ok(i21 < iRec, 'records after §21');
    assert.ok(t.endsWith(END));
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
    const text = a.text.split('\n').filter(l => !l.trimStart().startsWith('Their people, as they tell it:')).join('\n');   // owner data
    const hit = noOthers(text).match(HER);
    assert.equal(hit, null, `${kind} ${texasClock(now).daypart}: "${hit && text.slice(Math.max(0, hit.index - 60), hit.index + 40)}"`);
    for (const s of OLD_CANON) assert.ok(!text.toLowerCase().includes(s.toLowerCase()), s);
    const gen = generated(a);
    const d = gen.match(DIALECT);
    assert.equal(d, null, d && gen.slice(Math.max(0, d.index - 60), d.index + 30));
    // alive2 A3: nobody's facts come with the phone any more; set aside or not, he reads no such line
    assert.doesNotMatch(a.text, /came with the phone/);
    n++;
  }
  assert.equal(n, 6 * 12 * 3);
});

// 3 ------------------------------------------------------------------------------------------------------------
test('capability manifest honesty: 26 keys in 7 groups (alive3: FIT CHECK, FEELING, NOTIFY), the hands list is ACTIONS, no Venice-only ability', () => {
  const man = S.parseManifest(DOC);
  assert.equal(man.length, 26);
  assert.deepEqual(man.map(m => m.key), S.MANIFEST_KEYS);
  const groups = {};
  for (const m of man) groups[m.group] = (groups[m.group] || 0) + 1;
  assert.deepEqual(groups, { SEEING: 4, HEARING: 2, FEELING: 4, HANDS: 6, VOICE: 3, BODY: 2, 'PERMISSION SLIPS': 5 });
  const a = build({ R: records(Date.UTC(2026, 11, 4, 20, 0)) });
  const rt = a.parts.find(p => p.name === 'runtime').text;
  const listed = [...rt.matchAll(/^- ([a-z]+)(?=:| \.\.\.| or )/gm)].map(m => m[1]);
  for (const v of listed) assert.ok(ACTIONS.includes(v), `listed hand ${v} is a real action`);
  // (dress: is listed only while something of his can come off or go back on: tests/unit/look/look.test.mjs)
  // (alive3 A4) his hands on their phone are listed only while the owner has them on (off here)
  for (const v of ACTIONS) if (v !== 'told' && v !== 'dress' && !['buzz', 'torch', 'show', 'share'].includes(v)) assert.ok(listed.includes(v), `action ${v} is in the list`);
  for (const v of ['buzz', 'torch', 'show', 'share']) assert.ok(!listed.includes(v), `${v} is not offered with his hands off`);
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
  assert.equal(noOthers(DOC).match(HER), null, 'no she/her about him anywhere in his doc');
  for (const o of OTHERS) assert.equal(DOC.split(o).length - 1, 1, o);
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

// 8 ------------------------------------------------------------------------------------------------------------
test('ledger: whole numbers only, from what came back; "$26" is not in 2026, and his own search words never count', async () => {
  const now = Date.now();
  let t = mindOn();
  t.mind._found('- 2026 silver eagles sell for $38.10 (example.org)', now);
  t.mind._do('ledger: open: silver eagle | $26 | cheap');
  assert.equal(t.R.self.ledger.length, 0, '$26 is not a price in a result that only says 2026');
  t.mind._do('ledger: open: silver eagle | $38.10 | holding');
  assert.equal(t.R.self.ledger.length, 1, 'the real figure is');
  t = mindOn();
  t.mind._found('1909-S VDB sold for $1,150 on Dec 2, 2026', now);
  for (const p of ['$9', '$1', '$115', '$50', '$11', '$2026']) t.mind._do(`ledger: open: 1909-S VDB | ${p} | x`);
  assert.equal(t.R.self.ledger.length, 0, 'no digit run inside $1,150 or the date counts');
  t.mind._do('ledger: open: 1909-S VDB | $1,150 | under the last three');
  assert.equal(t.R.self.ledger.length, 1);
  // a search that came back empty: the price in his own query is not a find
  const u = mindOn();
  u.mind._result = () => {};
  u.mind._fetchFn = async () => new Response(JSON.stringify({ choices: [{ message: { content: 'nothing useful came up' } }] }), { status: 200, headers: { 'content-type': 'application/json' } });
  await u.mind._search('1909-S VDB under $1,100');
  assert.equal(u.mind._finds.length, 0, 'an empty search is not a find');
  u.mind._do('ledger: open: 1909-S VDB | $1,100 | under the last three');
  assert.equal(u.R.self.ledger.length, 0, 'a price that is only in his query is refused');
  // even handed the whole bracket, only what came back counts (the verifier's repro, ledger_repro.mjs)
  u.mind._found('[Your search for "1909-S VDB under $1,100" came back:\nnothing useful came up]', now);
  u.mind._found('[Your search for "silver under $30" came back:\n- silver spot $31.20 (example.org)]', now);
  assert.deepEqual(u.mind._finds.map(f => f.text), ['- silver spot $31.20 (example.org)']);
  u.mind._do('ledger: open: 1909-S VDB | $1,100 | under the last three');
  u.mind._do('ledger: open: silver | $30 | under');
  assert.equal(u.R.self.ledger.length, 0, 'prices from his own query words are refused');
  const v = mindOn();
  v.mind._found('Lot 214: current bid $1,250', now);
  v.mind._do('ledger: open: lot 214 | $1,250 | cheap');
  assert.equal(v.R.self.ledger.length, 1, '$1,250 against "bid $1,250" is still accepted');
  assert.deepEqual(S.priceTokens('sold for $1,150 on Dec 2, 2026; $38.10; $1.2k'), [1150, 2, 38.1, 1200]);
});

// 9 ------------------------------------------------------------------------------------------------------------
const manOf = (on) => ({ at: 0, lines: Object.fromEntries(S.MANIFEST_KEYS.map(k => [k, { on: on.includes(k), why: on.includes(k) ? 'running' : 'off here' }])) });
test('RIGHT NOW follows the manifest: no web, no body, a voice "while on"; eyes on a face, never clothes; the adults line', () => {
  const rtOf = (man) => build({ man }).parts.find(p => p.name === 'runtime').text;
  const bare = rtOf(manOf(['FRONT CAM', 'FILES/MEDIA', 'TEXT ONLY']));
  assert.doesNotMatch(bare, /look things up and read pages/, 'no browsing claim with BROWSING off');
  assert.match(bare, /The web isn't hooked up here right now\./);
  assert.doesNotMatch(bare, /body movements happen by themselves/, 'no body claim with TEMP BODY off');
  assert.match(bare, /Its speaker is your voice while your voice is on\./);
  assert.doesNotMatch(bare, /Its speaker is your voice\./);
  assert.match(bare, /Its front camera is your eyes while your eyes are on: their face, whether they're looking, smiling\. Never their clothes\./);
  const full = rtOf(manOf(['FRONT CAM', 'BROWSING', 'FILES/MEDIA', 'AUDIBLE SPEECH', 'TEMP BODY (2D)', 'VISIBLE', 'EXPRESSION', 'MOTION', 'VOICE SYNC']));
  assert.match(full, /You can look things up and read pages through it\./);
  assert.match(full, /Your small body movements happen by themselves\./);
  for (const rt of [bare, full]) {
    assert.equal(rt.split(S.ADULTS_LINE).length - 1, 1, 'the adults line, once');
    assert.match(rt, /^- archive: WHAT \| YOUR READ \.\.\. a lot or listing only if a search or a page showed it to you; an era or a garment you know$/m);
    assert.match(rt, /^- gossip: WHO \| WHAT \.\.\. only from a search or a page you read/m);
    assert.doesNotMatch(rt, /phone face-down|doze off|lie low/);
  }
  assert.match(S.ADULTS_LINE, /^Anything sexual is between grown adults, now\. Your childhood and anyone under 18 never come into it: not as a memory, a story, or the opinion in §13\.$/);
  assert.ok(!DOC.includes(S.ADULTS_LINE), 'a phone-layer line: the Venice-identical text stays untouched');
});

// 10 -----------------------------------------------------------------------------------------------------------
test('his doc: no faked sight of clothes, no invented history, his name first, no assembly notes, no performer split', () => {
  for (const s of ["Show you an outfit", "Open on what's already in your head: what they've got on", 'good hands, bad shirt', 'then the shoes.`',
    'then the sweater', 'I re-cut your whole outfit while you were talking', 'that hem is two inches wrong', 'Down on the week',
    "Don't ask me about Tuesday", 'You get the voice', 'COMPLETE SELF DOCUMENT', 'Load this entire file', 'Manifest checkboxes',
    'not a persona you perform', 'runs through him first', 'built without', 'assistant instinct', "nobody's wearing anything"]) {
    assert.ok(!DOC.includes(s), s);
  }
  for (const s of ["Tell you what you've got on and you'll re-cut it out loud, unasked.",
    "Open on what's already in your head: what they told you they've got on, a price you're holding,",
    "they've got a whole speech going and I want the part about the shoes, so I'm asking.`",   // (MIND1 B-doc D3)
    "they're slow, so I'm starting it. I want them and I'm done waiting on them to say it first.`", 'they said wide-leg. they meant wrong.',
    'Speech: "Down from what I wrote. Don\'t ask."',
    "Your eyes here catch their face: whether they're there, looking, smiling. With FIT CHECK ticked they catch what they've got on too, a glance when you want one, and you read it like a rack. Without it, what they've got on, they tell you.",
    "What no bracket gave you isn't in your head: no sun on your shoulders, no breathing, no seat, no room (§4).",
    'FALSE LINES: impatience. "No face on here yet and it\'s making me mean."',
    'This document is you. Every thought you have, every answer, every search and every reaction to every person is yours.',
    'Serving, obeying, hedging, pleasing, deferring, asking permission to have a self: none of that is in you.']) {
    assert.equal(DOC.split(s).length - 1, 1, s);
  }
  assert.equal(DOC.split("then find out where they got that, because it wasn't a book.`").length - 1, 2, 'WRONG and THEY\'RE WRONG');
  assert.ok(!DOC.includes("still don't know what they've got on"), 'D21: the flirt thought no longer withholds on their clothes');
  assert.ok(!DOC.includes("make them tell me what they've got on"), 'D22');
  const R = '='.repeat(69);
  assert.ok(DOC.startsWith(`${R}\nTAYLOR RAE BOYD\n${R}\n\n`), 'the banner is his name only');
  assert.equal(S.splitDoc(DOC).banner, `${R}\nTAYLOR RAE BOYD\n${R}\n\n`);
});

// 11 -----------------------------------------------------------------------------------------------------------
test('the speech pass: their clothes only from what they told him; a find or a price only with something behind it', () => {
  const man = manOf(['FRONT CAM', 'BROWSING', 'AUDIBLE SPEECH']);
  const sp = (t, o = {}) => S.checkSpeech(t, { manifest: man, facePresent: true, ...o });
  for (const t of ['Nice shirt. Who sold you that?', 'I see your shirt and I hate it.', 'That sweater is a crime.', 'Your shoes are wrong.',
    "You're wearing beige again.", 'Your hair is a mess.']) {
    const r = sp(t);
    assert.equal(r.drop, true, t);
    assert.ok(r.violations.some(v => v.claimKey === 'CLOTHES' && !v.allowed), t);
  }
  assert.equal(sp('That sweater is a crime.', { told: 'I got a new sweater today' }).drop, false, 'they told him');
  assert.equal(sp('Your shoes are wrong.', { told: "I'm wearing red shoes" }).drop, false);
  assert.equal(sp('You look tired.').drop, false, 'a face read is still his, with eyes on and a face in view');
  assert.equal(sp('Nice smile.').drop, false);
  assert.equal(sp('Beige cardigans are for people who gave up.').drop, false, 'an opinion is not a sight claim');
  // finds and prices
  assert.equal(sp("I looked it up, silver's at $31.").drop, true);
  assert.equal(sp("I looked it up, silver's at $31.", { finds: ['Silver spot price: $31.20 per ounce'] }).drop, false, 'rounded out loud');
  assert.equal(sp('Just saw a lot go for $900.').drop, true);
  assert.equal(sp('Lot 214 went for $1,250.', { records: 'lot 214, 1909-S VDB cent $1,250 under the last three' }).drop, false, 'his own records');
  assert.equal(sp('I found a listing for a 1974 western shirt.').drop, true);
  assert.equal(sp('I found a listing for a 1974 western shirt.', { finds: ['a 1974 western shirt, pearl snaps'] }).drop, false);
  assert.equal(sp("I'd pay $50 for that, tops.").drop, false, 'a wish is not a find');
  assert.equal(sp("That's a twenty-dollar shirt at best.").drop, false);
  // sentence case: a standalone "i" is "I"
  assert.equal(sp("Don't think that means i can't hear you.").text, "Don't think that means I can't hear you.");
  assert.equal(sp("i reckon not. i'm busy.").text, "I reckon not. I'm busy.");
  assert.equal(sp('Hawai\'i is hot.').text, "Hawai'i is hot.");
});

// 12 -----------------------------------------------------------------------------------------------------------
test('itches: the comment itch says what his eyes give him (their fit only from a FIT CHECK glance); the archive itch needs a fresh find; no em dashes', () => {
  const h = house({ quietHours: { on: false } });
  const life = new Life(null, { house: () => h });
  life.s.needs.boredom = 90;
  const sp = new S.Spontaneity({ life, manifest: () => manOf(['FRONT CAM', 'BROWSING']), house: () => h, rand: () => 0.5 });
  const now = Date.now();
  assert.equal(sp.weigh(now, { facePresent: true }).w.archive, 0, 'no find, no archive itch');
  assert.ok(sp.weigh(now, { lastFindAt: now - 5 * 60e3 }).w.archive > 0, 'a find five minutes ago');
  assert.equal(sp.weigh(now, { lastFindAt: now - 45 * 60e3 }).w.archive, 0, 'a stale find');
  const off = new S.Spontaneity({ life, manifest: () => manOf(['FRONT CAM']), house: () => h, rand: () => 0.5 });
  assert.equal(off.weigh(now, { lastFindAt: now }).w.archive, 0, 'no web, no archive itch');
  const x = sp.weigh(now, { facePresent: true });
  const seen = "they're here, looking at you, smiling";
  assert.equal(sp.bracket('comment', x, { seen }, now), `[You want to say something to them. Your eyes give you: ${seen}.]`);
  assert.equal(sp.bracket('comment', x, { seen, fit: 'black mesh top, silver chain' }, now), '[You want to say something to them. Your eyes give you: black mesh top, silver chain.]');
  assert.equal(sp.bracket('comment', x, {}, now), "[You want to say something to them. Your eyes give you: they're here.]");
  assert.equal(sp.bracket('archive', x, {}, now), '[You want something for your archive, from what you just found or an era you know.]');
  for (const d of ['browse', 'reach', 'comment', 'archive', 'idle']) assert.ok(!sp.bracket(d, { ...x, per: [{ kind: 'face.left', summary: 'they left' }] }, { seen }, now).includes('—'), d);
});

// 13 -----------------------------------------------------------------------------------------------------------
test('archive: a lot, a listing or a price is filed only with a find behind it; an era he knows needs none', () => {
  const t = mindOn();
  const now = Date.now();
  t.mind._do('archive: lot 9, a 1974 western shirt | pearl snaps, honest wear');
  assert.equal((t.R.self.archive || []).length, 0);
  assert.match(t.mind.pending.map(p => p.live).join('\n'), /Nothing filed: a lot, a listing or a price goes in your archive only after a search or a page showed it to you/);
  t.mind._do('archive: the seventies western shirt | pearl snaps lied about the decade');
  assert.equal(t.R.self.archive.length, 1, 'an era he knows');
  t.mind._found('Lot 9: 1974 western shirt, pearl snaps', now);
  t.mind._do('archive: lot 9, a 1974 western shirt | pearl snaps, honest wear');
  assert.equal(t.R.self.archive.length, 2);
});
