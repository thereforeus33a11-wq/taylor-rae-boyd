// Her ears: the phone mic, a small voice detector, and speech-to-text.
// onStart fires the moment you start talking (so she can stop mid-word), onText when your words are known.
// Speech-to-text runs on the phone (Moonshine, in ears-worker.js), so your voice never leaves it.
// Only while that loads, if it can't run, or if you choose "cloud" in settings does a clip go to Venice.

const TAP = `class Tap extends AudioWorkletProcessor {
  process(inputs) { const ch = inputs[0] && inputs[0][0]; if (ch) this.port.postMessage(ch.slice(0)); return true; }
}
registerProcessor('taylor-tap', Tap);`;

function pcm16k(chunks, sr) {
  let n = 0;
  for (const c of chunks) n += c.length;
  const all = new Float32Array(n);
  let o = 0;
  for (const c of chunks) { all.set(c, o); o += c.length; }
  const ratio = sr / 16000, m = Math.floor(n / ratio);
  const out = new Float32Array(m);
  for (let i = 0; i < m; i++) {
    const a = Math.floor(i * ratio), b = Math.min(n, Math.floor((i + 1) * ratio));
    let s = 0;
    for (let j = a; j < b; j++) s += all[j];
    out[i] = s / Math.max(1, b - a);
  }
  return out;
}

function wav(f32) {
  const pcm = new Int16Array(f32.length);
  for (let i = 0; i < f32.length; i++) pcm[i] = Math.max(-32768, Math.min(32767, Math.round(f32[i] * 32767)));
  const buf = new ArrayBuffer(44 + pcm.length * 2), dv = new DataView(buf);
  const w = (p, s) => { for (let i = 0; i < s.length; i++) dv.setUint8(p + i, s.charCodeAt(i)); };
  w(0, 'RIFF'); dv.setUint32(4, 36 + pcm.length * 2, true); w(8, 'WAVE'); w(12, 'fmt ');
  dv.setUint32(16, 16, true); dv.setUint16(20, 1, true); dv.setUint16(22, 1, true);
  dv.setUint32(24, 16000, true); dv.setUint32(28, 32000, true); dv.setUint16(32, 2, true); dv.setUint16(34, 16, true);
  w(36, 'data'); dv.setUint32(40, pcm.length * 2, true);
  new Int16Array(buf, 44).set(pcm);
  return new Blob([buf], { type: 'audio/wav' });
}

// the on-phone recognizer, in a worker
class LocalEars {
  constructor(model) {
    this.ready = false; this.failed = null; this.cb = new Map(); this.n = 0; this.rtf = null;
    try { this.w = new Worker(new URL('./ears-worker.js', import.meta.url), { type: 'module' }); }
    catch (e) { this.failed = String(e); return; }
    this.w.onmessage = (e) => {
      const m = e.data;
      if (m.type === 'ready') this.ready = true;
      else if (m.type === 'error') this.failed = m.error;
      else { const c = this.cb.get(m.id); this.cb.delete(m.id); if (c) m.type === 'fail' ? c.rej(new Error(m.error)) : c.res(m); }
    };
    this.w.onerror = (e) => { this.failed = e.message || 'worker error'; };
    this.w.postMessage({ type: 'init', model });
  }
  hear(audio) {
    const id = ++this.n, secs = audio.length / 16000;
    return new Promise((res, rej) => { this.cb.set(id, { res, rej }); this.w.postMessage({ type: 'asr', id, audio }, [audio.buffer]); })
      .then(m => { const r = m.ms / 1000 / Math.max(0.5, secs); this.rtf = this.rtf == null ? r : this.rtf * 0.7 + r * 0.3; return m.text; });
  }
}

