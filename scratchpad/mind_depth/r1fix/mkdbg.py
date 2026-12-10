import sys
p, out = sys.argv[1], sys.argv[2]
s = open(p).read()
old = "  await until(() => V.calls.some(c => c.stream && c.host === 'page' && /you there\\?/.test(c.user)), { timeout: 30000, what: 'the page\\'s brain call' });"
assert s.count(old) == 1, 'nf'
new = """  try { await until(() => V.calls.some(c => c.stream && c.host === 'page' && /you there\\?/.test(c.user)), { timeout: 30000, what: 'the page\\'s brain call' }); }
  catch (e) {
    const d = await T.page.evaluate(() => { const m = window.__taylor.mind; return { busy: m.busy, paused: m.paused, halted: m.halted, kid: m.kidAway(), asleep: window.__taylor.life.s.asleep,
      diary: (window.__taylor.store.data.diary || []).slice(-12) }; }).catch(x => String(x));
    console.log('DBG', JSON.stringify({ d, errors: T.errors, cerr: T.consoleErrors, calls: V.calls.map(c => [c.host, c.stream, String(c.user).slice(-80)]) }, null, 1).slice(0, 6000));
    throw e;
  }"""
open(out, 'w').write(s.replace(old, new))
