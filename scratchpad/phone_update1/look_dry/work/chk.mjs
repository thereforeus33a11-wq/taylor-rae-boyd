// Taylor's 2D rig: loads the layers, composes his face (expression, eyes, irises, blink, mouth) on a small
// canvas, and draws body + face through one WebGL mesh so breathing, head tilt/turn and hair sway bend
// both the same way.
//
// His body as layers (rig.json "layers", v1): his skin body at the bottom and every piece he wears as its own part
// with its own alpha, stored as 32 px tiles in atlas PNGs. When what he wears changes (setLook), the visible parts are
// composed once, in z order, into one picture the size of body.jpg, which is then drawn through the same mesh and
// weight map every frame, so dressed he moves exactly as the one picture did. Without layers (or if a layer file is
// missing or doesn't match its md5, or a compose fails on this phone) the rig draws body.jpg as before and art()
// reports nothing of his body that can come off ('art' event when that changes after load).
import { md5 } from './md5.js';

// decoded atlases are kept (in memory, not on the GPU) this long after a compose: the steps of one act come 10 s to
// 3 min apart, and the decode is most of a compose's time
export const ATLAS_KEEP_MS = 90e3;

const VS = `#version 300 es
in vec2 aPos; in vec4 aW; in vec2 aUV;
uniform vec4 uView; uniform vec2 uPivot; uniform float uRoll; uniform vec2 uHeadT; uniform vec2 uTurn;
uniform float uBreath; uniform vec2 uSway; uniform float uBody; uniform float uImgH;
uniform float uPitch; uniform vec3 uPitchC; uniform float uDrop;
uniform vec2 uBreathC; uniform float uBreathPx;   /* look2 */
out vec2 vUV;
void main(){
  vec2 p = aPos;
  vec2 cc = uBreathC;                           // his chest (rig.json breath.center; the weight map's breath channel) /* look2 */
  p.y -= uBreath * uBreathPx * aW.y;
  p.x += uBreath * 0.006 * (p.x - cc.x) * aW.y;
  vec2 pd = aPos - uPitchC.xy;
  p.y += uPitch * aW.x * (0.2 + 0.8 * exp(-dot(pd, pd) / (2.0 * uPitchC.z * uPitchC.z)));
  float a = uRoll * aW.x;
  vec2 d = p - uPivot;
  p = uPivot + vec2(cos(a) * d.x - sin(a) * d.y, sin(a) * d.x + cos(a) * d.y);
  p += uHeadT * aW.x;
  p += uTurn * aW.x * (0.3 + 0.7 * aW.w);
  p.y -= uBreath * 1.1 * aW.x;
  p += uSway * aW.z;
  p.x += uBody * (1.0 - aPos.y / uImgH);
  p.y += uDrop;                                 // his feet on the floor line with his platform boots off
  vec2 n = (p - uView.xy) / uView.zw * 2.0 - 1.0;
  gl_Position = vec4(n.x, -n.y, 0.0, 1.0);
  vUV = aUV;
}`;
const FS = `#version 300 es
precision mediump float;
in vec2 vUV; uniform sampler2D uTex; out vec4 o;
void main(){ o = texture(uTex, vUV); }`;

// the compose pass: atlas tiles drawn 1:1 into the body-sized picture (texelFetch: no filtering), each texel
// premultiplied in float and blended ONE, ONE_MINUS_SRC_ALPHA over what is already there
const CVS = `#version 300 es
in vec2 aF; in vec2 aA;
uniform vec2 uFrame; uniform vec2 uBand;
out vec2 vA;
void main(){
  vA = aA;
  gl_Position = vec4(aF.x / uFrame.x * 2.0 - 1.0, (aF.y - uBand.x) / uBand.y * 2.0 - 1.0, 0.0, 1.0);
}`;
const CFS = `#version 300 es
precision highp float;
precision highp sampler2D;
in vec2 vA; uniform sampler2D uAtlas; out vec4 o;
void main(){ vec4 c = texelFetch(uAtlas, ivec2(floor(vA)), 0); o = vec4(c.rgb * c.a, c.a); }`;

// bytes of an RGBA8 texture with its full mip chain (or level 0 only)
export function texBytes(w, h, mips) {
  let b = 0;
  for (;;) { b += w * h * 4; if (!mips || (w === 1 && h === 1)) break; w = Math.max(1, w >> 1); h = Math.max(1, h >> 1); }
  return b;
}
const lerp2 = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];

// Head pitch (params.pitch, degrees, + = chin down). A flat picture has no joint for it, so the vertex shader drops
// the head (weights' red channel) by px * (0.2 + 0.8 * falloff), the falloff a gaussian centred between his eyes:
// the eyes drop most, the chin less, the crown least, which is how a chin-down tilt projects in front view. Centring
// it between the eyes (not on the weight map's face-front channel, which sits right of his nose) keeps the eye line
// level, so it reads as a nod down and not a roll. Centred between his irises' rest points ((776,373) and (898,360));
// checked by screenshot on his rig: 10 deg = eyes ~15 px down (both the same), chin ~10, crown ~4.
export const PITCH = { px: 1.74, center: [837, 367], sigma: 110 };   // px per degree; falloff centre and width

// Touch regions in body.jpg pixels (his rig, 1664x2496; image-left is his right). rig.json "regions" overrides these;
// the defaults are the same values, so a rig without the key is still usable.
export const DEFAULT_REGIONS = {
  navel: { x: 838, y: 985, r: 55 },
  stomach: [692, 848, 998, 1030],
  face: [700, 315, 1010, 506],
  chest: [672, 506, 1016, 860],
  arm: { r: 55, lines: [[[660, 625], [555, 900], [442, 1062]], [[1025, 625], [1117, 900], [1233, 1062]]],
    hands: [[222, 1068, 482, 1292], [1190, 1068, 1452, 1292]] },
  hair: [588, 60, 1072, 330],
  hairSides: [[588, 330, 700, 530], [1010, 330, 1072, 530]],
  hips: [578, 1010, 1090, 1300],
  leg: [470, 1290, 1192, 2455],
};

function loadImage(src) {
  return new Promise((res, rej) => {
    const im = new Image();
    im.onload = () => res(im);
    im.onerror = () => rej(new Error('could not load ' + src));
    im.src = src;
  });
}

