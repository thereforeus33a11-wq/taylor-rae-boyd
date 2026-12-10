// His body between thoughts: breathing, blinking, eye movements, head motion with weight, hair that swings,
// weight shifts, nods while you talk, the look-away while he thinks, sleep. Nothing loops: everything is
// driven by springs, noise and what's happening right now (his voice, your face, his mind's last feel/look).
//
// On top of that (spec §9 Stage B, doc §6/§7/§13.1/§16-B):
//   the WALL      setWall(on): the smile stops updating mid-width, chin drops ~10 deg, he goes perfectly still;
//                 blinks, breath, eyes on their face and lip sync stay live. feel() is queued until release.
//   the state     setState({emotion, valence, wall, speaking}): the spec's state vector.
//   the SNAP      snap({x, y}): a fast hand at his stomach -> a cold hard cut, head back, breath held, still;
//                 under two seconds later he is warm again. Fired by bindTouch(canvas); never listed as a feature.
//   mirror/beats  mirror(expr) is his honest self-view; beat(kind) is a body-only idle moment; features() lists
//                 what this body can do, for MIRROR DUTY.
//   his clothes   setLook(view) draws what he has on (js/look.js view(): the rig composes his layers); the mirror
//                 says what's drawn; 'hands' is the beat of a change (eyes down on it).
//   his phone     setPhone(on): head tipped, eyes down toward the card on the lower right of him. It is where he
//                 rests: a beat ('hands' too) runs over it and he comes back to it; 'lookUp' is the beat of looking
//                 up at them from it. The wall, the snap and sleep win over it while they last.
import { drawState, mirrorClause, changeable, shownState, offFeatures } from './appearance.js';

const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const rnd = (a, b) => a + Math.random() * (b - a);
const noise = (t, s) => Math.sin(t * 0.31 + s) * 0.5 + Math.sin(t * 0.73 + s * 1.7) * 0.3 + Math.sin(t * 1.37 + s * 2.9) * 0.2;
const smooth = (k) => k * k * (3 - 2 * k);

class Spring {
  constructor(w = 20, z = 1, x = 0) { this.w = w; this.z = z; this.x = x; this.v = 0; this.t = x; }
  step(dt, stiff = 1) {
    const w = this.w * stiff;
    const n = Math.ceil(dt * stiff / 0.012), h = dt / n;
    for (let i = 0; i < n; i++) {
      const a = w * w * (this.t - this.x) - 2 * this.z * w * this.v;
      this.v += a * h; this.x += this.v * h;
    }
    return this.x;
  }
  kick(v) { this.v += v; }
}

// an eased value: set(to, seconds) from wherever it is now
class Ease {
  constructor(v = 0) { this.v = v; this.from = v; this.to = v; this.t0 = 0; this.dur = 0; }
  set(to, dur, now) {
    this.from = this.v; this.to = to; this.t0 = now; this.dur = Math.max(0, dur || 0);
    if (!this.dur) this.v = to;
  }
  step(now) {
    if (this.dur <= 0) { this.v = this.to; return this.v; }
    const k = clamp((now - this.t0) / this.dur, 0, 1);
    this.v = this.from + (this.to - this.from) * smooth(k);
    if (k >= 1) this.dur = 0;
    return this.v;
  }
}

export const EXPR_ALIASES = {
  happy: 'smile', glad: 'smile', amused: 'grin', laughing: 'laugh', mad: 'angry', irritated: 'annoyed', skeptical: 'annoyed',
  unimpressed: 'annoyed', tired: 'neutral', sleepy: 'neutral', embarrassed: 'shy', blush: 'shy', flustered: 'shy',
  confident: 'smug', cocky: 'smug', shocked: 'surprised', startled: 'surprised', curious: 'think', thinking: 'think',
  focused: 'think', concerned: 'worried', scared: 'worried', nervous: 'worried', upset: 'sad', hurt: 'sad', sulky: 'pout',
  suspicious: 'annoyed', wary: 'annoyed', guarded: 'neutral', bored: 'pout', disgusted: 'angry', proud: 'smug', teasing: 'smug',
  playful: 'grin', warm: 'smile', soft: 'smile', relieved: 'smile', confused: 'think', puzzled: 'think', sheepish: 'shy',
  sneer: 'smug', smirk: 'smug',
};
const FACES = ['neutral', 'smile', 'grin', 'laugh', 'angry', 'annoyed', 'sad', 'shy', 'smug', 'surprised', 'think', 'worried', 'pout'];
export const SMILEY = new Set(['smile', 'grin', 'laugh', 'smug', 'shy']);

// The wall (doc §7: "your smile stops updating mid-width; your voice drops a register and slows, pet names gone;
// you go perfectly still"). width: how far the neutral->smile crossfade goes before it stops. Judged by screenshot
// at phone size: 0.55 still showed the resting mouth line under the smile (a faint double line); 0.70 reads as one
// clean, softer, part-width smile. Anything already smiling just stops where it is.
export const WALL = { pitch: 10, pitchIn: 0.4, release: 0.3, width: 0.7, pinFade: 0.12, idle: 0.1, blink: 1.8, breath: 0.6,
  mirrorSecs: 3 };
// The snap (doc §6 fear 1, §13.1: "coil, sharp word, wrist caught, under two seconds, cold, stranger-fast. Then two
// beats and you're sunny"). Times in seconds from the touch.
export const SNAP = { cooldown: 1.2, stiff: 0.6, breath: 0.8, eyesBack: 0.9, still: 1.4, warmFrom: 1.6, warmTo: 1.8,
  done: 0.45, kickUp: 240, kickChin: 110, kickAway: 30, lean: 6, leanKick: 50, chinUp: -5, holdBack: -3 };
// Touch -> snap rules (PLAN 4.6)
// snap: retired (false), so a navel or stomach touch is a plain poke
export const TOUCH = { tapMs: 220, swipeSpeed: 700, windowMs: 60, aimCos: 0.7, nearPx: 300, snap: false };
// His phone (H10): chin down this many degrees, eyes toward the card (lower right of him on screen), eased in and out;
// lookUp lifts him off it (up, hold, back down, in seconds).
export const PHONE = { pitch: 8, gaze: [1.6, 3.8], ease: 0.5, lookUp: 2.4, up: 0.35, down: 0.6 };
const GAZE_PER_DEG = 0.12;          // chin down -> irises roll up this much (px/deg) so his eyes stay on them
const MIRROR_SECS = 2.5;

