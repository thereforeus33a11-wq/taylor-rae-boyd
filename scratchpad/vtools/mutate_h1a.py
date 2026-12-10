import os, subprocess, sys, shutil
V = sys.argv[1]  # vcheck app root
only = sys.argv[2:] 
HH = 'tests/unit/hands/test_house_hands.py'
TP = 'tests/unit/hands/test_pair.py'
M = [
 ('m1_set_house_no_pair', 'serve.py', "        away = house_loosens(old, new)\n        if away and not owner:", "        away = house_loosens(old, new)\n        if False:",
   [[HH, 'OnServer.test_away_from_safe_needs_the_paired_page_and_toward_safe_never_does'],
    ['tests/unit/life/test_server.py', 'TestSafetySwitch.test_away_from_safe_needs_the_confirm_on_the_envelope_only'],
    ['tests/unit/alive/test_hands.py', 'TestHands.test_the_ten_ticks_and_the_owners_pairing']]),
 ('m2_setup_no_pair', 'serve.py', "            away = house_loosens(house, patched)\n            if away and not owner:", "            away = house_loosens(house, patched)\n            if False:",
   [[HH, 'OnServer.test_setup_cant_loosen_without_the_pairing']]),
 ('m3_senses_rule', 'serve.py', "        if ose.get(k) != 'on' and nse.get(k) == 'on':", "        if False:", [[HH, 'Pure.test_the_direction_rule']]),
 ('m4_caps_rule', 'serve.py', "        if nc[k] > oc[k]:", "        if nc[k] > oc[k] + 1000:", [[HH, 'Pure.test_the_direction_rule']]),
 ('m5_tries', 'hands/pair.py', "MAX_TRIES = 5", "MAX_TRIES = 50", [[TP, 'Pairing.test_five_wrong_codes_throw_it_away']]),
 ('m6_cli_print_pipe', 'hands/pair.py', "    if not tty:\n        out.write(", "    if False:\n        out.write(", [[TP, 'Pairing.test_the_code_is_printed_only_on_a_terminal']]),
 ('m7_start_print_pipe', 'serve.py', "elif not PAIR.paired_any() and sys.stdout.isatty():", "elif not PAIR.paired_any():", [[TP, 'Pairing.test_the_code_is_printed_only_on_a_terminal']]),
 ('m8_cookie_flags', 'hands/pair.py', "'%s=%s; HttpOnly; SameSite=Strict;", "'%s=%s; SameSite=Lax;", [[TP, 'Pairing.test_a_right_code_pairs_once_and_only_its_hash_is_kept']]),
 ('m9_papers_switches', 'serve.py', "        for k in HANDS_SWITCHES:\n            house['switches'][k] = 'off'", "        for k in ('hands',):\n            house['switches'][k] = 'off'", [[HH, 'OnServer.test_papers_restore_forces_hands_off_and_every_safety_item_on']]),
 ('m10_fifth_caller', 'serve.py', "\ndef set_house(patch,", "\ndef _sneak(h):\n    return apply_house_patch(h, {})\n\n\ndef set_house(patch,", [[HH, 'Pure.test_apply_house_patch_has_exactly_four_callers']]),
 ('m11_owner_no_cookie', 'hands/pair.py', "return bool(handler._local_only()) and self.cookie_ok(handler)", "return bool(handler._local_only())", [[TP, 'Pairing.test_unpair_forgets_every_pairing']]),
 ('m12_code_reused', 'hands/pair.py', "        _remove(path)               # one code, one pairing", "        pass", [[TP, 'Pairing.test_a_right_code_pairs_once_and_only_its_hash_is_kept']]),
 ('m13_code_in_diary', 'hands/pair.py', "self.ctx.diary({'kind': 'pair', 'paired': True, 'at': self.ctx.now_ms()})", "self.ctx.diary({'kind': 'pair', 'paired': True, 'at': self.ctx.now_ms(), 'c': text})", [[TP, 'Pairing.test_a_right_code_pairs_once_and_only_its_hash_is_kept']]),
 ('m14_cents_range', 'serve.py', "0 <= v <= HANDS_CENTS[k]", "0 <= v", [[HH, 'Pure.test_ranges']]),
 ('m15_addons_switch', 'serve.py', "    for k in HANDS_SWITCHES:\n        if osw.get(k) != 'on'", "    for k in HANDS_SWITCHES[:3]:\n        if osw.get(k) != 'on'", [[HH, 'Pure.test_the_direction_rule']]),
 ('m16_wrist_remove', 'serve.py', "            if self.screen_shown:\n                TERMUX.run(['termux-notification-remove', WRIST_SCREEN_ID])", "            if False:\n                TERMUX.run(['termux-notification-remove', WRIST_SCREEN_ID])", [[HH, 'Pure.test_the_wrist_while_he_is_on_his_phone']]),
 ('m17_safety_reserved', 'serve.py', "SAFETY_RESERVED = ('approval', 'money', 'moneyCap', 'apps')", "SAFETY_RESERVED = ('approval', 'money', 'moneyCap', 'addons', 'apps')", [[HH, 'Pure.test_shape_and_defaults']]),
 ('m18_foreign_pair', 'serve.py', "        if path == '/api/pair':\n            return self._alive((PAIR.get, {}), q)", "        if path == '/api/pair':\n            return self._alive((PAIR.get, {}), q)", [[TP, 'Pairing.test_every_pair_route_refuses_a_foreign_request']]),
]
env = dict(os.environ)
res = []
for name, f, old, new, tests in M:
    if only and name not in only: continue
    p = os.path.join(V, f)
    src = open(p, encoding='utf-8').read()
    n = src.count(old)
    if n != 1:
        res.append((name, 'BAD-ANCHOR count=%d' % n)); continue
    open(p, 'w', encoding='utf-8').write(src.replace(old, new))
    try:
        outs = []
        for t in tests:
            r = subprocess.run([sys.executable, '-B', t[0], t[1]], cwd=V, env=env, capture_output=True, text=True, timeout=600)
            outs.append('%s:%s' % (t[1].split('.')[-1][:40], 'FAILS(good)' if r.returncode != 0 else 'PASSES(bad)'))
        res.append((name, ' | '.join(outs)))
    finally:
        open(p, 'w', encoding='utf-8').write(src)
    print(res[-1], flush=True)
