// node --test tests/unit/life/affect.test.mjs -- (MIND1) how he feels, kept with his life: what happens to him moves
// it (aimed at him, adult-only where it's the wanting kind), each family fades on its own clock back to his resting
// state, it survives a save and a reload exactly, the page takes the runner's back in place, it can't run away, and a
// night's sleep clears most of it. Pure Life: no network, no key.
import test from 'node:test';
import assert from 'node:assert/strict';
import { Life, defaultLife, FEEL_BASE, FEEL_HALF, inYouText } from '../../../js/life.js';

const MIN = 60e3, HOUR = 3.6e6;
const T0 = Date.UTC(2026, 11, 9, 18, 0);   // noon in Texas
const mk = (needs = {}, now = T0) => {
  const l = new Life({ ...defaultLife(now), lastTick: now, lastAddressed: now, lastEngaged: now });
  for (const f of Object.keys(l.s.fam)) l.s.fam[f].at = now;
  Object.assign(l.s.needs, needs);
  return l;
};
const near = (a, b, e = 1e-9) => Math.abs(a - b) <= e;
const allFam = (l, now) => Object.fromEntries(Object.keys(FEEL_BASE).map(f => [f, l.famNow(f, now)]));

test('1. what they say moves him: a compliment pleases him, being managed puts him out, pity and insults get him hot', () => {
  const c = mk({ attention: 70 });
  const out = c.hear('you look really good today', { now: T0 });
  assert.ok(out.compliment && out.kinds.includes('compliment'));
  assert.equal(c.s.needs.attention, 45, 'it feeds his vanity, as before');
  assert.ok(c.felt(T0).glow >= 0.25);
  assert.equal(inYouText(c.felt(T0)), 'smug (their compliment)');
  const m = mk();
  m.hear('ok tone it down a little', { now: T0 });
  assert.ok(m.felt(T0).sulk > 0.3);
  assert.equal(inYouText(m.felt(T0)), 'put out ("tone it down")');
  const p = mk();
  p.hear('aw poor thing', { now: T0 });
  assert.ok(p.felt(T0).hot > 0.3);
  const ins = mk();
  ins.hear('honestly your style is kind of tacky', { now: T0 });
  assert.ok(ins.felt(T0).hot > 0.4, 'S18: an argument registers');
  assert.equal(inYouText(ins.felt(T0)), 'ticked (what they said)');
  const ins2 = mk();
  ins2.hear("i'm serious. you dress like a clearance rack at a gas station", { now: T0 });
  assert.ok(ins2.felt(T0).hot > 0.4);
  const work = mk();
  work.hear('ok that was a good find', { now: T0 });
  assert.ok(near(work.famNow('glow', T0), FEEL_BASE.glow + 0.5 * (1 - FEEL_BASE.glow)), 'praise for his doing: glow +0.5');
});

test('1. an adult flirting warms him (lust +8, a little tickled); with a minor flag or the kid window nothing of it moves', () => {
  const a = mk({ lust: 30 });
  a.hear('come here babe, I missed you', { now: T0 });
  assert.equal(a.s.needs.lust, 38);
  assert.ok(a.famNow('spark', T0) > FEEL_BASE.spark);
  const kid = mk({ lust: 30 });
  kid.hear('come here babe, I missed you', { now: T0, minor: true });
  assert.equal(kid.s.needs.lust, 30, 'minor (a flag, an age in their words, or the kid window: Mind.hear passes one test)');
  assert.equal(kid.famNow('spark', T0), FEEL_BASE.spark);
  assert.equal(kid.famNow('want', T0), 0);
  const sx = mk({ lust: 30 });
  sx.hear('i want you naked', { now: T0, minor: true });
  assert.equal(sx.s.needs.lust, 30);
});

test('1. a no after his flirt cools him 15 and keeps the 6-hour gate, with no sulk and no temper', () => {
  const l = mk({ lust: 80 });
  l.heSaid('Come here and kiss me.', T0);
  const before = allFam(l, T0 + MIN);
  const out = l.hear('no.', { now: T0 + MIN });
  assert.ok(out.no);
  assert.equal(l.s.needs.lust, 65);
  assert.equal(l.s.flirtNoUntil, T0 + MIN + 6 * HOUR);
  assert.deepEqual(allFam(l, T0 + MIN), before, 'nothing he feels moves');
});

