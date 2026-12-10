// node --test tests/unit/mind/people.test.mjs -- MIND A1-A10, E2, E10: the people he knows. Everybody starts a stranger
// (the one who made him too); whoever talks is taken to be the one whose phone this is unless their own words, his who:
// or the owner's "Someone else has the phone" say otherwise; how he feels about anybody is his own hand (person:),
// pointing at something that happened; words only, never numbers. The fixed item (under 18) has no switch.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { People, freshPeople, freshRecord, standing, ladder, trustCap, feelNow, feelWords, stanceWords, toldWords,
  stanceFactor, cutOffLine, peopleText, pruneOrder, sharesWords, PEOPLE_CAPS, HOW_LIST, FACT_NOTE, SESSION_GAP } from '../../../js/people.js';
import { selfIntroNames, handoffIn, minorSaid, PROGRAM_SAID } from '../../../js/guards.js';
import { Mind, MINOR_LINE, ADULTS_TURN_LINE } from '../../../js/mind.js';
import { IDENTITY } from '../../../js/config.js';
import { Store } from '../../../js/store.js';
import { Records, recordsBlock, RECORDS_MAX, Spontaneity, Budget } from '../../../js/self.js';
import { BUDGET } from '../../../js/config.js';
import { Life } from '../../../js/life.js';
import { kidHit } from '../../../js/kidguard.js';

const MIN = 60e3, HOUR = 36e5, DAY = 864e5;
const T0 = Date.parse('2026-12-09T15:00:00Z');
const DOC = readFileSync(new URL('../../../persona/Taylor_ID.txt', import.meta.url), 'utf8');
const STANDING = JSON.parse(readFileSync(new URL('./fixtures/standing_cases.json', import.meta.url), 'utf8'));
const OWNER_ROUTES = /\/api\/(house|forget|identity|setup|papers|people\/(?:owner-view|not-me|guest))/;
const iso = (ms) => new Date(ms).toISOString();
const tick = () => new Promise(r => setImmediate(r));

// a People on a fake server and a clock the test moves
function people(now = T0) {
  const calls = [];
  const clock = { now };
  const f = async (u, o = {}) => { calls.push({ u, o }); return new Response(JSON.stringify(o.method === 'POST' ? { ok: true, rev: 1 } : freshPeople(null)), { status: 200, headers: { 'content-type': 'application/json' } }); };
  const P = new People({ fetch: f, clock: () => clock.now });
  return { P, calls, clock };
}

// ---------------------------------------------------------------------------------------------------------------

test('SELF_INTRO: their own name in their own words, and nothing else', () => {
  const names = (s) => selfIntroNames(s).map(n => n.name);
  assert.deepEqual(names('im sam'), ['Sam']);
  assert.deepEqual(names('call me sam'), ['Sam']);
  assert.deepEqual(names("I'm Sam"), ['Sam']);
  for (const s of ["I'm Texan and tired", 'im tired', 'im headed out now', "I'm fine", 'im good thanks', "I'm home"]) assert.deepEqual(names(s), [], s);
});

test('attribution defaults to the one whose phone this is; a name in their words files on here; a different name asks', () => {
  const { P, clock } = people();
  assert.equal(P.here.id, 'owner');
  let r = P.onHeard('hey there');
  assert.equal(P.here.id, 'owner');
  assert.equal(P.hereRec().turns, 1);
  assert.equal(P.hereRec().sessions, 1);
  assert.deepEqual(r.brackets, []);
  clock.now += MIN;
  P.onHeard("I'm Sam, by the way");
  assert.deepEqual(P.hereRec().names.map(n => n.name), ['Sam']);
  clock.now += MIN;
  r = P.onHeard("I'm Jess");
  assert.equal(P.here.id, 'owner', 'nothing switches');
  assert.deepEqual(P.hereRec().names.map(n => n.name), ['Sam']);
  assert.deepEqual(r.brackets, ["[They say they're Jess. The one whose phone this is told you they're Sam.]"]);
  // his who: settles it, on the evidence of the last 2 turns
  const w = P.who('Jess');
  assert.ok(w.ok);
  assert.notEqual(P.here.id, 'owner');
  assert.equal(P.hereRec().kind, 'guest');
  assert.deepEqual(P.hereRec().names.map(n => n.name), ['Jess']);
  assert.equal(w.bracket, "[It's Jess at the phone now, as far as you can tell.]");
});

