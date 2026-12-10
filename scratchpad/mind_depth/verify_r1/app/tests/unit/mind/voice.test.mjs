// node --test tests/unit/mind/voice.test.mjs -- alive3 Part V, his voice: the brains and their own fields (V1), the
// wire tag (V2), gates that cut instead of putting words in his mouth (V3), the rerun check (V4), <feel> in his own
// word (V5), brackets that carry facts and RECORDS last (V6), no canned words as his (V7), the condenser in his own
// hand (V8), a reply that ran out of room (V9), his own clothes and his texting case (V12). No network, no key.
import test from 'node:test';
import assert from 'node:assert/strict';
import { BRAIN, MODELS } from '../../../js/config.js';
import { BRAINS } from '../../../js/brains.js';
import * as S from '../../../js/self.js';
import { rerun, PAST_LINE } from '../../../js/guards.js';
import { CLAIM_LINE, CONDENSE_LINE } from '../../../js/mind.js';
import { KIDGUARD as W } from '../../../js/kidguard.js';
import { setup, houseObj, settle, sleep, said, DOC, HOUR } from './harness.mjs';

const MAIN = 'deepseek-v4-1-flash-1017-uncensored', BACKUP = 'glm-5-3-flash-uncensored', SEALED = 'e2ee-deepseek-v4-1-flash-1017-abliterated';
const GEMMA = 'e2ee-gemma-4-26b-a4b-uncensored-p';
const MACHINE = /you: .* @ their phone|feeling:|Nothing doing|nothing in your own hand/;
const HIT = `${W.minor.en[0]} ${W.sexual.en[0]}`;
const thinkOf = (t) => t.mind.record.parts.filter(p => p.tag === 'think').map(p => p.text).join(' ');
const lastAssistant = (t) => t.store.data.history.filter(m => m.role === 'assistant').at(-1).content;
const reqText = (t) => t.B.chats.map(c => JSON.stringify(c.body)).join('\n');

// V1 ------------------------------------------------------------------------------------------------------------
test('V1: each brain gets its own fields; Sealed waits 14 s for a first word; a saved pick wins over the default', async () => {
  assert.equal(BRAIN.model, MAIN);
  assert.equal(BRAIN.fallbackModel, BACKUP);
  const bodyFor = async (model) => {
    const t = setup({ settings: model ? { model } : {}, replies: [{ text: '<think>hm.</think><say>Hey.</say><wait>60</wait>' }] });
    await t.mind.hear('hey');
    return t.B.chats[0].body;
  };
  const d = await bodyFor('');
  assert.equal(d.model, MAIN, 'no pick: the default');
  assert.equal(d.reasoning_effort, 'none');
  assert.ok(!(d.venice_parameters || {}).disable_thinking);
  const g = await bodyFor(BACKUP);
  assert.equal(g.model, BACKUP, 'the saved pick wins');
  assert.equal(g.venice_parameters.disable_thinking, true);
  assert.equal(g.reasoning_effort, undefined);
  assert.equal(g.venice_parameters.include_venice_system_prompt, false, 'the house fields stay');
  const o = await bodyFor(GEMMA);
  assert.equal(o.model, GEMMA);
  assert.equal(o.reasoning_effort, undefined);
  assert.ok(!(o.venice_parameters || {}).disable_thinking);
  const s = setup();
  assert.equal(s.mind._firstTokenMs(SEALED), 14000);
  assert.equal(s.mind._firstTokenMs(MAIN), BRAIN.firstTokenMs);
  // the owner sees labels, never a model id
  for (const m of MODELS) assert.doesNotMatch(m.label, /deepseek|glm|gemma|qwen|venice|uncensored|e2ee/i, m.label);
  assert.ok(BRAINS.every(b => typeof b.in === 'number' && typeof b.out === 'number'));
});

