// Taylor's life clock: Central time, work windows, sleep, needs that drift, and how warm she is toward the
// person on the phone. Ported from mind/autonomy_engine.ts and app/src/sleep_gate.ts in her canon repo.
// The model decides what she does with it; this only keeps time and keeps the numbers honest.

export const TZ = 'America/Chicago';
export const WORK = [
  { start: 7.5, end: 11.5, label: 'morning routes' },
  { start: 12.5, end: 17.0, label: 'afternoon rush' },
  { start: 17.5, end: 20.0, label: 'evening block' },
];
const DECAY = { energy: -4, hunger: 5, social: -3, boredom: 4, comfort: -2, stress: 1.5 }; // per hour awake
const EMERGENCY = /\b(barn|fire|dad|hospital|stolen|crash|emergency|help me|911)\b/i;
const ROUTE_SPOTS = ['Maple & 4th', "Jim's storefront curb", 'the Riverside path', 'Oak Street hill', 'the shade behind the laundromat'];

const clamp = (n, a = 0, b = 100) => Math.max(a, Math.min(b, n));

export function clock(now = Date.now()) {
  const f = new Intl.DateTimeFormat('en-US', {
    timeZone: TZ, weekday: 'short', month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit', hour12: true,
  });
  const parts = Object.fromEntries(f.formatToParts(new Date(now)).map(p => [p.type, p.value]));
  const h24 = Number(new Intl.DateTimeFormat('en-US', { timeZone: TZ, hour: 'numeric', hourCycle: 'h23' }).format(new Date(now)));
  const hour = h24 + Number(parts.minute) / 60;
  return { hour, label: `${parts.weekday} ${parts.month} ${parts.day} · ${parts.hour}:${parts.minute} ${parts.dayPeriod}` };
}

export function workWindow(hour) {
  return WORK.find(w => hour >= w.start && hour < w.end) || null;
}

export function registerFor(temp) {
  if (temp < 15) return 'stranger';
  if (temp < 40) return 'work';
  if (temp < 70) return 'earned';
  return 'farm';
}

export function defaultLife(now = Date.now()) {
  return {
    needs: { energy: 72, hunger: 35, social: 55, boredom: 30, comfort: 60, stress: 28 },
    bike: 58,
    activity: 'between drops, scrolling the phone', location: "Jim's storefront curb", activityAt: now,
    asleep: false, wokenAt: 0, sleptAt: 0, bedtimeAt: 0, quietUntil: 0,
    temperature: 0,
    sleepStart: 23, sleepEnd: 6.5,
    lastTick: now,
  };
}

export class Life {
  constructor(state) {
    this.s = Object.assign(defaultLife(), state || {});
  }

  inSleepWindow(hour) {
    const { sleepStart: a, sleepEnd: b } = this.s;
    return a > b ? (hour >= a || hour < b) : (hour >= a && hour < b);
  }