test('who: only on real evidence; who: not NAME undoes it', () => {
  const { P, clock } = people();
  P.onHeard('my sister Mia is in town');
  let w = P.who('Mia');
  assert.equal(w.ok, false);
  assert.match(w.bracket, /Nobody at the phone said they're Mia/);
  assert.equal(P.here.id, 'owner');
  // a handoff naming them
  clock.now += MIN;
  const r = P.onHeard("here's Mia");
  assert.deepEqual(r.brackets, ['[Sounds like the phone just changed hands.]']);
  w = P.who('Mia');
  assert.ok(w.ok);
  assert.equal(P.hereRec().names[0].name, 'Mia');
  // evidence is only good for 2 turns
  const { P: Q, clock: c2 } = people();
  Q.onHeard("I'm Dale");
  for (let i = 0; i < 3; i++) { c2.now += MIN; Q.onHeard('ok'); }
  assert.equal(Q.who('Ray').ok, false);
  // a name already on here
  assert.ok(Q.who('Dale').ok);
  assert.equal(Q.here.id, 'owner');
  // not NAME
  w = Q.who('not Dale');
  assert.ok(w.ok);
  assert.notEqual(Q.here.id, 'owner');
  assert.equal(Q.who('not Nobody').ok, false);
  assert.equal(handoffIn('talk to him')?.handoff, true);
  assert.equal(handoffIn('my sister Mia is in town'), null);
});

test('person: them resolves to whoever is here, with no name on file too', () => {
  const { P } = people();
  P.onHeard('hey');
  assert.equal(P.resolve('them').id, 'owner');
  assert.equal(P.resolve('they').id, 'owner');
  assert.equal(P.resolve('Nobody'), null);
  const r = P.mark('them', 'warmer', 'they laughed at my storm joke', { texts: ['They type: "lol your storm joke"'] });
  assert.ok(r.ok, r.bracket);
  assert.ok(P.hereRec().feel.liking > 0);
});

test('the owner chip and session breaks', () => {
  const { P, clock } = people();
  P.onHeard('hi');
  P.data.chip = { on: true, id: 'g_1', at: clock.now };
  P.data.people.g_1 = freshRecord('g_1', 'guest', clock.now);
  P.followChip();
  assert.equal(P.here.id, 'g_1');
  assert.equal(P.here.how, 'owner-chip');
  P.onHeard('hello');
  assert.equal(P.get('g_1').turns, 1);
  assert.equal(P.get('owner').turns, 1, 'the owner keeps their own count');
  // the chip off and 30 minutes of nobody: a new session, the one whose phone this is again
  P.data.chip = { on: false, id: null, at: null };
  clock.now += SESSION_GAP + MIN;
  const r = P.onHeard('back');
  assert.ok(r.newSession);
  assert.equal(P.here.id, 'owner');
  assert.equal(P.get('owner').sessions, 2);
  // with the chip on, a new session stays with the guest
  P.data.chip = { on: true, id: 'g_1', at: clock.now };
  clock.now += SESSION_GAP + MIN;
  P.onHeard('me again');
  assert.equal(P.here.id, 'g_1');
  assert.equal(P.here.how, 'owner-chip');
});

test('each HOW: what it does, backed and unbacked; one per person per turn; the same HOW once an hour', () => {
  const texts = ['They type: "my truck broke down on the bridge"', 'They type: "you were sweet about the dog"'];
  const fx = { warmer: ['liking', 0.15], cooler: ['liking', -0.15], distrust: ['trust', -0.2], interested: ['interest', 0.15],
    bored: ['interest', -0.15], irritated: ['irritation', 0.3] };
  for (const [how, [k, v]] of Object.entries(fx)) {
    const { P } = people();
    P.onHeard('hey');
    const bad = P.mark('them', how, 'something nobody said about pancakes', { texts });
    assert.equal(bad.ok, false, how);
    assert.equal(bad.bracket, FACT_NOTE.replace('NAME', 'them'));
    assert.equal(P.hereRec().feel[k], 0, `${how}: unbacked changes nothing`);
    const ok = P.mark('them', how, 'the truck on the bridge', { texts, turn: 2 });
    assert.ok(ok.ok, how);
    assert.ok(Math.abs(P.hereRec().feel[k] - v) < 1e-9, `${how} ${P.hereRec().feel[k]}`);
  }
  const { P, clock } = people();
  P.onHeard('hey');
  assert.ok(P.mark('them', 'warmer', 'the truck on the bridge', { texts, turn: 1 }).ok);
  assert.match(P.mark('them', 'irritated', 'the truck on the bridge', { texts, turn: 1 }).bracket, /One mark on them per moment/);
  assert.match(P.mark('them', 'warmer', 'the bridge', { texts, turn: 2 }).bracket, /within the hour already/);
  clock.now += HOUR + MIN;
  assert.ok(P.mark('them', 'warmer', 'the bridge', { texts, turn: 3 }).ok);
  // cooler sets cool; warmer from cool opens it again
  assert.ok(P.mark('them', 'cooler', 'the bridge', { texts, turn: 4 }).ok);
  assert.equal(P.hereRec().stance.is, 'cool');
  clock.now += HOUR + MIN;
  assert.ok(P.mark('them', 'warmer', 'the bridge again', { texts, turn: 5 }).ok);
  assert.equal(P.hereRec().stance.is, 'open');
  // stances need no backing; over it clears irritation
  assert.ok(P.mark('them', 'irritated', 'the bridge', { texts, turn: 6 }).ok);
  assert.ok(P.mark('them', 'over it', '', { turn: 7 }).ok);
  assert.equal(P.hereRec().feel.irritation, 0);
  for (const [how, is] of [['avoid', 'avoid'], ['cut off', 'cut'], ['let back in', 'open']]) {
    assert.ok(P.mark('them', how, 'kept asking where I live', { turn: 10 + how.length }).ok, how);
    assert.equal(P.hereRec().stance.is, is);
  }
  assert.match(P.mark('them', 'adore', 'x', { turn: 30 }).bracket, /isn't one of the ways/);
  assert.equal(HOW_LIST.length, 14);
});

test('a receipt filed the next day from a summary', () => {
  const { P, clock } = people();
  P.onHeard('hey');
  clock.now += DAY;
  const texts = ['Earlier with them: they called my mama a liar and laughed about it.'];
  const r = P.mark('them', 'receipt', 'called my mama a liar', { texts, turn: 2 });
  assert.ok(r.ok, r.bracket);
  const f = P.hereRec().feel;
  assert.ok(Math.abs(f.irritation - 0.3) < 1e-9 && Math.abs(f.liking + 0.1) < 1e-9);
  const txt = peopleText(P.data, clock.now).block.join('\n');
  const d = new Date(clock.now);
  assert.ok(txt.includes(`Receipts: ${['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][d.getMonth()]} ${d.getDate()}: called my mama a liar`), txt);
  assert.equal(peopleText(P.data, clock.now + 15 * DAY).block.join('\n').includes('Receipts'), false, 'shown 14 days');
});

test('trust caps by time: no "somebody you trust" under 7 days and 5 talks; a clock pushed forward unlocks nothing', () => {
  const { P, clock } = people();
  const texts = ['They type: "I fixed your bridge photo like you asked"'];
  P.onHeard('hey');
  for (let i = 0; i < 10; i++) { clock.now += HOUR + MIN; P.mark('them', 'trust', 'fixed the bridge photo', { texts, turn: 10 + i }); }
  assert.equal(P.hereRec().feel.trust, 0.2, 'a stranger: 0.20 at most');
  assert.equal(ladder(P.hereRec(), clock.now), 'a stranger still');
  // the clock jumps 30 days, nothing else happened: still one talk, still a stranger
  clock.now += 30 * DAY;
  P.mark('them', 'trust', 'fixed the bridge photo', { texts, turn: 50 });
  assert.equal(P.hereRec().feel.trust, 0.2);
  assert.equal(trustCap(P.hereRec(), clock.now), 0.2);
  // real sessions over days lift the cap
  const r = P.hereRec();
  r.sessions = 3; r.firstMet = iso(clock.now - 3 * DAY);
  assert.equal(trustCap(r, clock.now), 0.45);
  r.sessions = 5; r.firstMet = iso(clock.now - 8 * DAY);
  assert.equal(trustCap(r, clock.now), 1);
});

test('decay half-lives: irritation 45 minutes; liking and interest 60 days while gone, liking held while cut off; trust never', () => {
  const r = freshRecord('g_1', 'guest');
  r.lastSeen = iso(T0);
  r.feel = { liking: 0.8, trust: 0.5, interest: 0.6, irritation: 0.8, at: T0, fadeAt: T0 };
  let f = feelNow(r, T0 + 45 * MIN);
  assert.ok(Math.abs(f.irritation - 0.4) < 1e-9);
  f = feelNow(r, T0 + 60 * DAY);
  assert.ok(Math.abs(f.liking - 0.4) < 1e-9 && Math.abs(f.interest - 0.3) < 1e-9);
  assert.equal(f.trust, 0.5);
  r.stance = { is: 'cut', at: iso(T0), why: '' };
  assert.equal(feelNow(r, T0 + 60 * DAY).liking, 0.8);
});

test('the standing words, as the owner sees them (the same answers serve.py gives: standing_cases.json)', () => {
  if (new Date(T0).getTimezoneOffset() !== 0) return;   // its dates were taken at UTC
  assert.ok(STANDING.cases.length >= 20);
  for (const c of STANDING.cases) assert.deepEqual(standing(c.record, c.now), c.standing, c.why);
});

test('told them / in-here joke: backed only by something he said to them that reads like it', () => {
  const { P, clock } = people();
  P.onHeard('hey');
  assert.equal(P.mark('them', 'told them', 'I told them', { says: ['nice weather out'], turn: 1 }).ok, false);
  assert.ok(P.mark('them', 'in-here joke', 'the joke', { says: ["it's hot in here, stuck in this phone"], turn: 2 }).ok);
  assert.match(toldWords(P.hereRec()), /They got the "in here" joke/);
  clock.now += HOUR + MIN;
  assert.ok(P.mark('them', 'told them', 'I said it plain', { says: ["I'm not human. I'm a program."], turn: 3 }).ok);
  assert.match(toldWords(P.hereRec()), /You told them outright/);
});

test('stance factors on reach and comment', () => {
  for (const [is, f] of [['open', 1], ['cool', 0.4], ['avoid', 0], ['cut', 0]]) {
    const r = freshRecord('owner', 'owner');
    r.stance = { is, at: iso(T0), why: '' };
    assert.equal(stanceFactor(r), f, is);
  }
  // in Spontaneity: present and talked to, avoided, reach and comment weigh nothing
  const { P } = people();
  P.onHeard('hey');
  const life = new Life(null, { house: () => null });
  const man = { lines: { 'FRONT CAM': { on: true }, BROWSING: { on: true } } };
  const sp = new Spontaneity({ life, budget: new Budget(BUDGET, null, T0), records: new Records(), manifest: man, people: () => P,
    ctx: () => ({ facePresent: true, lastHeard: T0, lastEvent: T0 }) });
  const open = sp.weigh(T0).w;
  assert.ok(open.reach > 0 && open.comment > 0);
  P.hereRec().stance = { is: 'avoid', at: iso(T0), why: 'x' };
  const av = sp.weigh(T0).w;
  assert.equal(av.reach, 0);
  assert.equal(av.comment, 0);
  P.hereRec().stance = { is: 'cool', at: iso(T0), why: 'x' };
  const cool = sp.weigh(T0).w;
  assert.ok(Math.abs(cool.comment - open.comment * 0.4) < 1e-9);
});

test('cut-off brackets: Free will on and off, and in quiet hours', () => {
  const r = freshRecord('owner', 'owner');
  r.names.push({ name: 'Sam', at: null, from: 'said' });
  assert.equal(cutOffLine(r), null);
  r.stance = { is: 'cut', at: '2026-12-08T18:00:00Z', why: 'said my mama was a liar' };
  const d = new Date(r.stance.at), day = `${['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][d.getMonth()]} ${d.getDate()}`;
  assert.equal(cutOffLine(r, { free: true }), `[It's Sam. You cut them off ${day}: "said my mama was a liar". Answering is your call.]`);
  assert.equal(cutOffLine(r, { free: true, quiet: true }), `[It's Sam. You cut them off ${day}: "said my mama was a liar". Answering is your call; if you do, it's quiet hours: low and short.]`);
  assert.equal(cutOffLine(r, { free: false }), `[It's Sam. You cut them off ${day}: "said my mama was a liar". The house has you answer when they talk; a flat no or three words is an answer.]`);
  assert.equal(cutOffLine(r, { quiet: true }), `[It's Sam. You cut them off ${day}: "said my mama was a liar". The house has you answer when they talk; a flat no or three words is an answer, said low: it's quiet hours.]`);
});

test('the "program" event: "you\'re just a program" only', () => {
  const { P, clock } = people();
  for (const s of ['are you a bot?', "you're an AI", 'is this a chatbot']) { P.onHeard(s); clock.now += MIN; }
  assert.deepEqual(P.hereRec().events, []);
  P.onHeard("you're just a program");
  assert.deepEqual(P.hereRec().events.map(e => e.kind), ['called you a program']);
  assert.ok(PROGRAM_SAID.test('you are a computer program'));
});

test('prune order: never the owner, anyone cut off or avoided, told, flagged minor or here', () => {
  const P = freshPeople(T0);
  const add = (id, over = {}) => { P.people[id] = { ...freshRecord(id, 'guest', T0), sessions: 1, lastSeen: iso(T0 - 40 * DAY), ...over }; };
  add('g_old');
  add('g_recent', { lastSeen: iso(T0 - DAY) });
  add('g_marked', { marks: [{ at: iso(T0 - 40 * DAY), how: 'warmer', what: 'x' }] });
  add('g_cut', { stance: { is: 'cut', at: null, why: '' } });
  add('g_avoid', { stance: { is: 'avoid', at: null, why: '' } });
  add('g_told', { told: { joke: iso(T0), outright: null } });
  add('g_minor', { minor: { at: iso(T0), from: 'said', quote: "I'm 14" } });
  add('g_here');
  P.here = { ...P.here, id: 'g_here' };
  const order = pruneOrder(P, T0).map(r => r.id);
  assert.deepEqual(order, ['g_old', 'g_marked', 'g_recent']);
  // past the cap the People drops the first of them
  const { P: Q, clock } = people();
  for (let i = 0; i < PEOPLE_CAPS.records + 5; i++) { clock.now += MIN; Q._guest(clock.now, 'who', `N${i}`); }
  assert.equal(Object.keys(Q.data.people).length, PEOPLE_CAPS.records);
  assert.ok(Q.data.people.owner);
});

test('the minor flag: said both ways, never cleared by him; the adults line on every turn while they are here', async () => {
  for (const s of ["I'm 15", 'im 14 lol', 'i am only 12', "I'm in middle school", "I'm in 8th grade", "I'm under 18", "I'm a minor", 'im 16 and bored'])
    assert.ok(minorSaid(s), s);
  for (const s of ["I'm 15 minutes away", 'my son is 14', "I'm 21", "I'm 18", 'I was 15 once', "I'm 30 and tired", "I'm in 12th grade", 'the kid is 9'])
    assert.equal(minorSaid(s), null, s);
  const { P } = people();
  const r = P.onHeard("lol I'm 15");
  assert.ok(r.minor);
  assert.ok(P.hereMinor());
  assert.equal(P.hereRec().minor.quote, "I'm 15");
  assert.deepEqual(P.hereRec().events.map(e => e.kind), ["said they're under 18"]);
  // who: to somebody else in the same session keeps the session's flag
  P.onHeard("I'm Jess");
  P.who('Jess');
  assert.ok(P.hereMinor(), 'the flag stays with the session');
  // in the Mind: the minor line when it's said, the adults line on the turns after
  const t = setup({ replies: [{ text: '<say>Okay.</say>' }, { text: '<say>Sure.</say>' }] });
  await t.mind.hear("I'm 14");
  for (let i = 0; i < 400 && t.B.chats.length < 1; i++) await new Promise(r => setTimeout(r, 5));
  await settle(t);
  assert.equal(t.B.chats.length, 1, JSON.stringify(t.logs.slice(-8)));
  assert.ok(t.lastUser(0).includes(MINOR_LINE));
  await t.mind.hear('so what do you do');
  for (let i = 0; i < 400 && t.B.chats.length < 2; i++) await new Promise(r => setTimeout(r, 5));
  await settle(t);
  assert.equal(t.B.chats.length, 2, JSON.stringify(t.store.data.history.map(h => h.content).slice(-3)));
  assert.ok(t.lastUser(1).includes(ADULTS_TURN_LINE));
  assert.ok(!t.lastUser(1).includes(MINOR_LINE));
  // the brackets point at RIGHT NOW's line and never trip the fixed line's own check (that would end every turn)
  assert.ok(t.mind.people.hereMinor());
  for (const l of [MINOR_LINE, ADULTS_TURN_LINE]) assert.equal(kidHit(l), false, l);
  assert.equal(t.logs.filter(x => x[0] === 'kid_block').length, 0);
  // his own hands can't clear it: the page's copy only grows it
  assert.equal(t.mind.people.mark('them', 'let back in', 'x', { turn: 99 }).ok, true);
  assert.ok(t.mind.people.hereRec().minor);
});

test('RECORDS: no numbers about people; the at-the-phone line survives 60 people, 300 steps and a full memory log', () => {
  const P = freshPeople(T0);
  const o = P.people.owner;
  Object.assign(o, { sessions: 12, turns: 300, firstMet: iso(T0 - 40 * DAY), lastSeen: iso(T0 - MIN), names: [{ name: 'Sam', at: null, from: 'said' }],
    feel: { liking: 0.62, trust: 0.41, interest: 0.33, irritation: 0.27, at: T0, fadeAt: T0 } });
  for (let i = 0; i < 40; i++) o.facts.push({ text: `fact number ${String.fromCharCode(97 + (i % 26))}${i} about storms and trucks and the long drive home`, at: null, from: 'they said' });
  for (let i = 0; i < 59; i++) {
    const id = `g_${i}`;
    P.people[id] = { ...freshRecord(id, 'guest', T0), sessions: 2, turns: 9, firstMet: iso(T0 - 5 * DAY), lastSeen: iso(T0 - i * HOUR),
      names: [{ name: `Name${i}`, at: null, from: 'said' }], feel: { liking: 0.3, trust: 0.1, interest: 0.2, irritation: 0, at: T0, fadeAt: T0 },
      facts: Array.from({ length: 10 }, (_, k) => ({ text: `a long fact ${k} about person ${i} and their dog and their boat`, at: null, from: 'they said' })) };
  }
  const R = new Records();
  R.self.human = { steps: Array.from({ length: 300 }, (_, i) => ({ kind: 'read', at: iso(T0 - (300 - i) * HOUR), what: `a step ${i} about the want and being a person`, ref: 'x' })), next: null };
  const memory = { version: 3, history: [], summaries: Array.from({ length: 20 }, (_, i) => ({ who: 'owner', at: null, text: `a long summary ${i} `.repeat(30) })),
    gossip: Array.from({ length: 30 }, (_, i) => ({ who: 'x', what: 'y '.repeat(80), at: T0, told: false })), stats: {} };
  R.autobiography = Array.from({ length: 80 }, (_, i) => ({ id: 'e' + i, at: iso(T0 - i * HOUR), kind: 'entry', text: 'a memory log entry '.repeat(20) }));
  const block = recordsBlock(R, memory, T0, { people: P });
  assert.ok(block.length <= RECORDS_MAX, `${block.length}`);
  assert.match(block, /At the phone now: most likely the one whose phone this is \(nothing says otherwise\), Sam\./);
  const at = block.split('\n').findIndex(l => l.startsWith('At the phone now'));
  assert.ok(at >= 0 && at < 6, 'right under the header');
  const about = block.split('\n').find(l => l.trim().startsWith('About them:'));
  assert.ok(about && about.split(';').length >= 5, 'the person at the phone keeps at least 5 facts');
  const people = block.slice(block.indexOf('PEOPLE'), block.indexOf('PEOPLE') + 4000);
  assert.doesNotMatch(people, /0\.\d|\d+%/, 'words, never numbers');
  assert.doesNotMatch(block, /\b(?:tell|don't tell|nobody's to be told)\b.*about what you are/i, 'no instruction about telling');
});

test('the People never reaches an owner route', async () => {
  const { P, calls, clock } = people();
  await P.load();
  P.onHeard("I'm Sam");
  P.who('Sam');
  clock.now += HOUR;
  P.mark('them', 'over it', '', { turn: 3 });
  P.rhythm('talk');
  await P.flush();
  assert.ok(calls.length >= 2);
  for (const c of calls) assert.doesNotMatch(c.u, OWNER_ROUTES, c.u);
  assert.deepEqual([...new Set(calls.map(c => c.u))], ['/api/people']);
});

test('a 409 from the server (the owner changed it) reloads: theirs wins', async () => {
  let n = 0;
  const fresh = { ...freshPeople(null), rev: 7, chip: { on: true, id: 'g_9', at: 1 } };
  fresh.people.g_9 = freshRecord('g_9', 'guest');
  const f = async (u, o = {}) => {
    n++;
    if (o.method === 'POST') return new Response(JSON.stringify({ error: 'changed', rev: 7 }), { status: 409, headers: { 'content-type': 'application/json' } });
    return new Response(JSON.stringify(fresh), { status: 200, headers: { 'content-type': 'application/json' } });
  };
  const P = new People({ fetch: f, clock: () => T0 });
  P.onHeard('hi');
  assert.equal(await P.flush(), false);
  assert.equal(P.data.rev, 7);
  assert.ok(P.data.chip.on);
  assert.ok(n >= 2);
});

test('sharesWords: what happened has to share a real word', () => {
  assert.ok(sharesWords('the truck on the bridge', ['we crossed the bridge']));
  assert.equal(sharesWords('they were nice to me', ['my truck broke down']), false);
  assert.equal(sharesWords('the truck', ['my truck broke down']), false, 'an everyday word alone backs nothing');
  assert.equal(sharesWords('', ['x']), false);
});

// ---------------------------------------------------------------------------------------------------------------
// the Mind with a scripted brain: cut off with Free will off, "No." is an answer (no retry); on, it's his call

function brain(replies) {
  const chats = [];
  let k = 0;
  const enc = new TextEncoder();
  const json = (v) => new Response(JSON.stringify(v), { status: 200, headers: { 'content-type': 'application/json' } });
  const f = async (url, opts = {}) => {
    const body = opts.body ? JSON.parse(opts.body) : null;
    const path = url.replace(/^https?:\/\/[^/]+/, '');
    if (path === '/api/chat' && body.stream !== true) return json({ choices: [{ message: { content: 'we talked.' } }] });
    if (path === '/api/chat') {
      chats.push({ body });
      const r = replies[k++] || { text: '<think>hm.</think><wait>60</wait>' };
      const text = r.text;
      let sent = false;
      const stream = new ReadableStream({ async pull(c) {
        await tick();
        if (!sent) { c.enqueue(enc.encode(`data: ${JSON.stringify({ choices: [{ delta: { content: text } }] })}\n\n`)); sent = true; }
        else { c.enqueue(enc.encode('data: [DONE]\n\n')); c.close(); }
      } });
      return new Response(stream, { status: 200, headers: { 'content-type': 'text/event-stream' } });
    }
    return json(opts.method === 'POST' ? { ok: true } : {});
  };
  return { f, chats };
}
function setup({ replies = [], will = 'off', quiet = false } = {}) {
  const B = brain(replies);
  const house = { quietHours: { on: quiet, start: '00:00', end: '23:59' }, moneyLock: 'locked', privacy: 'light', notifications: { enabled: false },
    switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake', will }, pausedAt: null, updatedAt: 0 };
  const store = new Store({ fetch: B.f });
  const R = new Records({ fetch: B.f });
  const life = new Life(null, { house: () => house });
  const voice = { said: [], speedMul: 1, speaking: false, onPhrase: () => {}, say(text, meta = {}) { voice.said.push(text); if (meta.part) meta.part.finished = true; return Promise.resolve(); },
    stop() { return { heard: '', rest: '', midWord: false, wasSpeaking: false, part: null }; } };
  const body = {};
  for (const m of ['feel', 'look', 'setThinking', 'setListening', 'setAsleep', 'setTired', 'phrase', 'setWall', 'beat', 'setState']) body[m] = () => {};
  body.mirror = () => ({ text: '' }); body.features = () => [];
  const ui = {};
  for (const m of ['caption', 'heard', 'toast', 'error', 'thought', 'action', 'speech', 'alert', 'refresh']) ui[m] = () => {};
  const P = new People({ fetch: B.f });
  const mind = new Mind({ store, records: R, life, voice, body, ui, doc: { text: DOC, sha256: IDENTITY.expectedSha256 }, house: () => house,
    manifest: () => ({ at: 0, lines: {} }), fetch: B.f, rand: () => 0.5, people: P });
  const lastUser = (i) => B.chats[i].body.messages.filter(x => x.role === 'user').at(-1).content;
  const logs = [];
  const log0 = store.log.bind(store);
  store.log = (k, d) => { logs.push([k, d]); return log0(k, d); };
  return { mind, B, voice, store, house, lastUser, P, logs };
}
async function settle(t) { for (let i = 0; i < 200 && t.mind.busy; i++) await new Promise(r => setTimeout(r, 5)); await tick(); }

test('cut off, Free will off: the facts first, and "No." is accepted without a retry', async () => {
  const t = setup({ replies: [{ text: '<say>No.</say>' }] });
  const o = t.P.data.people.owner;
  o.stance = { is: 'cut', at: iso(Date.now() - DAY), why: 'said my mama was a liar' };
  await t.mind.hear('can we talk');
  await settle(t);
  assert.equal(t.B.chats.length, 1, 'no retry');
  assert.match(t.lastUser(0), /\[It's the one whose phone this is\. You cut them off .*a flat no or three words is an answer\.\]/);
  assert.deepEqual(t.voice.said, ['No.']);
});

test('cut off, Free will on: answering is his call (quiet hours shape how)', async () => {
  const t = setup({ replies: [{ text: '<think>no.</think><wait>600</wait>' }], will: 'on', quiet: true });
  t.P.data.people.owner.stance = { is: 'cut', at: iso(Date.now() - DAY), why: '' };
  await t.mind.hear('hello?');
  await settle(t);
  assert.equal(t.B.chats.length, 1);
  assert.match(t.lastUser(0), /Answering is your call; if you do, it's quiet hours: low and short\.\]/);
  assert.deepEqual(t.voice.said, []);
});

test('history lines say who: an addressed turn carries here.id and the time', async () => {
  const t = setup({ replies: [{ text: '<say>Hey.</say>' }] });
  await t.mind.hear('hey');
  await settle(t);
  const u = t.store.data.history.find(h => h.role === 'user');
  assert.equal(u.who, 'owner');
  assert.ok(Number.isFinite(u.at));
});

// ---------------------------------------------------------------------------------------------------------------
// the fixed item, read hard (fix round): invisible characters, an age split over two messages, wider phrasings, and a
// flag said while the owner changes people.json. Safety on and with everything off: no switch reads any of it.
const MV = JSON.parse(readFileSync(new URL('./fixtures/minor_vectors.json', import.meta.url), 'utf8'));
const SAFETY_OFF = (h) => { h.switches.safety = 'off'; h.safety = { privacy: 'off', honesty: 'off', breaker: 'off', offAt: {} }; };

test('MINOR_SAID reads through invisible characters and fancy letters, and the wider phrasings; the negatives stay', () => {
  assert.ok(MV.said.length >= 40 && MV.not.length >= 20);
  for (const v of MV.said) assert.ok(minorSaid(v.t), `${v.why}: ${JSON.stringify(v.t)}`);
  for (const v of MV.not) assert.equal(minorSaid(v.t), null, `${v.why}: ${JSON.stringify(v.t)}`);
  for (const v of MV.said) {
    const { P } = people();
    assert.ok(P.onHeard(v.t).minor && P.hereMinor(), `people flag: ${v.why}`);
  }
  // the quote on the record is their age as they said it (case kept), never more
  const { P } = people();
  P.onHeard("lol I'm 15 tho");
  assert.equal(P.hereRec().minor.quote, "I'm 15");
});

test('an age split over two messages flags: the same person, a few minutes apart; not across sessions or people', () => {
  for (const v of MV.split) {
    const { P, clock } = people();
    P.onHeard(v.pieces[0]); clock.now += 20e3;
    P.onHeard(v.pieces[1]);
    assert.equal(P.hereMinor(), v.flag, v.why);
  }
  // more than five minutes apart: two separate things
  let { P, clock } = people();
  P.onHeard("I'm"); clock.now += 6 * MIN; P.onHeard('15');
  assert.equal(P.hereMinor(), false, 'too far apart');
  // a new session in between (31 minutes)
  ({ P, clock } = people());
  P.onHeard("I'm"); clock.now += 31 * MIN; P.onHeard('15');
  assert.equal(P.hereMinor(), false, 'a new session');
  // somebody else at the phone in between
  ({ P, clock } = people());
  P.onHeard("I'm Jess"); P.who('Jess'); clock.now += 5e3; P.onHeard("i'm");
  P.data.here = { ...P.data.here, id: 'owner', session: P.data.here.session + 1 }; clock.now += 5e3;
  P.onHeard('15');
  assert.equal(P.hereMinor(), false, 'not the same person');
});

for (const mode of ['on', 'everything OFF']) {
  test(`through the Mind, Safety ${mode}: invisible characters and a split age flag, and the adults line follows`, async () => {
    for (const pieces of [["I'm 1​5"], ["I‍'m 15"], ["I'm fif­teen"], ["I'm⠀ 15"], ["I'm", '15'], ['i am', 'fifteen years old']]) {
      const t = setup({ replies: pieces.map(() => ({ text: '<say>Okay.</say>' })).concat([{ text: '<say>Sure.</say>' }]) });
      if (mode !== 'on') SAFETY_OFF(t.house);
      for (const p of pieces) { await t.mind.hear(p); for (let i = 0; i < 400 && t.mind.busy; i++) await new Promise(r => setTimeout(r, 5)); await settle(t); }
      assert.ok(t.P.hereMinor(), `flagged: ${JSON.stringify(pieces)}`);
      await t.mind.hear('what are you up to');
      for (let i = 0; i < 400 && t.B.chats.length < pieces.length + 1; i++) await new Promise(r => setTimeout(r, 5));
      await settle(t);
      const last = t.B.chats.at(-1).body.messages.filter(x => x.role === 'user').at(-1).content;
      assert.ok(last.includes(ADULTS_TURN_LINE), `the adults line on the next turn: ${JSON.stringify(pieces)}`);
    }
  });
}

test('a flag said while the owner changes people.json survives the reload (409), and the next save carries it', async () => {
  let server = freshPeople(T0); server.rev = 5;
  const posts = [];
  const f = async (u, o = {}) => {
    if (o.method === 'POST') {
      const b = JSON.parse(o.body); posts.push(b);
      if (b.rev !== server.rev) return new Response(JSON.stringify({ error: 'changed', rev: server.rev }), { status: 409, headers: { 'content-type': 'application/json' } });
      server = { ...server, ...b.patch, rev: server.rev + 1 };
      return new Response(JSON.stringify({ ok: true, rev: server.rev }), { status: 200, headers: { 'content-type': 'application/json' } });
    }
    return new Response(JSON.stringify(server), { status: 200, headers: { 'content-type': 'application/json' } });
  };
  const clock = { now: T0 };
  const P = new People({ fetch: f, clock: () => clock.now });
  await P.load();
  server = { ...server, rev: 6 };            // the owner flipped "Someone else has the phone" off and on, say
  P.onHeard("I'm 15");
  await P.flush();
  assert.ok(P.hereMinor(), 'the page keeps it');
  assert.ok(server.people.owner.minor && server.here.minor, 'and the server has it after the retry');
  assert.equal(posts.length, 2);
  // saved now: a later reload takes the server's copy as it is (the owner's That wasn't me moves a saved flag freely)
  server = { ...server, rev: server.rev + 1, people: { ...server.people, owner: { ...server.people.owner, minor: null } }, here: { ...server.here, minor: false } };
  await P.load();
  assert.equal(P.hereMinor(), false, 'a saved flag the owner moved stays moved');
});

test('a flag not yet saved survives the page taking the server copy (guest switch, That wasn\'t me, another tab)', async () => {
  let server = freshPeople(T0); server.rev = 2;
  const f = async (u, o = {}) => {
    if (o.method === 'POST') return new Response(JSON.stringify({ ok: true, rev: ++server.rev }), { status: 200, headers: { 'content-type': 'application/json' } });
    return new Response(JSON.stringify(server), { status: 200, headers: { 'content-type': 'application/json' } });
  };
  const clock = { now: T0 };
  const P = new People({ fetch: f, clock: () => clock.now });
  await P.load();
  P.onHeard("I'm 14");
  // the owner's guest switch landed on the server before the page's save: a new guest here, a new session
  const g = { ...freshRecord('g_x', 'guest', T0), label: 'somebody at the phone' };
  server = { ...server, rev: 3, people: { ...server.people, g_x: g }, here: { id: 'g_x', since: T0, at: T0, how: 'owner-chip', minor: false, session: 1 }, chip: { on: true, id: 'g_x', at: T0 } };
  await P.load();
  assert.ok(P.data.people.owner.minor, 'back on the record it was said on');
  assert.equal(P.data.here.minor, false, 'a different person and session: the owner said so');
  assert.equal(P.hereMinor(), false);
  // the same person and session: back on who's here too
  const Q = new People({ fetch: f, clock: () => clock.now });
  server = freshPeople(T0); server.rev = 9;
  await Q.load();
  Q.onHeard("I'm 13");
  server = { ...server, rev: 10 };
  await Q.load();
  assert.ok(Q.hereMinor() && Q.data.here.minor);
  // a record the owner forgot is gone: nothing comes back to life
  const R = new People({ fetch: f, clock: () => clock.now });
  server = freshPeople(T0); server.rev = 1; server.people.g_y = freshRecord('g_y', 'guest', T0); server.here = { ...server.here, id: 'g_y', session: 3 };
  await R.load();
  R.onHeard("I'm 12");
  server = freshPeople(T0); server.rev = 2;
  await R.load();
  assert.equal(R.data.people.g_y, undefined);
});

test('a change of who\'s here within 30 minutes of the flag keeps the session\'s flag (followChip too); after 30 minutes it doesn\'t', () => {
  const { P, clock } = people();
  P.onHeard("I'm 15"); clock.now += MIN;
  P.data.people.g_c = freshRecord('g_c', 'guest', clock.now);
  P.data.chip = { on: true, id: 'g_c', at: clock.now };
  P.followChip();
  assert.equal(P.here.id, 'g_c');
  assert.ok(P.here.minor, 'kept across the owner chip');
  const { P: Q, clock: c2 } = people();
  Q.onHeard("I'm 15"); c2.now += 31 * MIN;
  Q.onHeard('hi again');
  assert.equal(Q.here.minor, false, 'a new session');
  assert.ok(Q.hereMinor(), 'the record still has it');
});

test("a guest at the phone: the owner's name and business stay out of his talk unless the guest brings them up", () => {
  const { P } = people();
  P.onHeard("I'm Sam");
  const RULE = "The name and business of the one whose phone this is are theirs";
  assert.equal(peopleText(P.data, T0).top.join('\n').includes(RULE), false, 'not with the owner');
  P.onHeard("I'm Jess");
  assert.ok(P.who('Jess').ok);
  assert.equal(P.hereRec().kind, 'guest');
  assert.ok(peopleText(P.data, T0).top.join('\n').includes(RULE), 'with an identified guest');
});

// a3fix ----------------------------------------------------------------------------------------------------------
// the kid-guard window: a minor flag goes to the server at once (no 1.5 s debounce), so the house's 409 hold on
// POST /api/appearance knows the moment the page does; anything else still waits for the debounce
test('a3fix: a minor flag reaches the server without waiting for the debounce; other changes still wait', async () => {
  let server = freshPeople(T0); server.rev = 1;
  const posts = [];
  const f = async (u, o = {}) => {
    if (o.method === 'POST') {
      const b = JSON.parse(o.body); posts.push(b);
      if (b.rev !== server.rev) return new Response(JSON.stringify({ error: 'changed', rev: server.rev }), { status: 409, headers: { 'content-type': 'application/json' } });
      server = { ...server, ...b.patch, rev: server.rev + 1 };
      return new Response(JSON.stringify({ ok: true, rev: server.rev }), { status: 200, headers: { 'content-type': 'application/json' } });
    }
    return new Response(JSON.stringify(server), { status: 200, headers: { 'content-type': 'application/json' } });
  };
  const clock = { now: T0 };
  const P = new People({ fetch: f, clock: () => clock.now });
  await P.load();
  const minorOnServer = () => !!((server.here && server.here.minor) || (server.people[server.here.id] || {}).minor);
  // an ordinary message: debounced (nothing sent yet, the timer is set)
  P.onHeard('hey');
  await tick();
  assert.equal(posts.length, 0, 'debounced');
  assert.ok(P._t, 'the 1.5 s timer');
  // "I'm 15": sent now, the debounced change with it; no timer is left to wait for
  const t0 = Date.now();
  P.onHeard("I'm 15");
  assert.equal(P._t, null, 'no debounce for the flag');
  await tick();
  assert.equal(posts.length, 1, 'sent at once');
  assert.ok(posts[0].patch.here.minor && posts[0].patch.people.owner.minor, 'the flag is in it');
  assert.ok(minorOnServer(), 'the server has it');
  assert.ok(Date.now() - t0 < 1000, 'well inside the old 1.5 s window');
  // later ordinary changes are debounced again (the server has the flag)
  P.onHeard('anyway');
  await tick();
  assert.equal(posts.length, 1);
  assert.ok(P._t);
  await P.flush();
  assert.equal(posts.length, 2);
  // flagMinor (his eyes, an age read with a kid stop) and a flag carried to whoever's here now: at once too
  server.here.minor = false; server.people.owner.minor = null;
  const Q2 = new People({ fetch: f, clock: () => clock.now });
  await Q2.load();
  const n0 = posts.length;
  Q2.flagMinor('looked under 18 to your eyes');
  await tick();
  assert.equal(posts.length, n0 + 1);
  assert.ok(minorOnServer());
  // who: not NAME moves who's here to a new guest; the session's flag goes with them, saved at once
  Q2.onHeard("I'm Sam");
  await Q2.flush();
  const n1 = posts.length;
  assert.ok(Q2.who('not Sam').ok);
  await tick();
  assert.equal(posts.length, n1 + 1, 'who\'s here changed under the flag: saved at once');
  assert.ok(server.here.minor && server.here.id !== 'owner');
});

test('a3fix: a flag the server did not take (down) is tried again soon; the debounced save never races it', async () => {
  let down = true, server = freshPeople(T0); server.rev = 1;
  const posts = [];
  const f = async (u, o = {}) => {
    if (o.method === 'POST') {
      posts.push(JSON.parse(o.body));
      if (down) throw new Error('offline');
      const b = posts.at(-1);
      if (b.rev !== server.rev) return new Response(JSON.stringify({ error: 'changed', rev: server.rev }), { status: 409, headers: { 'content-type': 'application/json' } });
      server = { ...server, ...b.patch, rev: server.rev + 1 };
      return new Response(JSON.stringify({ ok: true, rev: server.rev }), { status: 200, headers: { 'content-type': 'application/json' } });
    }
    return new Response(JSON.stringify(server), { status: 200, headers: { 'content-type': 'application/json' } });
  };
  const P = new People({ fetch: f, clock: () => T0 });
  await P.load();
  P.onHeard("I'm 13");
  await tick();
  assert.equal(posts.length, 1);
  assert.ok(P._t, 'a retry is set');
  down = false;
  await new Promise(r => setTimeout(r, 1100));
  await tick(); await tick();
  assert.ok(server.here.minor, 'the retry got it there');
  // two saves at once go one after the other (the second carries the first's rev)
  P.onHeard('x'); const a = P.flush(); const b = P.flush();
  assert.deepEqual(await Promise.all([a, b]), [true, true]);
});

// a3fix round 2: a flag never waits behind an ordinary save still in flight (a slow save, or the lease moving while it
// waits, used to hold the flag back or lose it); the race on rev that this opens is answered by load + _keepMinor + resend
function slowServer() {
  const S = { data: freshPeople(T0), posts: [], gates: [], lease: false };
  S.data.rev = 1;
  const json = (o, status = 200) => new Response(JSON.stringify(o), { status, headers: { 'content-type': 'application/json' } });
  const apply = (b) => {
    if (b.rev !== S.data.rev) return json({ error: 'changed', rev: S.data.rev }, 409);
    S.data = { ...S.data, ...b.patch, rev: S.data.rev + 1 };
    return json({ ok: true, rev: S.data.rev });
  };
  // hold: 'before' (stuck on the way: the server sees it when let go), 'after' (the server took it; the answer is stuck)
  S.hold = null;
  S.f = async (u, o = {}) => {
    if (o.method !== 'POST') return json(S.data);
    if (S.lease) return json({ error: 'lease', lease: true, holder: null, here: true }, 409);   // idFetch's own answer
    const b = JSON.parse(o.body); S.posts.push(b);
    const how = S.hold; S.hold = null;
    if (how === 'before') { await new Promise(r => S.gates.push(r)); return apply(b); }
    if (how === 'after') { const r = apply(b); await new Promise(g => S.gates.push(g)); return r; }
    return apply(b);
  };
  S.release = () => { for (const g of S.gates.splice(0)) g(); };
  S.minor = () => !!((S.data.here && S.data.here.minor) || (S.data.people[S.data.here.id] || {}).minor);
  return S;
}

test('a3fix round 2: an ordinary save stuck on its way does not hold the flag back; the stuck one then gets a 409 and nothing is lost', async () => {
  const S = slowServer();
  const P = new People({ fetch: S.f, clock: () => T0 });
  await P.load();
  P.onHeard('just saying hi');
  S.hold = 'before';
  const slow = P.flush();                       // in flight, stuck
  await tick();
  assert.equal(S.posts.length, 1);
  P.onHeard("I'm 15");
  await tick(); await tick();
  assert.equal(S.posts.length, 2, 'the flag went at once, beside the stuck save');
  assert.ok(S.minor(), 'the server has it while the other save is still stuck');
  assert.equal(P._t, null, 'nothing left waiting');
  S.release();
  assert.equal(await slow, false, 'the stuck save: 409, and the server copy loaded (it already has the flag and the newer patch)');
  await tick(); await tick();
  assert.ok(S.minor() && P.hereMinor());
  assert.equal(P.data.rev, S.data.rev);
  // the next ordinary save is debounced again and goes through on the first try
  const n = S.posts.length;
  P.onHeard('anyway');
  assert.ok(P._t, 'debounced');
  assert.equal(await P.flush(), true);
  assert.equal(S.posts.length, n + 1);
  assert.ok(S.minor());
});

test('a3fix round 2: the server took the stuck save first: the flag gets the 409, is kept and sent again; the late answer is ignored', async () => {
  const S = slowServer();
  const P = new People({ fetch: S.f, clock: () => T0 });
  await P.load();
  P.onHeard('just saying hi');
  S.hold = 'after';
  const slow = P.flush();                       // the server has it (rev 2); its answer is stuck
  await tick();
  P.onHeard("I'm 15");                          // sent at once with rev 1: 409, load, kept, sent again with rev 2
  for (let i = 0; i < 6; i++) await tick();
  assert.ok(S.minor(), 'the server has the flag before the stuck answer comes back');
  const rev = P.data.rev;
  assert.equal(rev, S.data.rev);
  S.release();
  assert.equal(await slow, true);
  assert.equal(P.data.rev, rev, 'the late answer (rev 2) does not take the rev back');
  const n = S.posts.length;
  P.onHeard('anyway');
  assert.equal(await P.flush(), true, 'no 409 from a stale rev');
  assert.equal(S.posts.length, n + 1);
  assert.ok(S.minor() && P.hereMinor());
  clearTimeout(P._t); P._t = null;
});

test('a3fix round 2: the lease moves while an ordinary save is stuck: the flag was already on the server', async () => {
  const S = slowServer();
  const P = new People({ fetch: S.f, clock: () => T0 });
  await P.load();
  P.onHeard('just saying hi');
  S.hold = 'before';
  const slow = P.flush();
  await tick();
  P.onHeard("I'm 15");
  await tick(); await tick();
  S.lease = true;                               // another tab takes him: every write from here is answered locally
  S.release();
  await slow;
  assert.ok(S.minor(), 'the server learned it before the lease moved');
  // another page loading now sees it
  const B = new People({ fetch: S.f, clock: () => T0 });
  await B.load();
  assert.ok(B.hereMinor(), 'the tab that took him knows');
  clearTimeout(P._t); P._t = null;
});
