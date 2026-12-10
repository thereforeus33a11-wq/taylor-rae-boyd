// lists string literals in js/*.js (not comments) with dialect or she/her
import fs from 'node:fs';
const dir = process.argv[2];
const RE = /\b[a-z]+in'(?![a-z])|\b(ye|ya|purty|nothin|somethin|ain't|'em|y'all|fixin')\b|\b(she|her|hers|herself|She|Her)\b/;
for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.js'))) {
  const src = fs.readFileSync(dir + '/' + f, 'utf8');
  const lines = src.split('\n');
  lines.forEach((l, i) => {
    const code = l.replace(/^\s*\/\/.*$/, '').replace(/\s\/\/ .*$/, '');
    // crude: only text inside quotes/backticks
    const strs = code.match(/'(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*"|`(?:[^`\\]|\\.)*`/g) || [];
    for (const s of strs) if (RE.test(s) && !/RegExp|\\\\b|\(\?:/.test(s)) { console.log(`${f}:${i + 1}: ${s.slice(0, 150)}`); }
  });
}
