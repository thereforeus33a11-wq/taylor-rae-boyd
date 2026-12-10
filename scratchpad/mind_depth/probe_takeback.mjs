// free probe (no brain calls): does the page keep what the runner did to his life while the app was closed?
import { setup } from '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/work/app/tests/unit/mind/harness.mjs';
const t = setup({ host: 'page' });
t.life.s.needs.lust = 90; t.life.s.needs.attention = 20;
// what the runner saved meanwhile: a mutual exchange settled him (lust 50) and nobody looked (attention 80)
const saved = JSON.parse(JSON.stringify(t.store.data)); saved.version = 3;
saved.life = JSON.parse(JSON.stringify(t.life.s)); saved.life.needs.lust = 50; saved.life.needs.attention = 80;
t.store._fetch = async (u, o) => (/\/api\/memory$/.test(u) && !(o && o.method === 'POST'))
  ? new Response(JSON.stringify(saved), { status: 200, headers: { 'content-type': 'application/json' } }) : new Response('{}', { status: 200 });
await t.mind.rehydrate(null);
console.log('after load, store.data.life lust/attention:', t.store.data.life.needs.lust, t.store.data.life.needs.attention);
t.mind.tick();
console.log('after one tick, store.data.life lust/attention:', t.store.data.life.needs.lust.toFixed(1), t.store.data.life.needs.attention.toFixed(1), '(runner had 50/80)');
process.exit(0);