function canvas(w, h) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  return c;
}

// An image's exact RGBA. A 2D canvas keeps pixels premultiplied, so wherever alpha is 0 its colour comes back as 0;
// the weight map keeps the head weight (red) under alpha-0 pixels too (crown, hair beside the head), and reading it
// through a 2D canvas pinned those parts in place while the face moved. WebGL with premultiplication off reads it
// as stored. Returns null when that is not possible (the caller falls back to the 2D canvas).
function rawPixels(img) {
  let gl = null;
  try {
    gl = canvas(img.width, img.height).getContext('webgl2');
    if (!gl) return null;
    const t = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, t);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
    gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img);
    const fb = gl.createFramebuffer();
    gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0);
    if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) return null;
    const out = new Uint8Array(img.width * img.height * 4);
    gl.readPixels(0, 0, img.width, img.height, gl.RGBA, gl.UNSIGNED_BYTE, out);   // row 0 = the image's top row
    return new Uint8ClampedArray(out.buffer);
  } catch (e) {
    return null;
  } finally {
    try { const x = gl && gl.getExtension('WEBGL_lose_context'); if (x) x.loseContext(); } catch (e) { /* gone anyway */ }
  }
}

export class Rig {
  // opts.manifest: rig.json from another URL (layer files then resolve next to it; the rest still comes from base)
  constructor(glCanvas, base = 'rig/', opts = {}) {
    this.cv = glCanvas;
    this.base = base;
    this.manifestUrl = opts.manifest || null;
    this.layers = { has: false, bodyOk: false, faceOk: false, why: 'no layers in rig.json', blobs: [], sprites: {} };
    this._look = null;                 // { parts, face, key } last asked for (setLook)
    this._lookKey = null;              // what the composed picture holds now
    this._faceDraw = null;             // the face pieces drawn on the face canvas (null: every one the art has)
    this._gpu = new Map(); this.gpuPeak = 0;
    this._on = {};
    this.lost = false;
    this.composeMs = null;
    this.params = {
      expr: 'neutral', prevExpr: 'neutral', exprT: 1,          // crossfade 0..1 from prev to expr
      lids: 'open',                                           // neutral only: open | half | wide
      blink: 0,                                               // 0 open .. 1 closed
      gaze: [0, 0],                                           // iris offset in px (image space)
      mouth: null, prevMouth: null, mouthT: 1, mouthAmt: 0,   // viseme overlay and its strength
      roll: 0, headT: [0, 0], turn: [0, 0], breath: 0, sway: [0, 0], body: 0,
      smileHold: 0,                                           // 0..1: the held (wall) smile shows through the visemes
      pitch: 0,                                               // degrees, + = chin down (see PITCH)
      still: 0,                                               // 0..1: how still the body is holding (body.js uses it)
    };
    this.regions = DEFAULT_REGIONS;
    // how far down the whole figure is drawn (body.jpg px) so his feet stay on the floor line when his platform boots
    // are off (js/appearance.js drawState drop); it eases to its target and changes with the picture it belongs to
    this.drop = 0; this.dropTarget = 0;
    this.view = [420, 0, 880, 1080];
    this.viewTarget = this.view.slice();
    this._faceKey = '';
  }

  async load(onProgress = () => {}) {
    const murl = this.manifestUrl || this.base + 'rig.json';
    const M = this.M = await (await fetch(murl)).json();
    this.regions = { ...DEFAULT_REGIONS, ...(M.regions || {}) };
    delete this.regions._note;
    const names = [];
    for (const k of Object.keys(M.plates)) names.push(`plates/${k}.png`, `plates/${k}_open.png`);
    for (const k of Object.keys(M.eyes)) names.push(`plates/eye_${k}.png`, `plates/eye_${k}_open.png`);
    for (const k of Object.keys(M.closed)) names.push(`plates/closed_${k}.png`);
    for (const k of Object.keys(M.mouths)) names.push(`mouths/${k}.png`);
    names.push('iris_L.png', 'iris_R.png', 'hair_front.png', M.weights.file);
    this._names = names.slice();
    // with face pieces in the layers, the plates and mouths without them come from layers.faceBase: the ones with the
    // pieces drawn in are fetched only when that set doesn't load (below)
    const L = M.layers, fb = L && L.v === 1 && L.face && L.faceBase ? L.faceBase : null;
    const later = new Set(fb ? Object.keys(fb).filter(n => names.includes(n)) : []);
    const now = names.filter(n => !later.has(n));
    const bodyName = M.body || 'body.jpg';
    this.img = {};
    let done = 0;
    const total = now.length + 1;
    await Promise.all([
      // body.jpg once: its bytes are what the layers' base md5 is checked against, its picture what the rig draws
      (async () => {
        const r = await fetch(this.base + bodyName);
        if (!r.ok) throw new Error('could not load ' + this.base + bodyName);
        const b = new Uint8Array(await r.arrayBuffer());
        if (L) this._bodyBytes = b;
        const u = URL.createObjectURL(new Blob([b], { type: r.headers.get('Content-Type') || 'image/jpeg' }));
        try { this.img[bodyName] = await loadImage(u); } finally { URL.revokeObjectURL(u); }
        onProgress(++done / total);
      })(),
      ...now.map(async n => {
        this.img[n] = await loadImage(this.base + n);
        onProgress(++done / total);
      })]);
    const [px0, py0, px1, py1] = M.plate_box;
    this.pw = px1 - px0; this.ph = py1 - py0;
    if (M.views && M.views.bust) { this.view = M.views.bust.slice(); this.viewTarget = this.view.slice(); }   /* look2 */
    this.face = canvas(this.pw, this.ph);
    this.fctx = this.face.getContext('2d');
    this.layer = [canvas(this.pw, this.ph), canvas(this.pw, this.ph)];
    this.irisC = canvas(this.pw, this.ph);
    // weight map for per-vertex sampling
    const wim = this.img[M.weights.file];
    let d = this.useRawWeights === false ? null : rawPixels(wim);
    if (!d) {
      const wc = canvas(wim.width, wim.height);
      const wx = wc.getContext('2d', { willReadFrequently: true });
      wx.drawImage(wim, 0, 0);
      d = wx.getImageData(0, 0, wim.width, wim.height).data;
    }
    this.wmap = { w: wim.width, h: wim.height, d, s: M.weights.scale };
    if (M.layers) {
      try { await this._loadLayers(murl); } catch (e) { this.layers.bodyOk = this.layers.faceOk = false; this.layers.why = String(e && e.message || e); }
    }
    this._bodyBytes = null;
    // the plates and mouths with the face pieces drawn in, when the set without them didn't load
    const missing = names.filter(n => !this.img[n]);
    if (missing.length) await Promise.all(missing.map(async n => { this.img[n] = await loadImage(this.base + n); }));
    this._initGL();
    if (!this._lossBound) {
      this._lossBound = true;
      this.cv.addEventListener('webglcontextlost', (e) => { e.preventDefault(); this.lost = true; this._gpu.clear(); this._drawnParts = null; this._emit('lost', {}); });
      this.cv.addEventListener('webglcontextrestored', () => {
        this.lost = false; this._lookKey = null; this.cprog = null;
        try { this._initGL(); this._emit('ready', { restored: true }); } catch (e) { console.warn('rig: restore', e); }
      });
    }
  }

