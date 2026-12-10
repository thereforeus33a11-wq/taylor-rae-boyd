import { espeak } from '/home/user/kyoko-agent/taylor/live/vendor/kokoro/kokoro.web.js';
import { PiperVoice } from '/home/user/kyoko-agent/taylor/live/js/piper.js';
import fs from 'fs';
const [cfgP, linesP, outP] = process.argv.slice(2);
const v = new PiperVoice(null, await espeak, null, JSON.parse(fs.readFileSync(cfgP)));
const out = fs.readFileSync(linesP, 'utf8').split('\n').filter(Boolean).map(l => v.phonemize(l).map(s => v.ids(s)));
fs.writeFileSync(outP, JSON.stringify(out));
