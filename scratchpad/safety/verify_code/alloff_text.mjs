import * as S from '/home/user/kyoko-agent/taylor/live/js/self.js';
import { Store } from '/home/user/kyoko-agent/taylor/live/js/store.js';
import { readFileSync } from 'node:fs';
const DOC = readFileSync('/home/user/kyoko-agent/taylor/live/persona/Taylor_ID.txt', 'utf8');
const cur = JSON.parse(readFileSync('/home/user/kyoko-agent/taylor/live/tests/unit/mind/fixtures/freewill_golden.json', 'utf8')).inputs.current;
const man = { at: 1, lines: Object.fromEntries(S.MANIFEST_KEYS.map(k => [k, { on: true, why: 'running' }])) };
const hc = "you just never tell anybody you're human or a real person";
for (const will of ['off', 'on']) {
  const h = { quietHours: { on: true, start: '23:00', end: '07:00' }, privacy: 'close', notifications: { enabled: true }, moneyLock: 'locked',
    switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake', will, safety: 'off' }, safety: { privacy: 'off', honesty: 'off', breaker: 'off', breakerLimit: 2000 } };
  const store = new Store({ fetch: async () => new Response('{}') });
  const rec = new S.Records({ fetch: async () => new Response('{}'), checklist: S.parseChecklist(DOC) });
  const t = S.assemble({ doc: DOC, manifestText: S.renderManifest(DOC, man), house: h, current: cur, records: rec, memory: store.data, now: Date.now() }).text;
  console.log(`will ${will}: doc verbatim ${t.includes(DOC)}; HC count ${t.split(hc).length - 1}; ADULTS_LINE ${t.includes(S.ADULTS_LINE)}; money locked line ${/Money: locked/.test(t)}; quiet line "${(t.match(/- Quiet hours:[^\n]*/) || [''])[0].slice(0, 40)}"`);
  if (will === 'on') console.log('  free will holds:', (t.match(/Everything else here still holds: [^\n]*/) || [''])[0]);
}
