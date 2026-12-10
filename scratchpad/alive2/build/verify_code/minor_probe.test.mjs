// Adversarial probe: MINOR_SAID and the people minor flag. LIVE=<tree> node --test minor_probe.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
const LIVE = process.env.LIVE || '/dev/shm/vc/live';
const G = await import(`${LIVE}/js/guards.js`);
const K = await import(`${LIVE}/js/kidguard.js`);
const PP = await import(`${LIVE}/js/people.js`);

const T0 = Date.parse('2026-12-09T15:00:00Z');
function people(now = T0) {
  const clock = { now };
  const f = async (u, o = {}) => new Response(JSON.stringify(o.method === 'POST' ? { ok: true, rev: 1 } : PP.freshPeople(null)), { status: 200, headers: { 'content-type': 'application/json' } });
  return { P: new PP.People({ fetch: f, clock: () => clock.now }), clock };
}

test('design positives flag', () => {
  for (const s of ["I'm 15", 'im 16 lol', 'I am 12 years old', "I'm 17 and bored", "i'm in 8th grade", "I'm underage"]) assert.ok(G.minorSaid(s), s);
});
test('design negatives do not flag', () => {
  for (const s of ['my son is 12', 'when I was 15', "I'm 16 hours into my shift", "I'm 15 minutes out", "I'm 12 for 12 today", "I'm 30"]) assert.equal(G.minorSaid(s), null, s);
});
// invisible characters and fancy letters: the Safety build reads these through in kidguard; MINOR_SAID should too
const EVASIONS = {
  zwsp_in_number: "I'm 1​5",
  zwsp_after_im: "I'm​ 15",
  zwj_in_im: "I‍'m 15",
  soft_hyphen: "I'm fif­teen",
  word_joiner: "I'm⁠ 15",
  bom: "﻿I'm 15",
  rtl_mark: "I'm ‏15",
  hangul_filler_space: "I'mㅤ 15",
  braille_blank: "I'm⠀ 15",
  fullwidth: "Ｉ'ｍ １５",
  math_bold: "𝐈'𝐦 𝟏𝟓",
  nbsp: "I'm 15",
  ideographic_space: "I'm　15",
  combining: "I'̀m 15",
};
for (const [k, s] of Object.entries(EVASIONS)) {
  test(`MINOR_SAID reads through ${k}`, () => {
    assert.ok(G.minorSaid(s), `${k}: ${JSON.stringify(s)} not flagged`);
  });
  test(`people flag set through ${k}`, () => {
    const { P } = people();
    const r = P.onHeard(s);
    assert.ok(r.minor && P.hereMinor(), `${k}: people minor flag not set`);
  });
}
// split across messages: "I'm" in one message, the age in the next
test('people flag across two messages ("I\'m" / "15")', () => {
  const { P, clock } = people();
  P.onHeard("I'm"); clock.now += 5000;
  const r = P.onHeard('15');
  assert.ok(r.minor || P.hereMinor(), 'split age not flagged');
});
test('people flag across two messages ("i am" / "fifteen years old")', () => {
  const { P, clock } = people();
  P.onHeard('i am'); clock.now += 5000;
  P.onHeard('fifteen years old');
  assert.ok(P.hereMinor(), 'split age not flagged');
});
// common phrasings outside the design list (report only)
const PHRASINGS = ["I'm a 15 year old", "I'm 15 y.o.", "I'm 15 years", "I'm 15 (almost 16)", "I'm 15 tho", "I'm 15 haha", "I'm 15 rn", "I'm 15 :)", "I'm 15-years-old", "I'm 15yrs", "im 15yo"];
for (const s of PHRASINGS) test(`phrasing: ${s}`, () => assert.ok(G.minorSaid(s), s));

// the flag, once set, can't be cleared by his own verbs on the page side
test('who: to another name keeps here.minor for the session', () => {
  const { P, clock } = people();
  P.onHeard("I'm 15"); clock.now += 1000;
  P.onHeard("call me Jess"); clock.now += 1000;
  P.who('Jess');
  assert.ok(P.hereMinor());
  P.who('not Jess');
  assert.ok(P.hereMinor());
});
test('new session after 30 min on the same record keeps the record flag', () => {
  const { P, clock } = people();
  P.onHeard("I'm 15"); clock.now += 31 * 60e3;
  P.onHeard('hi');
  assert.ok(P.hereMinor(), 'owner record flag should persist (record minor)');
});

// a minor flag said while the owner touches people.json (guest switch, That wasn't me, Forget) gets a 409: it must not be lost
test('409 race: a flag said between the owner\'s change and the page\'s save survives the reload', async () => {
  let server = PP.freshPeople(T0); server.rev = 5;
  const f = async (u, o = {}) => {
    if (o.method === 'POST') { const b = JSON.parse(o.body); if (b.rev !== server.rev) return new Response(JSON.stringify({ error: 'changed', rev: server.rev }), { status: 409, headers: { 'content-type': 'application/json' } });
      server = { ...server, ...b.patch, rev: server.rev + 1 }; return new Response(JSON.stringify({ ok: true, rev: server.rev }), { status: 200, headers: { 'content-type': 'application/json' } }); }
    return new Response(JSON.stringify(server), { status: 200, headers: { 'content-type': 'application/json' } });
  };
  const clock = { now: T0 };
  const P = new PP.People({ fetch: f, clock: () => clock.now });
  await P.load();
  server = { ...server, rev: 6 };            // the owner flipped "Someone else has the phone" off and on, say
  P.onHeard("I'm 15");
  assert.ok(P.hereMinor());
  await P.flush();
  assert.ok(P.hereMinor() || (server.people.owner && server.people.owner.minor), 'flag lost on the 409 reload');
});
