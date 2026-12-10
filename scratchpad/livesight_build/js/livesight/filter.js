// Live sight, small pure helpers: the One Euro filter that steadies the owner's eye positions,
// and the frame difference that finds movement in a tiny greyscale copy of the camera frame.
// Nothing here keeps a picture: the motion step takes two small grey arrays and returns numbers only.

// ---------------------------------------------------------------------------------------------
// One Euro filter (Casiez, Roussel & Vogel 2012). Low cutoff at rest removes landmark jitter;
// the cutoff rises with speed so a moving face is followed without lag.
// Times are in milliseconds (capture time of the frame); cutoffs are in Hz.

export const ONE_EURO_DEFAULTS = Object.freeze({ minCutoff: 1.0, beta: 0.05, dCutoff: 1.0 });
// A time that steps back by no more than this is a late or repeated frame and is ignored. A bigger
// step back means the clock itself jumped, and the filter starts over from the new sample.
export const BACK_TOLERANCE_MS = 250;

const alphaFor = (cutoffHz, dtS) => {
  const tau = 1 / (2 * Math.PI * cutoffHz);
  return 1 / (1 + tau / dtS);
};

export class OneEuro {
  constructor(opts = {}) {
    const o = { ...ONE_EURO_DEFAULTS, ...opts };
    this.minCutoff = o.minCutoff;
    this.beta = o.beta;
    this.dCutoff = o.dCutoff;
    this.backTolMs = Number.isFinite(o.backTolMs) ? o.backTolMs : BACK_TOLERANCE_MS;
    this.reset();
  }

  reset() {
    this.x = null;      // last filtered value
    this.dx = 0;        // last filtered speed (units per second)
    this.t = null;      // last time, ms
  }

  // One new sample at time tMs.
  // - A value or time that isn't a finite number changes nothing (and is never stored).
  // - A repeated time, or one a little older, gives the last value back unchanged, so a frame that
  //   is handed in twice or late can't move anything.
  // - A time far older than the last one means the clock jumped back: the filter starts over.
  // Before the first good sample there is no value, and null comes back.
  filter(value, tMs) {
    if (!Number.isFinite(value) || !Number.isFinite(tMs)) return this.x;
    if (this.x === null || this.t === null) return this._seed(value, tMs);
    const dt = (tMs - this.t) / 1000;
    if (!(dt > 0)) return -dt * 1000 > this.backTolMs ? this._seed(value, tMs) : this.x;
    const rawDx = (value - this.x) / dt;
    const aD = alphaFor(this.dCutoff, dt);
    this.dx = this.dx + aD * (rawDx - this.dx);
    const cutoff = this.minCutoff + this.beta * Math.abs(this.dx);
    const a = alphaFor(cutoff, dt);
    this.x = this.x + a * (value - this.x);
    this.t = tMs;
    // numbers so large that the arithmetic overflowed: start over from this sample rather than
    // stay stuck on a value that is not a number
    if (!Number.isFinite(this.x) || !Number.isFinite(this.dx)) return this._seed(value, tMs);
    return this.x;
  }

  _seed(value, tMs) {
    this.x = value; this.dx = 0; this.t = tMs;
    return value;
  }
}

// The same filter on each coordinate of a point (x, y, z in mm).
export class OneEuroVec {
  constructor(n = 3, opts = {}) {
    this.f = Array.from({ length: n }, () => new OneEuro(opts));
  }
  reset() { for (const f of this.f) f.reset(); }
  filter(v, tMs) { return v.map((x, i) => this.f[i].filter(x, tMs)); }
}

// ---------------------------------------------------------------------------------------------
// Frame difference (LIVE_SIGHT_SPEC §4.4). The tracker hands in two 160 x 120 greyscale copies
// (Uint8 arrays, row by row). Changed pixels are grouped into blobs; a blob of 2% of the frame
// or more, outside the owner's face box, is movement. When more than 40% of the frame changes at
// once the phone itself moved: no movement blob comes out, and `phoneMoved` says so (on the back
// camera that counts toward "the view changed a lot" instead).

