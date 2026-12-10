// Her voice: phrases are synthesized as soon as her mind produces them and played back to back.
// She can be cut off at any moment; stop() reports exactly how far she got (down to the half-spoken word)
// so her mind knows what you heard. The same audio drives her mouth.
//
// The sound is made on the phone (Kokoro in a worker, see speech-worker.js) with her own voice file.
// While that engine is still loading, or if it fails, a cloud voice through serve.py stands in.

const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));

export function cleanForSpeech(t) {
  return String(t || '')
    .replace(/\*[^*]*\*/g, ' ')                  // stage directions
    .replace(/\([^)]*\)/g, ' ')
    .replace(/[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}]/gu, ' ')
    .replace(/\s*[—–]\s*/g, ', ')
    .replace(/\s+/g, ' ')
    .trim();
}

// the on-phone engine, in a worker so her face keeps moving while it works
class LocalSpeech {
  constructor() {
    this.ready = false; this.failed = null; this.rtf = null; this.cb = new Map(); this.n = 0;
    this.onState = () => {};
    try {
      this.w = new Worker(new URL('./speech-worker.js', import.meta.url), { type: 'module' });
    } catch (e) { this.failed = String(e); return; }
    this.w.onmessage = (e) => {
      const m = e.data;
      if (m.type === 'ready') { this.ready = true; this.engineName = m.engine; this.onState('ready', m); }
      else if (m.type === 'error') { this.failed = m.error; this.onState('failed', m); }
      else if (m.type === 'audio' || m.type === 'fail') {
        const c = this.cb.get(m.id); this.cb.delete(m.id);
        if (!c) return;
        if (m.type === 'fail') return c.rej(new Error(m.error));
        const r = m.ms / Math.max(1, m.audio.length / m.sr * 1000);
        this.rtf = this.rtf == null ? r : this.rtf * 0.7 + r * 0.3;
        c.res(m);
      }
    };
    this.w.onerror = (e) => { this.failed = e.message || 'worker error'; this.onState('failed', { error: this.failed }); };
    this.w.postMessage({ type: 'init' });
  }
  synth(text, voice, speed) {
    const id = ++this.n;
    return new Promise((res, rej) => { this.cb.set(id, { res, rej }); this.w.postMessage({ type: 'synth', id, text, voice, speed }); });
  }
  cancel() {
    if (!this.w) return;
    this.w.postMessage({ type: 'cancel' });
    for (const c of this.cb.values()) c.rej(new Error('cancelled'));
    this.cb.clear();
  }
}

export class Voice {
  constructor(ctx, opts = {}) {
    this.ctx = ctx;
    // engine: 'phone' (private, made here) or 'cloud' (stand-in). deviceVoice: am_puck is the interim male voice until
    // his own trained voice (vendor/voice/taylor.onnx) ships; the worker prefers that file when it is there.
    this.opts = { engine: 'phone', deviceVoice: 'am_puck', model: 'tts-kokoro', voice: 'am_puck', speed: 1.0, ...opts };
    this.local = this.opts.engine !== 'cloud' ? new LocalSpeech() : null;
    this.out = ctx.createGain();
    this.analyser = ctx.createAnalyser();
    this.analyser.fftSize = 1024;
    this.analyser.smoothingTimeConstant = 0.25;
    this.out.connect(this.analyser);
    this.analyser.connect(ctx.destination);
    this.td = new Float32Array(this.analyser.fftSize);
    this.fd = new Float32Array(this.analyser.frequencyBinCount);
    this.queue = [];
    this.cur = null;
    this.gen = 0;
    this.speedMul = 1;
    this.muted = false;         // the owner's voice switch: while muted nothing is played (main.js shows it as text)
    this._vis = { name: null, since: 0 };
    this.onPhrase = () => {};   // (text) a phrase started playing
    this.onIdle = () => {};     // nothing left to say
    this.onError = () => {};
  }

