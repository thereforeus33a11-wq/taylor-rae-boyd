// Her body between thoughts: breathing, blinking, eye movements, head motion with weight, hair that swings,
// weight shifts, nods while you talk, the look-away while she thinks, sleep. Nothing loops: everything is
// driven by springs, noise and what's happening right now (her voice, your face, her mind's last feel/look).

const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const rnd = (a, b) => a + Math.random() * (b - a);
const noise = (t, s) => Math.sin(t * 0.31 + s) * 0.5 + Math.sin(t * 0.73 + s * 1.7) * 0.3 + Math.sin(t * 1.37 + s * 2.9) * 0.2;

class Spring {
  constructor(w = 20, z = 1, x = 0) { this.w = w; this.z = z; this.x = x; this.v = 0; this.t = x; }
  step(dt) {
    const n = Math.ceil(dt / 0.012), h = dt / n;
    for (let i = 0; i < n; i++) {
      const a = this.w * this.w * (this.t - this.x) - 2 * this.z * this.w * this.v;
      this.v += a * h; this.x += this.v * h;
    }
    return this.x;
  }
  kick(v) { this.v += v; }
}

const EXPR_ALIASES = {
  happy: 'smile', glad: 'smile', amused: 'grin', laughing: 'laugh', mad: 'angry', irritated: 'annoyed', skeptical: 'annoyed',
  unimpressed: 'annoyed', tired: 'neutral', sleepy: 'neutral', embarrassed: 'shy', blush: 'shy', flustered: 'shy',
  confident: 'smug', cocky: 'smug', shocked: 'surprised', startled: 'surprised', curious: 'think', thinking: 'think',
  focused: 'think', concerned: 'worried', scared: 'worried', nervous: 'worried', upset: 'sad', hurt: 'sad', sulky: 'pout',
  suspicious: 'annoyed', wary: 'annoyed', guarded: 'neutral', bored: 'pout', disgusted: 'angry', proud: 'smug', teasing: 'smug',
  playful: 'grin', warm: 'smile', soft: 'smile', relieved: 'smile', confused: 'think', puzzled: 'think', sheepish: 'shy',
};

export class Body {
  constructor(rig) {
    this.rig = rig;
    this.p = rig.params;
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
    this.fade = null;
    this.baseline = 'neutral';
    this.thinking = false; this.thinkingSince = 0;
    this.listening = false;
    this.asleep = false;
    this.tired = false;
    this.speaking = false;
    this.question = false;
    this.face = null;
  }

  // --- what the mind and senses tell the body ------------------------------------------------------------
  feel(name, s = 0.7) {
    name = String(name || 'neutral').toLowerCase().trim();
    if (!this.rig.M.plates[name]) name = EXPR_ALIASES[name] || 'neutral';
    s = clamp(Number(s) || 0.6, 0.1, 1);
    if (s < 0.3 && name !== 'neutral') name = this.baseline;   // too faint to show on this face
    this.expr = { name, s, at: this.t, hold: 3 + s * 9 };
  }

  look(where, secs) {
    const w = String(where || 'at').toLowerCase();
    const dur = secs || (w === 'at' ? 0 : rnd(1.2, 3));
    this.attn = { kind: w, until: this.t + dur, side: Math.random() < 0.5 ? -1 : 1 };
  }

  setThinking(v) {
    if (v && !this.thinking) {
      this.thinkingSince = this.t;
      // people glance away while they put a thought together, more often for longer ones
      if (Math.random() < 0.55 && !this.asleep) this.attn = { kind: 'aside', until: this.t + rnd(0.6, 1.6), side: Math.random() < 0.5 ? -1 : 1, up: Math.random() < 0.6 };
    }
    this.thinking = v;
  }

  setListening(v) { this.listening = v; if (v) this.nextNod = this.t + rnd(1.2, 2.5); }

  setAsleep(v) { this.asleep = v; if (v) this.expr = { name: 'neutral', s: 1, at: this.t, hold: 1e9 }; }

  setTired(v) { this.tired = v; }

  // a phrase of hers starts playing
  phrase(text) {
    const t = String(text || '').trim();
    this.question = /\?\s*$/.test(t);
    if (this.question) this.roll.t = rnd(0.018, 0.03) * (Math.random() < 0.5 ? -1 : 1);
    if (/[.!]\s*$/.test(t) && Math.random() < 0.55) this._nodLater = this.t + rnd(0.3, 0.8);
    if (!this.question && Math.random() < 0.18) this.attn = { kind: 'aside', until: this.t + rnd(0.5, 1.2), side: Math.random() < 0.5 ? -1 : 1, up: Math.random() < 0.4 };
  }

  nod(depth = 1) { this.hy.kick(28 * depth); this.roll.kick(0.02 * (Math.random() - 0.5)); }

