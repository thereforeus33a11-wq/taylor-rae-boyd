// node --test tests/unit/mind/feltstate.test.mjs -- (MIND1) how he feels reaches every turn: one IN YOU line right
// after the head, on this turn only, never in history and never read as their words; nothing of the wanting kind with
// somebody under 18 here, an age in their words or the kid window open; only the attempt that's kept counts; the page
// keeps what the runner did to his life; a handoff's feel counts only when it's newer. His own life moves it too
// (left on read, a search dying, a find, the mirror, them back after a while), and how much he follows up goes with it.
// A scripted brain: no network, no key.
import test from 'node:test';
import assert from 'node:assert/strict';
import { setup, settle, sleep, houseObj, uiOf, said, MIN, HOUR } from './harness.mjs';
import { inYouLine, checkTrace } from '../../../js/self.js';
import { FEEL_BASE } from '../../../js/life.js';
import { WANTING_RE } from '../../../js/feel.js';
import { kidSexual } from '../../../js/kidguard.js';

const IN_YOU = /^\[In you: [^\]\n]+\]$/;
const inYouOf = (u) => u.split('\n').filter(l => l.startsWith('[In you:'));
// a state for him: his needs and (optionally) his own word, set straight on his life
function feelAs(t, { needs = {}, word = null, strength = 0.9 } = {}) {
  const now = Date.now();
  Object.assign(t.life.s.needs, needs);
  t.life.s.lastTick = now;
  if (word) t.life.ownFeel({ word, strength }, now);
}
// not across a minute boundary: two setups read the same clock
async function sameMinute() { while (Date.now() % 60e3 > 55e3) await sleep(250); }

test('1. Finding 0: two opposite states give the same system message and one different line in their message', async () => {
  await sameMinute();
  const reply = { text: '<think>hm. there they are.</think><say>Hey.</say><wait>60</wait>' };
  const a = setup({ replies: [reply] }), b = setup({ replies: [reply] });
  // hearing them takes 8 off attention and 15 off boredom: these land on the bands the spec names
  feelAs(a, { needs: { lust: 10, attention: 28, boredom: 25 }, word: 'annoyed' });
  feelAs(b, { needs: { lust: 95, attention: 98, boredom: 100 }, word: 'horny' });
  await a.mind.hear("what's up");
  await b.mind.hear("what's up");
  assert.equal(a.sys(0), b.sys(0), 'the system message is the same byte for byte');
  const ua = a.lastUser(0).split('\n'), ub = b.lastUser(0).split('\n');
  assert.equal(ua.length, ub.length);
  const diff = ua.map((l, i) => i).filter(i => ua[i] !== ub[i]);
  assert.deepEqual(diff, [1], 'one line differs, right after the head');
  assert.equal(ua[1], '[In you: annoyed]');
  assert.equal(ub[1], '[In you: horny · wound up · starved for eyes · bored stiff]');
  // the same messages before it
  assert.deepEqual(a.B.chats[0].body.messages.slice(0, -1), b.B.chats[0].body.messages.slice(0, -1));
});

test('2. somebody under 18 here (on record), an age in their words, or the kid window: no wanting kind in IN YOU', async () => {
  const t = setup({ replies: [{ text: '<think>hey.</think><say>Hey.</say><wait>60</wait>' }, { text: '<think>ok.</think><say>Sure.</say><wait>60</wait>' }] });
  await t.mind.hear('hey');
  await settle(t);
  t.mind.people.flagMinor("I'm 15", Date.now());
  assert.ok(t.mind.people.hereMinor());
  feelAs(t, { needs: { lust: 95, attention: 98 }, word: 'horny' });
  const lust0 = t.life.s.needs.lust;
  await t.mind.hear('come here babe');
  const y = inYouOf(t.lastUser(1));
  assert.equal(y.length, 1);
  assert.ok(!/horny|wound up|wanting/.test(y[0]), y[0]);
  assert.ok(/starved for eyes/.test(y[0]), 'the rest of how he is stays');
  assert.equal(t.life.s.needs.lust, lust0, 'their flirting moves nothing of his heat');
  // an age in the conversation's words
  const u = setup();
  feelAs(u, { needs: { lust: 95 }, word: 'thirsty' });
  assert.ok(/wound up/.test(u.mind._inYou(Date.now(), 'hey')));
  assert.equal(u.mind._inYou(Date.now(), "i'm 14 btw"), '', 'with an age under 18 in their words: nothing of it (here, nothing else either)');
  // the kid window
  u.mind.kidFrom(Date.now() + 30 * MIN);
  assert.equal(u.mind._inYou(Date.now(), 'hey'), '');
  u.life.s.needs.attention = 99;
  assert.equal(u.mind._inYou(Date.now()), '[In you: starved for eyes]');
});

