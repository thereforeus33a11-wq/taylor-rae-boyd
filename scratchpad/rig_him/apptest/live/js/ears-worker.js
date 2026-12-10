// Her ears, on the phone: Moonshine (MIT, Useful Sensors) speech recognition, run with the transformers.js and
// ONNX Runtime already inside vendor/kokoro/kokoro.web.js. Audio never leaves the phone.
import { transformers as T } from '../vendor/kokoro/kokoro.web.js';

const base = new URL('../vendor/asr/models/', import.meta.url).href;
T.env.allowRemoteModels = false;
T.env.allowLocalModels = true;
T.env.localModelPath = base;
T.env.backends.onnx.wasm.wasmPaths = new URL('../vendor/kokoro/ort/', import.meta.url).href;
T.env.backends.onnx.wasm.numThreads = self.crossOriginIsolated ? Math.max(1, Math.min(4, (navigator.hardwareConcurrency || 2) - 1)) : 1;

let asr = null;
const queue = [];
let running = false;

async function pump() {
  if (running) return;
  running = true;
  while (queue.length) {
    const m = queue.shift();
    try {
      const t0 = performance.now();
      const out = await asr(m.audio);
      postMessage({ type: 'text', id: m.id, text: (out.text || '').trim(), ms: performance.now() - t0 });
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
      asr = await T.pipeline('automatic-speech-recognition', `onnx-community/${m.model || 'moonshine-base'}-ONNX`,
        { device: 'wasm', dtype: 'q8' });
      postMessage({ type: 'ready', ms: performance.now() - t0, model: m.model });
    } catch (err) {
      postMessage({ type: 'error', error: String(err && err.message || err) });
    }
  } else if (m.type === 'asr') {
    queue.push(m);
    pump();
  }
};
