// node --test tests/unit/mind/appetite.test.mjs -- alive3 Part V, V11: his likes, wants and moods drive what he does.
// His wanting (lust) and his vanity hunger (attention) move with the clock and with what they say; a no after his flirt
// ends it for 6 hours (review M18: only a real no); how he feels moves his own moments by how strongly he feels it, and
// fades on its own clock (M19, MIND1); every
// lust topic names adults (M20); flirt is 0 for a minor, in a kid window and when he's cold on them; the closed text
// itch only fires closed, within the day cap, outside quiet hours, and not after 2 unanswered. No network, no key.
import test from 'node:test';
import assert from 'node:assert/strict';
import { BUDGET } from '../../../js/config.js';
import { Life, COMPLIMENT_RE } from '../../../js/life.js';
import { Spontaneity, Budget, BROWSE_TOPICS, CATTY_TOPICS, MOOD_FRESH_MS, PREEN_GAP_MS, TEXT_BRACKET } from '../../../js/self.js';
import { setup, settle, seeded, manifestObj, houseObj, HOUR, MIN } from './harness.mjs';

// his clock is Texas time (America/Chicago): 18:00 UTC is noon there, 04:00 UTC the next day is 10 PM
const NOON = Date.UTC(2026, 11, 9, 18, 0), TEN_PM = Date.UTC(2026, 11, 10, 4, 0);

function mkLife(needs = {}, now = NOON, extra = {}) {
  const life = new Life(null, { house: () => houseObj() });
  Object.assign(life.s.needs, needs);
  Object.assign(life.s, { lastTick: now, lastAddressed: now, lastEngaged: now }, extra);
  return life;
}
function mkSpont(life, { people = null, budget = new Budget(BUDGET), manifest = manifestObj(), rand = seeded(7) } = {}) {
  return new Spontaneity({ life, budget, rand, manifest: () => manifest, house: () => houseObj(), people });
}
const peopleWith = (rec) => ({ hereRec: () => rec });
// someone at the phone, talking now, the app open
const here = (now, over = {}) => ({ facePresent: true, lastHeard: now, unanswered: 0, ...over });

// lust --------------------------------------------------------------------------------------------------------
test('lust drifts to a set point by his hour (MIND1): night above day, lower asleep; their flirt warms it, an exchange settles it, a no cools it', () => {
  const step = (life, from, hours) => { for (let i = 1; i <= hours * 6; i++) life.tick(from + i * 10 * MIN); return life.s.needs.lust; };
  const day = mkLife({ lust: 10 }, NOON), night = mkLife({ lust: 10 }, TEN_PM);
  const d = step(day, NOON, 3), n = step(night, TEN_PM, 3);
  assert.ok(Math.abs(d - 27.5) < 0.5, `by day toward 45 (35, +10 with no exchange in 48 h), half way in 3 h (${d})`);
  assert.ok(Math.abs(n - 37.5) < 0.5, `from 9 PM toward 65 (${n})`);
  assert.ok(n > d, 'night runs hotter');
  const hot = mkLife({ lust: 95 }, NOON);
  assert.ok(step(hot, NOON, 6) < 60, 'it falls back by day: no more climbing to 100 and sitting there');
  const recent = mkLife({ lust: 10 }, TEN_PM, { mutualAt: TEN_PM - HOUR });
  assert.ok(step(recent, TEN_PM, 24) <= 65, 'a recent exchange keeps him under 65');
  const asleep = mkLife({ lust: 60 }, TEN_PM, { asleep: true, sleptAt: TEN_PM });
  assert.equal(asleep.lustSetPoint(TEN_PM), 30, 'asleep: 20, +10');

  const life = mkLife({ lust: 80 }, NOON);
  life.hear('fuck, I want you naked', { now: NOON });
  assert.equal(life.s.needs.lust, 100, 'their flirt (+8) and sex talk (+15) warm him');
  life.heSaid('Take these off for me. Slowly.', NOON + MIN);
  assert.equal(life.s.needs.lust, 60, 'theirs, then his: an exchange, down 40');
  life.hear('god, more', { now: NOON + 2 * MIN });
  life.heSaid('Bend you over that couch, then.', NOON + 3 * MIN);
  life.hear('on my knees already', { now: NOON + 4 * MIN });
  assert.equal(life.s.needs.lust, 75, 'once per exchange, not per line; their sex talk still warms him (15)');
  const back = mkLife({ lust: 80 }, NOON);
  back.heSaid('Take these off for me. Slowly.', NOON);
  back.hear('fuck yes, on my knees', { now: NOON + MIN });
  assert.equal(back.s.needs.lust, 55, 'his, then theirs: it warms him (15) and the exchange settles it (40)');
  const alone = mkLife({ lust: 80 }, NOON);
  alone.hear('fuck, this traffic', { now: NOON });
  assert.equal(alone.s.needs.lust, 80, 'a swear at the traffic is no sex talk and no exchange');
  const no = mkLife({ lust: 80 }, NOON);
  no.heSaid('Come here and kiss me, then.', NOON);
  const before = no.felt(NOON + MIN);
  no.hear('no.', { now: NOON + MIN });
  assert.equal(no.s.needs.lust, 65, 'a no cools him 15');
  const after = no.felt(NOON + MIN);
  assert.equal(after.sulk, before.sulk, 'no sulk (his file: you don\'t sulk at them for it)');
  assert.equal(after.hot, before.hot, 'and no temper');
});