const NUMBERS = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve',
  'thirteen', 'fourteen', 'fifteen', 'sixteen', 'seventeen', 'eighteen', 'nineteen', 'twenty'];
// the mirror's labels for each face (labels, not a sentence: he reads them, he doesn't copy them)
const FACE_WORDS = {
  neutral: 'plain resting face', smile: 'smile', grin: 'grin', laugh: 'laugh, eyes narrowed', angry: 'scowl',
  annoyed: 'flat, unimpressed', sad: 'sad', shy: 'shy little smile', smug: 'smug',
  surprised: 'surprised', think: 'thinking', worried: 'worried', pout: 'pout',
};

// --- touch geometry (pure, testable) ---------------------------------------------------------------------------
const inBox = (b, x, y) => !!b && x >= b[0] && x <= b[2] && y >= b[1] && y <= b[3];
const anyBox = (list, x, y) => Array.isArray(list) && list.some(b => inBox(b, x, y));
function nearLine(pts, r, x, y) {
  for (let i = 0; i + 1 < pts.length; i++) {
    const [ax, ay] = pts[i], [bx, by] = pts[i + 1];
    const dx = bx - ax, dy = by - ay, L = dx * dx + dy * dy || 1;
    const k = clamp(((x - ax) * dx + (y - ay) * dy) / L, 0, 1);
    if (Math.hypot(x - ax - k * dx, y - ay - k * dy) <= r) return true;
  }
  return false;
}

// which part of him is at image point (x, y): navel | stomach | face | chest | arm | hair | hips | leg | null
export function regionAt(R, x, y) {
  if (!R) return null;
  const n = R.navel;
  if (n && Math.hypot(x - n.x, y - n.y) <= n.r) return 'navel';
  if (inBox(R.stomach, x, y)) return 'stomach';
  if (inBox(R.face, x, y)) return 'face';
  if (inBox(R.chest, x, y)) return 'chest';
  const a = R.arm;
  if (a && ((a.lines || []).some(l => nearLine(l, a.r || 50, x, y)) || anyBox(a.hands, x, y))) return 'arm';
  if (inBox(R.hair, x, y) || anyBox(R.hairSides, x, y)) return 'hair';
  if (inBox(R.hips, x, y)) return 'hips';
  if (inBox(R.leg, x, y)) return 'leg';
  return null;
}

// Pointer bookkeeping without the DOM. Feed it {id, x, y, t} (CSS px, ms); each call returns actions:
//   { type: 'snap', x, y, speed, how: 'tap'|'swipe' }  (x, y in image px)  or  { type: 'poke', region, x, y, slow }
export class TouchTracker {
  constructor({ regions, toImage, opts = {} } = {}) {
    this.regions = typeof regions === 'function' ? regions : () => regions;
    this.toImage = toImage || ((x, y) => [x, y]);
    this.o = { ...TOUCH, ...opts };
    this.ptrs = new Map();
  }

  down(e) {
    const [ix, iy] = this.toImage(e.x, e.y);
    const region = regionAt(this.regions(), ix, iy);
    const s = { t0: e.t, x0: e.x, y0: e.y, img0: [ix, iy], region, samples: [{ t: e.t, x: e.x, y: e.y, ix, iy }],
      fired: false, maxSpeed: 0 };
    this.ptrs.set(e.id, s);
    if (this.o.snap && region === 'navel') { s.fired = true; return [{ type: 'snap', x: ix, y: iy, speed: 0, how: 'tap' }]; }
    return [];
  }

  move(e) {
    const s = this.ptrs.get(e.id);
    if (!s || s.fired) return [];
    const [ix, iy] = this.toImage(e.x, e.y);
    const cur = { t: e.t, x: e.x, y: e.y, ix, iy };
    const prev = s.samples;
    // velocity over the last windowMs: from the oldest sample inside the window (or the last one, if it is recent)
    let ref = null;
    for (const q of prev) if (e.t - q.t <= this.o.windowMs && q.t < e.t) { ref = q; break; }
    if (!ref && prev.length && e.t - prev[prev.length - 1].t <= this.o.windowMs * 2 && prev[prev.length - 1].t < e.t) ref = prev[prev.length - 1];
    prev.push(cur);
    while (prev.length > 2 && e.t - prev[0].t > 250) prev.shift();
    if (!ref) return [];
    const speed = Math.hypot(e.x - ref.x, e.y - ref.y) / ((e.t - ref.t) / 1000);
    s.maxSpeed = Math.max(s.maxSpeed, speed);
    if (speed < this.o.swipeSpeed) return [];
    const R = this.regions(), N = R && R.navel;
    if (!N) return [];
    const vx = ix - ref.ix, vy = iy - ref.iy, wx = N.x - ix, wy = N.y - iy, dist = Math.hypot(wx, wy);
    const cos = dist <= N.r ? 1 : (vx * wx + vy * wy) / ((Math.hypot(vx, vy) * dist) || 1);
    const near = dist <= this.o.nearPx || inBox(R.stomach, ix, iy);
    if (this.o.snap && cos >= this.o.aimCos && near) { s.fired = true; return [{ type: 'snap', x: ix, y: iy, speed, how: 'swipe' }]; }
    return [];
  }

  up(e) {
    const s = this.ptrs.get(e.id);
    this.ptrs.delete(e.id);
    if (!s || s.fired) return [];
    const dur = e.t - s.t0;
    if (this.o.snap && s.region === 'stomach' && dur <= this.o.tapMs) return [{ type: 'snap', x: s.img0[0], y: s.img0[1], speed: 0, how: 'tap' }];
    if (!s.region || (this.o.snap && s.region === 'navel')) return [];
    return [{ type: 'poke', region: s.region, x: Math.round(s.img0[0]), y: Math.round(s.img0[1]), slow: dur > this.o.tapMs }];
  }

  cancel(e) { this.ptrs.delete(e.id); return []; }
}

