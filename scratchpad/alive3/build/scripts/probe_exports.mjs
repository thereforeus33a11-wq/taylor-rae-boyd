const root = process.argv[2];
for (const f of ['mind.js','self.js','life.js','guards.js']) {
  let M; try { M = await import(root + '/js/' + f); } catch (e) { console.log(f, 'IMPORT FAIL', e.message); continue; }
  const out = [];
  for (const [k, v] of Object.entries(M)) {
    const t = typeof v;
    if (t === 'string') out.push(k + ':str');
    else if (t === 'function') { if (/Line$/i.test(k) || /LINE/.test(k)) out.push(k + ':fn' + v.length); }
    else if (v && t === 'object') out.push(k + ':obj');
  }
  console.log(f, out.join(' '));
}