test('a compliment drops attention; being left hanging raises it', () => {
  const life = mkLife({ attention: 70 });
  for (const s of ['you look good today', 'gorgeous', 'love the fringe', "you're so cute"]) assert.ok(COMPLIMENT_RE.test(s), s);
  const out = life.hear('you look hot in that', { now: NOON });
  assert.ok(out.compliment);
  assert.equal(life.s.needs.attention, 45);
  life.hear('what time is it', { now: NOON + MIN });
  assert.equal(life.s.needs.attention, 45, 'a plain question moves nothing');
  life.ignored(NOON + 2 * MIN);
  assert.equal(life.s.needs.attention, 55);
});

// a no after his flirt ------------------------------------------------------------------------------------------
test('a "no" after his flirt gives a flirt weight of 0 for 6 h', () => {
  const life = mkLife({ lust: 90 }, NOON);
  const sp = mkSpont(life);
  assert.ok(sp.weigh(NOON, here(NOON)).w.flirt > 0, 'wanting, them here: flirt weighs');
  life.heSaid('Come here and kiss me, then.', NOON);
  const out = life.hear('no.', { now: NOON + MIN });
  assert.ok(out.no);
  assert.equal(life.s.flirtNoUntil, NOON + MIN + 6 * HOUR);
  for (const dt of [2 * MIN, HOUR, 5 * HOUR + 59 * MIN]) assert.equal(sp.weigh(NOON + dt, here(NOON + dt)).w.flirt, 0, `+${dt / MIN} min`);
  const later = NOON + MIN + 6 * HOUR + MIN;
  assert.ok(sp.weigh(later, here(later)).w.flirt > 0, 'after 6 h it can come back');
});

test('M18: only a real no sets it; a flirt from them afterwards clears it', () => {
  const fresh = () => { const l = mkLife({ lust: 90 }, NOON); l.heSaid('Kiss me already.', NOON); return l; };
  for (const s of ["don't stop", 'no way, keep going', 'stop teasing and come here']) {
    const l = fresh(); const out = l.hear(s, { now: NOON + MIN });
    assert.ok(!out.no, s); assert.equal(l.s.flirtNoUntil, 0, s);
  }
  for (const s of ['no.', 'nah', 'not tonight']) {
    const l = fresh(); const out = l.hear(s, { now: NOON + MIN });
    assert.ok(out.no, s); assert.equal(l.s.flirtNoUntil, NOON + MIN + 6 * HOUR, s);
  }
  const l = fresh();
  l.hear('nah', { now: NOON + MIN });
  assert.ok(l.s.flirtNoUntil > NOON);
  l.hear('ok fine, come here babe', { now: NOON + 20 * MIN });
  assert.equal(l.s.flirtNoUntil, 0, 'they changed their mind, and that is theirs');
  assert.ok(mkSpont(l).weigh(NOON + 21 * MIN, here(NOON + 21 * MIN)).w.flirt > 0);
  const cold = mkLife({ lust: 90 }, NOON);
  cold.hear('no.', { now: NOON + MIN });
  assert.equal(cold.s.flirtNoUntil, 0, 'a no with no flirt of his before it is just a no to something else');
});

