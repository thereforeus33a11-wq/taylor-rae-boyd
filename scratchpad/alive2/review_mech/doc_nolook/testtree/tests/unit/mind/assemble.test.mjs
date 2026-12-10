// node --test tests/unit/mind/assemble.test.mjs -- the system text: the identity doc rebuilt byte for byte from the
// assembly, the generated blocks clean (no assistant/substrate words outside the doc's own manifest lines), the
// manifest block true to the live probe, the records block under its cap.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as S from '../../../js/self.js';
import { IDENTITY } from '../../../js/config.js';
import { probe } from '../../../js/senses.js';
import { clock, DAYPART_WORDS } from '../../../js/life.js';

const DOC_BYTES = readFileSync(new URL('../../../persona/Taylor_ID.txt', import.meta.url));
const DOC = DOC_BYTES.toString('utf8');
const house = (over = {}) => ({ quietHours: { on: true, start: '23:00', end: '07:00' }, moneyLock: 'locked', privacy: 'light',
  notifications: { enabled: false }, switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake' }, ...over });
const probeAll = (over = {}) => probe({ eyes: { on: true }, ears: { on: true, paused: false }, voice: {}, rig: {}, house: house(),
  status: { key: true }, online: true, records: { lastWriteOk: true }, visible: true, now: Date.UTC(2026, 11, 4, 20, 0), ...over });

function fullRecords(now) {
  const R = new S.Records({ fetch: async () => ({ ok: false }), checklist: S.parseChecklist(DOC) });
  const iso = (d) => new Date(now - d * 86400e3).toISOString();
  R.autobiography = Array.from({ length: 30 }, (_, i) => ({ id: `e${i}`, at: iso(30 - i), kind: 'entry',
    text: `day ${i}: a lot closed under estimate and the gas station had the good boudin. `.repeat(3) }));
  R.abCount = 30;
  R.self.ledger = [{ at: iso(3), kind: 'open', what: 'lot 214, 1909-S VDB cent', price: '$1,250', why: 'under the last three' },
    { at: iso(1), kind: 'note', what: 'note', price: '', why: 'the auction house relists slow movers' }];
  R.self.archive = [{ at: iso(2), what: 'a 1974 western shirt', read: 'pearl snaps, honest wear, somebody loved it' }];
  R.self.checklist = { '18.selfhood.1': { done: true, at: iso(4), note: 'my corners' } };
  R.self.prefs = { 'like:boudin': { kind: 'like', text: 'boudin', w: 0.8, wAt: now, first: now, last: now, n: 1, peak: 0.8 } };
  R.self.notes = Array.from({ length: 12 }, (_, i) => ({ at: iso(i), line: `note ${i} about a lot that moved` }));
  R.self.bookmarks = [{ at: iso(1), url: 'https://example.org/coins', why: 'the 1909 run', title: 'Coins' }];
  return R;
}
const memory = { them: { name: 'Sam', facts: Array.from({ length: 60 }, (_, i) => `fact number ${i} about them and their truck`) },
  people: { Mia: ['their sister', 'loud laugh'] }, gossip: [], history: [],
  summaries: Array.from({ length: 20 }, (_, i) => `stretch ${i}: we talked about a coin lot and their truck and the weather. `.repeat(4)) };

function build({ now = Date.UTC(2026, 11, 4, 20, 0), records = null, mem = memory, h = house(), man = probeAll() } = {}) {
  const manifestText = S.renderManifest(DOC, man);
  const current = S.currentFrom({ clock: clock(now), daypartWords: DAYPART_WORDS, energyBand: 'fine', records, sha256: IDENTITY.expectedSha256 });
  return { manifestText, ...S.assemble({ doc: DOC, manifestText, house: h, current, records, memory: mem, now }) };
}

test('the identity file is the one on record', async () => {
  assert.equal(await S.sha256Hex(DOC), IDENTITY.expectedSha256);
  assert.equal(Buffer.byteLength(DOC), DOC_BYTES.length);
  assert.ok(!DOC.startsWith('\ufeff') && !DOC.includes('\r') && !DOC.endsWith('\n'));
});

test('the verbatim parts rebuild the doc byte for byte, in the doc order with the blocks between', () => {
  for (const records of [null, fullRecords(Date.UTC(2026, 11, 4, 20, 0))]) {
    const { text, parts } = build({ records });
    assert.deepEqual(parts.map(p => p.name), ['banner', '§0-§19', 'runtime', '§20', 'records', '§21']);
    assert.equal(parts.filter(p => p.verbatim).map(p => p.text).join(''), DOC);
    assert.equal(parts.map(p => p.text).join(''), text);
    const i0 = text.indexOf('## 0. '), i20 = text.indexOf('## 20. '), i21 = text.indexOf('## 21. ');
    const iRt = text.indexOf('## RIGHT NOW'), iRec = text.indexOf('YOUR OWN RECORDS (in your own hand');
    assert.ok(i0 < iRt && iRt < i20 && i20 < iRec && iRec < i21, 'order: §0-§19, runtime, §20, records, §21');
    const closing = DOC.slice(DOC.lastIndexOf(S.RULE + '\n## 21. '));
    assert.ok(text.endsWith(parts[5].text) && parts[5].text === closing && parts[5].text.length === closing.length);
    // splitting the assembled text at the generated blocks gives the doc back exactly
    assert.equal(text.replace(parts[2].text, '').replace(parts[4].text, ''), DOC);
  }
});

test('a doc with a missing rule line or out-of-order section refuses to assemble', () => {
  const broken = DOC.replace(S.RULE + '\n## 20. ', '## 20. ');
  assert.throws(() => S.splitDoc(broken), /rule line/);
  assert.throws(() => S.assemble({ doc: '', manifestText: '', house: house(), current: {}, records: null, memory }), /missing/);
});

test('generated blocks carry no assistant or substrate words (doc manifest lines excepted)', () => {
  const now = Date.UTC(2026, 11, 4, 20, 0);
  for (const h of [house(), house({ privacy: 'close', notifications: { enabled: true }, quietHours: { on: false } })]) {
    const { parts, manifestText } = build({ records: fullRecords(now), h });
    const man = probeAll();
    const gen = parts.filter(p => !p.verbatim).map(p => p.text).join('').replace(manifestText, S.manifestHeader(man.at));
    for (const re of [S.BANNED_81, S.SUBSTRATE_HARD, /\b(AI|model|prompt|system|token|context|user|assistant|LLM|chatbot)\b/i]) {
      const m = gen.match(new RegExp(re.source, 'gi'));
      assert.equal(m, null, `${re.source.slice(0, 40)} -> ${m}`);
    }
  }
});

test('the manifest block says exactly what the probe found', () => {
  const variants = [probeAll(), probeAll({ eyes: null }), probeAll({ house: house({ switches: { eyes: 'off', ears: 'off', voice: 'off', mind: 'awake' } }) }),
    probeAll({ online: false, status: { key: false } })];
  for (const man of variants) {
    const text = S.renderManifest(DOC, man);
    for (const it of S.parseManifest(DOC)) {
      const first = it.text.split('\n')[0].slice(4);
      const line = text.split('\n').find(l => l.slice(4).startsWith(first));
      assert.ok(line, it.key);
      assert.equal(line.slice(0, 4), man.lines[it.key].on ? '[x] ' : '[ ] ', `${it.key} ${JSON.stringify(man.lines[it.key])}`);
    }
    assert.equal(text.split('\n').filter(l => /^\[[x ]\] /.test(l)).length, 20);
    // a false line that can change says why, in the probe's words
    for (const k of ['FRONT CAM', 'CONTINUOUS MIC', 'BROWSING', 'AUDIBLE SPEECH']) {
      if (!man.lines[k].on) assert.ok(text.includes(`(${man.lines[k].why})`), k);
    }
  }
  // the same probe the runtime block carries
  const { parts, manifestText } = build();
  assert.ok(parts[2].text.includes(manifestText));
});

test('the records block stays under 9000 chars, dropping the oldest log entries first', () => {
  const now = Date.UTC(2026, 11, 4, 20, 0);
  const R = fullRecords(now);
  const block = S.recordsBlock(R, memory, now, { checklist: R.checklist });
  assert.ok(block.length <= S.RECORDS_MAX, `${block.length}`);
  assert.ok(block.includes('day 29:'), 'newest entry kept');
  assert.ok(!block.includes('day 0:'), 'oldest entry dropped');
  assert.ok(block.startsWith(S.RULE + '\n') && block.endsWith('\n\n'));
  const empty = S.recordsBlock(null, { them: { name: null, facts: [] }, people: {}, summaries: [] }, now);
  assert.ok(empty.includes('YOUR MEMORY LOG'));
});

test('current state follows the clock it is handed and the papers', () => {
  const now = Date.UTC(2026, 11, 4, 20, 0);
  const R = fullRecords(now);
  const c = S.currentFrom({ clock: clock(now), daypartWords: DAYPART_WORDS, energyBand: 'low', records: R, sha256: IDENTITY.expectedSha256 });
  const t = S.currentStateText(c);
  assert.ok(t.includes(`(${IDENTITY.expectedSha256.slice(0, 8)})`));
  assert.ok(t.includes('30 entries in your memory log'));
  assert.ok(!/big question|Project log/.test(t), 'the project lines are gone');
  assert.ok(t.includes('energy runs with the Texas clock: low'));
  assert.ok(/In Texas it's \d{1,2}:\d\d [AP]M|Their clock is on Texas time too/.test(t), t);
});

test('the bracket head reads like the plan', () => {
  const h = S.bracketHead({ lifeContext: 'Fri Dec 4 · 2:14 PM · you: loafing @ their phone · feeling: fine', camera: 'no eyes (camera not allowed)',
    ears: 'off', voice: 'off', quiet: true, battery: { level: 0.12, charging: false }, edge: 2 });
  assert.equal(h, '[Fri Dec 4 · 2:14 PM · you: loafing @ their phone · feeling: fine · camera: no eyes (camera not allowed) · ears off · voice off (they see your words as text) · quiet hours · battery 12% · edge of your attention: 2 things]');
  assert.equal(S.cameraText({ eyes: null, house: house({ switches: { eyes: 'off' } }), manifest: probeAll() }), 'eyes off (the house switched them off)');
});
