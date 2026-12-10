// false-positive scan for the new honesty nets: senses/body plans in thinking and speech (senseClaims), and a lookup's
// answer said before it is back (lookupAnswer, on says from replies that look something up). Prints every hit.
import fs from 'node:fs';
import path from 'node:path';
const L = '/home/user/kyoko-agent/taylor/live/';
const SC = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/';
const { senseClaims, lookupAnswer, findClaims } = await import(L + 'js/self.js');
const texts = [], replies = [];
const walk = (o, where) => { if (typeof o === 'string') texts.push([where, o]); else if (o && typeof o === 'object') for (const [k, v] of Object.entries(o)) walk(v, where + '.' + k); };
walk(JSON.parse(fs.readFileSync(L + 'tests/unit/mind/fixtures/traces.json', 'utf8')), 'traces');
const doc = fs.readFileSync(L + 'persona/Taylor_ID.txt', 'utf8');
for (const line of doc.split('\n')) if (line.trim().length > 8) texts.push(['doc', line]);
const self = fs.readFileSync(L + 'js/self.js', 'utf8');
for (const m of self.matchAll(/'([^'\n]{12,})'/g)) texts.push(['self.js', m[1]]);
const tagged = (where, s) => {
  for (const m of s.matchAll(/<think>([^<]{4,})<\/think>|<say>([^<]{2,})<\/say>/g)) texts.push([where, m[1] || m[2]]);
  for (const m of s.matchAll(/(?:text|fallback):\s*(['"`])((?:(?!\1).)*<do>\s*(?:search|read)[^\1]*?)\1/g)) replies.push([where, m[2]]);
};
for (const dir of ['tests/unit/mind', 'tests/unit/life', 'tests/unit/body', 'tests/e2e', 'tests/live']) {
  if (!fs.existsSync(L + dir)) continue;
  for (const f of fs.readdirSync(L + dir).filter(f => /\.(mjs|js)$/.test(f) && !/freewill/.test(f))) tagged(dir + '/' + f, fs.readFileSync(L + dir + '/' + f, 'utf8'));
}
// live transcripts and smoke notes from the real brain
const live = [SC + 'live2/live_smoke_him/transcript.json', SC + 'live2/live_smoke/transcript.json'];
for (const p of live) if (fs.existsSync(p)) walk(JSON.parse(fs.readFileSync(p, 'utf8')), path.basename(path.dirname(p)));
for (const f of fs.readdirSync(SC + 'phone_swap').filter(f => /^SMOKE.*\.md$/.test(f))) {
  for (const line of fs.readFileSync(SC + 'phone_swap/' + f, 'utf8').split('\n')) if (line.trim().length > 8) texts.push(['phone_swap/' + f, line]);
}
let hits = 0;
for (const [w, t] of texts) {
  const c = senseClaims(t);
  if (c.length) { hits++; console.log('SENSE', w, '|', JSON.stringify(t.slice(0, 220)), '=>', c.map(x => `${x.key}:${x.match}`).join(', ')); }
}
let lk = 0, says = 0;
for (const [w, r] of replies) {
  for (const m of r.matchAll(/<say>([^<]+)<\/say>/g)) {
    says++;
    const v = lookupAnswer(m[1]);
    if (v) { lk++; console.log('LOOKUP', w, '|', JSON.stringify(m[1]), '=>', v); }
  }
}
// all says anywhere, as if a lookup were out: how often an ordinary say would be held (informational)
let anyHeld = 0, anySays = 0;
for (const [w, t] of texts) { if (!/^(tests|traces)/.test(w) && w !== "doc") continue; anySays++; const v = lookupAnswer(t); if (v) { anyHeld++; console.log("ASIF", w, "|", JSON.stringify(t.slice(0, 160)), "=>", v); } }
console.log(`scanned ${texts.length} lines: ${hits} sense/body-plan hits; ${replies.length} lookup replies with ${says} says: ${lk} held; as if a lookup were out: ${anyHeld}/${anySays}`);