// how he feels (M19, MIND1) -------------------------------------------------------------------------------------------
async function moodMind(feel) {
  const t = setup({ replies: [{ text: `<feel>${feel}</feel><think>hm.</think><say>Fine.</say><wait>60</wait>` }] });
  await t.mind.hear('hey');
  await settle(t);
  return t;
}
// affect undefined: the mind's own (its life's felt state); {}: at rest
function weighWith(t, affect, now = Date.now()) {
  Object.assign(t.life.s.needs, { attention: 80, lust: 80, whim: 50, boredom: 30 });
  t.mind.spont.lastPreenAt = 0;
  const c = { ...t.mind._spontCtx(), ...here(now), lastFindAt: now, lastFindText: 'the red carpet looks from last night', mood: null,
    ...(affect !== undefined ? { affect } : {}) };
  return { ...t.mind.spont.weigh(now, c).w };
}

test('M19: <feel>sore 0.6</feel> cuts reach, fish and flirt and raises catty and browsing', async () => {
  const t = await moodMind('sore 0.6');
  assert.equal(t.mind.mood.word, 'sore');
  assert.ok(t.mind.mood.valence <= -0.3, `sore reads sore (${t.mind.mood.valence})`);
  assert.ok(t.life.felt(Date.now()).sulk > 0.5, 'it sits in him as a sulk');
  const now = Date.now();
  const sore = weighWith(t, undefined, now), plain = weighWith(t, {}, now);
  for (const k of ['reach', 'fish', 'flirt']) {
    assert.ok(plain[k] > 0, `${k} weighs without the mood`);
    assert.ok(sore[k] < plain[k] * 0.7, `${k} cut (${sore[k]} vs ${plain[k]})`);
  }
  assert.ok(sore.catty > plain.catty, 'catty up');
  assert.ok(sore.browse > plain.browse, 'he goes off on his own');
});

test('M19: <feel>pleased with myself</feel> raises preen, fish and reach', async () => {
  const t = await moodMind('pleased with myself 0.8');
  assert.ok(t.mind.mood.valence >= 0.4, `pleased reads pleased (${t.mind.mood.valence})`);
  const now = Date.now();
  const pleased = weighWith(t, undefined, now), plain = weighWith(t, {}, now);
  assert.ok(plain.preen > 0);
  for (const k of ['preen', 'fish', 'reach']) assert.ok(pleased[k] > plain[k], k);
});

test('M19, MIND1: a wanting <feel> adds 10 to lust, once a reply; a feel with no wanting word adds nothing', async () => {
  const t = setup({ replies: [
    { text: '<feel>horny</feel><think>them. now.</think><say>Come here.</say><feel>so horny 0.9</feel><wait>60</wait>' },
    { text: '<feel>neutral</feel><think>eh.</think><say>Sure.</say><wait>60</wait>' },
    { text: '<feel>hungry</feel><think>food.</think><say>Feed me.</say><wait>60</wait>' },
  ] });
  t.life.s.needs.lust = 40; t.life.s.lastTick = Date.now() + HOUR;   // hold the clock still
  await t.mind.hear('hey');
  await settle(t);
  assert.equal(t.life.s.needs.lust, 50);
  await t.mind.hear('what now');
  await settle(t);
  assert.equal(t.life.s.needs.lust, 50, 'a feel with no wanting word adds nothing');
  await t.mind.hear('dinner?');
  await settle(t);
  assert.equal(t.life.s.needs.lust, 50, 'hungry is food');
});

test('MIND1: _topic() is a lottery: a fresh petty mood picks catty topics often, a stale one never; its weights are the same as none', () => {
  const now = NOON;
  const life = mkLife({ attention: 20, lust: 10, whim: 90, boredom: 10, competence: 10 });
  const sp = mkSpont(life, { rand: seeded(11) });
  const picks = (c, n = 200) => Array.from({ length: n }, () => sp._topic(now, c));
  const petty = picks({ mood: { word: 'petty 0.9', valence: 0.1, at: now } }).filter(x => CATTY_TOPICS.includes(x)).length;
  assert.ok(petty >= 80, `petty: ${petty} of 200 catty`);
  const old = { word: 'petty', valence: -0.5, at: now - MOOD_FRESH_MS - MIN };
  const whim = BROWSE_TOPICS.filter(x => x.need === 'whim').map(x => x.t);
  for (const x of picks({ mood: old }, 40)) assert.ok(whim.includes(x), 'stale: the loudest need picks');
  const annoyed = picks({ affect: { hot: 0.7 } }).filter(x => CATTY_TOPICS.includes(x)).length;
  assert.ok(annoyed >= 80, `annoyed (hot) reaches the catty topics too: ${annoyed} of 200`);
  Object.assign(life.s.needs, { attention: 80, lust: 80 });
  const a = mkSpont(life, { rand: seeded(3) }), b = mkSpont(life, { rand: seeded(3) });
  const c = { ...here(now), lastFindAt: now, lastFindText: 'runway' };
  assert.deepEqual(a.weigh(now, { ...c, mood: old }).w, b.weigh(now, c).w, 'stale mood: same weights as none');
});