export const MOTION = Object.freeze({
  w: 160, h: 120,
  diff: 24,          // grey levels: a pixel changed when it moved by more than this
  minBlob: 0.02,     // fraction of the frame
  phoneMoved: 0.40,  // fraction of the frame changed at once
});

// prev, cur: grey arrays of w*h. skipBox: [x0, y0, x1, y1] in 0..1 of the frame (the owner's face), or null.
// Returns { changed, phoneMoved, blobs: [{ x, y, frac, strength, box }] } with x, y, box in 0..1.
// A frame size that is not a positive whole number (or is absurdly large) gives no blobs.
export const MOTION_MAX_SIDE = 4096;
const sideOk = (x) => Number.isInteger(x) && x > 0 && x <= MOTION_MAX_SIDE;
export function motionBlobs(prev, cur, opts = {}) {
  const w = opts.w ?? MOTION.w, h = opts.h ?? MOTION.h;
  const none = { changed: 0, phoneMoved: false, blobs: [] };
  if (!sideOk(w) || !sideOk(h)) return none;
  const thr = Number.isFinite(opts.diff) ? opts.diff : MOTION.diff;
  const n = w * h;
  if (!prev || !cur || prev.length < n || cur.length < n) return none;
  const mask = new Uint8Array(n);
  const mag = new Uint8Array(n);
  let changed = 0;
  for (let i = 0; i < n; i++) {
    const d = Math.abs(cur[i] - prev[i]);
    if (d > thr) { mask[i] = 1; mag[i] = d; changed++; }
  }
  const changedFrac = changed / n;
  if (changedFrac > (opts.phoneMoved ?? MOTION.phoneMoved)) return { changed: changedFrac, phoneMoved: true, blobs: [] };

  // the owner's own face moving is not "something moving at the edge of view"
  const sb = opts.skipBox;
  if (sb) {
    const x0 = Math.max(0, Math.floor(sb[0] * w)), x1 = Math.min(w - 1, Math.ceil(sb[2] * w));
    const y0 = Math.max(0, Math.floor(sb[1] * h)), y1 = Math.min(h - 1, Math.ceil(sb[3] * h));
    for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) mask[y * w + x] = 0;
  }

  // group changed pixels that touch (4 neighbours), with an explicit stack (no recursion)
  const minArea = Math.ceil((opts.minBlob ?? MOTION.minBlob) * n);
  const seen = new Uint8Array(n);
  const stack = new Int32Array(n);
  const blobs = [];
  for (let s = 0; s < n; s++) {
    if (!mask[s] || seen[s]) continue;
    let top = 0, area = 0, sx = 0, sy = 0, sm = 0;
    let bx0 = w, by0 = h, bx1 = 0, by1 = 0;
    stack[top++] = s; seen[s] = 1;
    while (top) {
      const i = stack[--top];
      const x = i % w, y = (i - x) / w;
      area++; sx += x; sy += y; sm += mag[i];
      if (x < bx0) bx0 = x; if (x > bx1) bx1 = x; if (y < by0) by0 = y; if (y > by1) by1 = y;
      if (x > 0 && mask[i - 1] && !seen[i - 1]) { seen[i - 1] = 1; stack[top++] = i - 1; }
      if (x < w - 1 && mask[i + 1] && !seen[i + 1]) { seen[i + 1] = 1; stack[top++] = i + 1; }
      if (y > 0 && mask[i - w] && !seen[i - w]) { seen[i - w] = 1; stack[top++] = i - w; }
      if (y < h - 1 && mask[i + w] && !seen[i + w]) { seen[i + w] = 1; stack[top++] = i + w; }
    }
    if (area < minArea) continue;
    const frac = area / n;
    // strength 0..1: half from size (a quarter of the frame is full), half from how hard it changed
    const strength = Math.min(1, 0.5 * Math.min(1, frac / 0.25) + 0.5 * Math.min(1, (sm / area) / 128));
    blobs.push({
      x: (sx / area + 0.5) / w, y: (sy / area + 0.5) / h, frac, strength,
      box: [bx0 / w, by0 / h, (bx1 + 1) / w, (by1 + 1) / h],
    });
  }
  blobs.sort((a, b) => b.frac - a.frac);
  return { changed: changedFrac, phoneMoved: false, blobs };
}