// --- the body -------------------------------------------------------------------------------------------------
export class Body {
  // drawn: false while the art in rig/ isn't his (main.js checks rig.json's subject): no features, no mirror
  constructor(rig, { bus = null, drawn = true } = {}) {
    this.rig = rig;
    this.drawn = drawn !== false;
    this.p = rig.params;
    this.bus = bus;
    this.t = 0;
    this.seed = Math.random() * 100;
    this.gx = new Spring(55, 0.9); this.gy = new Spring(55, 0.9);           // eyes: fast, a touch of overshoot
    this.hx = new Spring(7, 1); this.hy = new Spring(7, 0.8);                // head translation
    this.tx = new Spring(6, 1); this.ty = new Spring(6, 1);                  // head turn
    this.roll = new Spring(5, 0.9);
    this.sx = new Spring(5, 0.32); this.sy = new Spring(5, 0.4);             // hair: lags and swings
    this.bx = new Spring(1.6, 1);                                            // weight shift
    this.breathPhase = 0;
    this.blinkT = -1; this.nextBlink = rnd(1, 4);
    this.attn = { kind: 'at', until: 0 };
    this.nextMicro = 0; this.micro = [0, 0];
    this.nextAside = 0;
    this.nextShift = rnd(6, 14);
    this.nextNod = 0;
    this.expr = { name: 'neutral', s: 1, at: 0, hold: 0 };
    this.baseline = 'neutral';
    this.valence = 0;
    this.live = 1;                       // idle liveliness from valence
    this.thinking = false; this.thinkingSince = 0;
    this.listening = false;
    this.asleep = false;
    this.tired = false;
    this.speaking = false;
    this._speakHint = null;
    this.question = false;
    this.face = null;
    // wall: on = the real wall (getter); show = its face is up (real, releasing, or shown in the mirror)
    this._wall = { on: false, show: false, reason: '', since: 0, cap: 1, face: null, queued: null, releaseAt: 0,
      practiceUntil: 0, pending: null, pose: null };
    this._pitch = new Ease(0);
    this._hold = new Ease(0);
    this._still = new Ease(0);
    this._snap = null;
    this._lastSnapAt = -1e9;
    this._beat = null;
    this.phone = false;                  // on his phone (setPhone)
    this._phone = new Ease(0);           // how far into the posture, 0..1
    this._phoneW = 0;                    // the posture as drawn last frame (the mirror reads it)
    this.lastTouch = null;
    this._unbindTouch = null;
    for (const k of ['smileHold', 'pitch', 'still']) if (typeof this.p[k] !== 'number') this.p[k] = 0;
  }

  _plates() { return (this.rig.M && this.rig.M.plates) || Object.fromEntries(FACES.map(f => [f, {}])); }

  _emit(ev) {
    if (!this.bus || typeof this.bus.emit !== 'function') return;
    try { this.bus.emit(ev); } catch (e) { console.warn('body: bus', e); }
  }

  // --- what the mind and senses tell the body ------------------------------------------------------------
  feel(name, s = 0.7) {
    name = String(name || 'neutral').toLowerCase().trim();
    if (!this._plates()[name]) name = EXPR_ALIASES[name] || 'neutral';
    s = clamp(Number(s) || 0.6, 0.1, 1);
    if (s < 0.3 && name !== 'neutral') name = this.baseline;   // too faint to show on this face
    if (this._snap && !this._snap.warm) { this._snap.queued = { name, s }; return; }
    if (this._wall.show) { this._wall.queued = { name, s }; return; }   // the smile is held; this lands after
    this.expr = { name, s, at: this.t, hold: 3 + s * 9 };
  }

  look(where, secs) {
    const w = String(where || 'at').toLowerCase();
    if (this._snap && !this._snap.warm) return;
    if (this._wall.show && w !== 'at') return;                              // eyes stay on them
    const dur = secs || (w === 'at' ? 0 : rnd(1.2, 3));
    this.attn = { kind: w, until: this.t + dur, side: Math.random() < 0.5 ? -1 : 1 };
  }

  setThinking(v) {
    if (v && !this.thinking) {
      this.thinkingSince = this.t;
      // people glance away while they put a thought together, more often for longer ones
      if (Math.random() < 0.55 && !this.asleep && !this._held()) this.attn = { kind: 'aside', until: this.t + rnd(0.6, 1.6), side: Math.random() < 0.5 ? -1 : 1, up: Math.random() < 0.6 };
    }
    this.thinking = v;
  }

  setListening(v) { this.listening = v; if (v) this.nextNod = this.t + rnd(1.2, 2.5); }

  setAsleep(v) {
    v = !!v;
    if (v && (this._wall.on || this._wall.show)) this._wallOff('asleep', true);
    this.asleep = v;
    if (v) { this._beat = null; if (!this._snap) this.expr = { name: 'neutral', s: 1, at: this.t, hold: 1e9 }; }
  }

  setTired(v) { this.tired = v; }

  // on his phone: head tipped, eyes down toward the card. Held under any beat, never cancelling one.
  setPhone(on) {
    on = !!on;
    if (on === this.phone) return true;
    this.phone = on;
    this._phone.set(on ? 1 : 0, PHONE.ease, this.t);
    return true;
  }

  // a phrase of his starts playing
  phrase(text) {
    const t = String(text || '').trim();
    this.question = /\?\s*$/.test(t);
    if (this._held()) { this.question = false; return; }                  // still: no tilt, no nod, no glance
    if (this.question) this.roll.t = rnd(0.018, 0.03) * (Math.random() < 0.5 ? -1 : 1);
    if (/[.!]\s*$/.test(t) && Math.random() < 0.55) this._nodLater = this.t + rnd(0.3, 0.8);
    if (!this.question && Math.random() < 0.18) this.attn = { kind: 'aside', until: this.t + rnd(0.5, 1.2), side: Math.random() < 0.5 ? -1 : 1, up: Math.random() < 0.4 };
  }

  nod(depth = 1) {
    if (this._held()) return;
    this.hy.kick(28 * depth); this.roll.kick(0.02 * (Math.random() - 0.5));
  }

  _held() { return this._wall.show || (this._snap && !this._snap.warm); }

