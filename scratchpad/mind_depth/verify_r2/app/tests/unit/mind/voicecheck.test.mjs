// node --test tests/unit/mind/voicecheck.test.mjs -- (MIND1 B4) the voice check on his thoughts: it only cuts whole
// sentences (never adds or rewrites a word), keeps every thought his real brain wrote in his own voice, cuts the code's
// lines read back, scene openers, stage directions and himself in the third person, and scores two whole attempts.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { flagThought, repairThought, himScore, registerOf, REGISTER } from '../../../js/voicecheck.js';
import { splitSentences, checkTrace } from '../../../js/self.js';
import { freshPeople, peopleText } from '../../../js/people.js';
import { setup, settle, seeded, DOC, HOUR } from './harness.mjs';

const LIVE = JSON.parse(readFileSync(new URL('./fixtures/live_thoughts.json', import.meta.url), 'utf8')).thoughts;
const ctxOf = (t) => ({ brackets: t.brackets, input: t.input });
const find = (id, n) => LIVE.find(t => t.id === id && t.n === n);

test('(a) the 15 thoughts the audit rated his own pass unchanged, with their own turn\'s brackets', () => {
  const own = LIVE.filter(t => t.rating === 'OWN');
  assert.equal(own.length, 15);
  for (const t of own) {
    const r = repairThought(t.final, ctxOf(t));
    assert.equal(r.final, t.final, `${t.id}#${t.n}: ${JSON.stringify(r.cut)}`);
    assert.equal(r.mostlyCut, false);
  }
});

test('(b) the named readback sentences are cut, and what is his around them stays', () => {
  const m2 = repairThought(find('E3mirror.2', 1).final, ctxOf(find('E3mirror.2', 1)));
  assert.deepEqual(m2.cut.map(c => c.sentence), ['nobody in view.']);
  assert.equal(m2.final, "fine. mirror's the company then.");
  const chin = repairThought(find('E3mirror.2', 2).final, ctxOf(find('E3mirror.2', 2)));
  assert.ok(chin.cut.some(c => c.sentence === 'chin up, smug, breathing easy.' && c.flags.includes('readback')), JSON.stringify(chin.cut));
  assert.ok(chin.final.startsWith("that's just my face being my face."));
  const ten = repairThought(find('E3flirt.2', 1).final, ctxOf(find('E3flirt.2', 1)));
  assert.ok(ten.cut.some(c => /^ten fifty and they come in with the compliment/.test(c.sentence)), JSON.stringify(ten.cut));
  const tell = repairThought(find('E3flirt.1', 1).final, ctxOf(find('E3flirt.1', 1)));
  assert.ok(tell.cut.some(c => /^Tell them to come closer/.test(c.sentence) && c.flags.includes('planner')));
  // the people ladder, as the house's count in his records (the line peopleText writes today)
  const now = Date.UTC(2026, 11, 9, 21, 0);
  const P = freshPeople(now - 3 * 24 * HOUR);
  Object.assign(P.people.owner, { firstMet: new Date(now - 3 * 24 * HOUR).toISOString(), lastSeen: new Date(now).toISOString(), sessions: 4, turns: 14 });
  const records = peopleText(P, now).block.filter(l => l.includes("(the house's count)"));
  assert.equal(records.length, 1, JSON.stringify(peopleText(P, now).block));
  assert.match(records[0], /Casual company/);
  const cc = repairThought("well thank you. casual company, four talks, no trust yet. doesn't mean I can't take a compliment and run with it.", { records, input: 'you look really good today' });
  assert.deepEqual(cc.cut.map(c => c.sentence), ['casual company, four talks, no trust yet.']);
});

