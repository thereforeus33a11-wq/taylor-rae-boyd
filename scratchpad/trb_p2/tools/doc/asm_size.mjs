import { readFileSync } from 'node:fs';
const S = await import(process.argv[3] + '/self.js');
for (const f of [process.argv[2], process.argv[4]]) {
  const doc = readFileSync(f, 'utf8');
  const a = S.assemble({ doc, manifestText: S.renderManifest(doc, null), house: null, current: {}, records: null, memory: null });
  console.log(f.split('/').pop(), 'doc chars', doc.length, 'assembled chars', a.text.length);
}
