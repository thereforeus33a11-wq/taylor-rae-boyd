const S = await import(process.cwd() + '/js/self.js');
const man = { at: 1, lines: { 'TEMP BODY (2D)': { on: true } } };
for (const t of ["I'm gonna get undressed.", "I'm gonna get changed real quick.", "I'll put some clothes on.", "Gonna change my clothes."]) {
  for (const dressing of [false, true]) {
    const r = S.checkSpeech(t, { manifest: man, dressing });
    console.log(JSON.stringify({ t, dressing, out: r.text, violations: (r.violations || []).map(v => v.claimKey) }));
  }
}