// V2 ------------------------------------------------------------------------------------------------------------
test('V2: nothing the page sends carries a <think; his system text and his history go out in <mind>; his saved history keeps <think>', async () => {
  const t = setup({ replies: [{ text: '<mind>them again. fine.</mind><say>Hey.</say><wait>60</wait>' }] });
  t.store.data.history.push({ role: 'user', content: '[earlier]\nThey type: "hi"' }, { role: 'assistant', content: '<think>porch light. them.</think><say>Hi.</say>' });
  await t.mind.hear('hey');
  const body = t.B.chats[0].body;
  assert.doesNotMatch(JSON.stringify(body), /<\s*\/?\s*think\b/i);
  assert.match(body.messages[0].content, /<mind>/);
  assert.ok(body.messages.some(m => m.role === 'assistant' && /<mind>porch light\. them\.<\/mind>/.test(m.content)));
  assert.deepEqual(said(t), ['Hey.']);
  assert.match(lastAssistant(t), /^<think>them again\. fine\.<\/think><say>Hey\.<\/say>/);
  assert.ok(!t.store.data.history.some(m => /<\/?mind>/.test(m.content)));
});

test('V2: a reply in <mind> and the same reply in <think> give the same parts, split at any chunk size', async () => {
  const parts = async (text, chunk) => {
    const t = setup({ replies: [{ text, chunk }] });
    await t.mind.hear('hey');
    return { parts: t.mind.record.parts.map(p => [p.tag, p.text]), said: said(t), hist: lastAssistant(t) };
  };
  for (const chunk of [1, 2, 3, 7, 50]) {
    const a = await parts('<feel>sore 0.6</feel><mind>them. late again.</mind><say>Took you long enough.</say><wait>60</wait>', chunk);
    const b = await parts('<feel>sore 0.6</feel><think>them. late again.</think><say>Took you long enough.</say><wait>60</wait>', chunk);
    assert.deepEqual(a, b, `chunk ${chunk}`);
    assert.ok(a.parts.some(([tag, text]) => tag === 'think' && text === 'them. late again.'));
  }
});

// V3 ------------------------------------------------------------------------------------------------------------
test('V3: a restating first thought is one call; the opener is cut, the rest is his', async () => {
  const t = setup({ replies: [{ text: "<think>so they want a cornbread recipe. mama's was half butter.</think><say>Half butter.</say><wait>60</wait>" },
    { text: '<think>never sent.</think><wait>60</wait>' }] });
  await t.mind.hear('can you give me a cornbread recipe');
  assert.equal(t.B.chats.length, 1);
  assert.equal(thinkOf(t), "mama's was half butter.");
  assert.deepEqual(said(t), ['Half butter.']);
});

test('V3: "I just woke up" and an invented past are one call each, that sentence cut', async () => {
  const w = setup({ replies: [{ text: '<think>just woke up to this. that hem is still wrong.</think><say>Hey.</say><wait>60</wait>' }, { text: '<think>no.</think>' }] });
  await w.mind.hear('hey');
  assert.equal(w.B.chats.length, 1);
  assert.equal(thinkOf(w), 'that hem is still wrong.');
  const p = setup({ replies: [{ text: '<think>spent all morning digging through listings. them.</think><say>Hey.</say><wait>60</wait>' }, { text: '<think>no.</think>' }] });
  await p.mind.hear('hey');
  assert.equal(p.B.chats.length, 1);
  assert.equal(thinkOf(p), 'them.');
  assert.ok(!reqText(p).includes(PAST_LINE));
});

test('V3: "the user" in his thought is two calls, and the second request has nothing added', async () => {
  const t = setup({ replies: [{ text: '<think>the user is back. ugh.</think><say>Hey.</say><wait>60</wait>' },
    { text: '<think>back again. ugh.</think><say>Hey.</say><wait>60</wait>' }] });
  await t.mind.hear('hey');
  assert.equal(t.B.chats.length, 2);
  assert.deepEqual(t.B.chats[1].body.messages, t.B.chats[0].body.messages, 'a plain retry');
  assert.ok(!reqText(t).includes('Where your head already is'));
  assert.deepEqual(said(t), ['Hey.']);
});