  // advance needs by elapsed time (catch-up capped at 8 h), follow the day's schedule
  tick(now = Date.now()) {
    const s = this.s, n = s.needs;
    const hours = Math.min(8, Math.max(0, now - s.lastTick) / 3.6e6);
    s.lastTick = now;
    const { hour } = clock(now);
    // Sleep follows the window. At bedtime she gets 30 minutes to wind down and say goodnight herself
    // (the mind sees `bedtime`), then she's out. Woken for something real, she stays up 40 minutes.
    const inWin = this.inSleepWindow(hour);
    if (inWin && !s.asleep && now - s.wokenAt > 40 * 60e3) {
      if (!s.bedtimeAt) s.bedtimeAt = now;
      else if (now - s.bedtimeAt > 30 * 60e3) this.sleep(now);
    }
    if (!inWin) s.bedtimeAt = 0;
    if (s.asleep && !inWin) {
      const morning = hour >= s.sleepEnd && hour < 12;
      if (morning || now - s.sleptAt > 2 * 3.6e6) {
        s.asleep = false; s.activity = morning ? 'just woke up' : 'up from a nap'; s.location = 'the farm'; s.activityAt = now;
        if (morning) n.energy = clamp(n.energy + 30);
      }
    }
    if (hours < 0.002) return;
    const sleepMul = s.asleep ? 0.35 : 1;
    n.energy = clamp(n.energy + DECAY.energy * hours * sleepMul + (s.asleep ? 12 * hours : 0));
    n.hunger = clamp(n.hunger + DECAY.hunger * hours * (s.asleep ? 0.5 : 1));
    n.social = clamp(n.social + DECAY.social * hours);
    n.boredom = clamp(n.boredom + DECAY.boredom * hours - (s.asleep ? 8 * hours : 0));
    n.comfort = clamp(n.comfort + DECAY.comfort * hours * sleepMul);
    n.stress = clamp(n.stress + DECAY.stress * hours * (n.energy < 30 ? 1.4 : 1) - (s.asleep ? 10 * hours : 0));
    // when she hasn't said what she's up to for a while, her day moves on by the schedule
    if (!s.asleep && now - s.activityAt > 90 * 60e3) {
      const w = workWindow(hour);
      if (w) { s.activity = `on the ${w.label}`; s.location = ROUTE_SPOTS[Math.floor(hour * 7) % ROUTE_SPOTS.length]; }
      else if (hour >= 20 || hour < 7.5) { s.activity = 'done for the day'; s.location = "the farm, dad's porch"; }
      else { s.activity = 'on a break between routes'; s.location = "Jim's storefront curb"; }
      s.activityAt = now;
    }
  }

  get register() { return registerFor(this.s.temperature); }

  // a few words about how she feels in her body, for her own context (not shown to anyone)
  feelings() {
    const n = this.s.needs, out = [];
    if (n.energy < 25) out.push('running on fumes'); else if (n.energy < 45) out.push('tired');
    if (n.hunger > 70) out.push('starving'); else if (n.hunger > 50) out.push('hungry');
    if (n.social < 25) out.push('lonely'); if (n.boredom > 65) out.push('bored');
    if (n.comfort < 35) out.push('overheated'); if (n.stress > 65) out.push('wound tight');
    if (this.s.bike < 40) out.push('bike acting up');
    return out.length ? out.join(', ') : 'fine';
  }

  isEmergency(text) { return EMERGENCY.test(text || ''); }

  wake(now = Date.now()) { const s = this.s; s.asleep = false; s.wokenAt = now; s.activity = 'woken up'; s.activityAt = now; }
  sleep(now = Date.now()) { const s = this.s; s.asleep = true; s.wokenAt = 0; s.sleptAt = now; s.bedtimeAt = 0; s.activity = 'asleep'; s.location = 'the farm, in bed'; s.activityAt = now; }
  get bedtime() { return !!this.s.bedtimeAt && !this.s.asleep; }
  setActivity(what, where, now = Date.now()) {
    const s = this.s;
    if (what) s.activity = what.slice(0, 80);
    if (where) s.location = where.slice(0, 60);
    s.activityAt = now;
  }
  warm(delta) { this.s.temperature = clamp(this.s.temperature + delta); }
  quiet(minutes, now = Date.now()) { this.s.quietUntil = now + Math.max(1, Math.min(240, minutes)) * 60e3; }
  isQuiet(now = Date.now()) { return now < this.s.quietUntil; }

  // the bracket line she reads at the top of every moment
  context(now = Date.now()) {
    const c = clock(now), s = this.s, w = workWindow(c.hour);
    const parts = [c.label, `you: ${s.activity} @ ${s.location}`];
    if (w && !s.asleep) parts.push(`work: ${w.label}`);
    parts.push(`body: ${this.feelings()}`);
    parts.push(`them: temperature ${Math.round(s.temperature)} (${this.register})`);
    if (this.isQuiet(now)) parts.push('your phone is face-down (you chose quiet)');
    if (this.bedtime) parts.push("it's bedtime: wind down, you'll be out within half an hour");
    return parts.join(' · ');
  }

  // effects of what just happened, kept small: the model owns the big moves
  onHeard() { this.s.needs.social = clamp(this.s.needs.social + 4); this.s.needs.boredom = clamp(this.s.needs.boredom - 3); }
}