  // events: 'ready', 'lost', 'dressed'
  on(kind, fn) { (this._on[kind] = this._on[kind] || []).push(fn); return () => { this._on[kind] = this._on[kind].filter(f => f !== fn); }; }
  _emit(kind, data) { for (const f of this._on[kind] || []) { try { f(data); } catch (e) { console.warn('rig: ' + kind, e); } } }

  // rig.json "layers": every file is fetched and checked against its md5 before anything uses it. The body atlases and
  // the face pieces are checked apart: either can fail on its own and the other still works.
  async _loadLayers(murl) {
    const L = this.M.layers, at = (f) => new URL(f, new URL(murl, location.href)).href;
    const bytes = async (f) => { const r = await fetch(at(f)); if (!r.ok) throw new Error(`${f}: ${r.status}`); return new Uint8Array(await r.arrayBuffer()); };
    this.layers.has = true;
    if (L.v !== 1) throw new Error('layers: unknown version ' + L.v);
    const [IW, IH] = this.M.size;
    // the base picture they were cut from is the one this rig draws
    try {
      if (L.base && L.base.md5) {
        // (the picture this rig draws: base + body, the bytes load() fetched it from)
        let b = this._bodyBytes;
        if (!b) {
          const r = await fetch(new URL(this.base + (this.M.body || 'body.jpg'), location.href).href);
          if (!r.ok) throw new Error('body.jpg: ' + r.status);
          b = new Uint8Array(await r.arrayBuffer());
        }
        if (md5(b) !== L.base.md5) throw new Error('body.jpg is not the picture the layers were cut from');
      }
      if (!L.frame || L.frame[0] !== IW || L.frame[1] !== IH) throw new Error('layers frame is not the body size');
      const blobs = [];
      for (const a of L.atlases || []) {
        const b = await bytes(a.file);
        if (a.md5 && md5(b) !== a.md5) throw new Error(`${a.file}: md5`);
        blobs.push(new Blob([b], { type: 'image/png' }));
      }
      if (!blobs.length || !L.parts) throw new Error('no atlases');
      for (const [n, p] of Object.entries(L.parts)) {
        for (const t of p.tiles || []) if (!(t[0] >= 0 && t[0] < blobs.length)) throw new Error(`${n}: tile atlas ${t[0]}`);
      }
      this.layers.blobs = blobs;
      this.layers.bodyOk = true;
    } catch (e) { this.layers.bodyOk = false; this.layers.why = String(e && e.message || e); }
    try {
      const sprites = {}, base = {};
      for (const [id, f] of Object.entries(L.face || {})) {
        if (!f || !f.sprite) continue;
        const b = await bytes(f.sprite);
        if (f.md5 && md5(b) !== f.md5) throw new Error(`${f.sprite}: md5`);
        sprites[id] = await createImageBitmap(new Blob([b], { type: 'image/png' }));
      }
      // "faceBase": the plates and mouths with the face pieces taken out, which the sprites are drawn over. They take
      // the place of plates/ and mouths/ only when every one of them and every sprite loaded and matched; otherwise
      // the plates with the pieces drawn in stay and no sprite is drawn.
      for (const [name, f] of Object.entries(L.faceBase || {})) {
        if (!(this._names || []).includes(name)) throw new Error(`faceBase: ${name} is not a picture this rig loads`);
        const b = await bytes(f.file);
        if (f.md5 && md5(b) !== f.md5) throw new Error(`${f.file}: md5`);
        base[name] = await createImageBitmap(new Blob([b], { type: 'image/png' }));
      }
      this.layers.sprites = sprites;
      this.layers.faceOk = Object.keys(sprites).length > 0;
      if (this.layers.faceOk) Object.assign(this.img, base);
    } catch (e) { this.layers.faceOk = false; this.layers.sprites = {}; this.layers.why = String(e && e.message || e); }
    if (this.layers.bodyOk) this.layers.why = '';
  }

  // what this body can draw of what he wears (js/appearance.js reads it): rig.json "layers" cut down to what loaded.
  // null when the rig has no layers at all (nothing can come off; the one picture is drawn).
  art() {
    const L = this.M && this.M.layers;
    if (!L || !this.layers.has || (!this.layers.bodyOk && !this.layers.faceOk)) return null;
    const bodyOk = this.layers.bodyOk, faceOk = this.layers.faceOk;
    const items = {};
    for (const [id, a] of Object.entries(L.items || {})) if (a && (a.face ? faceOk : bodyOk)) items[id] = a;
    return { ...L, items, parts: bodyOk ? L.parts : null, face: faceOk ? L.face : null };
  }

  weightAt(x, y) {
    const { w, h, d, s } = this.wmap;
    const fx = Math.min(Math.max(x / s - 0.5, 0), w - 1.001), fy = Math.min(Math.max(y / s - 0.5, 0), h - 1.001);
    const x0 = Math.floor(fx), y0 = Math.floor(fy), tx = fx - x0, ty = fy - y0;
    const out = [0, 0, 0, 0];
    for (let c = 0; c < 4; c++) {
      const a = d[(y0 * w + x0) * 4 + c], b = d[(y0 * w + x0 + 1) * 4 + c];
      const e = d[((y0 + 1) * w + x0) * 4 + c], f = d[((y0 + 1) * w + x0 + 1) * 4 + c];
      out[c] = ((a * (1 - tx) + b * tx) * (1 - ty) + (e * (1 - tx) + f * tx) * ty) / 255;
    }
    return out;
  }