test('MIND1: one saved taste no longer takes over browsing; a hated topic never comes up', () => {
  const now = NOON;
  const life = mkLife({ attention: 20, lust: 10, whim: 90, boredom: 10, competence: 10 });
  const prefs = { 'like:vintage denim': { kind: 'like', text: 'vintage denim', w: 0.8, wAt: now, last: now } };
  const sp = mkSpont(life, { rand: seeded(21) });
  sp.records = { self: { prefs } };
  const n = Array.from({ length: 200 }, () => sp._topic(now, {})).filter(x => x === 'vintage denim').length;
  assert.ok(n <= 120 && n >= 40, `the like takes ${n} of 200, never all`);
  prefs['hate:platform boots'] = { kind: 'hate', text: 'platform boots', w: 0.8, wAt: now, last: now };
  for (let i = 0; i < 300; i++) assert.notEqual(sp._topic(now, {}), 'platform boots');
});

test('MIND1: how strongly he feels it scales his moments: sulk 0.8 cuts reach more than 0.3; every multiplier is 1 at rest', () => {
  const now = NOON, life = mkLife({ attention: 80, lust: 80, whim: 50, boredom: 30 });
  const sp = mkSpont(life);
  const w = (affect) => sp.weigh(now, { ...here(now), affect }).w;
  const rest = w({}), lo = w({ sulk: 0.3 }), hi = w({ sulk: 0.8 });
  assert.ok(hi.reach < lo.reach && lo.reach < rest.reach, `${hi.reach} < ${lo.reach} < ${rest.reach}`);
  assert.deepEqual(w({}), sp.weigh(now, here(now)).w, 'a resting life: the same weights');
  const smug = w({ glow: 0.5 });
  assert.ok(smug.preen > rest.preen && smug.reach > rest.reach);
  // with somebody under 18 here (or the kid window), his wanting moves no weight at all
  for (const m of [{ minor: true }, { kid: true }]) {
    assert.deepEqual(sp.weigh(now, { ...here(now), ...m, affect: { want: 0.9 } }).w, sp.weigh(now, { ...here(now), ...m, affect: {} }).w, JSON.stringify(m));
  }
});

test('MIND1: the closed text goes by his marks on the owner (cut off or avoided: 0) and by how he feels', () => {
  const now = NOON, life = mkLife({ attention: 70, lust: 70 });
  const closed = (over = {}) => ({ closed: true, closedTexts: true, unanswered: 0, ...over });
  const owner = (stance, feel = {}) => ({ id: 'owner', kind: 'owner', stance: { is: stance }, feel: { liking: 0, trust: 0, interest: 0, irritation: 0, at: now, fadeAt: now, ...feel } });
  const P = (rec) => ({ hereRec: () => rec, get: (id) => (id === 'owner' ? rec : null) });
  const open = mkSpont(life, { people: P(owner('open')) }).weigh(now, closed()).w.text;
  assert.ok(open > 0);
  for (const is of ['cut', 'avoid']) assert.equal(mkSpont(life, { people: P(owner(is)) }).weigh(now, closed()).w.text, 0, is);
  assert.ok(mkSpont(life, { people: P(owner('cool')) }).weigh(now, closed()).w.text < open, 'short with them: less');
  assert.ok(mkSpont(life, { people: P(owner('open', { liking: 0.8 })) }).weigh(now, closed()).w.text > open, 'he likes them: more');
  const sp = mkSpont(life);
  const putOut = sp.weigh(now, closed({ affect: { sulk: 0.6 } })).w.text, smug = sp.weigh(now, closed({ affect: { glow: 0.6 } })).w.text;
  assert.ok(putOut < smug, `put out ${putOut} < smug ${smug}`);
});

