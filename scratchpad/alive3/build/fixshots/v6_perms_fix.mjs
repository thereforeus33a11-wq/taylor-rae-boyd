// 6: the Permissions sheet rendered in Chromium (412x870, deviceScaleFactor 1) with the Termux:API commands present
// (the stub set on PATH) and missing (not on PATH). Screenshots to alive3/verify/perm_*.png.
import fs from 'node:fs';
import path from 'node:path';
import * as C from '../../verify/e2e/common.mjs';
const { say, check } = C;
const VER = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/alive3/build/fixshots';
const V = await C.startVenice();
const browser = await C.launch();
const servers = [];
const noStubPath = (process.env.PATH || '').split(':').filter(p => !p.includes('tests/stubs/bin')).join(':');
async function shoot(name, env) {
  const srv = await C.startServer('v6' + name, { house: C.HOUSE, env });
  servers.push(srv);
  const items = (await srv.api('/api/permissions')).data.items;
  const T = await C.open(browser, srv, { brain: new C.MockBrain() });
  await C.wake(T.page);
  await T.page.click('#menu');
  await T.page.click('#sPerms');
  await T.page.waitForSelector('#perms:not([hidden])');
  await C.until(async () => (await T.page.$$('#permsList .perm-row')).length === items.length, { timeout: 20000, what: 'rows' });
  await C.sleep(500);
  await T.page.screenshot({ path: path.join(VER, `perm_${name}_top.png`) });
  // the whole sheet: the same 412 px width, tall enough to show every row
  const h = await T.page.$eval('.perms-card', el => el.scrollHeight);
  await T.page.setViewportSize({ width: 412, height: Math.min(6000, h + 64) });
  await C.sleep(400);
  await T.page.screenshot({ path: path.join(VER, `perm_${name}_full.png`), fullPage: true });
  const rows = await T.page.$$eval('#permsList .perm-row', rs => rs.map(r => ({ id: r.dataset.id, chip: r.querySelector('.perm-chip').textContent,
    fix: (r.querySelector('.perm-fix') || {}).textContent || '', detail: (r.querySelector('.perm-detail') || {}).textContent || '',
    overflowX: r.scrollWidth > r.clientWidth + 1 })));
  const docOverflow = await T.page.evaluate(() => document.documentElement.scrollWidth > document.documentElement.clientWidth + 1);
  const fonts = await T.page.$$eval('.perm-gives, .perm-fix code, .perm-fix.plain', es => [...new Set(es.map(e => getComputedStyle(e).fontSize))]);
  const contrast = await T.page.evaluate(() => {
    const lum = (c) => { const m = c.match(/\d+(\.\d+)?/g).map(Number); const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; };
      const a = m.length > 3 ? m[3] : 1; return { l: 0.2126 * f(m[0]) + 0.7152 * f(m[1]) + 0.0722 * f(m[2]), a }; };
    const bg = getComputedStyle(document.querySelector('.perms-card')).backgroundColor;
    const B = lum(bg).l;
    const ratio = (c) => { const L = lum(c).l; return Math.round(((Math.max(L, B) + 0.05) / (Math.min(L, B) + 0.05)) * 10) / 10; };
    const out = {};
    for (const sel of ['.perm-group', '.perm-name', '.perm-gives', '.perm-detail', '.perm-row.missing .perm-detail', '.perm-chip.granted', '.perm-chip.missing', '.perm-chip.off', '.perm-fix code', '.perm-fix.plain']) {
      const e = document.querySelector(sel); if (e) out[sel] = [getComputedStyle(e).color, ratio(getComputedStyle(e).color)];
    }
    out.bg = bg; return out; });
  await T.context.close();
  return { items, rows, docOverflow, fonts, contrast };
}
try {
  const P = await shoot('present', { TAYLOR_STUB_DIR: C.stubDir('v6p'), TAYLOR_PROBE_TIMEOUT_S: '2', TAYLOR_TEST_VENICE_URL: V.url });
  const M = await shoot('missing', { PATH: noStubPath, TAYLOR_PROBE_TIMEOUT_S: '2', TAYLOR_TEST_VENICE_URL: V.url });
  for (const [n, R] of [['present', P], ['missing', M]]) {
    say(`--- ${n}:`, R.rows.map(r => `${r.id}=${r.chip}${r.detail ? ' (' + r.detail + ')' : ''}`).join(' | '));
    check(!R.docOverflow && !R.rows.some(r => r.overflowX), `${n}: no sideways overflow at 412 px`);
    say(`${n} font sizes:`, R.fonts.join(','), 'contrast on the card:', JSON.stringify(R.contrast));
    for (const [k, v] of Object.entries(R.contrast)) if (k !== 'bg') check(v[1] >= 4.5, `${n}: ${k} reads at ${v[1]}:1 (>= 4.5)`);
  }
  const g = (R, id) => (R.rows.find(r => r.id === id) || {}).chip;
  check(g(P, 'termux-api-pkg') === 'granted' && g(P, 'termux-api-app') === 'granted', 'present: Termux:API commands and app granted');
  check(g(M, 'termux-api-pkg') === 'missing' && g(M, 'termux-api-app') === 'missing', 'missing: Termux:API commands and app missing');
  check(g(M, 'curl') === g(P, 'curl'), 'curl state does not depend on the stubs');
  for (const id of ['location', 'camera', 'mic', 'notif-read', 'clipboard', 'hands']) check(g(P, id) === 'off' && g(M, id) === 'off', `${id}: off by default in both`);
  check(['missing', 'granted'].includes(g(M, 'sensors')) && g(M, 'sensors') === 'missing', 'missing: sensors missing', g(M, 'sensors'));
  check(g(M, 'notify') === 'missing', 'missing: notifications missing', g(M, 'notify'));
  check(g(P, 'overlay') === 'missing' && g(P, 'battery-opt') === 'missing' && g(P, 'phantom') === 'missing', 'present: owner-confirm rows show missing until "I did this"');
  const fixM = M.rows.find(r => r.id === 'termux-api-pkg');
  check(/pkg install termux-api/.test(fixM.fix), 'missing: the fix command is shown with a Copy button', fixM.fix);
} catch (e) {
  say('ERROR', String(e && e.stack || e).slice(0, 800));
} finally {
  await browser.close();
  for (const s of servers) { try { await s.stop(); } catch (e) { /* */ } }
  await V.close();
  fs.writeFileSync(path.join(path.dirname(new URL(import.meta.url).pathname), 'v6.out'), C.out.join('\n') + '\n');
  setTimeout(() => process.exit(0), 300);
}
