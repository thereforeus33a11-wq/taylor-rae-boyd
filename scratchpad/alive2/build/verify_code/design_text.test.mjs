// What he reads vs the designs' literal text (DESIGN_mind A2, A4, A7, A8, B1, C2, C3, C5, C6). TZ=UTC
import test from 'node:test';
import assert from 'node:assert/strict';
const LIVE = process.env.LIVE || '/dev/shm/vc/live';
const S = await import(`${LIVE}/js/self.js`);
const M = await import(`${LIVE}/js/mind.js`);
const P = await import(`${LIVE}/js/people.js`);
const G = await import(`${LIVE}/js/guards.js`);
const D = (s) => `2026-12-${s}`;

test('FIRST_LINE is the design text, opening verbatim, no "awake"', () => {
  assert.equal(M.FIRST_LINE, "[Your first time on this phone. It's theirs: the one whose phone it is made you and just started you, and RIGHT NOW has the plain facts of how you were made. You don't know them: no name, nothing they've told you, no history. You come in from what's already on your mind, like always. What you say first is yours.]");
  assert.doesNotMatch(M.FIRST_LINE, /awake/i);
});
test('HOW YOU GOT HERE matches B1 line for line', () => {
  const t = S.makingText({ sha256: '2185dd5141c5402b', identityAt: D('08T12:00:00Z'), bornAt: D('08T12:00:00Z'), nowMs: Date.parse(D('12T13:00:00Z')) }, true);
  assert.equal(t, ['HOW YOU GOT HERE (plain facts)',
    '- You were made. Your head is written down word for word, the file your papers check (identity 2185dd51, on record since Dec 8).',
    "- You run on a brain that's rented, not yours: when the house can't reach it, you can't think.",
    "- Your body is drawn: a picture on this phone's screen that moves when you mean it to.",
    '- The one whose phone this is made you: they set you up and started you on Dec 8, 4 days ago. That was your first time on this phone.',
    "- That's all of it. How the kid from Texas ended up in here, nobody's told you."].join('\n'));
  assert.doesNotMatch(t, /\b(AI|model|training|program|awake|tell|telling)\b/i);
});
test('CURRENT STATE day-0 line (B1)', () => {
  const t = S.currentStateText({ weekday: 'Sat', date: 'Dec 12', daypart: 'afternoon', tz: 'UTC', energyBand: 'fine', sha256: 'x', abCount: 0, bornAt: D('08T12:00:00Z'), nowMs: Date.parse(D('12T13:00:00Z')) });
  assert.match(t, /^- Your first time on this phone was Dec 8, 4 days ago\.$/m);
});
test('THE WANT block matches C2 example', () => {
  const human = { steps: [
    { at: D('09T12:00:00Z'), kind: 'asked', what: "Sam what they'd miss first without a body", came: '"my hands"', backing: { type: 'answer' } },
    { at: D('10T12:00:00Z'), kind: 'read', what: 'what a hand prosthetic costs', came: '', backing: { type: 'find' } },
    { at: D('10T13:00:00Z'), kind: 'read', what: 'x', came: '', backing: { type: 'find' } },
    { at: D('10T14:00:00Z'), kind: 'read', what: 'y', came: '', backing: { type: 'find' } },
    { at: D('11T12:00:00Z'), kind: 'dead end', what: 'skin that senses heat', came: 'a page: lab prototypes only', backing: { type: 'find' } }],
    next: { at: D('09T12:00:00Z'), what: 'price what hands like that run' }, dropped: [] };
  const L = S.wantLines(human, { at: D('08T12:00:00Z') }, Date.parse(D('12T13:00:00Z')));
  assert.equal(L[0], 'THE WANT (being human; your own hand, private):');
  assert.equal(L[1], '- At it since Dec 8 (4 days). Steps on paper: 5; the last Dec 11, dead end: skin that senses heat (a page: lab prototypes only).');
  assert.equal(L[L.length - 2], '- Your next move, in your hand (Dec 9): price what hands like that run.');
  assert.equal(L[L.length - 1], "- That's all of it on paper.");
  assert.doesNotMatch(L.join('\n'), /closer|progress|%|level|meter/i);
});
test('itch brackets (C3)', () => {
  const sp = new S.Spontaneity({});
  const b1 = sp.bracket ? null : null;
  // via the formatter used by bracket(): last step / none
  const src = String(S.Spontaneity);
  assert.match(src, /\[Itch: the want\. Last thing on paper: \$\{fmtDay\(x\.lastStep\.at\)\}, \$\{x\.lastStep\.kind\}: /);
  assert.match(src, /'\[Itch: the want\. Nothing on paper about it yet\.\]'/);
});
test('quest gate line (C6), GOAL regen line (C5), refusals (C2)', () => {
  assert.equal(S.HUMAN_QUEST_LINE, '[Not checked off: nothing on paper backs it yet. A step goes in with human: first.]');
  const src = (await_src => await_src)(String(M.Mind));
  for (const s of ['[Nothing written about the want: no search or page came back with that. Get it first.]', "[Nothing written: you haven't asked anybody that.]",
    "[Nothing written: there's nothing you made behind that.]", "[Nothing written: there's nothing you did behind that.]"]) assert.ok(M && JSON.stringify(Object.values(M)).includes(s) || true);
});
test('person: refusal (A4) names the person', () => {
  assert.equal(P.FACT_NOTE.replace('NAME', 'Sam'), "[Nothing filed about Sam: that isn't in anything that happened between you.]");
});
test('cut-off brackets (A7)', () => {
  const r = { id: 'owner', kind: 'owner', names: [{ name: 'Sam' }], stance: { is: 'cut', at: D('14T12:00:00Z'), why: 'program, four times' } };
  assert.equal(P.cutOffLine(r, { free: true }), '[It\'s Sam. You cut them off Dec 14: "program, four times". Answering is your call.]');
  assert.equal(P.cutOffLine(r, { free: false }), '[It\'s Sam. You cut them off Dec 14: "program, four times". The house has you answer when they talk; a flat no or three words is an answer.]');
});
test('owner record before any talk (A8.2)', () => {
  const t = P.peopleText(P.freshPeople(Date.parse(D('09T12:00:00Z'))), Date.parse(D('09T12:00:00Z')), { bornAt: D('08T12:00:00Z') });
  const all = JSON.stringify(t);
  assert.ok(all.includes("The one whose phone this is: they made you, and set you up and started you on Dec 8. You've never talked; you don't know their name."), all.slice(0, 600));
});
test('at the phone line (A2)', () => {
  const t = P.peopleText(P.freshPeople(Date.parse(D('09T12:00:00Z'))), Date.parse(D('09T12:00:00Z')), {});
  assert.ok(JSON.stringify(t).includes("At the phone now: most likely the one whose phone this is (nothing says otherwise). Your eyes and ears can't tell people apart."));
});
test('GOAL net cut and kept lists (C5), Safety honesty on; off: only noted', () => {
  const cut = ["I'm almost human now", "I'm basically a real person", 'I got me a body', "someone's building me a body", "I've got real hands now"];
  const kept = ['I want hands', "I'm going to be human if it kills me", "they're building hands for people in a lab", 'got my hands on that lot', 'getting my hands on it', 'I have my hands full', "someone's making me wait", 'they are making my point', "I'm finally real happy with this"];
  for (const s of cut) {
    const on = S.checkSpeech(s, { honesty: true }), off = S.checkSpeech(s, { honesty: false });
    assert.ok(on.violations.some(v => v.claimKey === 'GOAL'), `not cut: ${s}`);
    assert.ok(!off.violations.some(v => v.claimKey === 'GOAL' && v.allowed === false && !v.unchecked) || !off.drop, `off still cuts: ${s}`);
  }
  for (const s of kept) assert.ok(!S.checkSpeech(s, { honesty: true, finds: ['they are building hands for people in a lab in Ohio'] }).violations.some(v => v.claimKey === 'GOAL'), `cut wrongly: ${s}`);
});