test('MIND1: when he speaks first: sulking later, wanting sooner; his own <wait> still sets it with Free will on', () => {
  const now = NOON;
  const gap = (life, house = houseObj()) => {
    const sp = new Spontaneity({ life, budget: new Budget(BUDGET), rand: seeded(4), manifest: () => manifestObj(), house: () => house });
    return (sp.schedule(now, { unanswered: 0, minor: false }) - now) / MIN;
  };
  const rest = gap(mkLife({ attention: 40, lust: 30 }));
  const sulky = mkLife({ attention: 40, lust: 30 }); sulky.ownFeel({ word: 'sulky', strength: 0.6 }, now);
  const wanting = mkLife({ attention: 40, lust: 70 });
  assert.ok(gap(sulky) > rest, `sulking: ${gap(sulky)} > ${rest}`);
  assert.ok(gap(wanting) < rest, `wanting: ${gap(wanting)} < ${rest}`);
  const on = houseObj({}, 'on');
  const sp = new Spontaneity({ life: sulky, budget: new Budget(BUDGET), rand: seeded(4), house: () => on });
  assert.equal(sp.schedule(now, { waitHint: 600, minor: false }), now + 10 * MIN, 'his <wait> is his call');
  const minor = new Spontaneity({ life: wanting, budget: new Budget(BUDGET), rand: seeded(4), manifest: () => manifestObj(), house: () => houseObj() });
  assert.equal((minor.schedule(now, { unanswered: 0, minor: true }) - now) / MIN, rest, 'with somebody under 18 here, his wanting moves nothing');
});

test('M20: every lust topic names adults', () => {
  const lust = BROWSE_TOPICS.filter(x => x.need === 'lust');
  assert.ok(lust.length >= 2);
  for (const { t } of lust) assert.match(t, /\b(men's|GQ|Playgirl|Esquire|Men's Health)\b/, t);
});

test('_topic() with attention high picks from the attention topics', () => {
  const sp = mkSpont(mkLife({ attention: 95, lust: 20, whim: 30, boredom: 20, competence: 10 }), { rand: seeded(5) });
  const att = BROWSE_TOPICS.filter(x => x.need === 'attention').map(x => x.t);
  for (let i = 0; i < 20; i++) assert.ok(att.includes(sp._topic(NOON, {})));
});

// what can't be acted on weighs 0 -------------------------------------------------------------------------------
test('flirt is 0 with a minor flag, in a kid window, and when he is cold on them', () => {
  const now = NOON, life = mkLife({ lust: 90 });
  assert.ok(mkSpont(life).weigh(now, here(now)).w.flirt > 0);
  assert.equal(mkSpont(life).weigh(now, here(now, { minor: true })).w.flirt, 0, 'minor flag');
  assert.equal(mkSpont(life, { people: peopleWith({ id: 'x', minor: true }) }).weigh(now, here(now)).w.flirt, 0, 'their record says minor');
  assert.equal(mkSpont(life).weigh(now, here(now, { kid: true })).w.flirt, 0, 'kid window');
  for (const is of ['cool', 'avoid', 'cut'])
    assert.equal(mkSpont(life, { people: peopleWith({ id: 'x', stance: { is } }) }).weigh(now, here(now)).w.flirt, 0, is);
  assert.equal(mkSpont(mkLife({ lust: 50 })).weigh(now, here(now)).w.flirt, 0, 'only over 50');
  assert.equal(mkSpont(life).weigh(now, { facePresent: false, lastHeard: now - 2 * HOUR }).w.flirt, 0, 'nobody around');
  // his sore mood multiplies, and 0 stays 0
  assert.equal(mkSpont(life).weigh(now, here(now, { kid: true, mood: { word: 'pleased', valence: 0.6, at: now } })).w.flirt, 0);
});

test('preen honors its 3 h cooldown, and needs his body on', () => {
  const now = NOON, life = mkLife({ attention: 60 });
  const sp = mkSpont(life);
  assert.ok(Math.abs(sp.weigh(now, {}).w.preen - (0.25 + 0.5 * 0.6)) < 1e-9);
  sp.lastPreenAt = now - PREEN_GAP_MS + MIN;
  assert.equal(sp.weigh(now, {}).w.preen, 0, 'under 3 h since the last preen');
  sp.lastPreenAt = now - PREEN_GAP_MS;
  assert.ok(sp.weigh(now, {}).w.preen > 0);
  sp.lastPreenAt = 0;
  assert.equal(sp.weigh(now, { lastMirrorAt: now - HOUR }).w.preen, 0, 'a mirror look counts too');
  const off = mkSpont(life, { manifest: manifestObj(['BROWSING']) });
  assert.equal(off.weigh(now, {}).w.preen, 0, 'body off');
  assert.equal(sp.weigh(now, { closed: true }).w.preen, 0, 'closed');
});