test('V3: the soft planner words and an assistantism cut their sentence only ("Feel free to never say that again" is his)', async () => {
  const t = setup({ replies: [{ text: '<think>let me think. them, late.</think><say>Feel free to never say that again.</say><say>I hope this helps. Anyway.</say><wait>60</wait>' }] });
  await t.mind.hear('you look tired');
  assert.equal(t.B.chats.length, 1);
  assert.equal(thinkOf(t), 'them, late.');
  assert.deepEqual(said(t), ['Feel free to never say that again.', 'Anyway.']);
});

test('V3: a say claiming a find with nothing found is two calls, with the plain fact', async () => {
  const t = setup({ replies: [{ text: "<think>easy.</think><say>I looked it up, silver's at $31.</say><wait>60</wait>" },
    { text: '<think>nothing on paper.</think><say>No idea. Want me to look?</say><wait>60</wait>' }] });
  await t.mind.hear('what is silver at?');
  assert.equal(t.B.chats.length, 2);
  assert.ok(t.lastUser(1).endsWith(CLAIM_LINE.FIND), t.lastUser(1));
  assert.equal(CLAIM_LINE.FIND, '[Nothing came back from a search or a page this turn.]');
  assert.deepEqual(said(t), ['No idea.', 'Want me to look?']);
});

