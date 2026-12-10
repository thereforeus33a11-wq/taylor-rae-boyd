// The switch between the test double and rig2's real gaze.js (LIVE_SIGHT_SPEC §14: "the tests switch
// to the real gaze.js as soon as it exists").
//   LIVESIGHT_GAZE=double  the double only
//   LIVESIGHT_GAZE=real    rig2_build/js/rig2/gaze.js (fails loudly if it is missing or lacks a function)
//   unset / auto           the double (run.sh makes a second pass with =real when the file exists)
// The real file is only ever read, never edited.

import { existsSync } from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';
import path from 'node:path';
import * as double from './gaze_double.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
// tests/unit/livesight/lib -> livesight_build -> scratchpad
export const REAL_GAZE_PATH = process.env.LIVESIGHT_GAZE_PATH
  || path.resolve(here, '../../../../../rig2_build/js/rig2/gaze.js');
export const NEEDED = ['eyesOnScreen', 'frontAngles', 'backAngles', 'fromDrawn'];

const mode = process.env.LIVESIGHT_GAZE || 'auto';
let impl = double, source = 'double', missing = [];
if (mode === 'real') {
  if (!existsSync(REAL_GAZE_PATH)) throw new Error(`LIVESIGHT_GAZE=real but ${REAL_GAZE_PATH} does not exist`);
  const real = await import(pathToFileURL(REAL_GAZE_PATH).href);
  missing = NEEDED.filter((k) => typeof real[k] !== 'function');
  if (missing.length) throw new Error(`rig2 gaze.js lacks ${missing.join(', ')} (LIVE_SIGHT_SPEC §12)`);
  impl = real; source = 'real';
}

export const gaze = impl;
export const gazeSource = source;
export const realGazeExists = existsSync(REAL_GAZE_PATH);

// fromDrawn's result as a direction: the double returns { dir, point, fromS }; §12 says "a direction
// in the camera frame", which a real file may return bare
export const dirOf = (r) => (Array.isArray(r) ? r : r && r.dir);