test('1. false alarms move nothing: not aimed at him, an errand, a laugh', () => {
  for (const s of ["it's pretty cold out", 'this meeting was so boring', "I'm gonna relax tonight", 'I need you to look something up',
    "shut up that's amazing", 'pretty bad day honestly', 'fuck, this traffic', 'the movie was stupid', 'the storm is finally calming down']) {
    const l = mk({ lust: 30, attention: 50 });
    const before = allFam(l, T0);
    const out = l.hear(s, { now: T0 });
    assert.deepEqual(allFam(l, T0), before, s);
    assert.equal(l.s.needs.lust, 30, s);
    assert.equal(l.s.needs.attention, 50, s);
    assert.deepEqual(out.kinds, [], s);
    assert.equal(l.s.feel, null, s);
  }
});

test('2. fading by family: hot halves in 10 min, sulk in 40; glow fades to its resting base; felt() is 0 at rest', () => {
  const l = mk();
  l.ownFeel({ word: 'pissed', strength: 0.8 }, T0);
  assert.ok(near(l.famNow('hot', T0 + 10 * MIN), 0.4));
  l.ownFeel({ word: 'sulky', strength: 0.8 }, T0);
  assert.ok(near(l.famNow('sulk', T0 + 40 * MIN), 0.4));
  l.ownFeel({ word: 'pleased with myself', strength: 0.9 }, T0);
  assert.ok(near(l.famNow('glow', T0 + FEEL_HALF.glow * MIN), FEEL_BASE.glow + (0.9 - FEEL_BASE.glow) / 2));
  assert.ok(near(l.famNow('glow', T0 + 30 * HOUR), FEEL_BASE.glow, 1e-6), 'glow rests at its base, not at 0');
  // one of each: a need his mood word already says isn't said twice
  assert.equal(inYouText({ mood: { word: 'wanting', family: 'want', own: false }, needs: { lust: 70 } }), 'wanting');
  assert.equal(inYouText({ mood: { word: 'bored', family: 'curious', own: true, fading: true }, needs: { boredom: 70 } }), 'bored, fading');
  assert.equal(inYouText({ mood: { word: 'bored', family: 'curious', own: true }, needs: { boredom: 90 } }), 'bored · bored stiff');
  const rest = mk().felt(T0);
  for (const f of Object.keys(FEEL_BASE)) assert.equal(rest[f], 0, f);
  assert.equal(rest.mood, null);
  assert.equal(inYouText(rest), '', 'at rest IN YOU is left out');
});

test('3. heat with a set point: an afternoon settles toward 45, a night toward 65; asleep it heads for 30; a recent exchange takes 10 off', () => {
  const run = (l, from, hours) => { for (let i = 1; i <= hours * 6; i++) l.tick(from + i * 10 * MIN); return l.s.needs.lust; };
  // noon to 8 PM Texas, no exchange in 48 h: set point 45 (3-hour half-life), from either side
  const hi = run(mk({ lust: 90 }), T0, 8), lo = run(mk({ lust: 10 }), T0, 8);
  assert.ok(hi > 45 && hi < 55, `from 90: ${hi}`);
  assert.ok(lo < 45 && lo > 35, `from 10: ${lo}`);
  const night = Date.UTC(2026, 11, 10, 3, 0);  // 9 PM Texas
  const nhi = run(mk({ lust: 95 }, night), night, 4.5), nlo = run(mk({ lust: 10 }, night), night, 4.5);
  assert.ok(nhi < 95 && nhi > 65 && nlo > 10 && nlo < 65 && nlo > 40, `night: ${nhi} / ${nlo}`);
  const n = mk({}, night);
  assert.equal(n.lustSetPoint(night), 65);
  n.s.mutualAt = night - HOUR;
  assert.equal(n.lustSetPoint(night), 55, 'a mutual exchange in the last 48 h: 10 less');
  n.s.mutualAt = night - 49 * HOUR;
  assert.equal(n.lustSetPoint(night), 65);
  const sl = mk({ lust: 90 }, night); sl.s.asleep = true; sl.s.sleptAt = night;
  assert.equal(sl.lustSetPoint(night), 30);
});

