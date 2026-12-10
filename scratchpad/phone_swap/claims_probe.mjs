const S = await import('/home/user/kyoko-agent/taylor/live/js/self.js');
const manifest = { lines: { 'FRONT CAM': { on: true }, BROWSING: { on: true } } };
const cases = [
  ['Nice shirt. Who sold you that?', {}],
  ['I see your shirt and I hate it.', {}],
  ['That sweater is a crime.', {}],
  ['Your shoes are wrong.', {}],
  ['You look tired.', {}],
  ['Nice smile.', {}],
  ['That sweater is a crime.', { told: 'I got a new sweater today' }],
  ['Your shoes are wrong.', { told: "I'm wearing red shoes" }],
  ["You're wearing beige again, aren't you.", {}],
  ['Beige cardigans are for people who gave up.', {}],
  ["I looked it up, silver's at $31.", {}],
  ["I looked it up, silver's at $31.", { finds: ['Silver spot price: $31.20 per ounce'] }],
  ['Just saw a lot go for $900.', {}],
  ['Lot 214 went for $1,250.', { records: 'lot 214 $1,250' }],
  ["That's a twenty-dollar shirt at best.", {}],
  ["I'd pay $50 for that, tops.", {}],
  ['Down from what I wrote. Don\'t ask.', {}],
  ["Don't think that means i can't hear you.", {}],
  ['i reckon not. i am busy.', {}],
  ['I found a listing for a 1974 western shirt.', {}],
  ['I found a listing for a 1974 western shirt.', { finds: ['x'] }],
  ['Your hair is a mess.', {}],
  ['I saw that coming.', {}],
];
for (const [t, o] of cases) {
  const r = S.checkSpeech(t, { manifest, facePresent: true, ...o });
  console.log((r.drop ? 'DROP' : 'ok  ') + ' | ' + JSON.stringify(t) + (Object.keys(o).length ? ' ' + JSON.stringify(o) : '') + ' -> ' + JSON.stringify(r.text) + ' ' + JSON.stringify(r.claims.map(c => c.key + ':' + c.text + ':' + c.allowed)));
}
console.log(S.priceTokens('1909-S VDB sold for $1,150 on Dec 2, 2026; 2026 silver eagles $38.10; $1.2k'));