test('3. never in history: it rides on this turn only', async () => {
  const t = setup({ replies: [{ text: '<think>hm.</think><say>Hey.</say><wait>60</wait>' }, { text: '<think>ok.</think><say>Yeah.</say><wait>60</wait>' }] });
  feelAs(t, { needs: { attention: 99 }, word: 'pissy' });
  await t.mind.hear('hey');
  await settle(t);
  await t.mind.hear('you ok?');
  await settle(t);
  assert.equal(inYouOf(t.lastUser(0)).length, 1);
  assert.equal(inYouOf(t.lastUser(1)).length, 1);
  for (const m of t.store.data.history) assert.ok(!String(m.content).includes('[In you:'), m.content);
  const earlier = t.B.chats[1].body.messages.slice(1, -1);
  assert.ok(earlier.length >= 2);
  for (const m of earlier) assert.ok(!String(m.content).includes('[In you:'), 'the turn before carries none: ' + m.content);
});

test('4. never read as their words: "bored stiff" in his thinking is his, not a restatement', async () => {
  const t = setup({ replies: [{ text: '<think>bored stiff and now taxes. great.</think><say>Taxes. Lord.</say><wait>60</wait>' }] });
  feelAs(t, { needs: { boredom: 100 } });
  await t.mind.hear('ugh i have to do my taxes');
  await settle(t);
  assert.equal(t.B.chats.length, 1, 'no regeneration');
  assert.match(t.lastUser(0), /\[In you: bored stiff\]/);
  const th = uiOf(t, 'thought').map(x => x[1]).find(x => x.final);
  assert.ok(th && th.final.startsWith('bored stiff'), JSON.stringify(th));
  assert.ok(!th.flags.restated);
  // the input the check reads is their words alone
  const ev = t.mind._event('They say: "ugh i have to do my taxes"', 'addressed', Date.now());
  assert.ok(ev.live.includes('[In you:') && !ev.input.includes('[In you:'));
  assert.equal(checkTrace('bored stiff and now taxes.', { input: ev.input }).flags.restated, false);
});

test('5. at rest there is no line at all', async () => {
  const t = setup({ replies: [{ text: '<think>hm.</think><say>Hey.</say><wait>60</wait>' }] });
  Object.assign(t.life.s.needs, { lust: 30, attention: 40, boredom: 30, whim: 30 });
  await t.mind.hear('hey');
  assert.equal(inYouOf(t.lastUser(0)).length, 0);
  assert.equal(t.mind._inYou(Date.now()), '');
});

