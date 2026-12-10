import sys, subprocess, os, shutil
root = sys.argv[1]
M = [
 ('inyou splice', 'js/mind.js', "    if (yl) live.splice(1, 0, yl);\n", "", 'tests/unit/mind/feltstate.test.mjs'),
 ('adopt in rehydrate', 'js/mind.js', "      this.life.adopt(this.store.data.life, Date.now());\n", "", 'tests/unit/mind/feltstate.test.mjs'),
 ('commit regen guard', 'js/mind.js', "if (att && !keepOpen && !att.keepLost && !att.regen &&", "if (att && !keepOpen && !att.keepLost &&", 'tests/unit/mind/feltstate.test.mjs'),
 ('inyou minor lust', 'js/life.js', "  if (!minor) { if (n.lust >= 85)", "  if (true) { if (n.lust >= 85)", 'tests/unit/mind/feltstate.test.mjs'),
 ('inyou minor about', 'js/life.js', "const about = !minor && m.about ?", "const about = m.about ?", 'tests/unit/mind/feltstate.test.mjs'),
 ('keep tie', 'js/mind.js', "if (s2 > s1) win = a2;", "if (s2 >= s1) win = a2;", 'tests/unit/mind/keepbest.test.mjs'),
 ('keep kid', 'js/mind.js', "if (att.kidDropped || a1.kidDropped || this.kidAway()) { this._keepDrop(a1); break; }", "if (false) {}", 'tests/unit/mind/keepbest.test.mjs'),
 ('keep minor block', 'js/mind.js', "    if (this._minorNow(Date.now())) return 'minor';\n", "", 'tests/unit/mind/keepbest.test.mjs'),
 ('repair adds word', 'js/voicecheck.js', "const final = kept.join('')", "const final = (kept.length < fl.length ? 'so. ' : '') + kept.join('')", 'tests/unit/mind/voicecheck.test.mjs'),
 ('history head', 'js/mind.js', "const live = [head], hist = at ? [`[${at}]`] : [];", "const live = [head], hist = [head];", 'tests/unit/mind/history_heads.test.mjs'),
 ('texting', 'js/mind.js', "return this.host === 'runner' || !!(h.switches && h.switches.voice === 'off');", "return this.host === 'runner';", 'tests/unit/mind/texting.test.mjs'),
 ('topic hates', 'js/self.js', "const ok = (t) => !hates.some(h => contentWords(t).some(w => h.has(w)));", "const ok = (t) => true;", 'tests/unit/mind/appetite.test.mjs'),
 ('topic want minor', 'js/self.js', "['want', minor ? 0 : af.want]", "['want', af.want]", 'tests/unit/mind/appetite.test.mjs'),
 ('followcap minor', 'js/mind.js', "(!minor && (f.want || 0) >= 0.4)", "((f.want || 0) >= 0.4)", 'tests/unit/mind/feltstate.test.mjs'),
 ('doing minor', 'js/mind.js', "    if (this._minorNow(now, t) && (new RegExp(WANTING_RE.source, 'i').test(t) || kidSexual(t))) return '';\n", "", 'tests/unit/mind/doing.test.mjs'),
 ('hear minor', 'js/life.js', "    if (!minor) {\n      if (flirt)", "    if (true) {\n      if (flirt)", 'tests/unit/life/affect.test.mjs'),
 ('pace minor', 'js/self.js', "(!minor && n.lust >= 65 ? 1 : 0)", "(n.lust >= 65 ? 1 : 0)", 'tests/unit/mind/appetite.test.mjs'),
 ('pullOf text owner', 'js/self.js', "    if (ownerRec) w.text *= pullOf(ownerRec, now).text;\n", "", 'tests/unit/mind/appetite.test.mjs'),
 ('eyes', 'js/eyes.js', "if (!f.present) return 'no face';", "if (!f.present) return 'nobody in view';", 'tests/unit/mind/eyes_words.test.mjs'),
 ('third', 'js/voicecheck.js', "    if (isThird(sentence)) flags.push('third');\n", "", 'tests/unit/mind/voicecheck.test.mjs'),
 ('scene last', 'js/voicecheck.js', "      if (fl[i].flags.filter(f => CUTS.has(f)).every(f => f === 'scene')) { cutting[i] = false; break; }", "", 'tests/unit/mind/voicecheck.test.mjs'),
 ('echo guard', 'js/life.js', "const echo = !!(fam && cur && cur.family === fam && strength <= this.famNow(fam, now) + 0.1);", "const echo = false;", 'tests/unit/mind/feltstate.test.mjs'),
 ('handoff newer', 'js/mind.js', "if (Number.isFinite(fa) && fa > saved && fa <= now && !kidHit(h.mood.word))", "if (Number.isFinite(fa) && !kidHit(h.mood.word))", 'tests/unit/mind/feltstate.test.mjs'),
 ('condense repair', 'js/mind.js', "          h = v.final;\n", "", 'tests/unit/mind/voicecheck.test.mjs'),
 ('opener1', 'js/self.js', "  if (!f) return false;\n  if (!input) return false;", "  if (!f) return false;\n  if (OPENER_1.test(f) || OPENER_2.test(f)) return true;\n  if (!input) return false;", 'tests/unit/mind/trace.test.mjs'),
 ('lust setpoint', 'js/life.js', "th >= 21 || th < 2 ? 55 : 45;", "th >= 21 || th < 2 ? 35 : 45;", 'tests/unit/mind/appetite.test.mjs'),
 ('topic want minor F', 'js/self.js', "['want', minor ? 0 : af.want]", "['want', af.want]", 'tests/unit/mind/feltstate.test.mjs'),
 ('topic want minor T', 'js/self.js', "['want', minor ? 0 : af.want]", "['want', af.want]", 'tests/unit/mind/topics.test.mjs'),
 ('keep kid F', 'js/mind.js', "if (att.kidDropped || a1.kidDropped || this.kidAway()) { this._keepDrop(a1); break; }", "if (false) {}", 'tests/unit/mind/feltstate.test.mjs'),
 ('stir cap', 'js/life.js', "const inc = Math.max(0, Math.min(amt * (1 - x0), STIR_CAP - (e.ws || 0)));", "const inc = Math.max(0, amt * (1 - x0));", 'tests/unit/life/affect.test.mjs'),
 ('why', 'js/self.js', "+ (p.why ? ` (${cut(p.why, 80)})` : '')", "", 'tests/unit/mind/why.test.mjs'),
 ('forget about', 'js/mind.js', "      if (this.life.forgetAbout) this.life.forgetAbout(id);\n", "", 'tests/unit/mind/feltstate.test.mjs'),
 ('labels people', 'js/people.js', "join('; '))} (the house's count).", "join('; '))}.", 'tests/unit/mind/labels.test.mjs'),
]
only = sys.argv[2:] 
for name, f, old, new, test in M:
    if only and name not in only: continue
    p = os.path.join(root, f); src = open(p).read()
    n = src.count(old)
    if n != 1: print(f'{name}: PATTERN COUNT {n}'); continue
    open(p, 'w').write(src.replace(old, new))
    try:
        env = dict(os.environ)
        r = subprocess.run(['node', '--test', test], cwd=root, capture_output=True, text=True, timeout=600, env=env)
        out = r.stdout
        fails = [l for l in out.splitlines() if l.startswith('# fail')]
        print(f'{name}: exit={r.returncode} {fails[0] if fails else ""}', flush=True)
    finally:
        open(p, 'w').write(src)
