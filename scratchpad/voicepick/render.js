const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const [keyFile, outDir] = process.argv.slice(2);
  const cands = Object.keys(JSON.parse(fs.readFileSync(keyFile)));
  const lines = ["Mornin'. You eat yet? Don't lie.", "Hold up. That ain't the chain's fault. It's the hanger, it's bent.", "Nope. You heard me.", "Welp. Guess I live in your phone now. Weird, but it beats the break room."];
  const b = await chromium.launch(); const pg = await (await b.newContext()).newPage();
  pg.on('pageerror', e => console.log('[pageerror]', e.message));
  const speeds = Object.fromEntries(Object.entries(JSON.parse(fs.readFileSync(keyFile))).map(([k, v]) => [k, v.speed || 1]));
  await pg.addInitScript(([c, l, s]) => { window.__cands = c; window.__lines = l; window.__speeds = s; }, [cands, lines, speeds]);
  await pg.goto('http://localhost:8765/tests/voice-cands.html');
  await pg.waitForFunction(() => window.__done, null, { timeout: 900000, polling: 2000 });
  for (const v of cands) {
    const r = await pg.evaluate(v => window.__out[v], v); if (!r) { console.log('missing', v); continue; }
    const pcm = Buffer.from(new Int16Array(r.pcm).buffer), h = Buffer.alloc(44);
    h.write('RIFF', 0); h.writeUInt32LE(36 + pcm.length, 4); h.write('WAVEfmt ', 8); h.writeUInt32LE(16, 16); h.writeUInt16LE(1, 20); h.writeUInt16LE(1, 22);
    h.writeUInt32LE(r.sr, 24); h.writeUInt32LE(r.sr * 2, 28); h.writeUInt16LE(2, 32); h.writeUInt16LE(16, 34); h.write('data', 36); h.writeUInt32LE(pcm.length, 40);
    fs.writeFileSync(`${outDir}/${v}.wav`, Buffer.concat([h, pcm]));
  }
  console.log(await pg.textContent('#o')); await b.close();
})();
