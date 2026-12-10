// His voice, made on the phone, in this worker so his face keeps moving while it works. Nothing goes online.
// - His own trained voice (Piper), when vendor/voice/taylor.onnx is present and its json says "subject": "taylor-him".
// - Otherwise Kokoro-82M (Apache-2.0) with the interim male voice file am_puck.bin.
// Both use the espeak-ng phonemizer and ONNX Runtime that ship inside vendor/kokoro/kokoro.web.js.

import { KokoroTTS, tenv, espeak, ort } from '../vendor/kokoro/kokoro.web.js';
import { PiperVoice } from './piper.js';

const base = new URL('../vendor/kokoro/', import.meta.url).href;
const own = new URL('../vendor/voice/', import.meta.url).href;
globalThis.__KOKORO_VOICES__ = base + 'voices/';
tenv.allowRemoteModels = false;
tenv.allowLocalModels = true;
tenv.localModelPath = base + 'models/';
const threads = self.crossOriginIsolated ? Math.max(1, Math.min(4, (navigator.hardwareConcurrency || 2) - 1)) : 1;
tenv.backends.onnx.wasm.wasmPaths = base + 'ort/';
tenv.backends.onnx.wasm.numThreads = threads;

let engine = null;   // { name, generate(text, voice, speed) }
const queue = [];
let running = false;

// his own voice only: taylor.onnx.json must carry "subject": "taylor-him" (an earlier voice file of the old Taylor, left
// in place by an unzip over an older install, never loads as his)
const OWN_VOICE_SUBJECT = 'taylor-him';
async function loadOwn() {
  const head = await fetch(own + 'taylor.onnx', { method: 'HEAD' }).catch(() => null);
  if (!head || !head.ok) return null;
  const meta = await fetch(own + 'taylor.onnx.json').then(r => (r.ok ? r.json() : null)).catch(() => null);
  if (!meta || meta.subject !== OWN_VOICE_SUBJECT) {
    console.warn('vendor/voice/taylor.onnx is not marked as his voice ("subject": "taylor-him"); using Kokoro');
    return null;
  }
  ort.env.wasm.wasmPaths = base + 'ort/';
  ort.env.wasm.numThreads = threads;
  const v = await PiperVoice.load(ort, espeak, own + 'taylor.onnx', own + 'taylor.onnx.json');
  return { name: 'his own voice', generate: (text, _voice, speed) => v.synth(text, speed) };
}

async function loadKokoro() {
  const tts = await KokoroTTS.from_pretrained('kokoro', { dtype: 'q8', device: 'wasm' });
  return { name: 'kokoro', generate: (text, voice, speed) => tts.generate(text, { voice, speed }) };
}

async function pump() {
  if (running) return;
  running = true;
  while (queue.length) {
    const m = queue.shift();
    try {
      const t0 = performance.now();
      const out = await engine.generate(m.text, m.voice, m.speed);
      const audio = out.audio;
      postMessage({ type: 'audio', id: m.id, audio, sr: out.sampling_rate, ms: performance.now() - t0 }, [audio.buffer]);
    } catch (e) {
      postMessage({ type: 'fail', id: m.id, error: String(e && e.message || e) });
    }
  }
  running = false;
}

onmessage = async (e) => {
  const m = e.data;
  if (m.type === 'init') {
    try {
      const t0 = performance.now();
      engine = await loadOwn().catch(err => { console.warn('his own voice failed to load, using Kokoro:', err); return null; })
        || await loadKokoro();
      postMessage({ type: 'ready', ms: performance.now() - t0, threads, engine: engine.name });
    } catch (err) {
      postMessage({ type: 'error', error: String(err && err.message || err) });
    }
  } else if (m.type === 'synth') {
    queue.push(m);
    pump();
  } else if (m.type === 'cancel') {
    queue.length = 0;
  }
};