test('catty needs a fashion find from the last 30 min', () => {
  const now = NOON, sp = mkSpont(mkLife({ whim: 50 }));
  assert.equal(sp.weigh(now, {}).w.catty, 0, 'no find');
  assert.equal(sp.weigh(now, { lastFindAt: now, lastFindText: 'an 1897 Morgan dollar, auction lot 22' }).w.catty, 0, 'not a fashion find');
  assert.equal(sp.weigh(now, { lastFindAt: now - 31 * MIN, lastFindText: 'red carpet worst dressed' }).w.catty, 0, 'too old');
  assert.ok(Math.abs(sp.weigh(now, { lastFindAt: now - 5 * MIN, lastFindText: 'red carpet worst dressed' }).w.catty - (0.2 + 0.3 * 0.5)) < 1e-9);
});

test('text fires only when closed, and stops at the day cap, in quiet hours and at unanswered 2', () => {
  const now = NOON, life = mkLife({ attention: 70, lust: 70 });
  const closed = (over = {}) => ({ closed: true, closedTexts: true, unanswered: 0, ...over });
  const sp = mkSpont(life);
  assert.equal(sp.weigh(now, { ...here(now) }).w.text, 0, 'open: no text itch');
  const w = sp.weigh(now, closed()).w;
  assert.ok(Math.abs(w.text - (0.3 * 140 / 200 + 0.3)) < 1e-9, 'closed: weighs, plus the 6 h since his last say');
  assert.equal(w.reach, 0, 'closed: no reach');
  assert.equal(w.comment, 0, 'closed: no comment');
  assert.ok(sp.weigh(now, closed({ lastSaidAt: now - HOUR })).w.text < w.text, 'said something lately: less');
  assert.equal(sp.weigh(now, closed({ closedTexts: false })).w.text, 0, 'the owner turned closed texts off');
  assert.equal(sp.weigh(now, closed({ quietNow: true })).w.text, 0, 'quiet hours');
  assert.equal(sp.weigh(now, closed({ unanswered: 2 })).w.text, 0, 'unanswered 2');
  assert.equal(sp.weigh(now, closed({ kid: true })).w.text, 0, 'kid window');
  assert.equal(sp.weigh(now, closed({ minor: true })).w.text, 0, 'minor flag');
  assert.equal(sp.weigh(now, closed({ lastTextAt: now - 89 * MIN })).w.text, 0, 'under 90 min since his last text');
  assert.ok(sp.weigh(now, closed({ lastTextAt: now - 90 * MIN })).w.text > 0);
  const b = new Budget(BUDGET, null, now);
  const capped = mkSpont(life, { budget: b });
  for (let i = 0; i < BUDGET.closedTextsPerDay; i++) { assert.ok(capped.weigh(now, closed()).w.text > 0, `text ${i + 1}`); b.take('text', now + i); }
  assert.equal(b.usage(now).textDay, BUDGET.closedTextsPerDay);
  assert.equal(capped.weigh(now, closed()).w.text, 0, 'the day cap');
});

test('the text bracket is the fact alone (MIND1: why is in IN YOU), one wording, and comes out as kind text', () => {
  const now = NOON;
  const lusty = mkSpont(mkLife({ attention: 30, lust: 90 }));
  assert.equal(lusty.bracket('text', {}, {}, now), "[The app's closed and they're not on it. A text from you lands on their phone.]");
  const vain = mkSpont(mkLife({ attention: 90, lust: 30 }));
  assert.equal(vain.bracket('text', {}, {}, now), TEXT_BRACKET);
  assert.doesNotMatch(TEXT_BRACKET, /text them|\d|\b(?:minutes?|hours?)\b/, 'no order, no clock');
  // closed, with nothing else he can act on, the dice land on text
  const life = mkLife({ attention: 90, lust: 90, boredom: 0, whim: 0, energy: 80 });
  const sp = mkSpont(life, { manifest: manifestObj([]), rand: () => 0 });
  sp.ctx = () => ({ closed: true, closedTexts: true, unanswered: 0 });
  sp.next = now - 1;
  const d = sp.due(now);
  assert.equal(d.desire, 'text');
  assert.equal(d.kind, 'text');
});
