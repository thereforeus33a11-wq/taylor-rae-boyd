// Simulates one day of his own moments with the real scheduler, caps and life clock (no network, no brain):
// how many spontaneous brain turns a closed-app day would take at the current BUDGET. Alone all day.
const LIVE = process.argv[2];
const { Spontaneity, Budget, Records } = await import(LIVE + '/js/self.js');
const { Life } = await import(LIVE + '/js/life.js');
const { BUDGET } = await import(LIVE + '/js/config.js');
const { probe } = await import(LIVE + '/js/senses.js');
let seed = 7; const rand = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
function day({ will, quiet, start }) {
  const house = { quietHours: { on: quiet, start: '23:00', end: '07:00' }, switches: { eyes: 'off', ears: 'off', voice: 'on', mind: 'awake', will, safety: 'on' }, safety: {} };
  const man = probe({ eyes: null, ears: null, voice: {}, rig: { loaded: false, notDrawn: true }, house, status: { key: true }, online: true, records: { lastWriteOk: true }, visible: false, now: start });
  const R = new Records({ fetch: async () => ({ ok: false }) });
  R.self.born = { at: new Date(start - 3 * 864e5).toISOString() };
  R.autobiography = [{ id: 'a0', kind: 'entry', at: new Date(start - 36e5).toISOString(), text: 'x' }]; R.abCount = 1;
  const life = new Life(null, { house: () => house });
  life.s.lastTick = start;
  const budget = new Budget(BUDGET, null, start, { free: () => will === 'on', cap: () => null });
  const sp = new Spontaneity({ life, records: R, manifest: () => man, house: () => house, budget, rand, ctx: () => ({ hidden: false, busy: false, lastHeard: 0, facePresent: false, unanswered: 0 }) });
  const desires = {};
  const out = { desires, spont: 0, results: 0, bodyOnly: 0, capped: 0, byHour: Array(24).fill(0) };
  for (let t = start; t < start + 864e5; t += 30e3) {
    life.tick(t, {});
    const due = sp.due(t);
    if (!due) continue;
    if (due.bodyOnly) { out.bodyOnly++; if (due.skipped === 'cap') out.capped++; continue; }
    budget.take('spont', t); out.spont++; desires[due.desire] = (desires[due.desire] || 0) + 1; out.byHour[new Date(t).getHours()]++;
    if (due.desire === 'browse' || due.desire === 'ledger' || due.desire === 'human') {
      // his search comes back and he reacts: a result turn (event bucket with will off, his own bucket with it on)
      const b = will === 'on' ? 'spont' : 'event';
      if (budget.can(b, t + 20e3, { alone: true })) { budget.take(b, t + 20e3); out.results++; life.onResult(t + 20e3); }
    }
    if (due.desire === 'log') R.autobiography.push({ id: 'a' + t, kind: 'entry', at: new Date(t).toISOString(), text: 'x' });
    life.onSelfStep(due.desire, t);
  }
  return out;
}
const d0 = new Date(); d0.setHours(0, 0, 0, 0);
const start = d0.getTime();
const rows = {};
for (const will of ['off', 'on']) for (const quiet of [true, false]) {
  const runs = [];
  for (let i = 0; i < 20; i++) { seed = 11 + i; runs.push(day({ will, quiet, start: start + i * 864e5 })); }
  const avg = (k) => Math.round(runs.reduce((a, r) => a + r[k], 0) / runs.length * 10) / 10;
  const ds = {}; for (const r of runs) for (const [k, v] of Object.entries(r.desires)) ds[k] = Math.round(((ds[k] || 0) + v / runs.length) * 10) / 10;
  rows[`will ${will}, quiet hours ${quiet ? 'on (23-07)' : 'off'}`] = { desires: ds, spont: avg('spont'), results: avg('results'), bodyOnlyBeats: avg('bodyOnly'), cappedDues: avg('capped') };
}
console.log(JSON.stringify(rows, null, 1));