  // --- every frame -----------------------------------------------------------------------------------------
  update(dt, { mouth, face } = {}) {
    dt = Math.min(dt, 0.1);
    this.t += dt;
    const t = this.t, p = this.p;
    this.face = face && face.present ? face : null;
    this.speaking = !!(mouth && mouth.amt > 0.02);

    // breathing: slower asleep, faster when wound up; talking breath is shallower
    const bpm = this.asleep ? 9 : this.expr.name === 'angry' ? 19 : this.tired ? 12 : 14;
    this.breathPhase += dt * bpm / 60 * Math.PI * 2;
    const depth = this.asleep ? 1.25 : this.speaking ? 0.6 : 1;
    p.breath = (1 - Math.cos(this.breathPhase)) / 2 * depth;

    // eyes: where her attention is
    let gx = 0, gy = 0.6;
    const a = this.attn;
    if (a.until && t > a.until) this.attn = { kind: 'at', until: 0 };
    const k = this.attn.kind;
    if (k === 'at') {
      if (this.face) { gx = clamp(this.face.x * 4.5, -5.5, 5.5); gy = clamp(this.face.y * 2.5 + 0.4, -2.5, 3.5); }
    } else if (k === 'aside') { gx = 4.6 * a.side; gy = a.up ? -2.4 : 2.2; }
    else if (k === 'away') { gx = 5.2 * a.side; gy = 1.2; }
    else if (k === 'down') { gx = 0.8 * a.side; gy = 3.6; }
    else if (k === 'up') { gx = 1.5 * a.side; gy = -2.8; }
    else if (k === 'left') { gx = 5.5; gy = 0.3; }      // her left is screen right
    else if (k === 'right') { gx = -5.5; gy = 0.3; }
    // listening, she occasionally drops her eyes or glances off for a beat, then comes back
    if (!this.asleep && !this.thinking && k === 'at' && t > this.nextAside) {
      this.nextAside = t + rnd(this.speaking ? 3 : 4, this.speaking ? 7 : 11);
      if (this.nextAside && Math.random() < 0.35) this.attn = { kind: Math.random() < 0.6 ? 'aside' : 'down', until: t + rnd(0.5, 1.4), side: Math.random() < 0.5 ? -1 : 1, up: Math.random() < 0.3 };
    }
    // long think: the face shows it
    if (this.thinking && t - this.thinkingSince > 2.6 && this.expr.name === this.baseline && !this.asleep) this.feel('think', 0.6);
    // tiny fixational movements
    if (t > this.nextMicro) { this.nextMicro = t + rnd(0.5, 1.8); this.micro = [rnd(-0.35, 0.35), rnd(-0.25, 0.25)]; }
    const tgx = gx + this.micro[0], tgy = gy + this.micro[1];
    if (Math.hypot(tgx - this.gx.t, tgy - this.gy.t) > 2.5 && Math.random() < 0.35 && this.blinkT < 0) this.blinkT = 0;  // blink on a big glance
    this.gx.t = tgx; this.gy.t = tgy;
    p.gaze[0] = this.gx.step(dt); p.gaze[1] = this.gy.step(dt);

    // blinking: irregular, a bit more while talking, double blinks now and then
    if (this.asleep) p.blink = Math.min(1, p.blink + dt * 3);
    else {
      if (this.blinkT < 0 && t > this.nextBlink) {
        this.blinkT = 0;
        this.nextBlink = t + (this.speaking ? rnd(1.6, 4.2) : rnd(2.2, 6.5)) * (this.tired ? 0.75 : 1);
        if (Math.random() < 0.12) this._double = true;
      }
      if (this.blinkT >= 0) {
        this.blinkT += dt;
        const c = 0.07, h = 0.05, o = this.tired ? 0.2 : 0.13;
        const b = this.blinkT;
        p.blink = b < c ? b / c : b < c + h ? 1 : b < c + h + o ? 1 - (b - c - h) / o : 0;
        if (b >= c + h + o) { this.blinkT = -1; if (this._double) { this._double = false; this.nextBlink = t + 0.12; } }
      } else p.blink = 0;
    }
    p.lids = this.tired && this.expr.name === 'neutral' ? 'half' : 'open';

    // head: follows the eyes partway, drifts, bobs a little with her voice, nods
    const lv = mouth ? mouth.amt : 0;
    this.tx.t = p.gaze[0] * 0.55 + noise(t * 0.5, this.seed) * 0.8;
    this.ty.t = p.gaze[1] * 0.3 + noise(t * 0.45, this.seed + 3) * 0.4;
    this.hx.t = noise(t * 0.4, this.seed + 7) * 1.2;
    this.hy.t = noise(t * 0.37, this.seed + 11) * 0.8 + lv * 0.9 + (this.asleep ? 4.5 : 0);
    if (!this.question) this.roll.t = noise(t * 0.33, this.seed + 17) * 0.012 + (this.asleep ? 0.035 : 0) + (this.listening ? 0.012 : 0);
    if (this._nodLater && t > this._nodLater) { this._nodLater = 0; this.nod(0.8); }
    if (this.listening && t > this.nextNod) { this.nextNod = t + rnd(2.2, 5); if (Math.random() < 0.55) this.nod(0.6); }
    p.turn[0] = this.tx.step(dt); p.turn[1] = this.ty.step(dt);
    const ox = p.headT[0], oy = p.headT[1];
    p.headT[0] = this.hx.step(dt); p.headT[1] = this.hy.step(dt);
    p.roll = this.roll.step(dt);

    // hair: swings opposite to the head's motion and settles
    const vx = (p.headT[0] - ox) / dt + this.tx.v * 0.6, vy = (p.headT[1] - oy) / dt;
    this.sx.t = clamp(-vx * 0.08, -3, 3) + noise(t * 0.6, this.seed + 23) * 0.25;
    this.sy.t = clamp(-vy * 0.05, -2, 2);
    p.sway[0] = this.sx.step(dt); p.sway[1] = this.sy.step(dt);

    // weight shifts from foot to foot every so often
    if (t > this.nextShift) { this.nextShift = t + rnd(7, 18); this.bx.t = rnd(-2.2, 2.2); }
    p.body = this.bx.step(dt) + noise(t * 0.2, this.seed + 31) * 0.4;

    // expression: quick crossfade into the new one, then it eases back toward her baseline
    this._expression(dt);

    // mouth from her voice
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
