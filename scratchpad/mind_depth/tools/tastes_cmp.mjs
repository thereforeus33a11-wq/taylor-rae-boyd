// compare the TASTES line of W and the lane for the same prefs with no why
const [W, L] = process.argv.slice(2);
const out = [];
for (const root of [W, L]) {
  const m = await import(root + '/js/self.js');
  const R = new m.Records({ fetch: async () => new Response('{}') });
  R.patch = () => {};
  const now = Date.UTC(2026, 11, 9, 18, 0);
  R.pref('like', 'pearl snap western shirts', 0.8, now);
  R.pref('hate', 'cargo shorts', 0.9, now);
  R.pref('want', 'a cropped denim jacket', 0.7, now);
  R.pref('habit', 'checking the thrift drops at noon', 0.6, now);
  const b = m.recordsBlock({ self: R.self }, { summaries: [], facts: [] }, now);
  out.push((b.match(/TASTES LATELY:.*$/m) || [''])[0]);
}
console.log(JSON.stringify(out, null, 1));
console.log(out[0] === out[1] && out[0] ? 'IDENTICAL' : 'DIFFERENT');
