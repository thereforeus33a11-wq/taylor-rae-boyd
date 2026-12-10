const base = process.argv[2];
const S = await import(base + '/js/self.js');
const { houseObj } = await import(base + '/tests/unit/mind/harness.mjs');
const out = {};
for (const will of ['off', 'on']) {
  const rb = S.runtimeBlock({ manifestText: '', house: houseObj({}, will), current: {} });
  out[will] = rb.split('\n').filter(l => /<think>|<say>|<\/think>|<\/say>|shape/i.test(l));
}
console.log(JSON.stringify(out, null, 1));
