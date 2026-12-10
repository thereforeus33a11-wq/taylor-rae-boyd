import { startServer, launch, open, wake, MockBrain, sleep } from '/home/user/kyoko-agent/taylor/live/tests/e2e/lib/harness.mjs';
const srv = await startServer('probe_snap');
const browser = await launch();
const brain = new MockBrain([], { fallback: '<think>hm.</think><say>Hands to yourself.</say><wait>300</wait>' });
const T = await open(browser, srv, { brain });
await wake(T.page);
await sleep(6000);
for (let k = 0; k < 4; k++) {
  await T.page.waitForFunction(() => !window.__taylor.mind.busy && !window.__taylor.voice.speaking, null, { timeout: 15000 });
  await sleep(25000 * (k > 0));
  const r = await T.page.evaluate(async () => {
    const t = window.__taylor, cv = document.querySelector('#gl'), N = t.rig.regions.navel;
    const [nx, ny] = t.rig.imageToScreen(N.x, N.y);
    const [sx, sy] = t.rig.imageToScreen(N.x + 240, N.y - 60);
    const ev = (type, x, y) => cv.dispatchEvent(new PointerEvent(type, { pointerId: 7, pointerType: 'touch', isPrimary: true, bubbles: true, clientX: x, clientY: y, button: 0 }));
    const frame = () => new Promise(r => requestAnimationFrame(r));
    // idle frame time first
    let f0 = performance.now(); await frame(); await frame(); const idle2 = performance.now() - f0;
    ev('pointerdown', sx, sy); await new Promise(r => setTimeout(r, 16));
    ev('pointermove', (sx + nx) / 2, (sy + ny) / 2); await new Promise(r => setTimeout(r, 16));
    const t0 = performance.now();
    ev('pointermove', nx + 6, ny);
    const sync = performance.now() - t0;
    await frame(); const f1 = performance.now() - t0;
    await frame(); const f2 = performance.now() - t0;
    ev('pointerup', nx + 6, ny);
    return { idle2, sync, f1, f2 };
  });
  console.log(JSON.stringify(r));
}
await browser.close(); await srv.stop();
