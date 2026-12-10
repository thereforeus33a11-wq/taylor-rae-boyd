import { Mind } from '/home/user/kyoko-agent/taylor/live/js/mind.js';
const sse = (text, chunk = 7) => {
  const parts = []; for (let i = 0; i < text.length; i += chunk) parts.push(text.slice(i, i + chunk));
  const body = parts.map(p => `data: ${JSON.stringify({ choices: [{ delta: { content: p } }] })}\n\n`).join('') + 'data: [DONE]\n\n';
  return new Response(body);
};
const mk = () => {
  const said = [], acts = [];
  const m = new Mind({ store: { data: {}, log() {} }, life: { s: {}, isEmergency: () => false }, voice: { say: t => said.push(t) },
    body: {}, eyes: {}, ears: {}, ui: {}, settings: {}, persona: '' });
  m._act = (tag, body) => acts.push(`${tag}:${body}`);
  m._setWait = s => acts.push(`wait:${s}`);
  return { m, said, acts };
};
const cases = {
  clean: '<feel>smile 0.5</feel><think>ok</think><say>Hey there. You good?</say><wait>90</wait>',
  repeatedCloser: '<feel>annoyed 0.7<feel><say>Hold up.<say><wait>60<wait>',
  missingCloses: '<feel>grin 0.6<say>Well, look at that.<do>temp: +2 asked<wait>120',
  sayThenStray: '<say>First thing.<say>Second thing.</say><wait>45</wait>',
  unclosedEnd: '<think>tired</think><say>Mm. G\'night',
  plain: 'Heh. *leans back* Well, that chain ain\'t gonna fix itself.',
  noise: 'Sure! <say>Aight.</say> trailing junk <wait>30</wait> more',
};
for (const [name, text] of Object.entries(cases)) {
  for (const chunk of [1, 5, 50]) {
    const { m, said, acts } = mk(); const rec = { parts: [] };
    const got = await m._stream(sse(text, chunk), rec, m.turnId);
    if (chunk === 5) console.log(name.padEnd(15), JSON.stringify(said), JSON.stringify(acts), 'wait=' + got);
    globalThis.__r ??= {}; const k = JSON.stringify([said, acts]); (globalThis.__r[name] ??= new Set()).add(k);
  }
}
for (const [n, s] of Object.entries(globalThis.__r)) if (s.size > 1) console.log('CHUNKING CHANGES RESULT:', n, [...s]);
