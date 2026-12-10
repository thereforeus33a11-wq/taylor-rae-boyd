// DESIGN B.10: one cloud TTS call of "Took you long enough." with am_puck through the app's own /api/speech
// (at most 3 am_* tries). Writes live/venice_key.txt = "dummy" (the proxy injects the real key) and deletes it after.
import { writeFileSync, existsSync, unlinkSync } from 'node:fs';
import path from 'node:path';
import { LIVE, startServer } from '/home/user/kyoko-agent/taylor/live/tests/e2e/lib/harness.mjs';
const KEY = path.join(LIVE, 'venice_key.txt');
const OUTDIR = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/phone_swap/tts';
let wrote = false, srv = null;
const cleanup = () => { if (wrote) { try { unlinkSync(KEY); } catch (e) {} wrote = false; } };
process.on('exit', cleanup); process.on('SIGINT', () => { cleanup(); process.exit(130); });
const results = [];
try {
  if (existsSync(KEY)) throw new Error('key file already there; refusing');
  writeFileSync(KEY, 'dummy\n'); wrote = true;
  srv = await startServer('tts_check');
  for (const voice of ['am_puck', 'am_echo', 'am_eric']) {
    const r = await fetch(srv.url + '/api/speech', { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ model: 'tts-kokoro', voice, input: 'Took you long enough.', response_format: 'mp3', speed: 1 }) });
    const buf = Buffer.from(await r.arrayBuffer());
    const ok = r.ok && /audio/.test(r.headers.get('content-type') || '') && buf.length > 1000;
    results.push({ voice, status: r.status, type: r.headers.get('content-type'), bytes: buf.length, ok, err: ok ? null : buf.toString('utf8').slice(0, 160) });
    if (ok) { writeFileSync(path.join(OUTDIR, `took_you_long_enough_${voice}.mp3`), buf); break; }
  }
} catch (e) { results.push({ error: String(e && e.message || e) }); }
finally { if (srv) await srv.stop(); cleanup(); }
console.log(JSON.stringify(results));
console.log(existsSync(KEY) ? 'WARNING: key file still present' : 'key file removed');
