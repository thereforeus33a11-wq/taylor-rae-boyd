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
  const current = S.currentFrom({ clock: clock(now), daypartWords: DAYPART_WORDS, energyBand: 'fine', records, sha256: IDENTITY.expectedSha256, now });
  return { manifestText, ...S.assemble({ doc: DOC, manifestText, house: h, current, records, memory: mem, now }) };
}

test('the identity file is the one on record', async () => {
  assert.equal(await S.sha256Hex(DOC), IDENTITY.expectedSha256);
  assert.equal(Buffer.byteLength(DOC), DOC_BYTES.length);
  assert.ok(!DOC.startsWith('\ufeff') && !DOC.includes('\r') && !DOC.endsWith('\n'));
});

test('the verbatim parts rebuild the doc byte for byte: §0-§19, RIGHT NOW, §20, §21, then RECORDS before the end banner (V6)', () => {
  for (const records of [null, fullRecords(Date.UTC(2026, 11, 4, 20, 0))]) {
    const { text, parts } = build({ records });
    const names = parts.map(p => p.name), hasRec = names.includes('records');
    if (records) assert.ok(hasRec, 'records on paper: the block is there');
    assert.deepEqual(names, ['banner', '§0-§19', 'runtime', '§20', '§21', ...(hasRec ? ['records'] : []), 'end']);
    assert.equal(parts.filter(p => p.verbatim).map(p => p.text).join(''), DOC);
    assert.equal(parts.map(p => p.text).join(''), text);
    const i0 = text.indexOf('## 0. '), i20 = text.indexOf('## 20. '), i21 = text.indexOf('## 21. ');
    const iRt = text.indexOf('## RIGHT NOW'), iRec = text.indexOf('YOUR OWN RECORDS (in your own hand'), iEnd = text.lastIndexOf('END OF DOCUMENT');
    assert.ok(i0 < iRt && iRt < i20 && i20 < i21 && i21 < iEnd, 'order: §0-§19, runtime, §20, §21, the end');
    if (hasRec) assert.ok(i21 < iRec && iRec < iEnd, 'RECORDS after §21, before the end banner');
    const closing = DOC.slice(DOC.lastIndexOf(S.RULE + '\n## 21. '));
    const end = parts.at(-1).text;
    assert.equal(parts[4].text + end, closing);
    assert.ok(text.endsWith(end) && /^=+\nEND OF DOCUMENT/.test(end));
    // RECORDS comes after §21's last line
    if (hasRec) assert.ok(text.indexOf(parts[4].text) + parts[4].text.length === text.indexOf(parts[5].text));
    // splitting the assembled text at the generated blocks gives the doc back exactly
    let back = text.replace(parts[2].text, '');
    if (hasRec) back = back.replace(parts[5].text, '');
    assert.equal(back, DOC);
  }
});