export class Ears {
  constructor(ctx, opts = {}) {
    this.ctx = ctx;
    // where: 'phone' (private, default) or 'cloud'. model: the cloud model; local: the on-phone one
    this.opts = { where: 'phone', local: 'moonshine-base', model: 'nvidia/parakeet-tdt-0.6b-v3', endMs: 750, ...opts };
    this.local = this.opts.where === 'phone' ? new LocalEars(this.opts.local) : null;
    this.on = false;           // listening switch
    this.paused = false;       // true while the house has her ears off (mic released)
    this._gen = 0;             // bumps on pause: anything heard before it is dropped
    this.herSpeaking = false;  // set while her voice plays: harder to trigger (echo)
    this.floor = -60;
    this.level = -90;
    this.onStart = () => {};   // you started talking
    this.onCancel = () => {};  // it was only a noise
    this.onText = () => {};    // (text, {ms, overHer}) what you said
    this.onLevel = () => {};
    this._reset();
  }

  _reset() {
    this.state = 'idle';
    this.pre = [];             // ~400 ms of audio before speech starts
    this.seg = [];
    this.hot = 0; this.quietMs = 0; this.voicedMs = 0; this.startedOverHer = false;
  }

  _mic() {
    return navigator.mediaDevices.getUserMedia({
      audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true, channelCount: 1 },
    });
  }

  async start() {
    const gen = this._gen;
    const stream = await this._mic();
    if (gen !== this._gen) { stream.getTracks().forEach(t => t.stop()); return; }   // paused while asking
    this.stream = stream;
    if (!this.node) {
      // the worklet is registered once per audio context: registering 'taylor-tap' twice throws
      const url = URL.createObjectURL(new Blob([TAP], { type: 'text/javascript' }));
      await this.ctx.audioWorklet.addModule(url);
      this.node = new AudioWorkletNode(this.ctx, 'taylor-tap');
      const mute = this.ctx.createGain();
      mute.gain.value = 0;
      this.node.connect(mute); mute.connect(this.ctx.destination);
      this.frameLen = Math.round(this.ctx.sampleRate * 0.02);
      this.acc = new Float32Array(this.frameLen); this.accN = 0;
      this.node.port.onmessage = e => this._samples(e.data);
    }
    if (gen !== this._gen) { stream.getTracks().forEach(t => t.stop()); this.stream = null; return; }
    this.src = this.ctx.createMediaStreamSource(stream);
    this.src.connect(this.node);
    this.paused = false;
    this.on = true;
  }

  setOn(v) {
    if (this.paused) { this._wantOn = !!v; return; }
    this.on = v; if (!v) { if (this.state === 'speech') this.onCancel(); this._reset(); }
  }

  // Kill switch (the house turned her ears off): synchronous. The mic is released at once (tracks stopped), what
  // she was in the middle of hearing is dropped (onCancel), and nothing heard before this reaches her afterwards.
  // The AudioWorklet stays registered so resume() never adds the module again.
  pause() {
    this._gen++;
    if (this.paused) return;
    const mid = this.state === 'speech';
    if (this.node) this._wantOn = this.on;   // remember whether they had her listening (the mic button)
    this.paused = true;
    this.on = false;
    try { this.src && this.src.disconnect(); } catch (e) {}
    try { this.stream && this.stream.getTracks().forEach(t => t.stop()); } catch (e) {}
    this.src = null; this.stream = null;
    this._reset();
    this.accN = 0;
    this.level = -90;
    if (mid) this.onCancel();
  }

  // The house turned her ears back on: a new mic stream into the same worklet node.
  async resume() {
    if (!this.paused) return;
    if (!this.node) {                        // never got going (switched off while starting): start fresh
      await this.start();
      if (!this.paused && this._wantOn === false) this.on = false;
      return;
    }
    const gen = this._gen;
    const stream = await this._mic();
    if (gen !== this._gen || !this.paused) { stream.getTracks().forEach(t => t.stop()); return; }   // switched off again
    this.stream = stream;
    this.src = this.ctx.createMediaStreamSource(stream);
    this.src.connect(this.node);
    this._reset();
    this.paused = false;
    this.on = this._wantOn !== false;
  }

  _samples(x) {
    let i = 0;
    while (i < x.length) {
      const k = Math.min(x.length - i, this.frameLen - this.accN);
      this.acc.set(x.subarray(i, i + k), this.accN);
      this.accN += k; i += k;
      if (this.accN === this.frameLen) { this._frame(this.acc.slice(0)); this.accN = 0; }
    }
  }

  _frame(f) {
    let s = 0;
    for (let i = 0; i < f.length; i++) s += f[i] * f[i];
    const db = 10 * Math.log10(s / f.length + 1e-12);
    this.level = db;
    this.onLevel(db);
    if (!this.on) return;
    const her = this.herSpeaking;
    const onTh = her ? Math.max(this.floor + 20, -38) : Math.max(this.floor + 12, -50);
    const needMs = her ? 300 : 140;
    if (this.state === 'idle') {
      if (db < this.floor + 6) this.floor = Math.max(-75, this.floor * 0.99 + db * 0.01);  // follow the room
      this.pre.push(f);
      if (this.pre.length > 20) this.pre.shift();
      if (db > onTh) this.hot += 20; else this.hot = Math.max(0, this.hot - 40);
      if (this.hot >= needMs) {
        this.state = 'speech';
        this.seg = this.pre.slice();
        this.pre = [];
        this.voicedMs = this.hot; this.quietMs = 0; this.startedOverHer = her;
        this.onStart({ overHer: her });
      }
      return;
    }
    // in speech
    this.seg.push(f);
    if (db > this.floor + 8) { this.voicedMs += 20; this.quietMs = 0; } else this.quietMs += 20;
    const len = this.seg.length * 20;
    if (this.quietMs >= this.opts.endMs || len > 30000) {
      const seg = this.seg, voiced = this.voicedMs, overHer = this.startedOverHer;
      this._reset();
      if (voiced < 260) { this.onCancel(); return; }
      this._transcribe(seg, { ms: len, overHer });
    }
  }

  setWhere(w) {
    this.opts.where = w;
    if (w === 'phone' && !this.local) this.local = new LocalEars(this.opts.local);
  }
  get where() { return this.opts.where === 'phone' && this.local && this.local.ready ? 'phone' : 'cloud'; }
  describe() {
    const L = this.local;
    const s = !L ? 'not loaded' : L.failed ? `can't run here (${String(L.failed).slice(0, 60)})` : !L.ready ? 'loading…'
      : `ready${L.rtf != null ? ` · ${(1 / Math.max(0.01, L.rtf)).toFixed(0)}× faster than you talk` : ''}`;
    return `Ears on this phone: ${s}. Using: ${this.where === 'phone' ? 'this phone' : 'cloud'}.`;
  }

  async _transcribe(seg, info) {
    const gen = this._gen;
    const pcm = pcm16k(seg, this.ctx.sampleRate);
    let text = '';
    if (this.where === 'phone') {
      try { text = String(await this.local.hear(pcm.slice(0)) || '').trim(); }
      catch (e) { console.warn('on-phone transcription failed', e); }
    } else {
      const fd = new FormData();
      fd.append('file', wav(pcm), 'speech.wav');
      fd.append('model', this.opts.model);
      fd.append('response_format', 'json');
      try {
        const r = await fetch('/api/transcribe', { method: 'POST', body: fd });
        const d = await r.json();
        text = String(d.text || '').trim();
      } catch (e) {
        console.warn('transcription failed', e);
      }
    }
    if (gen !== this._gen) return;   // the house switched her ears off meanwhile: she never heard it
    // common non-speech guesses from noise
    if (!text || /^(\W+|thank you\.?|thanks\.?|you|bye\.?|uh+|um+|hmm+)$/i.test(text)) { this.onCancel(); return; }
    this.onText(text, info);
  }

  stop() {
    this._gen++;
    this.on = false;
    try { this.stream && this.stream.getTracks().forEach(t => t.stop()); } catch (e) {}
  }
}
