const root = process.argv[2];
const { Life, inYouText } = await import(root + '/js/life.js');
const { WANTING_RE, familyOf } = await import(root + '/js/feel.js');
const { kidSexual } = await import(root + '/js/kidguard.js');
const now = Date.now();
for (const w of ['flirty', 'frisky', 'thirsty', 'naughty', 'slutty', 'turned on', 'lusty', 'needy', 'horny', 'wanting', 'hot and bothered']) {
  // felt while a minor is here
  const L1 = new Life({});
  L1.ownFeel({ word: w + ' 0.8', strength: 0.8 }, now, { minor: true, lust: false });
  const t1 = inYouText(L1.felt(now + 1000), { minor: true });
  // felt as adult, then a minor shows up
  const L2 = new Life({});
  L2.ownFeel({ word: w, strength: 0.8 }, now, {});
  const t2 = inYouText(L2.felt(now + 1000), { minor: true });
  console.log(JSON.stringify(w), 'fam', familyOf(w), 'WANTING_RE', WANTING_RE.test(w), 'kidSexual', !!kidSexual(w), '| felt-under-minor IN YOU:', JSON.stringify(t1), '| adult-then-minor:', JSON.stringify(t2));
}