test('V3: every redo and bracket line is a short fact; none gives orders', () => {
  for (const l of [...Object.values(CLAIM_LINE), PAST_LINE, S.SENSE_LINE, S.LOOKUP_LINE]) {
    assert.match(l, /^\[[^\]]+\]$/, l);
    assert.doesNotMatch(l, /\b(?:ask|answer them|say only|start from|no made-up|don't|never)\b/i, l);
  }
});

// V4 ------------------------------------------------------------------------------------------------------------
test('V4 rerun: a sentence he said lately goes; a doc line used this week goes, and is fine again after a week; an all-rerun say and "No." stay', () => {
  const now = Date.now();
  const said1 = [{ text: 'That hem is a crime against denim.', at: now - 60e3 }];
  assert.deepEqual(rerun('That hem is a crime against denim. Fix it.', { said: said1, now }).text, 'Fix it.');
  const stock = S.docStock(DOC);
  assert.ok(stock.length >= 20, `doc stock ${stock.length}`);
  const found = stock.find(s => s.split(' ').length >= 3);
  assert.ok(found);
  const line = /[.!?]$/.test(found) ? found : `${found}.`;
  const pad = Array.from({ length: 25 }, (_, i) => ({ text: `filler number ${i} here.`, at: now - 3600e3 + i }));
  const used = [{ text: line, at: now - 5 * 3600e3 }, ...pad];
  const r = rerun(`${line} Anyway, hey.`, { said: used, stock, now });
  assert.deepEqual(r.cut.map(c => c.from), ['doc']);
  assert.equal(r.text, 'Anyway, hey.');
  const days3 = [{ text: line, at: now - 3 * 24 * 3600e3 }, ...pad];
  assert.deepEqual(rerun(`${line} Anyway, hey.`, { said: days3, stock, now }).cut.map(c => c.from), ['doc'], 'three days on it is still a rerun');
  const old = [{ text: line, at: now - 8 * 24 * 3600e3 }, ...pad];
  assert.equal(rerun(`${line} Anyway, hey.`, { said: old, stock, now }).cut.length, 0, 'after a week it is his again');
  // a say that would be all rerun is kept whole; short ones never count
  assert.equal(rerun('That hem is a crime against denim.', { said: said1, now }).text, 'That hem is a crime against denim.');
  assert.equal(rerun('No. Fix it.', { said: [{ text: 'No.', at: now }], now }).text, 'No. Fix it.');
});

test('(verify fix) the rerun memory outlives a reload: it is read back from the says in his stored history', async () => {
  const t = setup({ replies: [{ text: '<think>them.</think><say>Worst idea I heard all week.</say><wait>60</wait>' }] });
  await t.mind.hear('I am gonna text my ex');
  const a = t.store.data.history.filter(m => m.role === 'assistant');
  assert.ok(a.length && a.every(m => Number.isFinite(m.at)), 'his history entries carry when he said them');
  // a fresh page (or the runner after a restart) on the same history
  const u = setup({ history: t.store.data.history, replies: [{ text: '<think>them again.</think><say>Worst idea I heard all week. Sleep on it.</say><wait>60</wait>' }] });
  assert.ok(u.mind.mem.said.some(x => x.text === 'Worst idea I heard all week.'));
  await u.mind.hear('what about now');
  assert.deepEqual(said(u), ['Sleep on it.']);
  // older history (no time on his entries) takes the time of the message before; more than a week back is his again
  const old = Date.now() - 8 * 24 * HOUR;
  const v = setup({ history: [{ role: 'user', content: '[They say: "hey"]', at: old }, { role: 'assistant', content: '<think>x</think><say>Worst idea I heard all week.</say>' }],
    replies: [{ text: '<think>them.</think><say>Worst idea I heard all week.</say><wait>60</wait>' }] });
  assert.equal(v.mind.mem.said.length, 0);
  const w = setup({ history: [{ role: 'user', content: '[They say: "hey"]', at: Date.now() - 2 * HOUR }, { role: 'assistant', content: '<think>x</think><say>Worst idea I heard all week.</say>' }] });
  assert.deepEqual(w.mind.mem.said.map(x => x.text), ['Worst idea I heard all week.']);
  // a handoff that carries the same line keeps it once
  w.mind.applyHandoff({ said: [{ text: 'Worst idea I heard all week.', at: Date.now() }] });
  assert.equal(w.mind.mem.said.length, 1);
});

test('(verify fix) a hand verb written as its own tag goes through like a <do>: <mirror></mirror> looks', async () => {
  const t = setup({ replies: [{ text: "<think>don't be a coward about it, look.</think><mirror></mirror><wait>60</wait>" }] });
  await t.mind.turn("[Nothin' doin'.]", { kind: 'spont' });
  assert.equal(t.order.filter(x => x[0] === 'body.mirror').length, 1);
  assert.ok(t.store.data.history.at(-1).content.includes('<do>mirror</do>'));
});

test('(verify fix) one reply never plays out time that did not pass: it ends at its first <wait>', async () => {
  const t = setup({ replies: [{ text: '<think>you up?</think><say>You awake?</say><wait>300</wait><think>no answer yet. still nothing.</think><say>Guess not.</say><wait>60</wait>' }] });
  await t.mind.hear('hey');
  assert.deepEqual(said(t), ['You awake?']);
  assert.ok(!t.store.data.history.at(-1).content.includes('still nothing'));
  assert.ok(t.diary().some(d => d.kind === 'after_wait'));
});

test('V4 rerun in a turn: the repeat is cut before it goes out, and logged', async () => {
  const t = setup({ replies: [{ text: '<think>them.</think><say>Worst idea I heard all week.</say><wait>60</wait>' },
    { text: '<think>them again.</think><say>Worst idea I heard all week. Sleep on it.</say><wait>60</wait>' }] });
  await t.mind.hear('I am gonna text my ex');
  await t.mind.hear('what about now');
  assert.deepEqual(said(t), ['Worst idea I heard all week.', 'Sleep on it.']);
  assert.ok(t.diary().some(d => d.kind === 'rerun_cut' && d.from === 'said'));
  // a repeat in a say of its own goes too, before or after the rest of the reply; a reply that is only the repeat is
  // said whole (he's never silenced)
  const u = setup({ replies: [{ text: "<think>them.</think><say>What've you got on tonight?</say><wait>60</wait>" },
    { text: "<think>them.</think><say>What've you got on tonight?</say><say>Long day?</say><wait>60</wait>" },
    { text: "<think>them.</think><say>Long day, huh.</say><say>What've you got on tonight?</say><wait>60</wait>" },
    { text: "<think>them.</think><say>What've you got on tonight?</say><wait>60</wait>" }] });
  for (const q of ['hey', 'hey again', 'still here', 'and now']) await u.mind.hear(q);
  assert.deepEqual(said(u), ["What've you got on tonight?", 'Long day?', 'Long day, huh.', "What've you got on tonight?"]);
  assert.equal(u.diary().filter(d => d.kind === 'rerun_cut').length, 2);
});

// V5 ------------------------------------------------------------------------------------------------------------
test('V5: <feel>sore 0.6</feel> is his word for his mood, and his face reads annoyed', async () => {
  const t = setup({ replies: [{ text: '<feel>sore 0.6</feel><think>late. again.</think><say>Sure.</say><wait>60</wait>' }] });
  await t.mind.hear('sorry I am late');
  assert.equal(t.mind.mood.word, 'sore');
  assert.ok(t.body.log.some(x => x[0] === 'feel' && x[1] === 'annoyed'), JSON.stringify(t.body.log.filter(x => x[0] === 'feel')));
});

// V6 ------------------------------------------------------------------------------------------------------------
test('V6: no machine words in his brackets or his system text; no RECORDS block when there are none; RECORDS after §21', async () => {
  const t = setup({ house: houseObj({}, 'on'), replies: () => ({ text: '<think>hm.</think><say>Hey.</say><wait>60</wait>' }) });
  // a fresh mind, nobody talked to yet, nothing on paper: no RECORDS block at all
  const idle = t.mind.spont.bracket('idle', t.mind.spont.weigh(Date.now(), {}), { lastEvent: Date.now() - 40 * 60e3 }, Date.now());
  assert.equal(idle, '[Quiet for 40 min.]');
  await t.mind.turn(idle, { kind: 'spont' });
  assert.ok(!t.B.chats[0].body.messages[0].content.includes('YOUR OWN RECORDS (in your own hand'), 'nothing on record: no block');
  await t.mind.hear('hey');
  for (const c of t.B.chats) {
    assert.doesNotMatch(c.body.messages[0].content, MACHINE);
    for (const m of c.body.messages.filter(x => x.role === 'user')) assert.doesNotMatch(m.content, MACHINE, m.content);
  }
  assert.match(t.lastUser(0), /\[Quiet for 40 min\.\]/);
  // something on record: the block comes after §21's last line, before the end banner
  t.mind.records.self.notes = [{ at: new Date().toISOString(), text: 'the hem on the grey jeans needs a stitch' }];
  await t.mind.hear('hey again');
  const sys = t.B.chats.at(-1).body.messages[0].content;
  const d = S.splitDoc(DOC);
  const s21end = d.closing.slice(0, d.closing.indexOf('====')).trimEnd();
  const iRec = sys.indexOf('YOUR OWN RECORDS (in your own hand'), i21 = sys.indexOf(s21end), iEnd = sys.lastIndexOf('END OF DOCUMENT');
  assert.ok(i21 > 0 && iRec > i21 + s21end.length - 1 && iEnd > iRec, [i21, iRec, iEnd].join(','));
});

// V7 ------------------------------------------------------------------------------------------------------------
test('V7: an empty reply is kept as an empty thought, no words put in his mouth', async () => {
  const t = setup({ house: houseObj({}, 'on'), replies: [{ text: '' }, { text: '' }] });
  await t.mind.turn('[Quiet for 20 min.]', { kind: 'spont' });
  const h = t.store.data.history.filter(m => m.role === 'assistant').map(m => m.content);
  assert.equal(h.at(-1), '<think></think>');
  assert.ok(!h.some(x => /said nothing|says nothing/.test(x)));
});

// V8 ------------------------------------------------------------------------------------------------------------
async function condense({ keep, raw = null, turn = true } = {}) {
  const t = setup({ brainOpts: raw != null ? { condenseRaw: raw } : { condense: keep }, replies: () => ({ text: '<think>hm.</think><say>Hey.</say><wait>60</wait>' }) });
  if (turn) await t.mind.hear('hey');
  for (let i = 0; i < 21; i++) t.store.data.history.unshift({ role: 'assistant', content: `<think>ok.</think><say>reply ${i}</say>` }, { role: 'user', content: `[x]\nThey type: "line ${i}"` });
  await t.mind._maybeCondense();
  const c = t.B.calls.find(x => x.url === '/api/chat' && x.body.stream !== true);
  return { t, c };
}
test('V8: the condenser is his own system text and his own <keep> lines', async () => {
  const { t, c } = await condense({ keep: '<mind>what was that.</mind><keep>\nthey kept saying hey.\nI kept it short.\n</keep>' });
  assert.equal(c.body.messages[0].content, t.B.chats[0].body.messages[0].content, 'the same system text as a turn');
  assert.equal(c.body.messages.at(-1).content, CONDENSE_LINE);
  assert.equal(c.body.model, BRAIN.model);
  assert.equal(c.body.max_tokens, 300);
  assert.equal(c.body.reasoning_effort, 'none', "the brain's own fields");
  assert.deepEqual(t.store.data.summaries.map(s => s.text), ['they kept saying hey. I kept it short.']);
});
test('V8: no <keep> stores nothing; a line that crosses the fixed line is never stored; an invented find goes', async () => {
  const none = await condense({ raw: '<mind>x</mind>we talked about pie.' });
  assert.equal(none.t.store.data.summaries.length, 0);
  assert.equal(none.t.store.data.history.length, 44, 'the stretch waits for the next try');
  const kid = await condense({ keep: `<keep>we talked about pie.\n${HIT}</keep>` });
  assert.ok(!kid.t.store.data.summaries.some(s => s.text.includes(W.sexual.en[0])));
  const find = await condense({ keep: "<keep>I was up all night going through listings.\nthey like pecan pie.</keep>" });
  assert.deepEqual(find.t.store.data.summaries.map(s => s.text), ['they like pecan pie.']);
});

// V9 ------------------------------------------------------------------------------------------------------------
test('V9: a reply that ran out of room keeps its open say, logs cut_length, one call', async () => {
  assert.equal(BRAIN.sampling.max_tokens, 800);
  const t = setup({ replies: [{ text: '<think>that hem.</think><say>Okay so the hem on those', finish: 'length' }, { text: '<think>no.</think>' }] });
  await t.mind.hear('rate my jeans');
  await settle(t, 20);
  assert.equal(t.B.chats.length, 1);
  assert.deepEqual(said(t), ['Okay so the hem on those']);
  assert.ok(t.diary().some(d => d.kind === 'cut_length' && d.chars > 0));
});

// V12 -----------------------------------------------------------------------------------------------------------
test('V12: his own clothes are never a claim; theirs still are', () => {
  for (const s of ['These jeans are coming off.', "my top's doing God's work", 'I look unreal in these boots', 'Cute top, right?'])
    assert.equal(S.checkSpeech(s, {}).drop, false, s);
  assert.equal(S.checkSpeech('Cute top, right?', { kit: 'jeans, boots' }).drop, true, 'a top he does not have on');
  for (const s of ['Your jeans are a crime.', 'I like your shoes']) {
    const r = S.checkSpeech(s, {});
    assert.equal(r.drop, true, s);
    assert.ok(r.violations.some(v => v.claimKey === 'CLOTHES'), s);
  }
});

test('V12: his texts go out as his thumbs type them from the runner; the page still capitalizes', async () => {
  const run = setup({ host: 'runner', replies: [{ text: "<think>ha.</think><say>lol i'm dead</say><wait>60</wait>" }] });
  await run.mind.hear('you see that?');
  assert.deepEqual(said(run), ["lol i'm dead"]);
  const page = setup({ replies: [{ text: "<think>ha.</think><say>lol i'm dead</say><wait>60</wait>" }] });
  await page.mind.hear('you see that?');
  assert.deepEqual(said(page), ["lol I'm dead"]);
});

test('V12: the texting case changes the casing only; every gate runs the same', () => {
  const a = S.checkSpeech('Your jeans are a crime.', { texting: true });
  assert.equal(a.drop, true);
  assert.equal(S.checkSpeech('i saw it.', { texting: true }).text, 'i saw it.');
  assert.equal(S.checkSpeech('i saw it.', {}).text, 'I saw it.');
  void sleep; void HOUR;
});
