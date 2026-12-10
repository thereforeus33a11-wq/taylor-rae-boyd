// Feed each raw reply through the app's real parser (Mind._stream in js/mind.js) as a chunked SSE stream,
// and record exactly what the app would act on.  node parse_app.mjs IN.json OUT.json
import { Mind } from '/home/user/kyoko-agent/taylor/live/js/mind.js';
import fs from 'fs';

const [, , inPath, outPath] = process.argv;
const results = JSON.parse(fs.readFileSync(inPath, 'utf8'));
const sse = (text, chunk = 7) => {
  const parts = []; for (let i = 0; i < text.length; i += chunk) parts.push(text.slice(i, i + chunk));
  const body = parts.map(p => `data: ${JSON.stringify({ choices: [{ delta: { content: p } }] })}\n\n`).join('') + 'data: [DONE]\n\n';
  return new Response(body);
};
const out = {};
for (const [key, r] of Object.entries(results)) {
  const said = [], acts = [];
  const m = new Mind({ store: { data: {}, log() {} }, life: { s: {}, isEmergency: () => false }, voice: { say: t => said.push(t) },
    body: {}, eyes: {}, ears: {}, ui: {}, settings: {}, persona: '' });
  m._act = (tag, body) => acts.push([tag, body]);
  const waits = [];
  m._setWait = s => waits.push(s);
  const rec = { parts: [] };
  let gotWait = false;
  try { gotWait = await m._stream(sse(r.content || ''), rec, m.turnId); } catch (e) { acts.push(['ERROR', String(e)]); }
  out[key] = { said, acts, waits, gotWait, parts: rec.parts.map(p => [p.tag, p.text]) };
}
fs.writeFileSync(outPath, JSON.stringify(out, null, 1));
console.log('parsed', Object.keys(out).length);