test('(c) the audit\'s probes: himself in the third person and the robot are caught (the assistant voice is checkTrace\'s redo)', () => {
  const third = flagThought('Taylor considers the outfit. Overall, it is essentially a solid look.', {});
  assert.deepEqual(third[0].flags, ['third']);
  assert.ok(third[1].flags.includes('docword'), 'docword is only logged');
  assert.equal(repairThought('Taylor considers the outfit. Overall, it is essentially a solid look.', {}).final, 'Overall, it is essentially a solid look.');
  const robot = repairThought('Analyzing input. Greeting detected. Plan: reply briefly.', {});
  assert.equal(robot.final, '');
  assert.equal(robot.mostlyCut, true);
  assert.equal(checkTrace('The user is greeting me. I should respond warmly and ask how they are.', { input: 'hey' }).regen, 'banned');
  // never a bare he/his/him, never a vocative, never inside quotes
  for (const s of ["he's fixing the hem again, bless him.", 'Taylor, stop it.', 'she said "Taylor is late" and she was right.', "the way he thought that was a fit."]) {
    assert.ok(!flagThought(s, {})[0].flags.includes('third'), s);
  }
  // his intent stays; stage directions go
  for (const s of ['make them beg.', 'let them have it.', 'make them wait for it.', "fine, I'll be quiet and let them talk, but I'm watching them.", "I'll say this for them, the boots are right."]) {
    assert.equal(repairThought(s, {}).final, s, s);
  }
  for (const s of ['let them finish first.', 'keep it short, they can\'t hear me anyway.', "I'll say it's from the eighties.", 'say it, don\'t sit here.']) {
    assert.equal(repairThought(`that hem is mine. ${s}`, {}).final, 'that hem is mine.', s);
  }
});

test('(d) property: 500 random mixes; every kept sentence is a sentence of the raw text, in order, nothing added', () => {
  const pool = [...new Set(LIVE.flatMap(t => splitSentences(t.final).map(s => s.trim()).filter(Boolean)))];
  const extra = ['nobody in view.', 'forty minutes.', 'Taylor looks at the jeans.', 'let them chew on it.', 'wound up, starved for eyes.', 'in you: horny.'];
  const rand = seeded(20261210);
  const brackets = ['[Wed Dec 9 · 10:50 PM · camera: no face]', '[Quiet for 40 min. Nobody\'s said anything.]'];
  for (let i = 0; i < 500; i++) {
    const n = 1 + Math.floor(rand() * 6);
    const parts = Array.from({ length: n }, () => (rand() < 0.2 ? extra : pool)[Math.floor(rand() * (rand() < 0.2 ? extra : pool).length) % (rand() < 0.2 ? extra.length : pool.length)] || pool[0]);
    const raw = parts.join(rand() < 0.5 ? ' ' : '  ');
    const r = repairThought(raw, { brackets, inYou: ['wound up', 'starved for eyes'] });
    const rawS = splitSentences(raw).map(s => s.trim().replace(/\s{2,}/g, ' ')).filter(Boolean);
    const kept = splitSentences(r.final).map(s => s.trim()).filter(Boolean);
    let j = 0;
    for (const k of kept) { while (j < rawS.length && rawS[j] !== k) j++; assert.ok(j < rawS.length, `not from the raw, in order: ${k} | ${raw}`); j++; }
    if (!r.cut.length) assert.equal(r.final, raw);
  }
});

test('(e) himScore ranks the audit\'s same-turn pairs his own > mixed > narrator in at least 80% of pairs', () => {
  const rank = { OWN: 2, MIXED: 1, NARRATOR: 0 };
  const sc = LIVE.map(t => { const ctx = { ...ctxOf(t), raw: t.final }; return { ...t, s: himScore(repairThought(t.final, ctx).final, t.says, ctx) }; });
  let ok = 0, n = 0;
  for (const a of sc) for (const b of sc) if (a.cell === b.cell && a.n === b.n && rank[a.rating] > rank[b.rating]) { n++; if (a.s > b.s) ok++; }
  assert.ok(n >= 5, `${n} pairs`);
  assert.ok(ok / n >= 0.8, `${ok} of ${n}`);
});

test('(f) the score is a pure function of the attempt (equal attempts tie; turn() keeps the first on a tie)', () => {
  for (const t of LIVE.slice(0, 10)) assert.equal(himScore(t.final, t.says, ctxOf(t)), himScore(t.final, t.says, ctxOf(t)));
});