  get speaking() { return !!this.cur || this.queue.length > 0; }

  // queue one phrase; resolves when it finished, was cut, or failed
  say(text, meta = {}) {
    if (this.muted) return Promise.resolve({ spoken: false, muted: true });
    const clean = cleanForSpeech(text);
    if (!clean || !/[a-z0-9]/i.test(clean)) return Promise.resolve({ spoken: false });
    const item = { text: String(text).trim(), clean, meta, gen: this.gen, buf: null };
    item.ready = this._synth(clean, item.gen).then(b => { item.buf = b; }).catch(e => { item.err = e; this.onError(e); });
    return new Promise(res => { item.done = res; this.queue.push(item); this._pump(); });
  }

  // 'phone': always made here (cloud stands in only while it loads or if it can't run)
  // 'auto': made here when the phone keeps up with her speech, cloud when it can't · 'cloud': always cloud
  get engine() {
    const e = this.opts.engine, L = this.local;
    if (e === 'cloud' || !L || !L.ready) return 'cloud';
    if (e === 'auto' && L.rtf != null && L.rtf > 1.1) return 'cloud';
    return 'phone';
  }
  setEngine(e) {
    this.opts.engine = e;
    if (e !== 'cloud' && !this.local) this.local = new LocalSpeech();
  }
  describe() {
    const L = this.local;
    const phone = !L ? 'not loaded' : L.failed ? `can't run here (${String(L.failed).slice(0, 60)})` : !L.ready ? 'loading…'
      : `${L.engineName === 'his own voice' ? 'his own trained voice' : 'Kokoro'}, ready${L.rtf != null ? ` · ${L.rtf < 1 ? (1 / L.rtf).toFixed(1) + '× faster than he talks' : (L.rtf).toFixed(1) + '× slower than he talks'}` : ''}`;
    return `Voice on this phone: ${phone}. Using: ${this.engine === 'phone' ? 'this phone' : 'cloud'}.`;
  }

