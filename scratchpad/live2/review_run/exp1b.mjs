// Reviewer experiments (not part of the app's suite). Each prints what it saw.
import { writeFileSync, readFileSync, existsSync, mkdirSync } from 'node:fs';
import path from 'node:path';
import { spawn } from 'node:child_process';
const H = await import('/home/user/kyoko-agent/taylor/live/tests/e2e/lib/harness.mjs');
const { startServer, launch, open, wake, sleep, until, diary, MockBrain, LIVE, LIVE2 } = H;
const which = process.argv[2] || 'all';
const out = (...a) => console.log('[exp]', ...a);

const browser = await launch();
try {
  // 1. eyes switch: off at wake, then on/off quickly before the eyes module finished importing
  if (which === 'all' || which === 'eyes') {
    const srv = await startServer('rv_eyes', { switches: { eyes: 'off', ears: 'on', voice: 'on', mind: 'awake' } });
    const T = await open(browser, srv);
    await wake(T.page);
    for (const gap of [40, 120, 400]) {
      const r = await T.page.evaluate(async (gap) => {
        const t = window.__taylor;
        document.querySelector('#camBtn').click();            // on
        if (gap) await new Promise(r => setTimeout(r, gap)); else await Promise.resolve();
        document.querySelector('#camBtn').click();            // off again
        await new Promise(r => setTimeout(r, 6000));
        const tracks = t.eyes && t.eyes.stream ? t.eyes.stream.getTracks().map(x => x.readyState) : null;
        return { gap, switch: t.house.switches.eyes, eyesOn: !!(t.eyes && t.eyes.on), tracks, frontCam: t.manifest.lines['FRONT CAM'] };
      }, gap);
      out('eyes on->off race', JSON.stringify(r));
      if (r.eyesOn) { const s2 = await T.page.evaluate(() => { const t = window.__taylor; return { recentFace: t.bus.recent(200).filter(e => e.kind.startsWith("face.")).map(e => e.kind), pending: t.mind.pending.map(p => p.live) }; }); out("bus/pending", JSON.stringify(s2)); }
    }
    await T.context.close(); await srv.stop();
  }

  // 2. a doc saved with a UTF-8 BOM (Windows editors): can the owner install it?
  if (which === 'all' || which === 'bom') {
    const srv = await startServer('rv_bom', { setup: false, before: (sc) => {
      const b = readFileSync(path.join(LIVE, 'persona', 'Taylor_ID.txt'));
      writeFileSync(sc.persona, Buffer.concat([Buffer.from([0xef, 0xbb, 0xbf]), b]));
    } });
    const T = await open(browser, srv);
    await T.page.click('#wake');
    await T.page.waitForSelector('#setup:not([hidden])');
    await T.page.click('#gCamera [data-allow]'); await T.page.click('#gMic [data-allow]');
    await T.page.click('#gNext');
    await T.page.waitForFunction(() => document.querySelector('#idSha').textContent.length === 64);
    const r = await T.page.evaluate(() => ({ installDisabled: document.querySelector('#idInstall').disabled,
      match: document.querySelector('#idMatch').textContent, pageSha: document.querySelector('#idSha').textContent }));
    const boot = (await srv.api('/api/boot')).data;
    out('BOM setup', JSON.stringify({ ...r, serverSha: boot.identity.current.sha256 }));
    await T.context.close(); await srv.stop();

    // and replacing an installed doc with a BOM copy mid-life: accept -> ?
    const srv2 = await startServer('rv_bom2');
    const b = readFileSync(srv2.persona);
    writeFileSync(srv2.persona, Buffer.concat([Buffer.from([0xef, 0xbb, 0xbf]), b]));
    const T2 = await open(browser, srv2);
    await T2.page.click('#wake');
    await T2.page.waitForSelector('#halt:not([hidden])');
    out('halt 1', await T2.page.textContent('#haltTitle'));
    await T2.page.click('#haltAccept');
    await sleep(2500);
    const st = await T2.page.evaluate(() => ({ halt: !document.querySelector('#halt').hidden, title: document.querySelector('#haltTitle').textContent,
      fine: document.querySelector('#haltFine').textContent, mind: !!(window.__taylor && window.__taylor.mind) }));
    out('after accept 1', JSON.stringify(st));
    if (st.halt) {
      await T2.page.click('#haltAccept');
      await sleep(1500);
      out('after accept 2', JSON.stringify(await T2.page.evaluate(() => ({ halt: !document.querySelector('#halt').hidden,
        fine: document.querySelector('#haltFine').textContent, mind: !!(window.__taylor && window.__taylor.mind) }))));
    }
    out('boot now', JSON.stringify((await srv2.api('/api/boot')).data.identity));
    await T2.context.close(); await srv2.stop();
  }

  // 3. the server comes back with the old switches: does the owner's local "eyes off" survive?
  if (which === 'all' || which === 'sse') {
    const srv = await startServer('rv_sse');
    const T = await open(browser, srv);
    await wake(T.page);
    await until(() => T.page.evaluate(() => !!(window.__taylor.eyes && window.__taylor.eyes.on)), { timeout: 30000, what: 'eyes on' });
    await srv.stop();
    await sleep(500);
    await T.page.click('#camBtn');   // eyes off while the server is down
    await sleep(300);
    out('while server down', JSON.stringify(await T.page.evaluate(() => ({ sw: window.__taylor.house.switches.eyes, on: window.__taylor.eyes.on }))));
    const env = { ...process.env, PYTHONPYCACHEPREFIX: path.join(LIVE2, 'pycache') }; delete env.VENICE_API_KEY;
    const p = spawn('python3', ['-B', path.join(LIVE, 'serve.py'), '--port', String(srv.port), '--data', srv.data, '--persona', srv.persona], { env, stdio: 'ignore' });
    await sleep(9000);
    out('after server back', JSON.stringify(await T.page.evaluate(() => ({ sw: window.__taylor.house.switches.eyes, on: window.__taylor.eyes.on,
      tracks: window.__taylor.eyes.stream ? window.__taylor.eyes.stream.getTracks().map(x => x.readyState) : null,
      kill: window.__taylor.metrics.kill.slice(-3) }))));
    p.kill('SIGTERM');
    await T.context.close();
  }
} finally {
  await browser.close();
}
