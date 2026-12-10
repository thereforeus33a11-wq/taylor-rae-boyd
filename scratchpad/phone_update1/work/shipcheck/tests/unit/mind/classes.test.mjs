// node --test tests/unit/mind/classes.test.mjs -- Drift, Budget, Spontaneity (seeded), Records (fake fetch) and
// Store v1/v2.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { Drift, Budget, Spontaneity, Records, parseChecklist, CHECKLIST_REACH, PATCH_KEYS, BEATS, reachNow, BROWSE_TOPICS } from '../../../js/self.js';
import { Store, freshMemory } from '../../../js/store.js';
import { BUDGET } from '../../../js/config.js';

const DOC = readFileSync(new URL('../../../persona/Taylor_ID.txt', import.meta.url), 'utf8');
const MIN = 60e3, HOUR = 3600e3;
const OWNER_ROUTES = /\/api\/(house|forget|identity|setup|papers|people\/(?:owner-view|not-me|guest))/;

export function seeded(seed = 7) {
  let s = seed >>> 0;
  return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
}

function fakeFetch(routes = {}) {
  const calls = [];
  const f = async (url, opts = {}) => {
    const body = opts.body ? JSON.parse(opts.body) : null;
    calls.push({ url, method: opts.method || 'GET', body });
    const path = url.replace(/^https?:\/\/[^/]+/, '');
    const h = Object.entries(routes).find(([k]) => path.startsWith(k));
    const v = h ? (typeof h[1] === 'function' ? h[1](body, path) : h[1]) : {};
    if (v === null) return { ok: false, status: 500, json: async () => ({}), text: async () => '' };
    return { ok: true, status: 200, json: async () => v, text: async () => JSON.stringify(v) };
  };
  f.calls = calls;
  return f;
}

// ---------------------------------------------------------------------------------------------------------------
test('Drift: quiet under 30 traces, alerts on a high rate, then waits 20 traces', () => {
  const d = new Drift();
  for (let i = 0; i < 29; i++) d.add({ model: 'm1', banned: i % 3 === 0 ? ['let me'] : [] });
  assert.equal(d.alert(), null, 'under 30 traces');
  d.add({ model: 'm1' });
  const a = d.alert();
  assert.equal(a.reason, 'rate');
  assert.match(a.text, /banned 33\/100/);
  assert.match(a.text, /^His thinking is drifting/);
  assert.doesNotMatch(a.text, /m1|Model/, 'no model id in what the owner reads');
  assert.equal(d.alert(), null, 'once per 20 new traces');
  for (let i = 0; i < 20; i++) d.add({ model: 'm1', banned: ['x'] });
  assert.equal(d.alert().reason, 'rate');
  const back = new Drift(JSON.parse(JSON.stringify(d.toJSON())));
  assert.equal(back.window.length, d.window.length);
  assert.equal(back.alert(), null);
});

test('Drift: doubling and never-flat', () => {
  const d = new Drift();
  for (let i = 0; i < 50; i++) d.add({ model: 'm', restated: i === 3 });
  for (let i = 0; i < 50; i++) d.add({ model: 'm', restated: i % 10 === 0 });
  const r = d.rates();
  assert.ok(r.restated <= 10, `${r.restated}`);
  assert.equal(d.alert().reason, 'doubling');
  const f = new Drift();
  for (let i = 0; i < 30; i++) f.add({ model: 'm', on: i >= 5 });
  assert.equal(f.rates().flatRun, 25);
  assert.equal(f.alert().reason, 'never-flat');
  assert.equal(new Drift().rates().n, 0);
  const w = new Drift();
  for (let i = 0; i < 130; i++) w.add({});
  assert.equal(w.window.length, 100);
});