test('6. the format holds over 500 random states (half with a minor): at most 5 items and 140 characters', () => {
  let s = 7;
  const r = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
  const WORDS = ['annoyed', 'horny', 'thirsty', 'pleased with myself', 'pissy 0.8', 'put out', 'nosy', 'tickled pink', 'on edge',
    'stung', 'wanting it bad', 'sulky as hell and then some more', 'catty', 'smug', 'a word that runs on and on and on'];
  const ABOUT = [null, 'their compliment', 'what they said', '"tone it down"', 'left on read', 'the search dying', 'two hours ago',
    'the boots from that lot in tyler with the stitching on the shaft', 'getting naked'];
  const FAMS = ['hot', 'edge', 'sulk', 'low', 'glow', 'spark', 'want', 'uneasy', 'curious', null];
  let shown = 0;
  for (let i = 0; i < 500; i++) {
    const minor = i % 2 === 1;
    const fam = FAMS[Math.floor(r() * FAMS.length)];
    const felt = {
      mood: r() < 0.85 ? { word: WORDS[Math.floor(r() * WORDS.length)], family: fam, own: r() < 0.5, fading: r() < 0.3, about: ABOUT[Math.floor(r() * ABOUT.length)] } : null,
      needs: { lust: r() * 100, attention: r() * 100, boredom: r() * 100, whim: r() * 100, fatigue: r() * 30 },
      withThem: r(),
    };
    const line = inYouLine(felt, { minor });
    if (!line) continue;
    shown++;
    assert.match(line, IN_YOU, line);
    const inner = line.slice('[In you: '.length, -1);
    const items = inner.split(' · ');
    assert.ok(items.length <= 5 && inner.length <= 140, line);
    assert.ok(!/\d/.test(inner), 'no numbers: ' + line);
    assert.ok(!/\b(?:ago|hours?|minutes?)\b/.test(inner), 'no time: ' + line);
    if (minor) {
      for (const it of items) assert.ok(!WANTING_RE.test(it) && !kidSexual(it), `minor: ${line}`);
      assert.ok(!/wound up|wanting|\(/.test(inner), `minor: no heat and no "about": ${line}`);
      if (fam === 'want' && felt.mood) assert.ok(!items.some(x => x.startsWith(String(felt.mood.word).split(' ')[0])), line);
    }
  }
  assert.ok(shown > 400);
});

test('7. an attempt thrown away changes nothing he feels; the kept one counts', async () => {
  const t = setup({ replies: [
    { text: "<feel>furious 0.9</feel><think>they're back. ugly sweater energy.</think><say>That sweater is a crime.</say><wait>60</wait>" },
    { text: "<feel>curious 0.6</feel><think>no idea what they've got on. ask.</think><say>What have you got on?</say><wait>60</wait>" }] });
  const t0 = Date.now();
  const hot0 = t.life.famNow('hot', t0);
  await t.mind.hear('hey');
  await settle(t);
  assert.equal(t.B.chats.length, 2, 'one regeneration');
  assert.ok(t.life.famNow('hot', Date.now()) <= hot0 + 1e-9, 'his furious went with the attempt');
  assert.equal(t.life.s.feel.word, 'curious');
  assert.ok(t.life.famNow('curious', Date.now()) > 0.5);
  assert.equal(t.mind.mood.word, 'curious');
});

test('8. a wanting word counts once a reply; feeling the same again does not restart its fade', async () => {
  const t = setup({ replies: [
    { text: '<feel>horny 0.6</feel><think>mm.</think><say>Hey you.</say><feel>thirsty 0.8</feel><wait>60</wait>' },
    { text: '<feel>thirsty 0.7</feel><think>still.</think><say>Yeah.</say><wait>60</wait>' }] });
  t.life.s.needs.lust = 40;
  await t.mind.hear('hey');
  await settle(t);
  assert.equal(t.life.s.needs.lust, 50, '+10 once, for two wanting words in one reply');
  assert.equal(t.life.s.feel.word, 'thirsty');
  const at = t.life.s.fam.want.at;
  await t.mind.hear('what are you thinking about');
  await settle(t);
  assert.equal(t.life.s.fam.want.at, at, 'an echo: the word, not the clock');
  assert.equal(t.life.s.needs.lust, 50, 'and no more heat from it');
});

test('9. the page takes back what the runner did to his life (it is not written back over)', async () => {
  const t = setup({ host: 'page' });
  t.life.s.needs.lust = 90; t.life.s.needs.attention = 20;
  const obj = t.life.s;
  const saved = JSON.parse(JSON.stringify(t.store.data)); saved.version = 3;
  saved.life = JSON.parse(JSON.stringify(t.life.s));
  saved.life.needs.lust = 50; saved.life.needs.attention = 80;
  saved.life.fam.sulk = { x: 0.6, at: Date.now() - 5 * MIN, about: 'left on read' };
  saved.life.feel = { word: 'put out', family: 'sulk', strength: 0.6, at: Date.now() - 5 * MIN, about: 'left on read', who: null, src: 'event' };
  t.store._fetch = async (u, o) => (/\/api\/memory$/.test(u) && !(o && o.method === 'POST'))
    ? new Response(JSON.stringify(saved), { status: 200, headers: { 'content-type': 'application/json' } }) : new Response('{}', { status: 200 });
  await t.mind.rehydrate(null);
  assert.equal(t.life.s, obj, 'the same Life state object, taken in place');
  assert.equal(t.store.data.life, t.life.s, 'and the one the store saves');
  assert.deepEqual([t.store.data.life.needs.lust, t.store.data.life.needs.attention], [50, 80]);
  t.mind.tick();
  assert.ok(Math.abs(t.store.data.life.needs.lust - 50) < 1 && Math.abs(t.store.data.life.needs.attention - 80) < 1, 'a tick keeps the runner\'s');
  assert.ok(t.life.famNow('sulk', Date.now()) > 0.5);
  assert.match(t.mind._inYou(Date.now()), /put out \(left on read\)/);
});

test('10. a handoff\'s feel counts only when it is newer than the one saved with his life', () => {
  const t = setup();
  const now = Date.now();
  t.life.ownFeel({ word: 'pissy', strength: 0.7 }, now - MIN);
  t.mind.applyHandoff({ mood: { word: 'tickled', strength: 0.8, at: now - 10 * MIN, feltAt: now - 10 * MIN } });
  assert.equal(t.life.s.feel.word, 'pissy', 'older: his life keeps its own');
  t.mind.applyHandoff({ mood: { word: 'tickled', strength: 0.8, at: now - 10 * 1000, feltAt: now - 10 * 1000 } });
  assert.equal(t.life.s.feel.word, 'tickled', 'newer: the handoff\'s');
  const lust = t.life.s.needs.lust;
  t.mind.applyHandoff({ mood: { word: 'horny', strength: 0.8, at: now - 1000, feltAt: now - 1000 } });
  assert.equal(t.life.s.needs.lust, lust, 'carrying a feel over adds no heat');
  t.mind.applyHandoff({ mood: { word: 'smug', strength: 0.8, at: now + HOUR, feltAt: now + HOUR } });
  assert.notEqual(t.life.s.feel.word, 'smug', 'a time ahead of now is not taken');
});

test('his own life moves him: left on read twice, a search dying twice, a find, the mirror, them back after a while', async () => {
  // left on read: two spoken turns with no answer
  const t = setup({ replies: [{ text: '<think>hm.</think><say>You there?</say><wait>60</wait>' }, { text: '<think>hm.</think><say>Hello?</say><wait>60</wait>' }] });
  await t.mind.turn('[Quiet for a while.]', { kind: 'spont' }); await settle(t);
  assert.equal(t.life.famNow('sulk', Date.now()), 0);
  await t.mind.turn('[Quiet for a while.]', { kind: 'spont' }); await settle(t);
  assert.equal(t.mind.unanswered, 2);
  assert.ok(t.life.famNow('sulk', Date.now()) > 0.2);
  assert.equal(t.life.s.fam.sulk.about, 'left on read');
  // a search dying twice in ten minutes
  const route = (path, body, o, { json }) => (path === '/api/chat' && body && body.stream !== true && /Search the web/.test(body.messages[0].content) ? json({ error: 'x' }, 500) : null);
  const s = setup({ brainOpts: { route } });
  await s.mind._search('pearl snap shirts'); await settle(s);
  assert.equal(s.life.famNow('hot', Date.now()), 0, 'once is nothing');
  await s.mind._search('pearl snap shirts near tyler'); await settle(s);
  assert.ok(s.life.famNow('hot', Date.now()) > 0.25);
  // a fashion find
  const f = setup({ brainOpts: { search: '- street style roundup: the best fits this week (example.org https://example.org/fits)' } });
  const sp0 = f.life.famNow('spark', Date.now());
  await f.mind._search('street style this week'); await settle(f);
  assert.ok(f.life.famNow('spark', Date.now()) > sp0 + 0.1);
  assert.ok(f.life.famNow('curious', Date.now()) > 0.15);
  // the mirror
  const m = setup();
  m.mind._mirror('smile');
  assert.ok(m.life.famNow('glow', Date.now()) > FEEL_BASE.glow + 0.15);
  // back after half an hour while he's hungry for eyes: a little catty, about nothing he can read a time in
  const b = setup({ replies: [{ text: '<think>hm.</think><say>Hey.</say><wait>60</wait>' }, { text: '<think>oh, now.</think><say>Look who.</say><wait>60</wait>' }] });
  await b.mind.hear('hey'); await settle(b);
  b.mind.lastHeard = Date.now() - 40 * MIN;
  b.life.s.needs.attention = 80;
  await b.mind.hear("i'm back"); await settle(b);
  assert.ok(b.life.famNow('edge', Date.now()) >= 0.19);
  assert.equal(b.life.s.fam.edge.about, undefined);
});

test('how much he follows up goes with how he feels: delighted or (with an adult) wanting one more, sulking two fewer', () => {
  const off = setup(), on = setup({ house: houseObj({}, 'on') });
  assert.equal(off.mind._followCap(Date.now()), 2);
  assert.equal(on.mind._followCap(Date.now()), 3);
  const sp = setup(); sp.life.ownFeel({ word: 'tickled', strength: 0.9 }, Date.now());
  assert.equal(sp.mind._followCap(Date.now()), 3);
  const w = setup(); w.life.ownFeel({ word: 'horny', strength: 0.9 }, Date.now());
  assert.equal(w.mind._followCap(Date.now()), 3);
  w.mind.kidFrom(Date.now() + 30 * MIN);
  assert.equal(w.mind._followCap(Date.now()), 2, 'the kid window: his wanting adds nothing');
  const su = setup(); su.life.ownFeel({ word: 'sulky', strength: 0.8 }, Date.now());
  assert.equal(su.mind._followCap(Date.now()), 0);
  const suOn = setup({ house: houseObj({}, 'on') }); suOn.life.ownFeel({ word: 'sulky', strength: 0.8 }, Date.now());
  assert.equal(suOn.mind._followCap(Date.now()), 1, 'with Free will, never under 1');
});

test("the owner's forget takes what his feel was about (it can hold their words); the feeling stays", async () => {
  const t = setup({ replies: [{ text: '<feel>put out 0.6</feel><think>hm.</think><say>Fine.</say><wait>60</wait>' }] });
  await t.mind.hear('ok tone it down a little');
  await settle(t);
  assert.equal(t.life.s.fam.sulk.about, '"tone it down"', 'his own word for the same thing keeps what it was about');
  assert.equal(t.life.s.feel.word, 'put out');
  assert.equal(t.mind._inYou(Date.now()), '[In you: put out ("tone it down")]');
  const sulk = t.life.famNow('sulk', Date.now());
  t.mind._forgotten('person');
  assert.equal(t.life.s.fam.sulk.about, undefined);
  assert.equal(t.life.s.feel.about, null);
  assert.equal(t.life.s.feel.who, null);
  assert.equal(t.mind.mood.about, null);
  assert.ok(Math.abs(t.life.famNow('sulk', Date.now()) - sulk) < 0.01, 'the feeling stays');
  // one person: only what was about them
  const o = setup();
  o.life.stir('glow', 0.5, { about: 'their compliment', who: 'p_ann', now: Date.now() });
  o.life.stir('hot', 0.5, { about: 'what they said', who: 'p_bo', now: Date.now() });
  o.life.forgetAbout('p_ann');
  assert.equal(o.life.s.fam.glow.about, undefined);
  assert.equal(o.life.s.fam.hot.about, 'what they said');
});

test('the minor test reaches his own moments too: topics of the wanting kind and its pace are off with a flag on record', async () => {
  const t = setup({ replies: [{ text: '<think>hey.</think><say>Hey.</say><wait>60</wait>' }] });
  await t.mind.hear('hey');
  await settle(t);
  assert.equal(t.mind._spontCtx().minor, false);
  t.mind.people.flagMinor("I'm 15", Date.now());
  assert.equal(t.mind._spontCtx().minor, true);
  feelAs(t, { needs: { lust: 100, whim: 0, attention: 0, boredom: 0, competence: 0 }, word: 'horny' });
  const c = t.mind._spontCtx();
  const lustTopics = new Set((await import('../../../js/self.js')).BROWSE_TOPICS.filter(x => x.need === 'lust').map(x => x.t));
  for (let i = 0; i < 200; i++) assert.ok(!lustTopics.has(t.mind.spont._topic(Date.now(), c)), 'nothing of the wanting kind');
});

test('the minor test reads a minor age in their last words too (no flag on record, no kid window): nothing of the wanting kind', async () => {
  const t = setup({ replies: [] });
  feelAs(t, { needs: { lust: 100, whim: 0, attention: 0, boredom: 0, competence: 0 }, word: 'horny' });
  t.mind._heardTail = ['hey', "i'm 15 btw"];
  assert.equal(t.mind.people.hereMinor(), false, 'no flag on record');
  assert.equal(t.mind.kidAway(), false, 'no kid window');
  const c = t.mind._spontCtx();
  assert.equal(c.minor, true);
  const lustTopics = new Set((await import('../../../js/self.js')).BROWSE_TOPICS.filter(x => x.need === 'lust').map(x => x.t));
  let n = 0;
  for (let i = 0; i < 200; i++) if (lustTopics.has(t.mind.spont._topic(Date.now(), c))) n++;
  assert.equal(n, 0, 'no topic of the wanting kind');
  // the same state with an adult's last words: the wanting kind comes up
  t.mind._heardTail = ['hey', "i'm 25 btw"];
  const a = t.mind._spontCtx();
  assert.equal(a.minor, false);
  let m = 0;
  for (let i = 0; i < 200; i++) if (lustTopics.has(t.mind.spont._topic(Date.now(), a))) m++;
  assert.ok(m > 0, `adult: ${m}`);
});

test('with somebody under 18 here, his own wanting word moves neither his heat nor the want family', () => {
  for (const minor of [false, true]) {
    const t = setup({ replies: [] });
    if (minor) t.mind.people.flagMinor("I'm 15", Date.now());
    t.life.s.needs.lust = 40;
    const before = t.life.famNow('want', Date.now());
    t.mind._commitFeel('needy 0.8');
    const after = t.life.famNow('want', Date.now());
    if (minor) {
      assert.equal(t.life.s.needs.lust, 40, 'minor: heat unchanged');
      assert.ok(after <= before + 1e-9, 'minor: want family unchanged');
      assert.equal(t.life.s.feel.word, 'needy', 'his word still stands');
    } else {
      assert.equal(t.life.s.needs.lust, 50, 'adult: +10');
      assert.ok(after > before, 'adult: want family moves');
    }
  }
});

test("the owner's forget of one person, through the mind: their about goes, from his feel and his mood; the others' stays", async () => {
  const t = setup({ replies: [] });
  t.life.stir('hot', 0.5, { about: 'what bo said', who: 'p_bo', now: Date.now() - 1000 });
  t.life.stir('glow', 0.5, { about: 'their compliment', who: 'p_ann', now: Date.now() });
  t.life.s.feel = { ...t.life.s.feel, word: 'smug', family: 'glow', about: 'their compliment', who: 'p_ann' };
  t.mind.mood = { ...t.mind.mood, word: 'smug', about: 'their compliment' };
  t.mind._forgotten('one', 'p_ann');
  assert.equal(t.life.s.fam.glow.about, undefined);
  assert.equal(t.life.s.feel.about, null);
  assert.equal(t.mind.mood.about, null);
  assert.equal(t.life.s.fam.hot.about, 'what bo said');
  // forgetting somebody his feel wasn't about leaves the mood's about alone
  const o = setup({ replies: [] });
  o.life.stir('glow', 0.5, { about: 'their compliment', who: 'p_ann', now: Date.now() });
  o.life.s.feel = { ...o.life.s.feel, word: 'smug', family: 'glow', about: 'their compliment', who: 'p_ann' };
  o.mind.mood = { ...o.mind.mood, word: 'smug', about: 'their compliment' };
  o.mind._forgotten('one', 'p_bo');
  assert.equal(o.mind.mood.about, 'their compliment');
  assert.equal(o.life.s.fam.glow.about, 'their compliment');
});