  async _synth(text, gen) {
    const speed = clamp(this.opts.speed * this.speedMul, 0.6, 1.6);
    // "on this phone" means private: while her phone voice is still loading she waits for it rather than use the cloud
    const L = this.local;
    if (this.opts.engine === 'phone' && L && !L.ready && !L.failed) {
      const t0 = performance.now();
      while (!L.ready && !L.failed && performance.now() - t0 < 60000) await new Promise(r => setTimeout(r, 100));
      if (gen !== this.gen) return null;
    }
    if (this.engine === 'phone') {
      try {
        const m = await this.local.synth(text, this.opts.deviceVoice, speed);
        if (gen !== this.gen) return null;
        const buf = this.ctx.createBuffer(1, m.audio.length, m.sr);
        buf.copyToChannel(m.audio, 0);
        return buf;
      } catch (e) {
        if (gen !== this.gen) return null;
        console.warn('phone voice failed, using cloud for this phrase', e);
      }
    }
    const r = await fetch('/api/speech', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ model: this.opts.model, voice: this.opts.voice, input: text, response_format: 'mp3',
        speed }),
    });
    if (!r.ok) throw new Error('voice ' + r.status + ' ' + (await r.text()).slice(0, 120));
    const ab = await r.arrayBuffer();
    if (gen !== this.gen) return null;
    return await this.ctx.decodeAudioData(ab);
  }

  async _pump() {
    if (this.cur || this._pumping) return;
    this._pumping = true;
    try {
      while (!this.cur && this.queue.length) {
        const item = this.queue[0];
        await item.ready;
        if (this.queue[0] !== item) continue;   // cut off while this phrase was being made; look at the new queue
        this.queue.shift();
        if (!item.buf) { item.done({ spoken: false }); continue; }
        this._play(item);
      }
      if (!this.cur && !this.queue.length) this.onIdle();
    } finally {
      this._pumping = false;
    }
  }

  _play(item) {
    const ctx = this.ctx;
    const src = ctx.createBufferSource();
    src.buffer = item.buf;
    const g = ctx.createGain();
    src.connect(g); g.connect(this.out);
    item.src = src; item.g = g; item.t0 = ctx.currentTime + 0.015; item.dur = item.buf.duration;
    src.start(item.t0);
    this.cur = item;
    this.onPhrase(item.text, item.meta);
    src.onended = () => {
      if (this.cur !== item) return;
      this.cur = null;
      if (item.meta && item.meta.part) item.meta.part.finished = true;
      item.done({ spoken: true });
      if (this.queue.length) this._pump(); else this.onIdle();
    };
  }

  // Cut her off now. Returns what you actually heard and what she still had queued.
  stop() {
    this.gen++;
    if (this.local) this.local.cancel();
    const ctx = this.ctx;
    let heard = '', rest = '', midWord = false;
    const cur = this.cur;
    if (cur) {
      // TTS audio has a little air at both ends; spread the characters over the voiced part
      const el = ctx.currentTime - cur.t0;
      const frac = clamp((el - 0.08) / Math.max(0.1, cur.dur - 0.2));
      const txt = cur.text;
      let n = Math.round(frac * txt.length);
      if (n >= txt.length - 1) n = txt.length;
      const a = txt[n - 1] || '', b = txt[n] || '';
      midWord = n > 0 && n < txt.length && /[a-z']/i.test(a) && /[a-z']/i.test(b);
      heard = txt.slice(0, n).trimEnd();
      rest = txt.slice(n).trimStart();
      try {
        cur.g.gain.setTargetAtTime(0, ctx.currentTime, 0.012);
        cur.src.stop(ctx.currentTime + 0.06);
      } catch (e) { /* already stopped */ }
      this.cur = null;
      cur.done({ spoken: 'cut' });
    }
    for (const q of this.queue) { rest += (rest ? ' ' : '') + q.text; q.done({ spoken: false }); }
    this.queue = [];
    return { heard, rest: rest.trim(), midWord, wasSpeaking: !!cur, part: cur && cur.meta ? cur.meta.part : null };
  }

  // Mouth from the audio itself: loudness opens it, the spectrum picks the shape.
  mouth(now = performance.now()) {
    if (!this.cur) { this._vis.name = null; return { amt: 0, vis: null, level: 0 }; }
    const an = this.analyser;
    an.getFloatTimeDomainData(this.td);
    let s = 0;
    for (let i = 0; i < this.td.length; i++) s += this.td[i] * this.td[i];
    const rms = Math.sqrt(s / this.td.length);
    const db = 20 * Math.log10(rms + 1e-9);
    const amt = clamp((db + 48) / 28);
    an.getFloatFrequencyData(this.fd);
    const hz = this.ctx.sampleRate / an.fftSize;
    let lo = 0, mid = 0, hi = 0;
    for (let i = 1; i < this.fd.length; i++) {
      const f = i * hz, p = Math.pow(10, this.fd[i] / 10);
      if (f < 900) { if (f > 150) lo += p; } else if (f < 2600) mid += p; else if (f < 7500) hi += p;
    }
    const tot = lo + mid + hi + 1e-12;
    let want;
    if (amt < 0.06) want = null;
    else if (hi / tot > 0.5) want = amt < 0.45 ? 'F' : 'E';     // s, sh, f, t: teeth
    else if (lo / tot > 0.72) want = amt > 0.55 ? 'O' : 'U';    // rounded vowels, m/b blend toward closed
    else if (amt > 0.62) want = 'A';
    else if (mid / tot > 0.38) want = 'E';
    else want = 'talk';
    // hold each shape at least ~70 ms so the mouth doesn't flicker
    if (want !== this._vis.name && now - this._vis.since > 70) this._vis = { name: want, since: now };
    return { amt, vis: this._vis.name, level: rms };
  }
}
