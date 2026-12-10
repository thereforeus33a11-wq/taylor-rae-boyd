const root = process.argv[2];
const { Life, inYouText } = await import(root + '/js/life.js');
const { kidSexual } = await import(root + '/js/kidguard.js');
const now = Date.now();
for (const w of ['sexy', 'aroused', 'kinky', 'dtf', 'touchy', 'desperate', 'pent up', 'hard', 'wet', 'freaky', 'in the mood', 'hungry for it', 'feeling myself']) {
  const L1 = new Life({});
  L1.ownFeel({ word: w, strength: 0.8 }, now, { minor: true, lust: false });
  console.log(JSON.stringify(w), 'kidSexual', !!kidSexual(w), '| IN YOU minor:', JSON.stringify(inYouText(L1.felt(now + 1000), { minor: true })));
}