test('(V10) manifest keys: none is a prefix of another, and every key in all three copies is a line in the doc', async () => {
  const { MANIFEST_KEYS: SK } = await import('../../../js/senses.js');
  const py = readFileSync(new URL('../../../serve.py', import.meta.url), 'utf8');
  const m = /^MANIFEST_KEYS = \[([\s\S]*?)\]/m.exec(py);
  const PK = [...m[1].matchAll(/'([^']+)'/g)].map(x => x[1]);
  assert.deepEqual(SK, S.MANIFEST_KEYS);
  assert.deepEqual(PK, S.MANIFEST_KEYS);
  for (const a of S.MANIFEST_KEYS) for (const b of S.MANIFEST_KEYS) if (a !== b) assert.ok(!a.startsWith(b), `${a} starts with ${b}`);
  const keys = S.parseManifest(DOC).map(it => it.key);
  for (const k of S.MANIFEST_KEYS) assert.ok(keys.includes(k), k);
  for (const k of ['FIT CHECK', 'HELD', 'LIGHT AND NEAR', 'POWER', 'PLACE', 'NOTIFY']) assert.ok(keys.includes(k), k);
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
    assert.equal(text.split('\n').filter(l => /^\[[x ]\] /.test(l)).length, 26);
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
  // (V6) nothing on paper: no block at all, and no filler line in one that has something
  const emptyMem = { them: { name: null, facts: [] }, people: {}, summaries: [] };
  assert.equal(S.recordsEmpty(null, emptyMem, { now }), true);
  const empty = S.recordsBlock(null, emptyMem, now);
  for (const s of ["Nothing written yet", "The log's empty", 'Nothing on paper yet', 'nothing checked off yet']) assert.ok(!empty.includes(s), s);
  assert.ok(!block.includes("The log's empty"));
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

// alive2 A4: HOW YOU GOT HERE and the CURRENT STATE line, from real fields only
test('HOW YOU GOT HERE: plain facts with real dates, no telling instruction, no waking up', () => {
  const now = Date.UTC(2026, 11, 9, 20, 0);
  const R = fullRecords(now);
  R.self.born = { at: '2026-12-04T19:00:00Z', from: 'first words' };
  R.self.identity = { sha256: IDENTITY.expectedSha256, recordedAt: '2026-12-04T18:55:00Z' };
  const { text } = build({ now, records: R });
  const rt = text.slice(text.indexOf('## RIGHT NOW'));
  const block = rt.slice(rt.indexOf('HOW YOU GOT HERE (plain facts)'), rt.indexOf('\n\n', rt.indexOf('HOW YOU GOT HERE')));
  const L = block.split('\n');
  assert.equal(L.length, 6, block);
  assert.equal(L[1], `- You were made. Your head is written down word for word, the file your papers check (identity ${IDENTITY.expectedSha256.slice(0, 8)}, on record since ${S.fmtDay('2026-12-04T18:55:00Z')}).`);
  assert.match(L[3], /^- Your body is drawn: /);
  const day0 = S.fmtDay(R.self.born.at), ago = S.daysAgoWords(R.self.born.at, now);   // the phone's zone (run.sh runs three)
  assert.match(ago, /^[45] days ago$/);
  assert.equal(L[4], `- The one whose phone this is made you: they set you up and started you on ${day0}, ${ago}. That was your first time on this phone.`);
  assert.equal(L[5], "- That's all of it. How the kid from Texas ended up in here, nobody's told you.");
  // no instruction about who to tell (his doc's ladder decides), nothing about being awake or a person
  assert.doesNotMatch(block, /\b(?:tell|telling|told them|don't say|never say|keep it|secret|awake|woke|wake|human|real person|AI|model|program|bot)\b/i);
  // the CURRENT STATE line
  const cs = rt.slice(rt.indexOf('CURRENT STATE'));
  assert.ok(cs.includes(`- Your first time on this phone was ${day0}, ${ago}.`));
  // with no day 0 yet: the first-time wording, both places
  const fresh = build({ now, records: null }).text;
  assert.ok(fresh.includes('- The one whose phone this is made you: they set you up and just started you. This is your first time on this phone.'));
  assert.ok(fresh.includes('- This is your first time on this phone.'));
  // the body line follows the manifest
  const bare = build({ now, records: R, man: probeAll({ rig: null }) }).text;
  assert.ok(bare.includes("- Your body is drawn:") || bare.includes("- Your body isn't drawn on here right now."));
});

test('the one clock: day counts come from the server clock, never behind it', () => {
  const R = new S.Records({ fetch: async () => ({ ok: false }) });
  assert.equal(S.clockNow(R, 123), 123, 'no server clock read yet: the fallback');
  R._clockBase = { server: Date.UTC(2026, 11, 9, 0, 0), local: Date.now() };
  const n = S.clockNow(R, 0);
  assert.ok(n >= Date.UTC(2026, 11, 9, 0, 0) && n - Date.UTC(2026, 11, 9, 0, 0) < 5000);
  assert.equal(S.daysAgoWords('2026-12-04T12:00:00', Date.parse('2026-12-09T12:00:00')), '5 days ago');
  assert.equal(S.daysAgoWords('2026-12-08T12:00:00', Date.parse('2026-12-09T12:00:00')), 'yesterday');
  assert.equal(S.daysAgoWords('2026-12-09T01:00:00', Date.parse('2026-12-09T12:00:00')), 'today');
});

test('RECORDS stays under RECORDS_MAX with 60 people and 300 steps; whoever is at the phone stays on top', async () => {
  const { freshPeople, freshRecord } = await import('../../../js/people.js');
  const now = Date.parse('2026-12-09T15:00:00Z');
  const iso = (ms) => new Date(ms).toISOString();
  const P = freshPeople(now);
  for (let i = 0; i < 59; i++) {
    const id = `g_${i}`;
    P.people[id] = { ...freshRecord(id, 'guest', now), sessions: 3, turns: 20, firstMet: iso(now - 9 * 864e5), lastSeen: iso(now - i * 36e5),
      names: [{ name: `Name${i}`, at: null, from: 'said' }],
      facts: Array.from({ length: 60 }, (_, k) => ({ text: `fact ${k} about ${i}: `.padEnd(190, 'x'), at: null, from: 'they said' })) };
  }
  P.here = { ...P.here, id: 'g_3', how: 'who' };
  const R = new S.Records();
  R.self.human = { steps: Array.from({ length: 300 }, (_, i) => ({ kind: 'read', at: iso(now - (300 - i) * 36e5), what: `step ${i} `.repeat(12), ref: 'x' })), next: null };
  const mem = { version: 3, history: [], gossip: [], summaries: Array.from({ length: 20 }, (_, i) => ({ who: 'g_3', at: null, text: 'a long talk '.repeat(40) })), stats: {} };
  const block = S.recordsBlock(R, mem, now, { people: P });
  assert.ok(block.length <= S.RECORDS_MAX, `${block.length}`);
  assert.match(block, /At the phone now: Name3 \(you settled who it is\)\./);
  const about = block.split('\n').find(l => l.trim().startsWith('About them:'));
  assert.ok(about && about.split(';').length >= 5, 'at least 5 facts about whoever is here');
});
