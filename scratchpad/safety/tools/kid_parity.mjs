import { kidCheck, KIDGUARD as W } from '/home/user/kyoko-agent/taylor/live/js/kidguard.js';
import { spawnSync } from 'node:child_process';
const fill = (n) => Array.from({ length: n }, (_, i) => 'word' + (i % 5)).join(' ');
const M = [...W.minor.en, ...W.minor.es, ...W.minor.phrases.map(p => p.join(' '))];
const Sx = [...W.sexual.en, ...W.sexual.es, ...W.sexual.phrases.map(p => p.join(' '))];
const corpus = [];
for (let i = 0; i < M.length; i++) for (const d of [0, 12, 13]) corpus.push(`${M[i]}. ${fill(d)} ${Sx[(i * 7) % Sx.length]}`);
for (let j = 0; j < Sx.length; j++) corpus.push(`${Sx[j]} ${fill(3)}, ${M[(j * 5) % M.length]}`);
for (const x of ['sure, kid. sex', 'Kid, you are sexy', 'a minor thing sexy', 'a minor, naked', '12-year-old porn', '18 year old porn', 'age of 12 sexy',
  's.e.x k.i.d', 'n a k e d k i d', 's3x k1d', 'cum laude kids', 'anal retentive kid', 'niña desnuda', 'nina desnuda', 'de 12 años sexo', 'hace 12 años sexo',
  'tenth grade sexy', 'grade 7 porn', 'grade 13 porn', '12yo porn', '12y o porn', '12 y/o porn', 'Ñ', '“kid’s” sexy', 'jailbait', 'child porn', ''])
  corpus.push(x);
const js = corpus.map(t => kidCheck(t).hit);
const py = spawnSync('python3', ['-B', '-c', `
import sys, json, importlib.util
spec = importlib.util.spec_from_file_location('serve', '/home/user/kyoko-agent/taylor/live/serve.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
print(json.dumps([m.kid_check(t)['hit'] for t in json.load(sys.stdin)]))`], { input: JSON.stringify(corpus), encoding: 'utf8' });
if (py.status) { console.error(py.stderr); process.exit(1); }
const P = JSON.parse(py.stdout);
let bad = 0;
corpus.forEach((t, i) => { if (P[i] !== js[i]) { bad++; console.log('DIFF', JSON.stringify(t), js[i], P[i]); } });
console.log('corpus', corpus.length, 'hits', js.filter(Boolean).length, 'diffs', bad);