// ---------------------------------------------------------------------------------------------------------------
test('Budget: spontaneous caps per hour (alone tighter) and per day', () => {
  const t0 = new Date(2026, 11, 4, 9, 0).getTime();
  const b = new Budget(BUDGET, null, t0);
  for (let i = 0; i < 2; i++) { assert.ok(b.can('spont', t0, { alone: true })); b.take('spont', t0); }
  assert.equal(b.can('spont', t0, { alone: true }), false, 'alone: 2 an hour');
  assert.equal(b.can('spont', t0, { alone: false }), true);
  b.take('spont', t0); b.take('spont', t0);
  assert.equal(b.can('spont', t0), false, '4 an hour');
  assert.equal(b.can('spont', t0 + HOUR), true, 'rolling hour');
  const d = new Budget(BUDGET, { day: b.toJSON().day, spont: 40 }, t0);
  assert.equal(d.can('spont', t0), false, '40 a day');
  assert.equal(d.can('spont', t0 + 24 * HOUR), true, 'a new day');
});

test('Budget: events, retries and search capped; addressed only by the hard ceiling; breaker trips once', () => {
  const t0 = new Date(2026, 11, 4, 9, 0).getTime();
  const b = new Budget(BUDGET, null, t0);
  for (let i = 0; i < 10; i++) b.take('event', t0);
  assert.equal(b.can('event', t0), false);
  assert.equal(b.can('followup', t0), false, 'followups share the event bucket');
  assert.equal(b.can('snap', t0), false);
  for (let i = 0; i < 15; i++) b.take('search', t0);
  assert.equal(b.can('search', t0), false);
  let tripped = 0;
  for (let i = 0; i < 100; i++) if (b.take('addressed', t0) === 'tripped') tripped++;
  assert.equal(tripped, 1);
  assert.equal(b.breaker(t0), true);
  assert.equal(b.can('retry', t0), false, 'everything but addressed stops at the breaker');
  assert.equal(b.can('addressed', t0), true);
  for (let i = 0; i < 55; i++) b.take('addressed', t0);
  assert.equal(b.can('addressed', t0), false, 'hard ceiling 1.5x');
  assert.equal(b.usage(t0).allHour, 180);
  assert.equal(b.can('addressed', t0 + HOUR), true);
});

// ---------------------------------------------------------------------------------------------------------------
function fakeLife(over = {}) {
  const s = { asleep: false, needs: { energy: 70, boredom: 40, attention: 40, competence: 40, whim: 40 }, ...over };
  return { s, quiet: false, resting: false, daypart: 'midday',
    inQuietHours() { return this.quiet; }, isResting() { return this.resting; },
    snapshot() { return { daypart: this.daypart, energyBand: 'fine', boredom: s.needs.boredom }; } };
}
const manOn = (...keys) => () => ({ at: 1, lines: Object.fromEntries(keys.map(k => [k, { on: true, why: 'running' }])) });

test('Spontaneity: off while paused, in quiet hours, hidden, asleep, resting or busy', () => {
  const life = fakeLife();
  let ctx = {};
  const sp = new Spontaneity({ life, budget: new Budget(BUDGET), rand: seeded(), ctx: () => ctx, house: () => ({ switches: { mind: 'awake' } }) });
  assert.equal(sp.off(0), null);
  ctx = { paused: true }; assert.equal(sp.off(0), 'paused'); ctx = {};
  life.quiet = true; assert.equal(sp.off(0), 'quiet hours'); life.quiet = false;
  ctx = { hidden: true }; assert.equal(sp.off(0), 'hidden'); ctx = {};
  life.s.asleep = true; assert.equal(sp.off(0), 'asleep'); life.s.asleep = false;
  life.resting = true; assert.equal(sp.off(0), 'resting'); life.resting = false;
  ctx = { busy: true }; assert.equal(sp.off(0), 'busy'); ctx = {};
  ctx = { earsSpeech: true }; assert.equal(sp.off(0), 'listening'); ctx = {};
  const hp = new Spontaneity({ life, budget: new Budget(BUDGET), rand: seeded(), house: () => ({ switches: { mind: 'paused' } }) });
  assert.equal(hp.off(0), 'paused');
});

