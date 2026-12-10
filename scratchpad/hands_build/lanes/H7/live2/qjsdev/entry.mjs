// The add-on host's engine: quickjs-emscripten 0.31.0 (MIT), the single-file browser build (its wasm embedded, so the
// frame never fetches). Bundled once into a classic script that sets one global, QuickJSHost.
import { newQuickJSWASMModuleFromVariant, shouldInterruptAfterDeadline } from 'quickjs-emscripten-core';
import variant from '@jitl/quickjs-singlefile-browser-release-sync';
globalThis.QuickJSHost = Object.freeze({
  version: '0.31.0',
  load: () => newQuickJSWASMModuleFromVariant(variant),
  shouldInterruptAfterDeadline,
});
