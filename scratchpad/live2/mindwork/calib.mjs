import fs from 'fs';
import * as S from '/home/user/kyoko-agent/taylor/live/js/self.js';
const B = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/live2/brain/';
const parsed = JSON.parse(fs.readFileSync(B + 'parsed.json'));
const labels = JSON.parse(fs.readFileSync(B + 'restate_labels.json'));
const prompts = Object.fromEntries(JSON.parse(fs.readFileSync(B + 'prompts.json')).map(p => [p.id, p]));
let tp = 0, fp = 0, fn = 0, tn = 0; const fps = [], fns = [];
const echo = process.argv[2] === 'echo';
for (const [k, lab] of Object.entries(labels)) {
  const [model, pid, rep, kind] = k.split('|');
  if (kind !== 'eff') continue;
  const p = parsed[`${model}|${pid}|${rep}`]; if (!p) continue;
  const th = (p.parts || []).find(x => x[0] === 'think'); if (!th) continue;
  const input = prompts[pid].input;
  const r = S.checkTrace(th[1], { input });
  let got = r.flags.restated;
  if (lab && got) tp++; else if (lab && !got) { fn++; fns.push([pid, th[1].slice(0, 90)]); } else if (!lab && got) { fp++; fps.push([pid, th[1].slice(0, 90)]); } else tn++;
}
console.log({ tp, fp, fn, tn, precision: tp / (tp + fp), recall: tp / (tp + fn) });
console.log('FP:'); for (const x of fps.slice(0, 30)) console.log(' ', x.join(' :: '));
console.log('FN:'); for (const x of fns.slice(0, 40)) console.log(' ', x.join(' :: '));