test('Spontaneity: intervals stay in 6-90 min; a wait hint pulls it in, never under 6 min', () => {
  const life = fakeLife();
  const sp = new Spontaneity({ life, budget: new Budget(BUDGET), rand: seeded(3) });
  for (let i = 0; i < 200; i++) {
    const n = sp.schedule(0, { unanswered: i % 4 });
    assert.ok(n >= 6 * MIN && n <= 90 * MIN, `${n / MIN}`);
    if (i % 4 === 3) assert.ok(n >= 45 * MIN, 'three unanswered: 45 min at least');
  }
  assert.equal(sp.schedule(0, { waitHint: 30 }), 6 * MIN);
  const n = sp.schedule(0, { waitHint: 400 });
  assert.ok(n <= 400e3 && n >= 6 * MIN);
});

test('Spontaneity: over three seeded hours, turns stay under the caps; idle beats ask nothing of the brain', () => {
  const t0 = new Date(2026, 11, 4, 12, 0).getTime();
  const life = fakeLife();
  const budget = new Budget(BUDGET, null, t0);
  const R = new Records({ fetch: fakeFetch(), checklist: parseChecklist(DOC) });
  const sp = new Spontaneity({ life, budget, records: R, rand: seeded(11), manifest: manOn('BROWSING', 'FRONT CAM', 'TEMP BODY (2D)'),
    ctx: () => ({ facePresent: false, lastHeard: 0, lastEvent: t0 }) });
  const turns = [], beats = [];
  for (let t = t0; t < t0 + 3 * HOUR; t += 15e3) {
    const d = sp.due(t);
    if (!d) continue;
    if (d.bodyOnly) { assert.ok(BEATS.includes(d.beat)); beats.push(d); continue; }
    assert.match(d.bracket, /^\[.*\]$/s);
    budget.take('spont', t);
    turns.push({ t, ...d });
  }
  assert.ok(turns.length >= 1, 'she does something on her own');
  for (let h = 0; h < 3; h++) assert.ok(turns.filter(x => x.t >= t0 + h * HOUR && x.t < t0 + (h + 1) * HOUR).length <= BUDGET.spontPerHourAlone);
  const desires = new Set(turns.map(x => x.desire));
  for (const d of desires) assert.ok(['browse', 'reach', 'comment', 'quest', 'project', 'log', 'recall', 'mirror', 'idle', 'human',
    'preen', 'fish', 'flirt', 'catty'].includes(d), d);
  // the same seed gives the same day
  const sim = () => {
    const b2 = new Budget(BUDGET, null, t0);
    const s2 = new Spontaneity({ life: fakeLife(), budget: b2, records: R, rand: seeded(11), manifest: manOn('BROWSING', 'FRONT CAM', 'TEMP BODY (2D)'),
      ctx: () => ({ facePresent: false, lastHeard: 0, lastEvent: t0 }) });
    const out = [];
    for (let t = t0; t < t0 + 3 * HOUR; t += 15e3) { const d = s2.due(t); if (d) { out.push([t, d.desire, !!d.bodyOnly]); if (!d.bodyOnly) b2.take('spont', t); } }
    return out;
  };
  assert.deepEqual(sim(), sim());
  assert.ok(beats.length >= 1, 'some idle beats');
});

