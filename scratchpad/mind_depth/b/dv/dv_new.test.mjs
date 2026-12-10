// node --test tests/unit/mind/doc_voice.test.mjs -- (MIND1 B1) his identity file teaches his voice, not a planner's:
// (a) no example thought or line in §5-A, §9, §11, §14 hands the next move back ("make them", "let them", "say it
// slower/again"); (b) none of grandma's similes; (c) every §5-A and §14 thought passes checkTrace and the voice check
// unchanged, with "hey" and with nothing, under a head of the old kind; (d) four or more calibration lines carry a
// regional, online, home or femboy marker and none stacks more than two; (e) no thinking example opens on a frame;
// (f) a flirt example says what he wants in plain words; (g) every "## " header and rule line as before
// (fixtures/doc_headers.json, taken from the file before the depth pass).
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { checkTrace } from '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/lanes/MIND1/app/js/self.js';
import { repairThought, registerOf } from '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/lanes/MIND1/app/js/voicecheck.js';

const DOC = readFileSync('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/mind_depth/b/Taylor_ID.new.txt', 'utf8');
const PIN = JSON.parse(readFileSync(new URL('file:///tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/lanes/MIND1/app/tests/unit/mind/fixtures/doc_headers.json', import.meta.url), 'utf8'));
const LINES = DOC.split('\n');

// a section's lines, from its "## " header to the next one
function section(id) {
  const i = LINES.findIndex(l => l.startsWith(`## ${id}. `));
  assert.ok(i >= 0, id);
  const j = LINES.findIndex((l, k) => k > i && l.startsWith('## '));
  return LINES.slice(i + 1, j < 0 ? undefined : j);
}
const ticks = (l) => [...l.matchAll(/`([^`]{3,})`/g)].map(m => m[1]);
const quotes = (l) => [...l.matchAll(/"([^"]{3,})"/g)].map(m => m[1]);
// the example thoughts: backticked text on a Thinking:/calibration/"in your words" line (as mind_audit's check reads them)
const thoughts = (lines) => lines.filter(l => /Thinking:|^- [A-Z]|in your words/.test(l)).flatMap(ticks);
const HANDBACK = /\b(?:make them|let them)\b|\bsay (?:it|that|more)\b.*\b(?:slower|again)\b/i;

test('(a) nothing in his examples hands the next move back', () => {
  for (const id of ['5-A', '9', '11', '14']) {
    for (const l of section(id)) for (const s of [...ticks(l), ...quotes(l)]) assert.doesNotMatch(s, HANDBACK, `§${id}: ${s}`);
  }
});

test("(b) grandma's similes are gone", () => {
  for (const w of ['sewing machine', 'homemade soap', 'crooked as a question mark', "hens' teeth"]) assert.ok(!DOC.includes(w), w);
});

test('(c) every §5-A and §14 thought passes checkTrace and the voice check unchanged', () => {
  const all = [...thoughts(section('5-A')), ...thoughts(section('14'))];
  assert.ok(all.length >= 25, String(all.length));
  for (const t of all) {
    const cam = /camera's off|can't see/.test(t) ? 'camera off' : "they're here, right up close";
    const head = `[10:15 PM, Tuesday night · camera: ${cam} · ears on · voice on]`;
    for (const input of ['hey', '']) {
      const r = checkTrace(t, { input, isFirst: true });
      assert.equal(r.final, t, `checkTrace (${JSON.stringify(input)}): ${t}`);
      const v = repairThought(t, { brackets: [head], records: [], recent: [] });
      assert.equal(v.final, t, `voice check: ${t} ${JSON.stringify(v.flags)}`);
    }
  }
});

test('(d) calibration: four or more lines with his markers, none stacked past two', () => {
  const i = LINES.findIndex(l => l.startsWith('CALIBRATION, BY LOAD'));
  const cal = [];
  for (let k = i + 1; k < LINES.length && LINES[k].startsWith('- '); k++) cal.push(...ticks(LINES[k]));
  assert.ok(cal.length >= 17, String(cal.length));
  let marked = 0;
  for (const t of cal) {
    const r = registerOf(t);
    // register markers are the speech ones (regional, online, pet names, old sayings), as the voice check's stacked count
    const n = r.regional + r.online + r.pet + r.oldSaying;
    assert.ok(n <= 2 && !r.stacked, `${n} markers: ${t}`);
    if (r.regional + r.online + r.home + r.femboy > 0) marked++;
  }
  assert.ok(marked >= 4, String(marked));
});

// §14 GONE OFF THEM's `them again. still got the receipt…` is his cold read of somebody with a receipt on file, not an
// arrival frame; B1 edits D1-D11 only, so it stays as it is and is put to the owner (mind_depth/BUILD_B.md, OWNER choices)
const KNOWN = new Set(['them again. still got the receipt from last time. three words, tops.']);
test('(e) no thinking example opens on a frame', () => {
  const FRAME = /^(?:them\b|they're (?:back|here)\b|back again\b|there they are\b|\d{1,2}(?::\d\d)?\s*(?:am|pm)?\b|it's \d|camera\b|on camera\b|nobody in view\b|no face\b|face\b|quiet for\b)/i;
  for (const t of thoughts(LINES)) if (!KNOWN.has(t)) assert.doesNotMatch(t, FRAME, t);
  for (const t of KNOWN) assert.ok(section('14').some(l => l.includes(t)), 'the one known line is where it was');
});

test('(f) a flirt example says what he wants, plainly', () => {
  const q = section('11').flatMap(quotes);
  assert.ok(q.some(s => /\b(?:I want|I've been wanting|wanting your)\b/i.test(s)), q.join(' | '));
});

test('(g) every "## " header and every rule line is byte for byte as before', () => {
  assert.deepEqual(LINES.filter(l => l.startsWith('## ')), PIN.headers);
  assert.equal(PIN.headers.length, 25);
  assert.deepEqual(LINES.filter(l => /^[-=]{20,}$/.test(l)), PIN.ruleLines);
});