  _mesh(x0, y0, x1, y1, step, uvOf) {
    const nx = Math.ceil((x1 - x0) / step), ny = Math.ceil((y1 - y0) / step);
    const pos = [], w = [], uv = [], idx = [];
    for (let j = 0; j <= ny; j++) {
      for (let i = 0; i <= nx; i++) {
        const x = Math.min(x0 + i * step, x1), y = Math.min(y0 + j * step, y1);
        pos.push(x, y); w.push(...this.weightAt(x, y)); uv.push(...uvOf(x, y));
      }
    }
    for (let j = 0; j < ny; j++) {
      for (let i = 0; i < nx; i++) {
        const a = j * (nx + 1) + i, b = a + 1, c = a + nx + 1, d = c + 1;
        idx.push(a, b, c, b, d, c);
      }
    }
    const gl = this.gl;
    const vao = gl.createVertexArray();
    gl.bindVertexArray(vao);
    const buf = (arr, loc, n) => {
      const b = gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER, b);
      gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(arr), gl.STATIC_DRAW);
      gl.enableVertexAttribArray(loc);
      gl.vertexAttribPointer(loc, n, gl.FLOAT, false, 0, 0);
      this._gpuAdd(b, arr.length * 4);
    };
    buf(pos, this.loc.aPos, 2); buf(w, this.loc.aW, 4); buf(uv, this.loc.aUV, 2);
    const ib = gl.createBuffer();
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ib);
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint32Array(idx), gl.STATIC_DRAW);
    this._gpuAdd(ib, idx.length * 4);
    gl.bindVertexArray(null);
    return { vao, count: idx.length };
  }

  _initGL() {
    const gl = this.gl = this.gl || this.cv.getContext('webgl2', { premultipliedAlpha: true, antialias: true, alpha: false });
    if (!gl) throw new Error('WebGL2 is not available in this browser');
    const sh = (type, src) => {
      const s = gl.createShader(type);
      gl.shaderSource(s, src); gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
      return s;
    };
    const p = this.prog = gl.createProgram();
    gl.attachShader(p, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, FS));
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
    this.loc = { aPos: gl.getAttribLocation(p, 'aPos'), aW: gl.getAttribLocation(p, 'aW'), aUV: gl.getAttribLocation(p, 'aUV') };
    this.u = {};
    for (const n of ['uView', 'uPivot', 'uRoll', 'uHeadT', 'uTurn', 'uBreath', 'uSway', 'uBody', 'uImgH', 'uTex', 'uPitch', 'uPitchC', 'uDrop', 'uBreathC', 'uBreathPx']) this.u[n] = gl.getUniformLocation(p, n);
    const [IW, IH] = this.M.size;
    this.IW = IW; this.IH = IH;
    const STEP = 16;
    this.bodyMesh = this._mesh(0, 0, IW, IH, STEP, (x, y) => [x / IW, y / IH]);
    const [px0, py0, px1, py1] = this.M.plate_box;
    const fx0 = Math.floor(px0 / STEP) * STEP, fy0 = Math.floor(py0 / STEP) * STEP;
    const fx1 = Math.ceil(px1 / STEP) * STEP, fy1 = Math.ceil(py1 / STEP) * STEP;
    this.faceMesh = this._mesh(fx0, fy0, fx1, fy1, STEP, (x, y) => [(x - px0) / this.pw, (y - py0) / this.ph]);
    const tex = (src, mip) => this._tex(src, mip);
    this.bodyTex = null;
    if (this.layers.bodyOk) {
      // his layered body: one picture the size of body.jpg, composed from the visible parts (the first compose is the
      // usual look, or whatever setLook asked for before this)
      try { this._composeTarget(); } catch (e) { console.warn('rig: compose target', e); this.layers.bodyOk = false; this.layers.why = 'compose: ' + (e.message || e); }
    }
    if (!this.layers.bodyOk) this.bodyTex = tex(this.img[this.M.body || 'body.jpg'], true);
    this.composeFace(true);
    this.faceTex = tex(this.face, true);
  }

  // a picture as a texture (premultiplied, with mips when asked)
  _tex(src, mip) {
    const gl = this.gl, t = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, t);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, src);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    if (mip) { gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); }
    else gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    this._gpuAdd(t, texBytes(src.width, src.height, mip));
    return t;
  }

  // --- his layered body -------------------------------------------------------------------------------------------
  _gpuAdd(obj, bytes) {
    this._gpu.set(obj, bytes);
    const n = this.gpuBytes();
    if (n > this.gpuPeak) this.gpuPeak = n;
  }
  _gpuDel(obj) { this._gpu.delete(obj); }
  // every texture and buffer this rig holds on the GPU right now, in bytes (the canvas's own backbuffer is not the rig's)
  gpuBytes() { let n = 0; for (const b of this._gpu.values()) n += b; return n; }

  // every part the art can draw, in order, that is not under something (the dressed body as cut): before any setLook.
  // Parts in "body" and parts of an item he wears are drawn even when an underlayer lists them too.
  _defaultLook() {
    const L = this.M.layers, refs = new Set(), keep = new Set(Array.isArray(L.body) ? L.body : []);
    for (const a of Object.values(L.items || {})) {
      for (const n of a.parts || []) keep.add(n);
      for (const l of Object.values(a.sides || {})) for (const n of l) keep.add(n);
    }
    for (const u of Object.values(L.under || {})) for (const n of u.parts || []) if (!keep.has(n)) refs.add(n);
    const parts = (L.order || Object.keys(L.parts)).filter(n => L.parts[n] && !L.parts[n].slot && (L.parts[n].tiles || []).length && !refs.has(n));
    return { parts, face: null, key: parts.join(',') + '|*' };
  }

  _composeTarget() {
    const gl = this.gl, [IW, IH] = this.M.size;
    const t = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, t);
    const levels = Math.floor(Math.log2(Math.max(IW, IH))) + 1;
    gl.texStorage2D(gl.TEXTURE_2D, levels, gl.RGBA8, IW, IH);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    this._gpuAdd(t, texBytes(IW, IH, true));
    this.bodyTex = t;
    this._lookKey = null;
    this._drawnParts = null;
  }

  // what he wears changed: compose the parts asked for (js/appearance.js drawState). Resolves true when the picture
  // changed. The face pieces (septum, brow, lip studs) are drawn on the face canvas; parts null keeps the one picture.
  async setLook(draw) {
    if (!draw) return false;
    this._look = draw;
    const faceKey = JSON.stringify(draw.face || null);
    if (faceKey !== JSON.stringify(this._faceDraw)) { this._faceDraw = draw.face ? draw.face.slice() : null; this._faceKey = ''; }
    if (!this.layers.bodyOk || !draw.parts || this.lost) { this.dropTarget = 0; return false; }
    if (draw.key === this._lookKey) {
      // what's drawn is what's asked: a compose still running for a look asked before this one is dropped
      if (this._composing) { this._composeSeq = (this._composeSeq || 0) + 1; this._composing = false; }
      this.dropTarget = draw.drop || 0;
      return false;
    }
    return this._composeNow(draw);
  }

  async _composeNow(draw) {
    const seq = this._composeSeq = (this._composeSeq || 0) + 1;
    this._composing = true;
    try { return await this._composeRun(draw, seq); } finally { if (seq === this._composeSeq) this._composing = false; }
  }

  async _composeRun(draw, seq) {
    const t0 = typeof performance !== 'undefined' ? performance.now() : 0;
    const L = this.M.layers, need = new Set();
    for (const n of draw.parts) for (const t of (L.parts[n] && L.parts[n].tiles) || []) need.add(t[0]);
    // the atlases are kept as their PNG bytes and decoded for a compose (nothing of them stays on the GPU); the decoded
    // pictures are kept a while for the next step of an act (ATLAS_KEEP_MS)
    let bmps;
    try { bmps = await this._atlasBitmaps(need); }
    catch (e) { if (!this.lost) this._composeFailed(e); return false; }
    if (seq !== this._composeSeq || this.lost) return false;
    const t1 = typeof performance !== 'undefined' ? performance.now() : 0;
    try { this._composePass(draw, bmps, this._lookKey != null ? this._drawnParts : null); }
    catch (e) { if (!this.lost) this._composeFailed(e); return false; }
    this._lookKey = draw.key;
    this._drawnParts = draw.parts.slice();
    this.dropTarget = draw.drop || 0;            // he settles down with the picture that has his boots off
    const t2 = typeof performance !== 'undefined' ? performance.now() : 0;
    this.composeMs = { decode: +(t1 - t0).toFixed(1), gl: +(t2 - t1).toFixed(1), region: this._composeRegion || null };
    this._emit('dressed', { key: draw.key, parts: draw.parts.length, ms: this.composeMs });
    return true;
  }

  async _atlasBitmaps(need) {
    const C = this._atlasBmp = this._atlasBmp || {};
    const out = {};
    try {
      for (const i of need) {
        if (!C[i]) C[i] = await createImageBitmap(this.layers.blobs[i], { premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
        out[i] = C[i];
      }
    } catch (e) { this._dropAtlasBitmaps(); throw e; }
    clearTimeout(this._atlasT);
    this._atlasT = setTimeout(() => this._dropAtlasBitmaps(), ATLAS_KEEP_MS);
    return out;
  }

  _dropAtlasBitmaps() {
    clearTimeout(this._atlasT); this._atlasT = null;
    for (const b of Object.values(this._atlasBmp || {})) { try { b.close && b.close(); } catch (e) { /* gone */ } }
    this._atlasBmp = {};
  }

  // the layered picture can't be made on this phone (an atlas won't decode, the compose pass fails): he is drawn from
  // body.jpg as before, for good on this page, and whoever keeps his look is told what this body can draw now ('art')
  _composeFailed(e) {
    console.warn('rig: the layered picture failed, drawing body.jpg', e);
    this.layers.bodyOk = false;
    this.layers.blobs = [];
    this.layers.why = 'compose: ' + String(e && e.message || e);
    this._dropAtlasBitmaps();
    this._composeSeq = (this._composeSeq || 0) + 1; this._composing = false;
    const gl = this.gl;
    if (gl && !this.lost) {
      if (this.bodyTex) { gl.deleteTexture(this.bodyTex); this._gpuDel(this.bodyTex); }
      this.bodyTex = this._tex(this.img[this.M.body || 'body.jpg'], true);
    }
    this._lookKey = null; this._drawnParts = null;
    this.dropTarget = 0;
    this._emit('art', { art: this.art(), why: this.layers.why });
  }

  _composeProg() {
    if (this.cprog) return this.cprog;
    const gl = this.gl;
    const sh = (type, src) => {
      const x = gl.createShader(type);
      gl.shaderSource(x, src); gl.compileShader(x);
      if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(x));
      return x;
    };
    const p = gl.createProgram();
    gl.attachShader(p, sh(gl.VERTEX_SHADER, CVS)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, CFS));
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
    this.cprog = { p, aF: gl.getAttribLocation(p, 'aF'), aA: gl.getAttribLocation(p, 'aA'),
      uFrame: gl.getUniformLocation(p, 'uFrame'), uBand: gl.getUniformLocation(p, 'uBand'), uAtlas: gl.getUniformLocation(p, 'uAtlas') };
    return this.cprog;
  }

  // the picture's boxes [x0, y0, x1, y1] that differ between the parts drawn and the parts asked for: the tiles of every
  // part that came or went (the order is fixed, so the parts both have compose the same everywhere else). null: all of it
  _dirtyBoxes(prev, parts) {
    if (!prev) return null;
    const L = this.M.layers, T = L.tile || 32, a = new Set(prev), b = new Set(parts);
    const boxes = [];
    for (const n of [...prev.filter(x => !b.has(x)), ...parts.filter(x => !a.has(x))]) {
      const p = L.parts[n];
      if (!p || p.slot || !(p.tiles || []).length) continue;
      let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
      for (const [, , , fx, fy] of p.tiles) { x0 = Math.min(x0, fx); y0 = Math.min(y0, fy); x1 = Math.max(x1, fx + T); y1 = Math.max(y1, fy + T); }
      boxes.push([x0, y0, Math.min(x1, this.M.size[0]), Math.min(y1, this.M.size[1])]);
    }
    // boxes that touch become one
    for (let merged = true; merged;) {
      merged = false;
      for (let i = 0; i < boxes.length && !merged; i++) for (let j = i + 1; j < boxes.length && !merged; j++) {
        const A = boxes[i], B = boxes[j];
        if (A[0] <= B[2] && B[0] <= A[2] && A[1] <= B[3] && B[1] <= A[3]) {
          boxes[i] = [Math.min(A[0], B[0]), Math.min(A[1], B[1]), Math.max(A[2], B[2]), Math.max(A[3], B[3])];
          boxes.splice(j, 1); merged = true;
        }
      }
    }
    return boxes;
  }

  // one pass into bodyTex: clear to the background, then every tile of every part in order; after the first compose only
  // the boxes where a part came or went are cleared and drawn again (scissored), the rest of the picture stays as it is
  _composePass(draw, bmps, prev = null) {
    const gl = this.gl, L = this.M.layers, [IW, IH] = this.M.size, T = L.tile || 32;
    const boxes = this._dirtyBoxes(prev, draw.parts);
    this._composeRegion = boxes ? boxes.reduce((n, b) => n + (b[2] - b[0]) * (b[3] - b[1]), 0) : IW * IH;
    if (boxes && !boxes.length) return;
    const C = this._composeProg();
    // quads in z order; a run is consecutive tiles from one atlas
    const verts = [], runs = [];
    for (const n of draw.parts) {
      const part = L.parts[n];
      if (!part || part.slot) continue;
      for (const [a, ax, ay, fx, fy] of part.tiles || []) {
        const w = Math.min(T, IW - fx), h = Math.min(T, IH - fy);
        if (w <= 0 || h <= 0) continue;
        if (!runs.length || runs[runs.length - 1].a !== a) runs.push({ a, first: verts.length / 4, count: 0 });
        const x0 = fx, y0 = fy, x1 = fx + w, y1 = fy + h, u0 = ax, v0 = ay, u1 = ax + w, v1 = ay + h;
        verts.push(x0, y0, u0, v0, x1, y0, u1, v0, x0, y1, u0, v1, x1, y0, u1, v0, x1, y1, u1, v1, x0, y1, u0, v1);
        runs[runs.length - 1].count += 6;
      }
    }
    const texs = {};
    for (const [i, bm] of Object.entries(bmps)) {
      const t = gl.createTexture();
      gl.bindTexture(gl.TEXTURE_2D, t);
      gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
      gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
      gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, bm);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      this._gpuAdd(t, texBytes(bm.width, bm.height, false));
      texs[i] = t;
    }
    const vao = gl.createVertexArray();
    gl.bindVertexArray(vao);
    const vb = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, vb);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(verts), gl.STREAM_DRAW);
    this._gpuAdd(vb, verts.length * 4);
    gl.enableVertexAttribArray(C.aF); gl.vertexAttribPointer(C.aF, 2, gl.FLOAT, false, 16, 0);
    gl.enableVertexAttribArray(C.aA); gl.vertexAttribPointer(C.aA, 2, gl.FLOAT, false, 16, 8);
    const fb = gl.createFramebuffer();
    gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, this.bodyTex, 0);
    try {
      if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) throw new Error('compose framebuffer incomplete');
      const bg = (L.bg || [201, 201, 203]).map(v => v / 255);
      gl.useProgram(C.p);
      gl.uniform2f(C.uFrame, IW, IH);
      gl.uniform1i(C.uAtlas, 0);
      gl.activeTexture(gl.TEXTURE0);
      gl.blendFuncSeparate(gl.ONE, gl.ONE_MINUS_SRC_ALPHA, gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
      gl.clearColor(bg[0], bg[1], bg[2], 1);
      // a GPU that can't draw into the full height at once composes in horizontal bands (the framebuffer's row y is the
      // picture's row y, so a box scissors as it is)
      const vmax = gl.getParameter(gl.MAX_VIEWPORT_DIMS), rmax = gl.getParameter(gl.MAX_RENDERBUFFER_SIZE);
      const bandH = Math.min(IH, vmax[1], rmax);
      for (const box of boxes || [null]) {
        if (box) { gl.enable(gl.SCISSOR_TEST); gl.scissor(box[0], box[1], box[2] - box[0], box[3] - box[1]); }
        else gl.disable(gl.SCISSOR_TEST);
        gl.disable(gl.BLEND);
        gl.viewport(0, 0, IW, IH);
        gl.clear(gl.COLOR_BUFFER_BIT);
        gl.enable(gl.BLEND);
        for (let y0 = 0; y0 < IH; y0 += bandH) {
          const h = Math.min(bandH, IH - y0);
          if (box && (y0 >= box[3] || y0 + h <= box[1])) continue;
          gl.viewport(0, y0, IW, h);
          gl.uniform2f(C.uBand, y0, h);
          for (const r of runs) { gl.bindTexture(gl.TEXTURE_2D, texs[r.a]); gl.drawArrays(gl.TRIANGLES, r.first, r.count); }
        }
      }
      this.bands = Math.ceil(IH / bandH);
    } finally {
      gl.disable(gl.SCISSOR_TEST);
      gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      gl.deleteFramebuffer(fb);
      gl.bindVertexArray(null);
      gl.deleteVertexArray(vao);
      gl.deleteBuffer(vb); this._gpuDel(vb);
      for (const t of Object.values(texs)) { gl.deleteTexture(t); this._gpuDel(t); }
      gl.disable(gl.BLEND);
    }
    gl.bindTexture(gl.TEXTURE_2D, this.bodyTex);
    gl.generateMipmap(gl.TEXTURE_2D);
  }

  // the composed picture as RGBA bytes, image row 0 first (tests compare it to the reference composite)
  readComposite() {
    const gl = this.gl, [IW, IH] = this.M.size;
    const fb = gl.createFramebuffer();
    gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, this.bodyTex, 0);
    const out = new Uint8Array(IW * IH * 4);
    gl.readPixels(0, 0, IW, IH, gl.RGBA, gl.UNSIGNED_BYTE, out);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    gl.deleteFramebuffer(fb);
    return out;
  }

  setView(rect, immediate = false) {
    this.viewTarget = rect.slice();
    if (immediate) this.view = rect.slice();
  }

  // --- face compositing -------------------------------------------------------------------------------------
  _eyeSource(expr) {
    // which image provides the eyes (and the opening the irises are clipped to)
    const p = this.params;
    if (expr === 'neutral' && p.lids !== 'open' && this.M.eyes[p.lids]) {
      return { over: `plates/eye_${p.lids}.png`, open: `plates/eye_${p.lids}_open.png`, iris: this.M.eyes[p.lids].iris };
    }
    return { over: null, open: `plates/${expr}_open.png`, iris: this.M.plates[expr].iris };
  }

  _drawExpression(ctx, expr) {
    const p = this.params, M = this.M, [px0, py0] = M.plate_box;
    ctx.clearRect(0, 0, this.pw, this.ph);
    ctx.globalCompositeOperation = 'source-over';
    ctx.globalAlpha = 1;
    ctx.drawImage(this.img[`plates/${expr}.png`], 0, 0);
    const src = this._eyeSource(expr);
    if (src.over) ctx.drawImage(this.img[src.over], 0, 0);
    // irises, clipped to the eye opening
    const ic = this.irisC.getContext('2d');
    ic.globalCompositeOperation = 'source-over';
    ic.clearRect(0, 0, this.pw, this.ph);
    const sz = M.iris.size * M.iris.scale;
    // /* look2 */ rig.json gaze: k scales the body's gaze (old iris px) to this rig's iris; range clamps it to the opening
    const G = M.gaze, gk = (G && G.k) || 1, cl = (v, r) => (r ? Math.min(r[1], Math.max(r[0], v)) : v);
    const gzx = cl(p.gaze[0] * gk, G && G.range && G.range.x), gzy = cl(p.gaze[1] * gk, G && G.range && G.range.y);
    for (const k of ['L', 'R']) {
      const c = src.iris[k];
      if (!c) continue;
      ic.drawImage(this.img[`iris_${k}.png`], c[0] + gzx - sz / 2 - px0, c[1] + gzy - sz / 2 - py0, sz, sz);
    }
    ic.globalCompositeOperation = 'destination-in';
    ic.drawImage(this.img[src.open], 0, 0);
    ctx.drawImage(this.irisC, 0, 0);
    // blink: this expression's own closed eyes (his laugh has none: its eyes stay narrowed and open, never blinking)
    if (p.blink > 0.001 && expr !== 'laugh') {
      const name = M.closed[expr] ? `plates/closed_${expr}.png` : 'plates/eye_closed.png';
      ctx.globalAlpha = Math.min(1, p.blink);
      ctx.drawImage(this.img[name], 0, 0);
      ctx.globalAlpha = 1;
    }
  }

  composeFace(force = false) {
    const p = this.params;
    const key = [p.expr, p.prevExpr, p.exprT.toFixed(2), p.lids, p.blink.toFixed(2), p.gaze[0].toFixed(1), p.gaze[1].toFixed(1),
      p.mouth, p.prevMouth, p.mouthT.toFixed(2), p.mouthAmt.toFixed(2), (p.smileHold || 0).toFixed(2), JSON.stringify(this._faceDraw)].join('|');
    if (!force && key === this._faceKey) return false;
    this._faceKey = key;
    const ctx = this.fctx, M = this.M;
    const [px0, py0] = M.plate_box, [mx0, my0] = M.mouth_box;
    ctx.clearRect(0, 0, this.pw, this.ph);
    if (p.exprT < 1 && p.prevExpr !== p.expr) {
      const a = this.layer[0].getContext('2d'), b = this.layer[1].getContext('2d');
      this._drawExpression(a, p.prevExpr);
      this._drawExpression(b, p.expr);
      ctx.drawImage(this.layer[0], 0, 0);
      ctx.globalAlpha = p.exprT;
      ctx.drawImage(this.layer[1], 0, 0);
      ctx.globalAlpha = 1;
    } else {
      this._drawExpression(ctx, p.expr);
    }
    if (p.mouthAmt > 0.01 && p.mouth) {
      const ox = mx0 - px0, oy = my0 - py0;
      // a held smile (the wall) shows through: the visemes draw lighter over it, lips still moving
      const amt = p.mouthAmt * (1 - 0.4 * Math.min(1, Math.max(0, p.smileHold || 0)));
      if (p.prevMouth && p.mouthT < 1) {
        ctx.globalAlpha = amt;
        ctx.drawImage(this.img[`mouths/${p.prevMouth}.png`], ox, oy);
        ctx.globalAlpha = amt * p.mouthT;
      } else ctx.globalAlpha = amt;
      ctx.drawImage(this.img[`mouths/${p.mouth}.png`], ox, oy);
      ctx.globalAlpha = 1;
    }
    this._drawFacePieces(ctx);
    ctx.drawImage(this.img['hair_front.png'], 0, 0);
    return true;
  }

  // the face piercings he has in: one sprite each, full strength, once, where the face drawn right now puts that spot
  // (the plates and mouths carry none of them, so a crossfade never shows two)
  _drawFacePieces(ctx) {
    const F = this.layers.faceOk && this.M.layers && this.M.layers.face;
    if (!F) return;
    const [px0, py0] = this.M.plate_box;
    const ids = this._faceDraw || Object.keys(F);
    for (const id of ids) {
      const f = F[id], img = this.layers.sprites[id];
      if (!f || !img) continue;
      const [x, y] = this.studAt(id);
      const pv = f.pivot || [0, 0];
      // on whole pixels, so the sprite's own pixels land unresampled (at rest that is the picture the plates were cut from)
      ctx.drawImage(img, Math.round(x - pv[0]) - px0, Math.round(y - pv[1]) - py0);
    }
  }

  // where a face piece sits now: the expression anchors blended as composeFace blends the expressions, and for the
  // lip studs the mouth anchors weighted by how much of each mouth shows (base, the mouth fading out, the mouth in)
  studAt(id) {
    const f = this.M.layers.face[id], p = this.params;
    const pl = f.plates || {}, rest = pl.neutral || f.rest || [0, 0];
    const A = (e) => pl[e] || rest;
    const E = p.exprT < 1 && p.prevExpr !== p.expr ? lerp2(A(p.prevExpr), A(p.expr), p.exprT) : A(p.expr);
    const mo = f.mouths;
    if (!mo || !(p.mouthAmt > 0.01 && p.mouth)) return E;
    const amt = p.mouthAmt * (1 - 0.4 * Math.min(1, Math.max(0, p.smileHold || 0)));
    const Mo = (v) => mo[v] || E;
    let wb, wp = 0, wc, prev = E;
    if (p.prevMouth && p.mouthT < 1) { wc = amt * p.mouthT; wp = amt * (1 - wc); wb = (1 - amt) * (1 - wc); prev = Mo(p.prevMouth); }
    else { wc = amt; wb = 1 - amt; }
    const cur = Mo(p.mouth);
    return [E[0] * wb + prev[0] * wp + cur[0] * wc, E[1] * wb + prev[1] * wp + cur[1] * wc];
  }

  // --- drawing --------------------------------------------------------------------------------------------------
  resize() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = Math.round(this.cv.clientWidth * dpr), h = Math.round(this.cv.clientHeight * dpr);
    if (this.cv.width !== w || this.cv.height !== h) { this.cv.width = w; this.cv.height = h; }
  }

  _fitView(r) {
    // expand the requested rect to the canvas aspect, keeping its centre
    const ca = this.cv.width / this.cv.height;
    let [x, y, w, h] = r;
    if (w / h < ca) { const nw = h * ca; x -= (nw - w) / 2; w = nw; } else { const nh = w / ca; y -= (nh - h) / 2; h = nh; }
    return [x, y, w, h];
  }

  // the view drawn now: the fitted view, following him down by his drop when it is framed on him (his feet out of
  // it); a view that shows his feet stays on the floor, so they land on the same floor line
  _viewNow() {
    const v = this._fitView(this.view);
    if (!this.drop) return v;
    const L = this.M && this.M.layers, floorY = (L && L.floor && L.floor.y) || this.IH || 0;
    const follow = Math.min(1, Math.max(0, (floorY - (v[1] + v[3])) / 300));
    return [v[0], v[1] + follow * this.drop, v[2], v[3]];
  }

  // pointer position (CSS px, as in PointerEvent.clientX/Y) -> body.jpg pixels, through the view drawn last
  screenToImage(clientX, clientY) {
    const r = this.cv.getBoundingClientRect();
    const [vx, vy, vw, vh] = this._viewNow();
    return [vx + (clientX - r.left) / (r.width || 1) * vw, vy + (clientY - r.top) / (r.height || 1) * vh - this.drop];
  }

  // the inverse (tests, and anything that wants to point at a part of him)
  imageToScreen(x, y) {
    const r = this.cv.getBoundingClientRect();
    const [vx, vy, vw, vh] = this._viewNow();
    return [r.left + (x - vx) / vw * r.width, r.top + (y + this.drop - vy) / vh * r.height];
  }

  draw(dt) {
    if (this.lost || !this.gl) return;
    this.resize();
    const k = 1 - Math.exp(-dt * 4);
    for (let i = 0; i < 4; i++) this.view[i] += (this.viewTarget[i] - this.view[i]) * k;
    this.drop += (this.dropTarget - this.drop) * (1 - Math.exp(-dt * 8));
    if (Math.abs(this.dropTarget - this.drop) < 0.05) this.drop = this.dropTarget;
    const gl = this.gl, p = this.params, u = this.u;
    if (this.composeFace()) {
      gl.bindTexture(gl.TEXTURE_2D, this.faceTex);
      gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, this.face);
      gl.generateMipmap(gl.TEXTURE_2D);
    }
    gl.viewport(0, 0, this.cv.width, this.cv.height);
    const bgc = (this.M && this.M.bg) || [201, 201, 204];   // look2: the rig's backdrop (views past the picture show no band)
    gl.clearColor(bgc[0] / 255, bgc[1] / 255, bgc[2] / 255, 1);
    gl.clear(gl.COLOR_BUFFER_BIT);
    gl.useProgram(this.prog);
    gl.uniform4fv(u.uView, this._viewNow());
    gl.uniform1f(u.uDrop, this.drop);
    gl.uniform2fv(u.uPivot, this.M.weights.pivot);
    gl.uniform1f(u.uRoll, p.roll);
    gl.uniform2fv(u.uHeadT, p.headT);
    gl.uniform2fv(u.uTurn, p.turn);
    const PT = (this.M && this.M.pitch) || PITCH;   /* look2 */
    gl.uniform1f(u.uPitch, (p.pitch || 0) * PT.px);
    gl.uniform3f(u.uPitchC, PT.center[0], PT.center[1], PT.sigma);
    const BR = (this.M && this.M.breath) || { center: [845, 700], px: 2.4 };
    gl.uniform2fv(u.uBreathC, BR.center); gl.uniform1f(u.uBreathPx, BR.px);
    gl.uniform1f(u.uBreath, p.breath);
    gl.uniform2fv(u.uSway, p.sway);
    gl.uniform1f(u.uBody, p.body);
    gl.uniform1f(u.uImgH, this.IH);
    gl.uniform1i(u.uTex, 0);
    gl.activeTexture(gl.TEXTURE0);
    gl.disable(gl.BLEND);
    // his layered body: the first compose (or one after a lost context) starts here if nothing asked for one yet
    const composed = !this.layers.bodyOk || this._lookKey != null;
    if (!composed && !this._composing) this._composeNow(this._look && this._look.parts ? this._look : this._defaultLook());
    if (composed) {
      gl.bindTexture(gl.TEXTURE_2D, this.bodyTex);
      gl.bindVertexArray(this.bodyMesh.vao);
      gl.drawElements(gl.TRIANGLES, this.bodyMesh.count, gl.UNSIGNED_INT, 0);
    }
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    gl.bindTexture(gl.TEXTURE_2D, this.faceTex);
    gl.bindVertexArray(this.faceMesh.vao);
    gl.drawElements(gl.TRIANGLES, this.faceMesh.count, gl.UNSIGNED_INT, 0);
    gl.bindVertexArray(null);
  }
}
