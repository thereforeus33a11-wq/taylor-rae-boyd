// His eyes: the front camera and face tracking that runs entirely on the phone (MediaPipe, shipped in vendor/).
// No picture ever leaves the phone. His body uses where your face is to look at you; his mind only gets a few
// words ("they're here, looking at you, smiling").

import { FaceLandmarker, FilesetResolver } from '../vendor/mediapipe/vision_bundle.mjs';

const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

export class Eyes {
  constructor(video) {
    this.video = video;
    this.on = false;
    this.face = { present: false, x: 0, y: 0, size: 0, yaw: 0, pitch: 0, smile: 0, eyesClosed: false, mouthOpen: 0 };
    this._seen = 0; this._missed = 0;
    this._mood = '';
    this._gen = 0;     // bumps on stop: a start that was still waiting for the camera gives it straight back
    this.failed = null;
    this.onChange = () => {};   // (what, face) arrived | left | smiling | looking away | looking at you | eyes closed
  }

  async start() {
    const gen = ++this._gen;
    const drop = (st) => { try { st && st.getTracks().forEach(t => t.stop()); } catch (e) {} };
    let stream;
    try {
      stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'user', width: { ideal: 640 }, height: { ideal: 480 } }, audio: false });
    } catch (e) { this.failed = String(e && e.message || e); throw e; }
    if (gen !== this._gen) { drop(stream); return; }          // switched off while the camera was starting
    this.stream = stream;
    this.video.srcObject = stream;
    this.video.muted = true;
    this.video.playsInline = true;
    try { await this.video.play(); } catch (e) { if (gen !== this._gen) return; throw e; }
    if (!this.lm) {     // the face tracker loads once; a restart after the eyes kill switch reuses it
      const base = new URL('../vendor/mediapipe/', import.meta.url).href;
      const fileset = await FilesetResolver.forVisionTasks(base + 'wasm');
      const opts = (delegate) => ({
        baseOptions: { modelAssetPath: base + 'face_landmarker.task', delegate },
        runningMode: 'VIDEO', numFaces: 1, outputFaceBlendshapes: true, outputFacialTransformationMatrixes: true,
      });
      try { this.lm = await FaceLandmarker.createFromOptions(fileset, opts('GPU')); }
      catch (e) { this.lm = await FaceLandmarker.createFromOptions(fileset, opts('CPU')); }
    }
    if (gen !== this._gen) { drop(stream); if (this.stream === stream) this.stream = null; return; }
    this.failed = null;
    this.on = true;
    clearInterval(this._timer);
    this._timer = setInterval(() => this._detect(), 80);   // ~12 times a second is plenty for a glance
  }

  // Kill switch: synchronous. Detection stops, the camera tracks stop, and he sees them leave.
  stop() {
    this._gen++;
    this.on = false;
    clearInterval(this._timer);
    try { this.stream && this.stream.getTracks().forEach(t => t.stop()); } catch (e) {}
    this.stream = null;
    try { this.video.srcObject = null; } catch (e) {}
    this._set(false);
  }

  _detect() {
    const v = this.video;
    if (!this.on || v.readyState < 2) return;
    let r;
    try { r = this.lm.detectForVideo(v, performance.now()); } catch (e) { return; }
    const lmk = r.faceLandmarks && r.faceLandmarks[0];
    if (!lmk) { this._missed++; this._seen = 0; if (this._missed > 20) this._set(false); return; }
    this._missed = 0; this._seen++;
    let x0 = 1, x1 = 0, y0 = 1, y1 = 0;
    for (const p of lmk) { if (p.x < x0) x0 = p.x; if (p.x > x1) x1 = p.x; if (p.y < y0) y0 = p.y; if (p.y > y1) y1 = p.y; }
    const f = this.face;
    // the raw front camera is not mirrored: your right is the image's left. He faces you, so he looks
    // toward screen-right when you're on your right.
    const nx = (0.5 - (x0 + x1) / 2) * 2, ny = ((y0 + y1) / 2 - 0.45) * 2;
    f.x += (clamp(nx, -1, 1) - f.x) * 0.35;
    f.y += (clamp(ny, -1, 1) - f.y) * 0.35;
    f.size = x1 - x0;
    const m = r.facialTransformationMatrixes && r.facialTransformationMatrixes[0];
    if (m && m.data) {
      const d = m.data;   // column-major 4x4; rotation part
      f.yaw = Math.atan2(-d[8], Math.hypot(d[9], d[10]));
      f.pitch = Math.atan2(d[9], d[10]);
    }
    const bs = {};
    for (const c of (r.faceBlendshapes && r.faceBlendshapes[0] && r.faceBlendshapes[0].categories) || []) bs[c.categoryName] = c.score;
    f.smile = ((bs.mouthSmileLeft || 0) + (bs.mouthSmileRight || 0)) / 2;
    f.eyesClosed = (bs.eyeBlinkLeft || 0) > 0.55 && (bs.eyeBlinkRight || 0) > 0.55;
    f.mouthOpen = bs.jawOpen || 0;
    if (this._seen > 5) this._set(true);
    if (f.present) {
      const looking = Math.abs(f.yaw) < 0.35 && Math.abs(f.pitch) < 0.4;
      const mood = f.eyesClosed ? 'eyes closed' : f.smile > 0.45 ? 'smiling' : looking ? 'looking at you' : 'looking away';
      if (mood !== this._mood) {
        this._moodSince = performance.now();
        this._mood = mood;
      } else if (this._moodSince && performance.now() - this._moodSince > 1200 && mood !== this._told) {
        this._told = mood;          // only report a change once it has held for over a second
        this.onChange(mood, f);
      }
    }
  }

  _set(present) {
    const f = this.face;
    if (f.present === present) return;
    f.present = present;
    this._told = '';
    this.onChange(present ? 'arrived' : 'left', f);
  }

  // FIT CHECK (V4): one frame from the running camera as a 512 px JPEG data URL, for the server's describe-only glance.
  // Nothing is kept here: the canvas is dropped with the call. null when the camera isn't running.
  grabFrame(max = 512) {
    const v = this.video;
    if (!this.on || !v || v.readyState < 2 || !v.videoWidth || typeof document === 'undefined') return null;
    const k = Math.min(1, max / Math.max(v.videoWidth, v.videoHeight));
    const c = document.createElement('canvas');
    c.width = Math.round(v.videoWidth * k); c.height = Math.round(v.videoHeight * k);
    try { c.getContext('2d').drawImage(v, 0, 0, c.width, c.height); return c.toDataURL('image/jpeg', 0.8); }
    catch (e) { return null; }
  }

  // what he sees, as plain labels (MIND1 B3): "no face", or "face" with close/far, where they're looking, smiling, mouth
  // open. Facts, not sentences, so there's nothing in them for his head to read back
  describe() {
    if (!this.on) return 'camera off';
    const f = this.face;
    if (!f.present) return 'no face';
    const bits = ['face'];
    const dist = f.size > 0.55 ? 'close' : f.size < 0.18 ? 'far' : '';
    if (dist) bits.push(dist);
    if (f.eyesClosed) bits.push('eyes closed');
    else bits.push(Math.abs(f.yaw) < 0.35 && Math.abs(f.pitch) < 0.4 ? 'looking at you' : 'looking away');
    if (f.smile > 0.45) bits.push('smiling');
    if (f.mouthOpen > 0.35) bits.push('mouth open');
    return bits.join(', ');
  }
}