  // spec §9 state vector; any subset
  setState({ emotion, valence, wall, speaking } = {}) {
    if (emotion != null) {
      if (typeof emotion === 'string') this.feel(emotion);
      else if (emotion.name) this.feel(emotion.name, emotion.s != null ? emotion.s : emotion.strength);
    }
    if (valence != null && Number.isFinite(Number(valence))) {
      const v = clamp(Number(valence), -1, 1);
      this.valence = v;
      this.live = clamp(0.85 + 0.25 * v, 0.6, 1.1);
      const base = v > 0.45 ? 'smile' : 'neutral';
      if (base !== this.baseline) {
        const resting = this.expr.name === this.baseline && this.expr.hold >= 1e8;
        this.baseline = base;
        if (resting && !this.asleep && !this._held()) this.expr = { name: base, s: 1, at: this.t, hold: 1e9 };
      }
    }
    if (wall != null && !!wall !== this.wall) this.setWall(!!wall, { reason: 'state' });
    if (speaking !== undefined) this._speakHint = speaking == null ? null : !!speaking;
  }

  // --- the wall -------------------------------------------------------------------------------------------------
  get wall() { return this._wall.on || !!this._wall.pending; }

  setWall(on, { reason = '' } = {}) {
    on = !!on;
    const W = this._wall;
    if (on) {
      if (W.on || W.pending) { W.reason = reason || W.reason; return; }
      if (this._snap && !this._snap.warm) { W.pending = reason || 'wall'; return; }   // after the reflex
      W.on = true; W.reason = reason; W.since = this.t;
      W.practiceUntil = 0;
      this._wallUp();
      this._emit({ source: 'body', kind: 'body.wall', data: { on: true, reason } });
    } else {
      if (W.pending) { W.pending = null; return; }
      if (!W.on) return;
      this._wallOff(reason, false);
    }
  }

  _wallOff(reason, immediate) {
    const W = this._wall, was = W.on;
    W.on = false; W.pending = null;
    if (was) this._emit({ source: 'body', kind: 'body.wall', data: { on: false, reason } });
    this._wallDown(immediate);
  }

  // the face of it: the smile freezes, chin drops, stillness
  _wallUp() {
    const W = this._wall, p = this.p, t = this.t;
    W.releaseAt = 0;
    if (!W.show) {                                     // (re-raised while releasing: the face never let go)
      W.show = true;
      W.cap = this._pinSmile();
      W.face = p.expr;
      W.queued = null;
      this.expr = { name: p.expr, s: 1, at: t, hold: 1e9 };
      // he freezes where he is (no drifting back to centre); any weight shift in progress stops
      W.pose = { tx: this.tx.x, ty: this.ty.x, hx: this.hx.x, hy: this.hy.x, roll: this.roll.x };
      this.bx.t = this.bx.x; this.bx.v = 0;
    }
    this._pitch.set(WALL.pitch, WALL.pitchIn, t);
    this._hold.set(1, 0.15, t);
    this._still.set(1, 0.25, t);
    this.attn = { kind: 'at', until: 0 };
    this._nodLater = 0; this._beat = null;
    this.question = false;
  }

  _wallDown(immediate = false) {
    const W = this._wall, t = this.t;
    W.practiceUntil = 0;
    if (!W.show) return;
    if (immediate) {
      W.show = false; W.releaseAt = 0; W.queued = null;
      this._pitch.set(0, 0.2, t); this._hold.set(0, 0, t); this._still.set(0, 0.1, t);
      return;
    }
    this._pitch.set(0, WALL.release, t); this._hold.set(0, WALL.release, t); this._still.set(0, WALL.release, t);
    W.releaseAt = t + WALL.release;
  }

  // release ramp over: warm again, and whatever he felt meanwhile lands now
  _wallDone() {
    const W = this._wall, p = this.p;
    W.show = false; W.releaseAt = 0;
    const q = W.queued; W.queued = null;
    if (q) this.feel(q.name, q.s);
    else if (!this.asleep) this.expr = { name: SMILEY.has(p.expr) && p.expr !== 'laugh' ? p.expr : 'smile', s: 0.6, at: this.t, hold: 3 };
  }

  // stop the face where it is if it is already a smile; otherwise pin one. Returns how far the crossfade may go.
  _pinSmile() {
    const p = this.p;
    const mid = p.prevExpr !== p.expr && p.exprT < 0.98;
    const dom = !mid || p.exprT >= 0.5 ? p.expr : p.prevExpr;
    const onTop = () => { if (dom !== p.expr) { p.prevExpr = p.expr; p.expr = dom; p.exprT = 1 - p.exprT; } };
    if (dom === 'laugh') {                      // a laugh can't be held still (it never blinks); hold an open grin, eyes on them
      p.prevExpr = 'laugh'; p.expr = 'grin'; p.exprT = 0; return 1;
    }
    if (SMILEY.has(dom)) {
      if (!mid) { p.prevExpr = p.expr; p.exprT = 1; return 1; }
      const other = dom === p.expr ? p.prevExpr : p.expr;
      onTop();
      return other === 'neutral' ? p.exprT : 1;  // part-width already: it stops right there
    }
    if (dom === 'neutral') { p.prevExpr = 'neutral'; p.expr = 'smile'; p.exprT = 0; return WALL.width; }
    p.prevExpr = dom; p.expr = 'smile'; p.exprT = 0; return 1;
  }