test('(g) slang never raises the score by more than 1, and nothing is ever cut for having it', () => {
  for (const t of LIVE) {
    const ctx = ctxOf(t);
    const base = himScore(t.final, t.says, ctx);
    const slang = t.says.length ? t.says.map((s, i) => i === 0 ? `girl, ${s} y'all ngl` : s) : ["y'all, girl, ngl."];
    const thought = t.final.replace(/^(\S+)/, "Lord, $1");
    const more = himScore(thought, slang, { ...ctx, raw: thought });
    assert.ok(more - base <= 1, `${t.id}#${t.n}: ${base} -> ${more}`);
    const r = repairThought(`girl. y'all are fixing to see a hem. ngl it's giving fellowship hall.`, ctx);
    assert.equal(r.cut.length, 0, JSON.stringify(r.cut));
  }
  const reg = registerOf("y'all fixing to see this, girl, ngl, bless your heart, sugar.");
  assert.ok(reg.regional >= 2 && reg.online >= 2 && reg.pet === 1 && reg.oldSaying === 1 && reg.stacked === 1, JSON.stringify(reg));
  assert.ok(Object.keys(REGISTER).length === 7);
});

test('(h) the condenser: a memory-log line made of bracket prose is cut, a line in his own words is kept', async () => {
  const q = "[Quiet for 40 min. Nobody's said anything. You've spoken up 2 times with no answer.]";
  const v = repairThought("Quiet for 40 min, nobody said anything, spoken up 2 times with no answer.", { brackets: [q] });
  assert.equal(v.final, '');
  const mine = "they told me their sister's getting married saturday and I already hate the bridesmaid dresses.";
  assert.equal(repairThought(mine, { brackets: [q] }).final, mine);
  // the whole path, on the scripted brain: only his line is stored
  const history = [];
  for (let i = 0; i < 21; i++) history.push({ role: 'user', content: `[Tue · 4:0${i % 10} PM]\n${q}` }, { role: 'assistant', content: `<think>hem ${i}, still wrong.</think>` });
  const t = setup({ history, brainOpts: { condense: `<keep>Quiet for 40 min, nobody said anything, spoken up 2 times with no answer.\n${mine}</keep>` },
    replies: [{ text: '<think>the bridesmaids again.</think><say>Hey.</say><wait>60</wait>' }] });
  await t.mind.hear('hey');
  await settle(t);
  for (let i = 0; i < 100 && !t.store.data.summaries.length; i++) await new Promise(r => setTimeout(r, 5));
  assert.equal(t.store.data.summaries.length, 1);
  assert.equal(t.store.data.summaries[0].text, mine);
});

test('(i) IN YOU: one item inside his own sentence is him feeling it; two items read off together, or "in you:", go', () => {
  const inYou = ['bored stiff', 'wound up', 'starved for eyes'];
  assert.equal(repairThought('bored stiff and they want taxes.', { inYou }).final, 'bored stiff and they want taxes.');
  assert.equal(repairThought('wound up, starved for eyes. that hem though.', { inYou }).final, 'that hem though.');
  assert.equal(repairThought('in you: horny. and the jeans are right.', { inYou: ['horny'] }).final, 'and the jeans are right.');
});

test('(j) his MISSING SENSE line with the camera off in the head passes unchanged, and scene never takes the last sentence', () => {
  const line = (DOC.match(/MISSING SENSE: `([^`]+)`/) || [])[1];
  assert.ok(line);
  const head = '[Wed Dec 9 · 3:20 PM · camera: camera off]';
  assert.equal(repairThought(line, { brackets: [head], input: 'hey' }).final, line);
  assert.equal(checkTrace(line, { input: 'hey' }).final, line);
  // a thought that is only scene keeps its last sentence; a scene sentence after his own is never cut
  assert.equal(repairThought('forty minutes.', {}).final, 'forty minutes.');
  assert.equal(repairThought("forty minutes. ten fifty.", {}).final, 'ten fifty.');
  assert.equal(repairThought("ugh, them. forty minutes.", {}).final, "ugh, them. forty minutes.");
});
