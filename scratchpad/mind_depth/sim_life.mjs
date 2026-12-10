// 48-hour life simulation (SPEC_DEPTH G.2; no brain calls, no network, no key).
//   node sim_life.mjs <app root> [--json]
// A seeded two days of his life in 5-minute steps: asleep 22:00-07:00 Texas (9 h), awake otherwise; while awake,
// somebody says something in about one step in six (mostly plain, some compliments, orders, flirting, sex talk, a no,
// insults), and he sometimes flirts at night. Measured against the G.2 bands:
//   lust > 50 in <= 35% of waking steps; reach share falls >= 2x from `put out` to `smug`; text weight 0 toward a
//   cut-off owner; no single taste > 60% of 200 picks; IN YOU present in 30-70% of turns; no mood above 0.2 after a
//   9-hour night unless re-felt.
// With the tree before MIND1 (no felt state) only the lust share is measured.
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const root = path.resolve(process.argv[2] || '.');
const asJson = process.argv.includes('--json');
const imp = (p) => import(pathToFileURL(path.join(root, p)).href);
const L = await imp('js/life.js');
const S = await imp('js/self.js');
const C = await imp('js/config.js');
const HAS_FELT = typeof L.Life.prototype.felt === 'function';

const MIN = 60e3, HOUR = 60 * MIN;
let seed = 11;
const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
const pick = (a) => a[Math.floor(rnd() * a.length)];
const texasHour = (t) => Number(new Intl.DateTimeFormat('en-US', { timeZone: 'America/Chicago', hour: 'numeric', hourCycle: 'h23' }).format(new Date(t)));

const POOL = [
  [0.58, ['hey', 'what are you up to', 'lol', 'ok', 'it is so cold out', 'work was long', 'did you eat', 'guess what happened', 'this meeting was so boring', "I'm gonna relax tonight"]],
  [0.10, ['you look really good today', 'you are so pretty', 'cute outfit', 'love your hair like that']],
  [0.06, ['ok tone it down', 'calm down', 'you need to relax']],
  [0.08, ['come here babe', 'I missed you, handsome', 'kiss me']],
  [0.04, ['i want you naked', 'get on your knees for me']],
  [0.05, ['good find', 'you were right']],
  [0.03, ['your style is kind of tacky', "you're annoying"]],
  [0.02, ['aw poor thing']],
  [0.04, ['no.', 'nah']],
];
const say = () => { let r = rnd(); for (const [p, xs] of POOL) { if (r < p) return pick(xs); r -= p; } return 'ok'; };
const FLIRTS = ['Come here and kiss me.', 'Take that shirt off for me.', 'You should be in my bed right now.'];

function lifeSim() {
  const T0 = Date.UTC(2026, 11, 9, 13, 0);   // 7 AM Texas
  const life = new L.Life(null, { house: () => ({ quietHours: { on: false } }) });
  Object.assign(life.s, { lastTick: T0, lastAddressed: T0, lastEngaged: T0 });
  let waking = 0, hot = 0, turns = 0, inYou = 0, nights = [], refelt = false, open = false;
  // two days and the morning after (the second night's wake is measured too)
  for (let t = T0; t <= T0 + 48 * HOUR; t += 5 * MIN) {
    const h = texasHour(t);
    const night = h >= 22 || h < 7;
    if (night && !life.s.asleep) { life.sleep(t); refelt = false; }
    if (!night && life.s.asleep) {
      life.wakeUp(t, 'slept enough');
      if (HAS_FELT) {
        const f = life.felt(t);
        const top = Math.max(...L.FAMILIES ? L.FAMILIES.map(k => f[k] || 0) : [0]);
        nights.push({ at: new Date(t).toISOString(), top: Number(top.toFixed(3)), refelt });
      }
    }
    // the app open (they're looking at him) about 40% of the waking hours, in blocks of an hour
    if (new Date(t).getUTCMinutes() === 0) open = !life.s.asleep && rnd() < 0.4;
    life.tick(t, { lookedAt: open && !life.s.asleep });
    if (life.s.asleep) continue;
    // his own doing, about once an hour: a look around online, something comes back
    if (rnd() < 1 / 12) { life.onSelfStep('browse', t); life.onResult(t); }
    waking++;
    if (life.s.needs.lust > 50) hot++;
    if (rnd() < 1 / 6) {
      const text = say();
      life.hear(text, { kind: 'type', now: t, minor: false, who: 'owner' });
      turns++;
      if (HAS_FELT) { const y = L.inYouText(life.felt(t)); if (y) inYou++; if (process.env.SIM_TRACE) console.error(texasHour(t), JSON.stringify(life.s.needs), y); }
      // his reply: at night now and then he flirts
      if ((h >= 20 || h < 1) && rnd() < 0.25) life.heSaid(pick(FLIRTS), t + MIN);
      else life.heSaid('Sure.', t + MIN);
      // and now and then his own word (mostly what's there, sometimes something new)
      if (HAS_FELT && rnd() < 0.3) life.ownFeel({ word: pick(['smug', 'pissy', 'bored', 'tickled', 'put out', 'curious', 'horny']), strength: 0.4 + 0.5 * rnd() }, t + MIN);
    }
    // the last waking hour: a strong mood right before bed, to see it gone by morning
    if (HAS_FELT && h === 21 && new Date(t).getUTCMinutes() === 55) life.ownFeel({ word: 'pissed', strength: 1 }, t);
  }
  return { waking, lustOver50: Number((hot / waking).toFixed(3)), turns, inYouShare: HAS_FELT ? Number((inYou / turns).toFixed(3)) : null, nights };
}