  // --- the snap ---------------------------------------------------------------------------------------------------
  snap({ x, y } = {}) {
    if (this.t - this._lastSnapAt < SNAP.cooldown) return false;
    this._lastSnapAt = this.t;
    const p = this.p, t = this.t, W = this._wall;
    const R = this.rig.regions || {}, N = R.navel || { x: 838, y: 985 };
    x = Number.isFinite(x) ? x : N.x; y = Number.isFinite(y) ? y : N.y;
    // whatever else was going on stops: the wall, a beat, a mirror pose
    if (W.on) { W.on = false; this._emit({ source: 'body', kind: 'body.wall', data: { on: false, reason: 'snap' } }); }
    W.pending = null; W.show = false; W.releaseAt = 0; W.practiceUntil = 0; W.queued = null;
    this._beat = null; this._nodLater = 0; this.question = false;
    // t=0: a hard cut to cold. No crossfade.
    p.expr = 'annoyed'; p.prevExpr = 'annoyed'; p.exprT = 1;
    this.expr = { name: 'annoyed', s: 1, at: t, hold: 1e9 };
    // eyes on the hand (measured from between his eyes, about (835, 370) on his rig)
    const gaze = [clamp((x - 835) * 0.02, -5.5, 5.5), clamp((y - 370) * 0.0065 + 0.4, -2.5, 3.8)];
    this.gx.x = this.gx.t = gaze[0]; this.gy.x = this.gy.t = gaze[1]; this.gx.v = this.gy.v = 0;
    p.gaze[0] = gaze[0]; p.gaze[1] = gaze[1];
    p.blink = 0; this.blinkT = -1; this._double = false;
    // head jerks back and up, weight goes away from the hand
    const side = Math.abs(x - N.x) > 12 ? Math.sign(x - N.x) : (Math.random() < 0.5 ? -1 : 1);
    this.hy.kick(-SNAP.kickUp); this.ty.kick(-SNAP.kickChin); this.tx.kick(-side * SNAP.kickAway);
    this.roll.kick(-side * 0.06);
    this.bx.t = -side * SNAP.lean; this.bx.kick(-side * SNAP.leanKick);
    this._pitch.set(SNAP.chinUp, 0.08, t);
    this._hold.set(0, 0, t); this._still.set(1, 0, t);
    p.smileHold = 0; p.still = 1;
    this.attn = { kind: 'at', until: 0 };
    const queued = this._snap && !this._snap.warm ? this._snap.queued : null;   // a restarted reflex keeps it
    this._snap = { t0: t, x, y, side, gaze, warmAt: t + rnd(SNAP.warmFrom, SNAP.warmTo), warm: false, mid: false,
      queued, breath0: p.breath, held: true };
    return true;
  }

  _snapPhase() {
    const S = this._snap, t = this.t, st = t - S.t0;
    if (!S.mid && st >= SNAP.stiff) { S.mid = true; this._pitch.set(-2, 0.5, t); }
    if (!S.warm && t >= S.warmAt) {
      S.warm = true;
      const q = S.queued;
      if (q) this.feel(q.name, q.s);
      else this.feel(Math.random() < 0.7 ? 'grin' : 'laugh', 0.7);
      this._pitch.set(0, 0.35, t); this._still.set(0, 0.3, t);
      this.attn = { kind: 'at', until: 0 };
      this.bx.t = rnd(-0.8, 0.8);
      this.nextShift = t + rnd(5, 10);
      if (this.blinkT < 0) this.blinkT = 0;                                 // the reset blink
    }
    if (S.warm && t >= S.warmAt + SNAP.done) {
      this._snap = null;
      if (this.asleep) this.expr = { name: 'neutral', s: 1, at: t, hold: 1e9 };
      const r = this._wall.pending;
      if (r) { this._wall.pending = null; this.setWall(true, { reason: r }); }
    }
  }

  // --- touch on the canvas ------------------------------------------------------------------------------------
  bindTouch(canvas) {
    if (this._unbindTouch) this._unbindTouch();
    const rig = this.rig;
    const tracker = this._tracker = new TouchTracker({
      regions: () => rig.regions,
      toImage: (x, y) => (rig.screenToImage ? rig.screenToImage(x, y) : [x, y]),
    });
    const ptr = (e) => ({ id: e.pointerId, x: e.clientX, y: e.clientY, t: e.timeStamp });
    const run = (acts, e) => { for (const a of acts) this._touch(a, e); };
    const down = (e) => {
      if (e.pointerType === 'mouse' && e.button !== 0) return;
      try { canvas.setPointerCapture(e.pointerId); } catch (err) { /* not capturable: fine */ }
      run(tracker.down(ptr(e)), e);
    };
    const move = (e) => {
      if (!tracker.ptrs.has(e.pointerId)) return;                           // only pointers that pressed on him
      const list = (e.getCoalescedEvents && e.getCoalescedEvents()) || [];
      for (const c of (list.length ? list : [e])) { const a = tracker.move(ptr(c)); if (a.length) { run(a, e); break; } }
    };
    const up = (e) => run(tracker.up(ptr(e)), e);
    const cancel = (e) => tracker.cancel(ptr(e));
    canvas.addEventListener('pointerdown', down);
    canvas.addEventListener('pointermove', move);
    canvas.addEventListener('pointerup', up);
    canvas.addEventListener('pointercancel', cancel);
    this._unbindTouch = () => {
      canvas.removeEventListener('pointerdown', down);
      canvas.removeEventListener('pointermove', move);
      canvas.removeEventListener('pointerup', up);
      canvas.removeEventListener('pointercancel', cancel);
      this._unbindTouch = null;
    };
    return this._unbindTouch;
  }

  _touch(a, e) {
    const at = e && Number.isFinite(e.timeStamp) ? e.timeStamp : null;
    const handled = typeof performance !== 'undefined' ? performance.now() : null;
    if (a.type === 'snap') {
      const fired = this.snap({ x: a.x, y: a.y });                          // the reflex first, in this same event
      if (fired) this._drawNow();
      this.lastTouch = { type: 'snap', fired, how: a.how, at, handled, drawn: fired && typeof performance !== 'undefined' ? performance.now() : null,
        x: a.x, y: a.y, speed: a.speed };
      if (fired) this._emit({ source: 'touch', kind: 'touch.snap',
        data: { x: Math.round(a.x), y: Math.round(a.y), speed: Math.round(a.speed || 0), how: a.how } });
    } else if (a.type === 'poke') {
      this.lastTouch = { type: 'poke', at, region: a.region, slow: a.slow };
      this._emit({ source: 'touch', kind: 'touch.poke', data: { region: a.region, x: a.x, y: a.y, slow: a.slow } });
    }
  }

  // The cold face goes out now, not on the next animation frame: a phone running 30 fps (or a busy one) would
  // otherwise add up to a frame and a draw before anything shows. The loop draws again as usual.
  _drawNow() {
    const r = this.rig;
    if (!r || !r.gl || typeof r.draw !== 'function') return;
    try { r.draw(0); } catch (e) { /* the loop will draw it */ }
  }