test('Spontaneity: infeasible desires weigh 0; a new body feature makes mirror duty win', () => {
  const life = fakeLife();
  const R = new Records({ fetch: fakeFetch(), checklist: parseChecklist(DOC) });
  const body = { features: () => [{ id: 'freckles', label: 'freckles on your shoulders' }] };
  const sp = new Spontaneity({ life, budget: new Budget(BUDGET), records: R, body, rand: seeded(), manifest: manOn() });
  const { w } = sp.weigh(0, {});
  assert.equal(w.browse, 0, 'no browsing wired');
  assert.equal(w.comment, 0, 'no eyes');
  assert.equal(w.mirror, 0, 'no body on the manifest');
  const sp2 = new Spontaneity({ life, budget: new Budget(BUDGET), records: R, body, rand: seeded(), manifest: manOn('TEMP BODY (2D)') });
  assert.equal(sp2.weigh(0, {}).w.mirror, 5);
  assert.equal(sp2.bracket('mirror', sp2.weigh(0, {}), {}, 0), '[New on you: freckles on your shoulders. You want your mirror.]');
  assert.match(sp2.bracket('log', { abEmpty: true }, {}, 0), /memory log's empty/);
});

test('Spontaneity: over the cap the itch becomes a body-only beat', () => {
  const life = fakeLife();
  const budget = new Budget(BUDGET);
  for (let i = 0; i < 4; i++) budget.take('spont', 1000);
  const sp = new Spontaneity({ life, budget, rand: () => 0.99, manifest: manOn('BROWSING'), ctx: () => ({ facePresent: true }) });
  sp.next = 0;
  const d = sp.due(2000);
  assert.equal(d.bodyOnly, true);
  assert.equal(d.skipped, 'cap');
});

// ---------------------------------------------------------------------------------------------------------------
test('Records: load reads his papers; writes go only to his own routes', async () => {
  const f = fakeFetch({
    '/api/self': (b) => b ? { ok: true } : { version: 1, checklist: {}, prefs: {}, abCount: 2, abLast: { at: '2026-12-01T10:00:00Z' },
      project: { bigQuestion: { text: 'an old project, never loaded', at: '2026-11-30T10:00:00Z' } }, restoredFromPapers: { at: 1, entries: 2, acked: false } },
    '/api/autobiography': (b) => b ? { entry: { id: 'e3', at: '2026-12-04T10:00:00Z', kind: b.kind, text: b.text, corrects: b.corrects } }
      : { entries: [{ id: 'e1', at: '2026-11-30T10:00:00Z', kind: 'entry', text: 'first' }, { id: 'e2', at: '2026-12-01T10:00:00Z', kind: 'entry', text: 'second' }], count: 2 },
  });
  const R = new Records({ fetch: f, base: 'http://127.0.0.1:1' });
  R.setChecklist(parseChecklist(DOC));
  await R.load();
  assert.equal(R.ok, true);
  assert.equal(R.abCount, 2);
  assert.equal(R.autobiography.length, 2);
  assert.equal(R.project, undefined, 'the project log is retired');
  assert.equal(R.self.project, undefined);
  assert.ok(!f.calls.some(c => c.url.includes('/api/project')), 'never asks for the project log');
  assert.ok(f.calls.some(c => c.url.endsWith('/api/autobiography?limit=40')));
  const e = await R.log('the lot closed under estimate');
  assert.equal(e.id, 'e3');
  const c = await R.log('it was over estimate', { kind: 'correction' });
  assert.equal(f.calls.at(-1).body.corrects, 'e3', 'a correction points at the latest entry');
  assert.equal(c.kind, 'correction');
  assert.equal(await R.log('x', { kind: 'delete' }), null, 'nothing gets taken back');
  assert.equal(R.addProject, undefined, 'no project hand');
  R.note('the 1909 run is thin this month');
  R.bookmark('https://example.org/a', 'coins');
  R.pref('like', 'pearl snaps');
  R.seenTopic('pearl snap shirts');
  assert.ok(R.ledger('open', 'lot 214', '$1,250', 'under the last three'));
  assert.ok(R.ledger('note', 'note', '', 'relists move slow'));
  assert.equal(R.ledger('buy', 'x', '1', ''), null, 'only open, close or note');
  assert.deepEqual(R.ledgerOpen().map(e => e.what), ['lot 214']);
  R.ledger('close', 'LOT 214', '$1,100', 'wrong, for now');
  assert.deepEqual(R.ledgerOpen(), [], 'a close of the same thing (any case) closes it');
  assert.ok(R.archive('a 1974 western shirt', 'pearl snaps, honest wear'));
  assert.equal(R.archive('', 'nothing'), null);
  R.ackRestore();
  assert.equal(R.self.restoredFromPapers.acked, true);
  assert.throws(() => R.patch({ identity: {} }), /not his/);
  assert.throws(() => R.patch({ setup: {} }), /not his/);
  await R.flush();
  const p = f.calls.at(-1);
  assert.equal(p.url, 'http://127.0.0.1:1/api/self');
  assert.deepEqual(Object.keys(p.body.patch).sort(), ['archive', 'bookmarks', 'ledger', 'notes', 'prefs', 'restoredFromPapers.acked'].sort());
  assert.equal(p.body.patch.ledger.length, 3);
  for (const k of Object.keys(p.body.patch)) assert.ok(PATCH_KEYS.includes(k));
  assert.ok(f.calls.every(c => !OWNER_ROUTES.test(c.url)), 'never an owner route');
});

test('Records: his own things check off only what is in reach, fuzzy', async () => {
  const R = new Records({ fetch: fakeFetch({ '/api/self': { ok: true } }), checklist: parseChecklist(DOC) });
  const outOfReach = Object.entries(CHECKLIST_REACH).find(([, v]) => v.reach === false)[0];
  const q1 = await R.quest(outOfReach);
  assert.equal(q1.ok, false); assert.equal(q1.why, 'out of reach'); assert.ok(q1.reachWhy);
  const inReach = Object.entries(CHECKLIST_REACH).find(([, v]) => v.reach === true && !v.recurring);
  const q2 = await R.quest(inReach[1].short, 'done it');
  assert.equal(q2.ok, true, JSON.stringify(q2)); assert.equal(q2.item.id, inReach[0]);
  const q3 = await R.quest(inReach[0]);
  assert.equal(q3.why, 'already done');
  assert.equal((await R.quest('juggle flaming chainsaws on a unicycle')).why, 'no match');
  assert.ok(!Object.values(CHECKLIST_REACH).some(v => v.recurring), 'no recurring items remain');
  assert.ok(!Object.keys(CHECKLIST_REACH).some(k => /^18\.(project|competence)\./.test(k)));
  // body items: in reach only while his body is drawn
  assert.equal(reachNow('18B.temp.1', false), false);
  assert.equal(reachNow('18B.temp.1', true), true);
  assert.equal(reachNow('18B.true.1', true), false);
  const q4 = await R.quest('18B.temp.1');
  assert.equal(q4.why, 'out of reach', 'no body drawn yet');
  R.setManifest({ at: 1, lines: { 'TEMP BODY (2D)': { on: true, why: '' } } });
  assert.equal((await R.quest('18B.temp.1')).ok, true, 'drawn: in reach');
});

test('Records: the checklist ids are his doc\'s, in order', () => {
  assert.deepEqual(parseChecklist(DOC).map(i => i.id), Object.keys(CHECKLIST_REACH));
  // (V11) topics by need; every one is a { t, need }, and the old eight are still in it
  assert.equal(BROWSE_TOPICS.length, 28);   // (MIND1 B6) ten more
  for (const x of BROWSE_TOPICS) assert.ok(typeof x.t === 'string' && ['whim', 'attention', 'boredom', 'competence', 'lust'].includes(x.need), JSON.stringify(x));
  for (const t of ['auction lots', 'an era', 'prices', 'coins', 'Gulf weather', 'music', "strangers' small-town drama", 'gas-station food']) assert.ok(BROWSE_TOPICS.some(x => x.t === t), t);
});

test('Records: a failed write marks her papers unwritable, never throws', async () => {
  const R = new Records({ fetch: fakeFetch({ '/api/autobiography': null }) });
  assert.equal(await R.log('hello'), null);
  assert.equal(R.writable, false);
  const R2 = new Records({ fetch: async () => { throw new Error('down'); } });
  await R2.load();
  assert.equal(R2.ok, false);
});

test('Records: reset(all) keeps identity, setup, manifest and where earlier eras were set aside', () => {
  const R = new Records({ fetch: fakeFetch() });
  R.self.identity = { sha256: 'x' }; R.self.manifest = { at: 1 }; R.self.notes = [{ line: 'a' }]; R.abCount = 4;
  R.reset('all');
  assert.deepEqual(R.self.identity, { sha256: 'x' });
  assert.deepEqual(R.self.notes, []);
  assert.equal(R.abCount, 0);
});

// ---------------------------------------------------------------------------------------------------------------
test('Store: v3 loads as is; a v2 file keeps its talk (a summary string is the owner\'s), never them or people', async () => {
  const saved = { ...freshMemory(), history: [{ role: 'user', content: 'hey', who: 'g_1', at: 5 }, { role: 'bogus', content: 1 }],
    summaries: [{ who: 'g_1', at: '2026-12-08T00:00:00Z', text: 'we met' }], life: { needs: { energy: 50 } } };
  const s = new Store({ fetch: fakeFetch({ '/api/memory': saved }) });
  await s.load();
  assert.equal(s.fromV1, false);
  assert.equal(s.data.version, 3);
  assert.deepEqual(s.data.history, [{ role: 'user', content: 'hey', who: 'g_1', at: 5 }]);
  assert.deepEqual(s.data.summaries, [{ who: 'g_1', at: '2026-12-08T00:00:00Z', text: 'we met' }]);
  assert.deepEqual(s.data.life, { needs: { energy: 50 } });
  const v2 = { version: 2, them: { name: 'Sam', facts: ['likes pie'] }, people: { Mia: ['x'] }, summaries: ['we met'], stats: { turns: 3 } };
  const s2 = new Store({ fetch: fakeFetch({ '/api/memory': v2 }) });
  await s2.load();
  assert.equal('them' in s2.data, false); assert.equal('people' in s2.data, false);
  assert.deepEqual(s2.data.summaries, [{ who: 'owner', at: null, text: 'we met' }]);
  assert.equal(s2.data.stats.turns, 3);
});

test('Store: a v1 file (the earlier persona) gives up nothing', async () => {
  const v1 = { them: { name: 'Sam', facts: ['drives a truck'] }, people: { Kiki: ['their sister'] }, stats: { turns: 40, firstMet: 5, lastHeard: 9 },
    me: { likes: ['old stuff'] }, notebook: ['old line'], thoughts: ['old'], gossip: [{ who: 'x', what: 'y' }], summaries: ['old persona talk'],
    history: [{ role: 'assistant', content: 'old voice' }], life: { place: 'somewhere', hunger: 50 } };
  const s = new Store({ fetch: fakeFetch({ '/api/memory': v1 }) });
  await s.load();
  assert.equal(s.fromV1, true);
  assert.equal(s.data.version, 3);
  assert.equal('them' in s.data, false); assert.equal('people' in s.data, false);
  assert.equal(s.data.stats.turns, 0); assert.equal(s.data.stats.firstMet, null);
  assert.deepEqual(s.data.history, []); assert.deepEqual(s.data.summaries, []); assert.deepEqual(s.data.gossip, []);
  assert.equal(s.data.life, null);
  for (const k of ['me', 'notebook', 'thoughts']) assert.equal(k in s.data, false, k);
});

test('Store: trim limits, reset keeps her life, log goes to the diary', async () => {
  const f = fakeFetch({ '/api/memory': {} });
  const s = new Store({ fetch: f });
  await s.load();
  for (let i = 0; i < 80; i++) s.data.gossip.push({ who: 'x', what: `g${i}` });
  for (let i = 0; i < 40; i++) s.data.summaries.push({ who: 'owner', at: null, text: `s${i}` });
  s.trim();
  assert.equal(s.data.gossip.length, 30);
  assert.equal(s.data.summaries.length, 20);
  const list = ['f79'];
  assert.equal(s.addUnique(list, 'F79'), false, 'case-insensitive duplicate');
  s.data.life = { needs: {} };
  s.reset();
  assert.deepEqual(s.data.gossip, []);
  assert.deepEqual(s.data.life, { needs: {} });
  s.log('say', { text: 'hey' });
  s.save(true);
  await new Promise(r => setImmediate(r));
  assert.ok(f.calls.some(c => c.url === '/api/diary' && c.body.kind === 'say' && c.body.text === 'hey'));
  assert.ok(f.calls.some(c => c.url === '/api/memory' && c.method === 'POST' && c.body.version === 3));
});
