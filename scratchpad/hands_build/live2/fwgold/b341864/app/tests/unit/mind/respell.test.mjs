// node --test tests/unit/mind/respell.test.mjs -- everything the runtime can put in front of him is in standard
// spelling (§19 R19: his own register comes from him, not from the brackets) and never calls him she/her.
// Two passes: every string and template literal in the runtime files (comments and regex literals skipped), and the
// text builders run with fixtures (Spontaneity brackets, activity, feelings, probe whys, body words, house rules,
// current state, records).
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as S from '../../../js/self.js';
import { probe } from '../../../js/senses.js';
import { Life, defaultLife, clock, DAYPART_WORDS } from '../../../js/life.js';
import { Body } from '../../../js/body.js';
import { DEFAULT_REGIONS } from '../../../js/rig.js';

const DIALECT = /\b[a-z]+in'(?![a-z])|\b(ye|ya|nothin|somethin|fixin)\b|'em\b|ain't|y'all/i;
const HER = /\b(she|her|hers|herself)\b/i;
const FILES = ['js/mind.js', 'js/self.js', 'js/guards.js', 'js/life.js', 'js/senses.js', 'js/body.js', 'js/main.js', 'js/config.js', 'js/voice.js', 'js/safety.js', 'index.html'];
// regex sources (claim and cue detection has to match the way people really type) and lookup word lists are data,
// not words put in front of him
const DETECTION = /\\[bswd]|\(\?[:!=<]/;
const DATA_WORDS = new Set(['She', 'Ya', 'Ye']);
const DOC = readFileSync(new URL('../../../persona/Taylor_ID.txt', import.meta.url), 'utf8');

// a small JS lexer: string and template literals, with comments and regex literals skipped
function literals(src) {
  const out = [];
  let i = 0, prev = '';
  const regexOk = () => /[(,=:[!&|?{};+\-*%<>~^]$|^$|\b(return|typeof|case|in|of|new|delete|void|throw|else|do)$/.test(prev);
  while (i < src.length) {
    const c = src[i], d = src[i + 1];
    if (c === '/' && d === '/') { while (i < src.length && src[i] !== '\n') i++; continue; }
    if (c === '/' && d === '*') { i = src.indexOf('*/', i + 2); i = i < 0 ? src.length : i + 2; continue; }
    if (c === '"' || c === "'" || c === '`') {
      let j = i + 1, s = '';
      while (j < src.length && src[j] !== c) {
        if (src[j] === '\\') { s += src[j + 1]; j += 2; continue; }
        if (c === '`' && src[j] === '$' && src[j + 1] === '{') {      // skip the expression, keep the text around it
          let depth = 1; j += 2; s += ' ';
          while (j < src.length && depth) { if (src[j] === '{') depth++; else if (src[j] === '}') depth--; j++; }
          continue;
        }
        s += src[j++];
      }
      out.push({ s, at: src.slice(0, i).split('\n').length });
      i = j + 1; prev = 'x'; continue;
    }
    if (c === '/' && regexOk()) {
      let j = i + 1, cls = false;
      while (j < src.length && (src[j] !== '/' || cls) && src[j] !== '\n') { if (src[j] === '\\') j++; else if (src[j] === '[') cls = true; else if (src[j] === ']') cls = false; j++; }
      i = j + 1; while (/[a-z]/i.test(src[i] || '')) i++;
      prev = 'x'; continue;
    }
    if (!/\s/.test(c)) {
      const m = src.slice(i).match(/^[A-Za-z_$][\w$]*/);
      if (m) { prev = m[0]; i += m[0].length; continue; }
      prev = c;
    }
    i++;
  }
  return out;
}

test('every string literal in the runtime files: standard spelling, never she/her about him', () => {
  const hits = [];
  let n = 0;
  for (const f of FILES) {
    let src = readFileSync(new URL(`../../../${f}`, import.meta.url), 'utf8');
    if (f.endsWith('.html')) src = src.replace(/<!--[\s\S]*?-->/g, '').split(/<script\b/i)[0];   // the page's own words
    const lits = f.endsWith('.html') ? [{ s: src.replace(/<[^>]+>/g, ' '), at: 0 }] : literals(src);
    for (const { s, at } of lits) {
      n++;
      if (DETECTION.test(s) || DATA_WORDS.has(s) || s.startsWith('a an the and or ')) continue;   // patterns and word lists it matches against
      const d = s.match(DIALECT);
      if (d) hits.push(`${f}:${at}: dialect "${d[0]}" in ${JSON.stringify(s.slice(0, 90))}`);
      const h = s.match(HER);
      if (h) hits.push(`${f}:${at}: "${h[0]}" in ${JSON.stringify(s.slice(0, 90))}`);
    }
  }
  assert.ok(n > 1000, `${n} literals scanned`);
  assert.deepEqual(hits, []);
});

const clean = (label, text) => {
  const d = String(text).match(DIALECT);
  assert.equal(d, null, `${label}: dialect "${d && d[0]}" in ${JSON.stringify(String(text).slice(0, 200))}`);
  const h = String(text).match(HER);
  assert.equal(h, null, `${label}: "${h && h[0]}" in ${JSON.stringify(String(text).slice(0, 200))}`);
};

test('Spontaneity brackets, every desire', () => {
  const sp = new S.Spontaneity({ life: new Life(defaultLife()), rand: () => 0.3 });
  const x = { per: [{ kind: 'speech.text', summary: 'they said the truck is making that noise again' }], openReach: [{ text: 'Name one thing you are good at, out loud.' }],
    openLedger: [{ what: 'lot 214, 1909-S VDB cent' }], abEmpty: false, days: 3, perCount: 2, newFeatures: [{ label: 'a mirror: you can look at your own face' }] };
  const now = Date.now();
  for (const desire of ['browse', 'reach', 'comment', 'quest', 'ledger', 'archive', 'log', 'recall', 'mirror', 'idle']) {
    clean(desire, sp.bracket(desire, x, { lastEvent: now - 20 * 60e3 }, now));
  }
  clean('log empty', sp.bracket('log', { ...x, abEmpty: true }, {}, now));
  clean('reach notif', sp.bracket('reach', { ...x, per: [{ kind: 'phone.notification', summary: 'x' }] }, {}, now));
});

test('his life: activity words, feelings, context, day-part words', () => {
  const life = new Life(defaultLife());
  for (const a of ['idle', 'talking', 'writing', 'mirror', 'dozing', 'resting', 'searching', 'reading']) {
    life.setActivity(a, a === 'searching' || a === 'reading' ? 'estate auctions' : undefined);
    clean(a, life.activityText());
  }
  for (const [b, e, a, w] of [[90, 90, 5, 5], [10, 20, 90, 90], [50, 50, 50, 50]]) {
    Object.assign(life.s.needs, { boredom: b, energy: e, attention: a, whim: w });
    clean('feelings', life.feelings());
    clean('context', life.context(Date.now()));
  }
  for (const [k, v] of Object.entries(DAYPART_WORDS)) clean(k, v);
});

test('probe whys in every state', () => {
  const house = (sw = {}) => ({ quietHours: { on: true, start: '23:00', end: '07:00' }, switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake', ...sw } });
  const base = { eyes: { on: true }, ears: { on: true, paused: false }, voice: {}, rig: {}, house: house(), status: { key: true }, online: true, records: { lastWriteOk: true }, visible: true };
  for (const over of [{}, { eyes: null, ears: null, voice: null, rig: null, status: null, records: null, online: false, visible: false },
    { house: house({ eyes: 'off', ears: 'off', voice: 'off' }) }, { eyes: { on: false } }, { rig: { loaded: false, notDrawn: true } },
    { status: { key: false } }, { records: { lastWriteOk: false } }, { ears: { on: true, paused: true } }]) {
    for (const [k, l] of Object.entries(probe({ ...base, ...over }).lines)) clean(k, l.why);
  }
});

test('his body\'s words: mirror text for every face, features', () => {
  const rig = JSON.parse(readFileSync(new URL('../../../rig/rig.json', import.meta.url), 'utf8'));
  const params = { expr: 'neutral', prevExpr: 'neutral', exprT: 1, lids: 'open', blink: 0, gaze: [0, 0], mouth: null, prevMouth: null,
    mouthT: 1, mouthAmt: 0, roll: 0, headT: [0, 0], turn: [0, 0], breath: 0, sway: [0, 0], body: 0, smileHold: 0, pitch: 0, still: 0 };
  const body = new Body({ params, regions: DEFAULT_REGIONS, M: { plates: rig.plates, mouths: rig.mouths } }, { bus: { emit: (e) => e } });
  for (const face of [...Object.keys(rig.plates), 'sneer', 'smirk', 'happy', 'wall', 'nonsense', undefined]) {
    const m = body.mirror(face);
    clean(`mirror ${face}`, m.text);
  }
  body.setAsleep(true); clean('asleep', body.mirror().text); body.setAsleep(false);
  for (const f of body.features()) clean(f.id, f.label);
});

test('house rules, current state, records: every house and day part', () => {
  for (const q of [true, false]) for (const n of [true, false]) for (const privacy of ['light', 'standard', 'close']) {
    clean('house', S.houseRulesText({ quietHours: { on: q, start: '22:30', end: '06:15' }, notifications: { enabled: n }, privacy, moneyLock: 'locked' }));
  }
  const base = Date.UTC(2026, 11, 4, 0, 0);
  const R = new S.Records({ fetch: async () => ({ ok: false }), checklist: S.parseChecklist(DOC) });
  R.self.ledger = [{ at: base, kind: 'open', what: 'lot 9', price: '$40', why: 'cheap' }, { at: base, kind: 'note', what: 'note', price: '', why: 'slow movers' }];
  R.self.archive = [{ at: base, what: 'a 1974 western shirt', read: 'pearl snaps' }];
  R.self.setAside = [{ at: base, kept: { name: true, facts: 1, people: 0 } }];
  for (let h = 0; h < 24; h += 3) {
    const now = base + h * 3600e3;
    for (const band of ['sleepy', 'fine', 'wired']) {
      clean(`current ${h}`, S.currentStateText(S.currentFrom({ clock: clock(now), daypartWords: DAYPART_WORDS, energyBand: band, records: R, sha256: 'x'.repeat(64) })));
    }
    const rec = S.recordsBlock(R, { them: { name: 'Sam', facts: ['works nights'] }, people: {}, gossip: [{ who: 'the auction house', what: 'relisted lot 9' }], summaries: [], stats: { firstMet: base } }, now, { checklist: S.parseChecklist(DOC) });
    clean(`records ${h}`, rec);
  }
  clean('records empty', S.recordsBlock(new S.Records({ fetch: async () => ({ ok: false }) }), null, base));
});