  // --- idle beats, the mirror, what this body can do ----------------------------------------------------------
  beat(kind) {
    if (this._wall.show || this._snap || this.asleep || (this._beat && this.t < this._beat.until)) return false;
    const t = this.t;
    switch (kind) {
      case 'sigh': this._beat = { kind, t0: t, until: t + 2.6, b0: this.p.breath }; return true;
      case 'stretch': this._beat = { kind, t0: t, until: t + 2.8, b0: this.p.breath, side: Math.random() < 0.5 ? -1 : 1 }; return true;
      case 'glance':
        this._beat = { kind, t0: t, until: t + 1.8 };
        this.attn = { kind: Math.random() < 0.6 ? 'aside' : 'away', until: t + rnd(0.8, 1.5), side: Math.random() < 0.5 ? -1 : 1, up: Math.random() < 0.4 };
        return true;
      case 'hum':
        this._beat = { kind, t0: t, until: t + 3.4 };
        if (this.expr.name === this.baseline) this.feel('smile', 0.4);
        return true;
      case 'hands':
        // a change of clothes: eyes down on it a moment
        this._beat = { kind, t0: t, until: t + 2.2 };
        this.attn = { kind: 'down', until: t + rnd(1.6, 2.1), side: Math.random() < 0.5 ? -1 : 1 };
        return true;
      case 'lookUp':
        // up from his phone at them a moment, then back to it (nothing to look up from when he isn't on it)
        if (!this.phone) return false;
        this._beat = { kind, t0: t, until: t + PHONE.lookUp };
        this.attn = { kind: 'at', until: 0 };
        return true;
      default: return false;
    }
  }

  // honest self-view. With a face name (or 'wall') he shows it for a moment, then goes back to normal.
  mirror(expr = null) {
    if (!this.drawn) return null;
    let shown = null;
    let e = expr == null ? '' : String(expr).toLowerCase().trim();
    if (e && e !== 'wall' && !this._plates()[e]) e = EXPR_ALIASES[e] || '';
    if (e && !this._snap && !this.asleep) {
      if (e === 'wall') {
        if (!this._wall.on) { this._wallUp(); this._wall.practiceUntil = this.t + WALL.mirrorSecs; }
        shown = 'wall';
      } else if (!this._wall.show) {
        this.expr = { name: e, s: 1, at: this.t, hold: MIRROR_SECS };
        this.attn = { kind: 'at', until: 0 };
        shown = e;
      }
    }
    return this._describe(shown);
  }

  _describe(shown) {
    const p = this.p, W = this._wall, S = this._snap && !this._snap.warm ? this._snap : null;
    const wall = shown === 'wall' || W.show;
    const name = wall ? (W.face || p.expr) : shown || this.expr.name || p.expr;
    const strength = wall ? +(W.cap || 1).toFixed(2) : +(shown ? 1 : this.expr.s || 1).toFixed(2);
    const face = FACE_WORDS[name] || name;
    const pitch = wall ? WALL.pitch : (this._pitch.to != null ? this._pitch.to : p.pitch);
    const a = this.attn.kind;
    const phone = !wall && !S && !this.asleep && this.phone && this._phoneW > 0.5;
    const gaze = this.asleep && !S ? 'eyes shut' : S ? 'eyes down' : a === 'at' ? (phone ? 'eyes on your phone' : this.face ? 'eyes on them' : 'eyes ahead')
      : a === 'down' ? 'eyes down' : a === 'up' ? 'eyes up' : 'eyes to the side';
    const head = phone ? 'head tipped down' : pitch > 5 ? 'chin down' : pitch < -4 ? 'chin up' : Math.abs(p.roll) > 0.025 ? 'head tilted' : 'chin level';
    const breath = this.asleep && !S ? 'breathing slow' : S ? 'holding your breath' : wall ? `held still${(W.cap || 1) < 0.95 ? ' at half-width' : ''}`
      : this.speaking ? 'talking' : '';
    // what he has on, as it's drawn (with the minor hold the screen shows his usual)
    const L = this._look, worn = L ? mirrorClause(shownState(L.state, L.art, L.hold)) : '';
    return { expr: wall ? 'wall' : name, face: name, strength, gaze, head, wall, asleep: !!this.asleep, speaking: !!this.speaking, phone,
      text: [face, gaze, head, breath, worn].filter(Boolean).join('; ') };
  }

  // body features for MIRROR DUTY (the reflex is deliberately not one of them)
  features() {
    const M = this.rig && this.rig.M;
    if (!this.drawn || !M || !M.plates) return [];
    const n = Object.keys(M.plates).length;
    const out = [{ id: 'face-2d', label: `a live 2D face and body: breathing, blinking, ${NUMBERS[n] || n} faces` }];
    if (M.mouths && Object.keys(M.mouths).length) out.push({ id: 'lipsync', label: 'lips that keep up when you talk' });
    out.push({ id: 'mirror', label: 'a mirror: you can look at your own face' });
    // what can come off, while nobody under 18 is at the phone (then it's new to him once they've gone)
    if (this._look && !this._look.hold && changeable(this._look.art)) out.push({ id: 'dress', label: 'clothes that come off and go back on' }, ...offFeatures(this._look.art));
    return out;
  }

  // what he has on (js/look.js view()): the rig composes it; resolves when the picture changed
  setLook(view) {
    this._look = view && view.state ? { state: view.state, art: view.art || null, hold: !!view.hold } : null;
    if (!this._look || !this.rig || typeof this.rig.setLook !== 'function') return Promise.resolve(false);
    const d = drawState(this._look.state, this._look.art, this._look.hold);
    return d ? this.rig.setLook(d).catch(() => false) : Promise.resolve(false);
  }

