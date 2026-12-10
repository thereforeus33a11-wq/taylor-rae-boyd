// His trained voice (Piper / VITS), made on the phone. It reuses the espeak-ng phonemizer and the ONNX Runtime
// already inside the Kokoro bundle, so it adds no download beyond the voice file itself (~20-60 MB).
// The text -> phonemes -> ids steps copy Piper 1.x exactly (phonemize_espeak.py, phoneme_ids.py), so the phone
// feeds the model the same ids it was trained on.

const CLAUSE = /([.!?,:;]+|…)/;   // espeak-ng ends a clause at these; Piper keeps the terminator as a token

export class PiperVoice {
  constructor(ort, espeak, session, config) {
    Object.assign(this, { ort, espeak, session, config });
    this.voice = config.espeak?.voice || 'en-us';
    this.map = config.phoneme_id_map;
    this.clusters = (config.vowel_clusters || []).map(c => c.join(''));
    this.sr = config.audio?.sample_rate || 22050;
    const inf = config.inference || {};
    this.noise = inf.noise_scale ?? 0.667;
    this.length = inf.length_scale ?? 1;
    this.noiseW = inf.noise_w ?? 0.8;
  }

  static async load(ort, espeakReady, modelUrl, configUrl, opts = {}) {
    const [cfg, buf, espeak] = await Promise.all([
      fetch(configUrl).then(r => { if (!r.ok) throw new Error(`no voice config (${r.status})`); return r.json(); }),
      fetch(modelUrl).then(r => { if (!r.ok) throw new Error(`no voice model (${r.status})`); return r.arrayBuffer(); }),
      espeakReady,
    ]);
    const session = await ort.InferenceSession.create(new Uint8Array(buf), { executionProviders: ['wasm'], ...opts });
    return new PiperVoice(ort, espeak, session, cfg);
  }

  // text -> sentences of phonemes, as Piper's EspeakPhonemizer does
  phonemize(text) {
    const e = this.espeak;
    e.set_voice(this.voice);
    const sentences = [];
    let cur = [];
    const parts = String(text).replace(/\s+/g, ' ').trim().split(CLAUSE);
    for (let i = 0; i < parts.length; i += 2) {
      const words = parts[i].trim();
      const term = (parts[i + 1] || '');
      const t = term === '…' ? '.' : term.slice(-1);   // "..." and "?!" end as their last mark, like espeak
      if (!words && !term) continue;
      let ph = words ? (e.synthesize_ipa(words).ipa || '').split('\n').filter(Boolean).join(' ').trim() : '';
      ph = ph.replace(/\([^)]+\)/g, '');                 // language-switch flags
      if (!ph && !t) continue;
      ph += t;
      if (',:;'.includes(t) && t) ph += ' ';
      cur.push(...[...ph.normalize('NFD')]);
      if ('.!?'.includes(t) && t) { sentences.push(this._merge(cur)); cur = []; }
    }
    if (cur.length) sentences.push(this._merge(cur));
    return sentences.filter(s => s.some(p => /\S/.test(p)));
  }

  _merge(phones) {
    if (!this.clusters.length) return phones;
    const out = [];
    for (let i = 0; i < phones.length;) {
      let hit = null;
      for (let n = Math.min(3, phones.length - i); n > 1; n--) {
        const c = phones.slice(i, i + n).join('');
        if (this.clusters.includes(c)) { hit = { c, n }; break; }
      }
      if (hit) { out.push(hit.c); i += hit.n; } else out.push(phones[i++]);
    }
    return out;
  }

  ids(phones) {
    const m = this.map, ids = [...m['^'], ...m['_']];
    for (const p of phones) { if (m[p]) ids.push(...m[p], ...m['_']); }
    ids.push(...m['$']);
    return ids;
  }

  // one sentence at a time, joined with a short breath, like Piper does
  async synth(text, speed = 1) {
    const { ort } = this;
    const chunks = [];
    for (const s of this.phonemize(text)) {
      const ids = this.ids(s);
      const feeds = {
        input: new ort.Tensor('int64', BigInt64Array.from(ids.map(BigInt)), [1, ids.length]),
        input_lengths: new ort.Tensor('int64', BigInt64Array.from([BigInt(ids.length)]), [1]),
        scales: new ort.Tensor('float32', Float32Array.from([this.noise, this.length / speed, this.noiseW]), [3]),
      };
      if (this.session.inputNames.includes('sid')) feeds.sid = new ort.Tensor('int64', BigInt64Array.from([0n]), [1]);
      const out = await this.session.run(feeds);
      chunks.push(out[this.session.outputNames[0]].data);
      chunks.push(new Float32Array(Math.round(this.sr * 0.12)));
    }
    if (chunks.length) chunks.pop();
    const n = chunks.reduce((a, c) => a + c.length, 0), audio = new Float32Array(n);
    let o = 0; for (const c of chunks) { audio.set(c, o); o += c.length; }
    return { audio, sampling_rate: this.sr };
  }
}
