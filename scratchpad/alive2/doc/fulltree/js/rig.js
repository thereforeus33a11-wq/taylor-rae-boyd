// Taylor's 2D rig: loads the layers, composes his face (expression, eyes, irises, blink, mouth) on a small
// canvas, and draws body + face through one WebGL mesh so breathing, head tilt/turn and hair sway bend
// both the same way.

const VS = `#version 300 es
in vec2 aPos; in vec4 aW; in vec2 aUV;
uniform vec4 uView; uniform vec2 uPivot; uniform float uRoll; uniform vec2 uHeadT; uniform vec2 uTurn;
uniform float uBreath; uniform vec2 uSway; uniform float uBody; uniform float uImgH;
uniform float uPitch; uniform vec3 uPitchC;
out vec2 vUV;
void main(){
  vec2 p = aPos;
  vec2 cc = vec2(845.0, 700.0);                 // his chest (the weight map's breath channel centres here)
  p.y -= uBreath * 2.4 * aW.y;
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
  vec2 n = (p - uView.xy) / uView.zw * 2.0 - 1.0;
  gl_Position = vec4(n.x, -n.y, 0.0, 1.0);
  vUV = aUV;
}`;
const FS = `#version 300 es
precision mediump float;
in vec2 vUV; uniform sampler2D uTex; out vec4 o;
void main(){ o = texture(uTex, vUV); }`;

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
  constructor(glCanvas, base = 'rig/') {
    this.cv = glCanvas;
    this.base = base;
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
    this.view = [420, 0, 880, 1080];
    this.viewTarget = this.view.slice();
    this._faceKey = '';
  }

  async load(onProgress = () => {}) {
    const M = this.M = await (await fetch(this.base + 'rig.json')).json();
    this.regions = { ...DEFAULT_REGIONS, ...(M.regions || {}) };
    delete this.regions._note;
    const names = [];
    for (const k of Object.keys(M.plates)) names.push(`plates/${k}.png`, `plates/${k}_open.png`);
    for (const k of Object.keys(M.eyes)) names.push(`plates/eye_${k}.png`, `plates/eye_${k}_open.png`);
    for (const k of Object.keys(M.closed)) names.push(`plates/closed_${k}.png`);
    for (const k of Object.keys(M.mouths)) names.push(`mouths/${k}.png`);
    names.push('iris_L.png', 'iris_R.png', 'hair_front.png', M.weights.file, M.body || 'body.jpg');
    this.img = {};
    let done = 0;
    await Promise.all(names.map(async n => {
      this.img[n] = await loadImage(this.base + n);
      onProgress(++done / names.length);
    }));
    const [px0, py0, px1, py1] = M.plate_box;
    this.pw = px1 - px0; this.ph = py1 - py0;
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
    this._initGL();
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
    };
    buf(pos, this.loc.aPos, 2); buf(w, this.loc.aW, 4); buf(uv, this.loc.aUV, 2);
    const ib = gl.createBuffer();
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ib);
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint32Array(idx), gl.STATIC_DRAW);
    gl.bindVertexArray(null);
    return { vao, count: idx.length };
  }

  _initGL() {
    const gl = this.gl = this.cv.getContext('webgl2', { premultipliedAlpha: true, antialias: true, alpha: false });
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
    for (const n of ['uView', 'uPivot', 'uRoll', 'uHeadT', 'uTurn', 'uBreath', 'uSway', 'uBody', 'uImgH', 'uTex', 'uPitch', 'uPitchC']) this.u[n] = gl.getUniformLocation(p, n);
    const [IW, IH] = this.M.size;
    this.IW = IW; this.IH = IH;
    const STEP = 16;
    this.bodyMesh = this._mesh(0, 0, IW, IH, STEP, (x, y) => [x / IW, y / IH]);
    const [px0, py0, px1, py1] = this.M.plate_box;
    const fx0 = Math.floor(px0 / STEP) * STEP, fy0 = Math.floor(py0 / STEP) * STEP;
    const fx1 = Math.ceil(px1 / STEP) * STEP, fy1 = Math.ceil(py1 / STEP) * STEP;
    this.faceMesh = this._mesh(fx0, fy0, fx1, fy1, STEP, (x, y) => [(x - px0) / this.pw, (y - py0) / this.ph]);
    const tex = (src, mip) => {
      const t = gl.createTexture();
      gl.bindTexture(gl.TEXTURE_2D, t);
      gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, src);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      if (mip) { gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); }
      else gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
      return t;
    };
    this.bodyTex = tex(this.img[this.M.body || 'body.jpg'], true);
    this.composeFace(true);
    this.faceTex = tex(this.face, true);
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
    for (const k of ['L', 'R']) {
      const c = src.iris[k];
      if (!c) continue;
      ic.drawImage(this.img[`iris_${k}.png`], c[0] + p.gaze[0] - sz / 2 - px0, c[1] + p.gaze[1] - sz / 2 - py0, sz, sz);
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
      p.mouth, p.prevMouth, p.mouthT.toFixed(2), p.mouthAmt.toFixed(2), (p.smileHold || 0).toFixed(2)].join('|');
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
    ctx.drawImage(this.img['hair_front.png'], 0, 0);
    return true;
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

  // pointer position (CSS px, as in PointerEvent.clientX/Y) -> body.jpg pixels, through the view drawn last
  screenToImage(clientX, clientY) {
    const r = this.cv.getBoundingClientRect();
    const [vx, vy, vw, vh] = this._fitView(this.view);
    return [vx + (clientX - r.left) / (r.width || 1) * vw, vy + (clientY - r.top) / (r.height || 1) * vh];
  }

  // the inverse (tests, and anything that wants to point at a part of him)
  imageToScreen(x, y) {
    const r = this.cv.getBoundingClientRect();
    const [vx, vy, vw, vh] = this._fitView(this.view);
    return [r.left + (x - vx) / vw * r.width, r.top + (y - vy) / vh * r.height];
  }

  draw(dt) {
    this.resize();
    const k = 1 - Math.exp(-dt * 4);
    for (let i = 0; i < 4; i++) this.view[i] += (this.viewTarget[i] - this.view[i]) * k;
    const gl = this.gl, p = this.params, u = this.u;
    if (this.composeFace()) {
      gl.bindTexture(gl.TEXTURE_2D, this.faceTex);
      gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, this.face);
      gl.generateMipmap(gl.TEXTURE_2D);
    }
    gl.viewport(0, 0, this.cv.width, this.cv.height);
    gl.clearColor(0.79, 0.79, 0.8, 1);
    gl.clear(gl.COLOR_BUFFER_BIT);
    gl.useProgram(this.prog);
    gl.uniform4fv(u.uView, this._fitView(this.view));
    gl.uniform2fv(u.uPivot, this.M.weights.pivot);
    gl.uniform1f(u.uRoll, p.roll);
    gl.uniform2fv(u.uHeadT, p.headT);
    gl.uniform2fv(u.uTurn, p.turn);
    gl.uniform1f(u.uPitch, (p.pitch || 0) * PITCH.px);
    gl.uniform3f(u.uPitchC, PITCH.center[0], PITCH.center[1], PITCH.sigma);
    gl.uniform1f(u.uBreath, p.breath);
    gl.uniform2fv(u.uSway, p.sway);
    gl.uniform1f(u.uBody, p.body);
    gl.uniform1f(u.uImgH, this.IH);
    gl.uniform1i(u.uTex, 0);
    gl.activeTexture(gl.TEXTURE0);
    gl.disable(gl.BLEND);
    gl.bindTexture(gl.TEXTURE_2D, this.bodyTex);
    gl.bindVertexArray(this.bodyMesh.vao);
    gl.drawElements(gl.TRIANGLES, this.bodyMesh.count, gl.UNSIGNED_INT, 0);
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    gl.bindTexture(gl.TEXTURE_2D, this.faceTex);
    gl.bindVertexArray(this.faceMesh.vao);
    gl.drawElements(gl.TRIANGLES, this.faceMesh.count, gl.UNSIGNED_INT, 0);
    gl.bindVertexArray(null);
  }
}