  // --- every frame -----------------------------------------------------------------------------------------
  update(dt, { mouth, face } = {}) {
    dt = Math.min(dt, 0.1);
    this.t += dt;
    const t = this.t, p = this.p, W = this._wall;
    this.face = face && face.present ? face : null;
    this.speaking = !!(mouth && mouth.amt > 0.02) || this._speakHint === true;

    if (W.releaseAt && t >= W.releaseAt) this._wallDone();
    if (W.practiceUntil && t >= W.practiceUntil) { W.practiceUntil = 0; if (!W.on) this._wallDown(false); }
    if (this._snap) this._snapPhase();
    const S = this._snap, st = S ? t - S.t0 : 1e9;
    const cold = !!S && !S.warm && st < SNAP.still;                       // perfectly still, eyes wide
    const still = cold ? 1 : clamp(this._still.step(t), 0, 1);
    p.still = still;
    p.pitch = this._pitch.step(t);
    p.smileHold = this._hold.step(t);
    const idle = cold ? 0 : this.live * (1 - still * (1 - WALL.idle));   // idle noise: x0.1 at full stillness
    const held = W.show || (!!S && !S.warm);
    const asleep = this.asleep && !S;
    const B = this._beat && t < this._beat.until ? this._beat : null;
    if (this._beat && !B) this._beat = null;
    const bt = B ? t - B.t0 : 0;
    // his phone: how far into the posture this frame (0 while he isn't on it, so nothing below changes then).
    // The wall, the snap and sleep win over it; lookUp lifts him off it for the beat.
    let ph = 0;
    if (this.phone || this._phone.v) {
      ph = this._phone.step(t) * (1 - still) * (asleep ? 0 : 1);
      if (B && B.kind === 'lookUp') ph *= 1 - Math.min(smooth(clamp(bt / PHONE.up, 0, 1)), smooth(clamp((B.until - t) / PHONE.down, 0, 1)));
    }
    this._phoneW = ph;

    // breathing: slower asleep, faster when wound up; talking breath is shallower; held through the snap
    const bpm = asleep ? 9 : this.expr.name === 'angry' ? 19 : this.tired ? 12 : 14;
    const depth = (asleep ? 1.25 : this.speaking ? 0.6 : 1) * (1 - still * (1 - WALL.breath));
    if (S && S.held && st < SNAP.breath) {
      p.breath = S.breath0 + (0.85 - S.breath0) * Math.min(1, st / 0.12);   // sharp intake, then held
    } else if (B && (B.kind === 'sigh' || B.kind === 'stretch')) {
      const peak = B.kind === 'sigh' ? 1.7 : 1.5, up = B.kind === 'sigh' ? 1.0 : 1.2, dur = B.until - B.t0;
      p.breath = bt < up ? B.b0 + (peak - B.b0) * smooth(bt / up) : peak * (1 - smooth(clamp((bt - up) / (dur - up), 0, 1)));
      this.breathPhase = 0;
    } else {
      if (S && S.held) {                                                     // let go of the breath where it is
        S.held = false;
        this.breathPhase = Math.acos(clamp(1 - 2 * p.breath / (depth || 1), -1, 1));
      }
      this.breathPhase += dt * bpm / 60 * Math.PI * 2;
      p.breath = (1 - Math.cos(this.breathPhase)) / 2 * depth;
    }

    // eyes: where his attention is
    let gx = 0, gy = 0.6;
    if (S && !S.warm && st < SNAP.eyesBack) { gx = S.gaze[0]; gy = S.gaze[1]; }
    else {
      const a = this.attn;
      if (a.until && t > a.until) this.attn = { kind: 'at', until: 0 };
      const k = this.attn.kind;
      if (k === 'at') {
        if (this.face) { gx = clamp(this.face.x * 4.5, -5.5, 5.5); gy = clamp(this.face.y * 2.5 + 0.4, -2.5, 3.5); }
      } else if (k === 'aside') { gx = 4.6 * a.side; gy = a.up ? -2.4 : 2.2; }
      else if (k === 'away') { gx = 5.2 * a.side; gy = 1.2; }
      else if (k === 'down') { gx = 0.8 * a.side; gy = 3.6; }
      else if (k === 'up') { gx = 1.5 * a.side; gy = -2.8; }
      else if (k === 'left') { gx = 5.5; gy = 0.3; }      // his left is screen right
      else if (k === 'right') { gx = -5.5; gy = 0.3; }
      // listening, he occasionally drops his eyes or glances off for a beat, then comes back
      if (!asleep && !held && !this.thinking && k === 'at' && t > this.nextAside) {
        this.nextAside = t + rnd(this.speaking ? 3 : 4, this.speaking ? 7 : 11);
        if (this.nextAside && Math.random() < 0.35) this.attn = { kind: Math.random() < 0.6 ? 'aside' : 'down', until: t + rnd(0.5, 1.4), side: Math.random() < 0.5 ? -1 : 1, up: Math.random() < 0.3 };
      }
    }
    if (ph) p.pitch += PHONE.pitch * ph;                   // head tipped to his phone
    gy -= p.pitch * GAZE_PER_DEG;                          // chin down, eyes up: still on them
    if (ph && this.attn.kind === 'at' && !(S && !S.warm && st < SNAP.eyesBack)) {
      gx += (PHONE.gaze[0] - gx) * ph; gy += (PHONE.gaze[1] - gy) * ph;   // ... or down on his phone
    }
    // long think: the face shows it
    if (this.thinking && !held && t - this.thinkingSince > 2.6 && this.expr.name === this.baseline && !asleep) this.feel('think', 0.6);
    // tiny fixational movements
    if (t > this.nextMicro) { this.nextMicro = t + rnd(0.5, 1.8); this.micro = [rnd(-0.35, 0.35), rnd(-0.25, 0.25)]; }
    const mk = cold ? 0 : 1;
    const tgx = gx + this.micro[0] * mk, tgy = gy + this.micro[1] * mk;
    if (!cold && Math.hypot(tgx - this.gx.t, tgy - this.gy.t) > 2.5 && Math.random() < 0.35 && this.blinkT < 0) this.blinkT = 0;  // blink on a big glance
    this.gx.t = tgx; this.gy.t = tgy;
    p.gaze[0] = this.gx.step(dt); p.gaze[1] = this.gy.step(dt);

    // blinking: irregular, a bit more while talking, double blinks now and then; rarer when he holds still
    if (asleep) p.blink = Math.min(1, p.blink + dt * 3);
    else if (cold) { p.blink = 0; this.blinkT = -1; this.nextBlink = Math.max(this.nextBlink, t + 0.2); }
    else if (B && B.kind === 'stretch' && bt > 0.5 && bt < 1.7) { p.blink = Math.min(1, p.blink + dt * 5); this.blinkT = -1; }
    else {
      if (this.blinkT < 0 && t > this.nextBlink) {
        this.blinkT = 0;
        this.nextBlink = t + (this.speaking ? rnd(1.6, 4.2) : rnd(2.2, 6.5)) * (this.tired ? 0.75 : 1) * (1 + still * (WALL.blink - 1));
        if (Math.random() < 0.12) this._double = true;
      }
      if (this.blinkT >= 0) {
        this.blinkT += dt;
        const c = 0.07, h = 0.05, o = this.tired ? 0.2 : 0.13;
        const b = this.blinkT;
        p.blink = b < c ? b / c : b < c + h ? 1 : b < c + h + o ? 1 - (b - c - h) / o : 0;
        if (b >= c + h + o) { this.blinkT = -1; if (this._double) { this._double = false; this.nextBlink = t + 0.12; } }
      } else p.blink = Math.max(0, p.blink - dt * 6);
    }
    p.lids = this.tired && this.expr.name === 'neutral' && !held ? 'half' : 'open';

    // head: follows the eyes partway, drifts, bobs a little with his voice, nods; barely moves while he holds still
    const lv = mouth ? mouth.amt : 0;
    const follow = 1 - still;                              // still: the eyes track them, the head does not
    let aTx = p.gaze[0] * 0.55 * follow, aTy = p.gaze[1] * 0.3 * follow, aHx = 0;
    let aHy = lv * 0.9 * (1 - still * 0.9) + (asleep ? 4.5 : 0);
    let aRoll = (asleep ? 0.035 : 0) + (this.listening && !held ? 0.012 : 0);
    const pose = W.show && W.pose;
    if (pose) {                                            // held where the wall found him
      aTx += (pose.tx - aTx) * still; aTy += (pose.ty - aTy) * still; aHx += (pose.hx - aHx) * still;
      aHy += (pose.hy - aHy) * still; aRoll += (pose.roll - aRoll) * still;
    }
    this.tx.t = aTx + noise(t * 0.5, this.seed) * 0.8 * idle;
    this.ty.t = aTy + noise(t * 0.45, this.seed + 3) * 0.4 * idle;
    this.hx.t = aHx + noise(t * 0.4, this.seed + 7) * 1.2 * idle;
    this.hy.t = aHy + noise(t * 0.37, this.seed + 11) * 0.8 * idle;
    if (S && !S.warm) { this.hy.t += SNAP.holdBack; this.tx.t += -S.side * 1.5; }
    let rollT = aRoll + noise(t * 0.33, this.seed + 17) * 0.012 * idle;
    if (B) {
      const env = Math.sin(Math.PI * clamp(bt / (B.until - B.t0), 0, 1));
      if (B.kind === 'sigh' && bt > 1.0) { this.hy.t += 2.5 * env; rollT += 0.012 * env; if (this.attn.kind === 'at' && bt < 1.1) this.attn = { kind: 'down', until: t + 1.0, side: 1 }; }
      if (B.kind === 'stretch') { rollT += 0.045 * B.side * env; this.hy.t -= 1.5 * env; this.bx.t = 2 * B.side * env; }
      if (B.kind === 'hum') { rollT += 0.016 * Math.sin(bt * Math.PI * 2 * 0.8) * env; this.hy.t += 0.7 * Math.sin(bt * Math.PI * 2 * 1.6) * env; }
    }
    if (B && B.kind === 'stretch' && !B.chin) { B.chin = true; this._pitch.set(-6, 0.6, t); }
    if (B && B.kind === 'stretch' && bt > 1.8 && !B.back) { B.back = true; this._pitch.set(0, 0.6, t); }
    if (!this.question || held) this.roll.t = rollT;
    if (!held) {
      if (this._nodLater && t > this._nodLater) { this._nodLater = 0; this.nod(0.8); }
      if (this.listening && t > this.nextNod) { this.nextNod = t + rnd(2.2, 5); if (Math.random() < 0.55) this.nod(0.6); }
    }
    const stiff = S && st < SNAP.stiff ? 2 : 1;                           // the reflex: springs twice as stiff
    p.turn[0] = this.tx.step(dt, stiff); p.turn[1] = this.ty.step(dt, stiff);
    const ox = p.headT[0], oy = p.headT[1];
    p.headT[0] = this.hx.step(dt, stiff); p.headT[1] = this.hy.step(dt, stiff);
    p.roll = this.roll.step(dt, stiff);

    // hair: swings opposite to the head's motion and settles
    const vx = (p.headT[0] - ox) / dt + this.tx.v * 0.6, vy = (p.headT[1] - oy) / dt;
    this.sx.t = clamp(-vx * 0.08, -3, 3) + noise(t * 0.6, this.seed + 23) * 0.25 * idle;
    this.sy.t = clamp(-vy * 0.05, -2, 2);
    p.sway[0] = this.sx.step(dt); p.sway[1] = this.sy.step(dt);

    // weight shifts from foot to foot every so often (not while he holds still)
    if (t > this.nextShift) { this.nextShift = t + rnd(7, 18); if (!held && !B) this.bx.t = rnd(-2.2, 2.2); }
    p.body = this.bx.step(dt, stiff) + noise(t * 0.2, this.seed + 31) * 0.4 * idle;

    // expression: quick crossfade into the new one, then it eases back toward his baseline; frozen under the wall
    if (W.show) this._wallExpression(dt); else this._expression(dt);

    // mouth from his voice (the lips stay live under the wall: the rig draws them lighter over the held smile)
    if (mouth && mouth.vis && mouth.amt > 0.04) {
      if (mouth.vis !== p.mouth) { p.prevMouth = p.mouth; p.mouth = mouth.vis; p.mouthT = p.prevMouth ? 0 : 1; }
      p.mouthT = Math.min(1, p.mouthT + dt / 0.06);
      const target = clamp(0.35 + mouth.amt * 0.75, 0, 1);
      p.mouthAmt += (target - p.mouthAmt) * Math.min(1, dt / (target > p.mouthAmt ? 0.025 : 0.07));
    } else {
      p.mouthAmt = Math.max(0, p.mouthAmt - dt / 0.08);
      if (p.mouthAmt === 0) { p.mouth = null; p.prevMouth = null; }
    }
  }

  _wallExpression(dt) {
    const p = this.p, W = this._wall;
    if (p.exprT < W.cap) p.exprT = Math.min(W.cap, p.exprT + dt / WALL.pinFade);
  }

  _expression(dt) {
    const p = this.p, e = this.expr;
    if (e.name !== this.baseline && this.t - e.at > e.hold) this.expr = { name: this.baseline, s: 1, at: this.t, hold: 1e9 };
    const want = this.expr.name;
    if (want !== p.expr) {
      p.prevExpr = p.exprT >= 0.5 ? p.expr : p.prevExpr;
      p.expr = want;
      p.exprT = 0;
    }
    if (p.exprT < 1) p.exprT = Math.min(1, p.exprT + dt / 0.18);
  }
}