test('4. it is saved with his life: a JSON round trip six hours later shows the same feel, faded exactly; adopt() works in place and drops junk', () => {
  const l = mk();
  l.ownFeel({ word: 'put out', strength: 0.7, about: 'the Helmut lot' }, T0);
  l.stir('hot', 0.5, { about: 'what they said', now: T0 });
  const saved = JSON.parse(JSON.stringify(l.s));
  const back = new Life(saved);
  const t6 = T0 + 6 * HOUR;
  for (const f of Object.keys(FEEL_BASE)) assert.ok(near(back.famNow(f, t6), l.famNow(f, t6)), f);
  assert.ok(near(back.famNow('sulk', t6), 0.7 * Math.pow(0.5, 360 / 40)));
  assert.deepEqual(back.s.feel, l.s.feel);
  // adopt: the page takes the runner's life into its own object
  const page = mk({ lust: 90, attention: 20 });
  const obj = page.s;
  const runner = mk({ lust: 50, attention: 80 });
  runner.ownFeel({ word: 'tickled', strength: 0.8 }, T0);
  const junk = JSON.parse(JSON.stringify(runner.s));
  junk.fam.bogus = { x: 1, at: T0 }; junk.fam.hot = { x: 'lots', at: T0 }; junk.feel.word = 'x'.repeat(90); junk.feel.about = 'y'.repeat(200);
  page.adopt(junk, T0);
  assert.equal(page.s, obj, 'the same object');
  assert.deepEqual([page.s.needs.lust, page.s.needs.attention], [50, 80]);
  assert.ok(!('bogus' in page.s.fam));
  assert.equal(page.s.fam.hot.x, 0, 'a bad number: back to rest');
  assert.equal(page.s.feel.word.length, 40);
  assert.equal(page.s.feel.about.length, 80);
  assert.ok(page.famNow('spark', T0) > 0.7);
  assert.equal(new Life({ ...junk, feel: { word: '', at: 'x' } }).s.feel, null, 'a feel with no word or time is dropped');
});

test('5. it saturates: ten unanswered stirs in 10 minutes keep sulk within 0.6 of where it started', () => {
  const l = mk();
  for (let i = 0; i < 10; i++) l.stir('sulk', 0.4, { about: 'left on read', now: T0 + i * MIN });
  assert.ok(l.famNow('sulk', T0 + 9 * MIN) <= 0.6 + 1e-9);
  assert.ok(l.famNow('sulk', T0 + 9 * MIN) > 0.4);
});

test('6. a night asleep (8 h) leaves hot, sulk and edge under 0.1', () => {
  const l = mk();
  l.ownFeel({ word: 'pissed', strength: 1 }, T0);
  l.stir('sulk', 0.6, { now: T0 }); l.stir('edge', 0.6, { now: T0 });
  l.sleep(T0);
  l.s.sleptAt = T0;
  l.wakeUp(T0 + 8 * HOUR, 'slept enough');
  const f = l.felt(T0 + 8 * HOUR);
  for (const k of ['hot', 'sulk', 'edge']) assert.ok(l.famNow(k, T0 + 8 * HOUR) < 0.1, k);
  assert.equal(f.hot + f.sulk + f.edge, 0);
});

test('his own word has the final say; re-feeling what he already feels does not restart the fade (echo guard)', () => {
  const l = mk();
  l.stir('glow', 0.4, { about: 'their compliment', now: T0 });
  l.ownFeel({ word: 'pissy', strength: 0.6 }, T0 + MIN);
  assert.equal(l.s.feel.word, 'pissy');
  assert.equal(l.s.feel.src, 'feel');
  assert.ok(l.famNow('spark', T0 + MIN) < FEEL_BASE.spark, 'hot damps spark');
  const one = mk();
  one.ownFeel({ word: 'pissy', strength: 0.6 }, T0);
  assert.equal(one.ownFeel({ word: 'pissy', strength: 0.5 }, T0 + 2 * MIN).echo, true);
  const single = mk(); single.ownFeel({ word: 'pissy', strength: 0.6 }, T0);
  assert.ok(near(one.famNow('hot', T0 + 40 * MIN), single.famNow('hot', T0 + 40 * MIN)), 'an echo leaves the fade alone');
  one.ownFeel({ word: 'pissy', strength: 0.9 }, T0 + 20 * MIN);
  assert.ok(near(one.famNow('hot', T0 + 20 * MIN), 0.9), 'a stronger one restarts it');
  // his own word for the same thing it already was, with no about of his own: still about what it was about
  const m = mk();
  m.hear('ok tone it down a little', { now: T0 });
  m.ownFeel({ word: 'put out', strength: 0.6 }, T0 + MIN);
  assert.equal(m.s.feel.src, 'feel');
  assert.equal(inYouText(m.felt(T0 + MIN)), 'put out ("tone it down")');
  m.ownFeel({ word: 'pissy', strength: 0.7 }, T0 + 2 * MIN);
  assert.equal(m.s.feel.about, null, 'another feeling: about nothing he said');
  const w = mk({ lust: 40 });
  assert.equal(w.ownFeel({ word: 'horny', strength: 0.7 }, T0).wanting, true);
  assert.equal(w.s.needs.lust, 50, 'a wanting word: +10');
  w.ownFeel({ word: 'thirsty', strength: 0.9 }, T0, { lust: false });
  assert.equal(w.s.needs.lust, 50, 'once a reply');
});