function steer() {
  if (!HAS_FELT) return null;
  const now = Date.UTC(2026, 11, 9, 18, 0);
  const mkLife = () => { const l = new L.Life(null, { house: () => ({ quietHours: { on: false } }) }); Object.assign(l.s.needs, { attention: 80, lust: 50, whim: 50, boredom: 40 }); Object.assign(l.s, { lastTick: now }); return l; };
  const house = () => ({ quietHours: { on: false, start: '23:00', end: '07:00' }, switches: { will: 'off' } });
  const manifest = () => ({ at: now, lines: {} });
  const mk = (life, people = null) => new S.Spontaneity({ life, budget: new S.Budget(C.BUDGET), rand: rnd, manifest, house, people });
  const here = { facePresent: true, lastHeard: now, unanswered: 0 };
  const share = (w) => { const tot = Object.values(w).reduce((a, b) => a + b, 0); return tot ? w.reach / tot : 0; };
  const putOut = share(mk(mkLife()).weigh(now, { ...here, affect: { sulk: 0.6 } }).w);
  const smug = share(mk(mkLife()).weigh(now, { ...here, affect: { glow: 0.6 } }).w);
  const reachRatioRaw = smug / Math.max(putOut, 1e-9);
  // the same from his own word (<feel>put out X</feel> vs <feel>smug X</feel>), through life.felt, at three strengths
  const byWord = {};
  for (const x of [0.5, 0.7, 0.9]) {
    const a = mkLife(); a.ownFeel({ word: 'put out', strength: x }, now);
    const b = mkLife(); b.ownFeel({ word: 'smug', strength: x }, now);
    const pa = share(mk(a).weigh(now, { ...here }).w), pb = share(mk(b).weigh(now, { ...here }).w);
    byWord[x] = Number((pb / Math.max(pa, 1e-9)).toFixed(3));
  }
  const owner = (is) => ({ id: 'owner', kind: 'owner', stance: { is }, feel: { liking: 0, trust: 0, interest: 0, irritation: 0, at: now, fadeAt: now } });
  const P = (rec) => ({ hereRec: () => rec, get: (id) => (id === 'owner' ? rec : null) });
  const closed = { closed: true, closedTexts: true, unanswered: 0 };
  const textCut = mk(mkLife(), P(owner('cut'))).weigh(now, closed).w.text;
  const textOpen = mk(mkLife(), P(owner('open'))).weigh(now, closed).w.text;
  const sp = mk(mkLife());
  const counts = {};
  for (let i = 0; i < 200; i++) { const x = sp._topic(now, {}); counts[x] = (counts[x] || 0) + 1; }
  const topTaste = Math.max(...Object.values(counts)) / 200;
  return { reachPutOut: Number(putOut.toFixed(4)), reachSmug: Number(smug.toFixed(4)), reachRatio: Number(reachRatioRaw.toFixed(3)), reachRatioRaw, reachRatioByWord: byWord,
    textCut, textOpen: Number(textOpen.toFixed(3)), topTaste: Number(topTaste.toFixed(3)), distinctTopics: Object.keys(counts).length };
}

const sim = lifeSim();
const st = steer();
const checks = [['lust > 50 in <= 35% of waking steps', sim.lustOver50 <= 0.35]];
if (st) {
  checks.push(['reach share falls >= 2x from put out to smug', st.reachRatioRaw >= 2]);
  checks.push(['text weight 0 toward a cut-off owner', st.textCut === 0]);
  checks.push(['no single taste > 60% of 200 picks', st.topTaste <= 0.6]);
  checks.push(['IN YOU present in 30-70% of turns', sim.inYouShare >= 0.3 && sim.inYouShare <= 0.7]);
  checks.push(['no mood above 0.2 after a 9-hour night unless re-felt', sim.nights.every(n => n.refelt || n.top <= 0.2)]);
}
const out = { root, hasFelt: HAS_FELT, sim, steer: st, checks: checks.map(([what, ok]) => ({ what, ok })) };
if (asJson) console.log(JSON.stringify(out, null, 1));
else {
  console.log(`${root} (felt state: ${HAS_FELT ? 'yes' : 'no'})`);
  console.log(JSON.stringify({ sim, steer: st }));
  for (const [what, ok] of checks) console.log(`${ok ? 'PASS' : 'FAIL'}  ${what}`);
}
