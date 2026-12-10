"""AG0, the server's copy (alive/aging.py): parity with js/aging (the same inputs give the same numbers, texts and
hashes), the time-travel property on the server model, and the server-only rules (what forget keeps, no genesis in her
era). Runs node for the JS side: tests/unit/aging/parity_driver.mjs.

    python3 -B tests/unit/aging/test_aging.py            (AGING_SEED=n, AGING_PY_SEQS=n to change the replay)
"""
import json
import math
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'alive'))
import aging as G  # noqa: E402

SEED = int(os.environ.get('AGING_SEED', '7'))
NSEQ = int(os.environ.get('AGING_PY_SEQS', '1000'))
CURVES, CURVES_SHA = G.load_curves()
_JS = None


def js():
    global _JS
    if _JS is None:
        out = subprocess.run(['node', os.path.join(HERE, 'parity_driver.mjs'), str(SEED), str(NSEQ)], check=True,
                             capture_output=True, cwd=HERE)
        _JS = json.loads(out.stdout)
    return _JS


def norm(x):
    """a Python value as JSON would carry it (tuples to lists), to compare with what node printed"""
    return json.loads(json.dumps(x))


def real_max(t, born, a0=G.A0_DAY0):
    return max(a0, a0 + (t + G.PMAX_SLACK_MS - born) / G.YEAR_MS)


Y2060 = G.to_ms('2060-01-01T00:00:00.000Z')


def tamper(files, op, snaps):
    """the Python twin of sim.mjs tamper: one tamper on a copy of the files, or None when there was nothing to do"""
    f = json.loads(json.dumps(files))
    k = op['kind']
    if k in ('hwUp', 'hwLow'):
        if not f['ledger'] or not f['ledger'].get('hw'):
            return None
        f['ledger']['hw']['P'] = 60 if k == 'hwUp' else 22
    elif k == 'selfUp':
        if not f['self'].get('agingHw'):
            return None
        f['self']['agingHw']['P'] = 40
    elif k == 'lose':
        if not f['ledger']:
            return None
        f['ledger'] = None
    elif k in ('oldLedger', 'oldSelf'):
        if not snaps:
            return None
        s = snaps[int(op['pick'] * len(snaps))]
        if k == 'oldLedger':
            if not s['ledger']:
                return None
            f['ledger'] = json.loads(json.dumps(s['ledger']))
        else:
            f['self'] = json.loads(json.dumps(s['self']))
    elif k == 'genesisA0':
        if not f['ledger']:
            return None
        f['ledger']['genesis']['A0'] = 22.9
    elif k == 'chainEdit':
        if not f['ledger'] or not f['ledger']['chain']:
            return None
        f['ledger']['chain'][int(op['pick'] * len(f['ledger']['chain']))]['P'] += 0.5
    elif k in ('selfClock2060', 'clockPage'):
        f['self']['clock'] = dict(f['self'].get('clock') or {}, maxSeenMs=Y2060)
    elif k == 'selfTwo':
        if not f['self'].get('agingHw'):
            return None
        f['self']['clock'] = dict(f['self'].get('clock') or {}, maxSeenMs=Y2060)
        f['self']['agingHw']['P'] = 40
    elif k == 'ledgerChain':
        if not f['ledger']:
            return None
        f['ledger'] = faked(f['ledger'])
    else:
        return None
    return f


def faked(ledger):
    """a chain that ends in one entry dated 2060 with P 55, hashed afresh (sim.mjs faked)"""
    return G.append(json.loads(json.dumps(ledger)), {'at': G.iso_of(Y2060), 'kind': 'tick', 'P': 55, 'clockMs': Y2060})


def papers_of(files, op, snaps):
    """the papers bundle a one-shot tamper brings with the next read (sim.mjs papersOf), or None"""
    k = op['kind']
    cl = lambda x: json.loads(json.dumps(x))  # noqa: E731
    if k == 'papersOld':
        if not snaps:
            return None
        s = snaps[int(op['pick'] * len(snaps))]
        return {'aging': cl(s['ledger']), 'self': cl(s['self'])}
    if not files['ledger'] or not files['self'].get('agingHw'):
        return None
    if k == 'papersFake':
        return {'aging': dict(cl(files['ledger']), hw=dict(files['ledger']['hw'], P=40)),
                'self': dict(cl(files['self']), clock={'maxSeenMs': Y2060, 'trustedMs': Y2060},
                             agingHw=dict(files['self']['agingHw'], P=40))}
    if k == 'papersChain':
        return {'aging': faked(files['ledger'])}
    return None


def run_seq(seq, curves, sha):
    """the Python twin of tests/unit/aging/lib/sim.mjs runSeq (Date skew and tampering included)"""
    true_ms, offset, skew, net_on = seq['t0'], 0, 0, True
    run = {'net': None}
    files = {'ledger': None, 'self': {'born': {'at': G.iso_of(seq['born']), 'from': 'first words'},
                                      'clock': {'maxSeenMs': seq['born'], 'trustedMs': seq['t0']}}}
    page_cache = runner = last = None
    net_hi = -math.inf
    damaged, page_once, papers_once, snaps = False, None, None, []
    wrote_hi = -math.inf
    trace, violations = [], []
    for op in seq['ops']:
        k = op['op']
        if k == 'adv':
            true_ms += op['ms']
        elif k == 'phone':
            offset = op['offsetMs']
        elif k == 'net':
            net_on = op['on']
        elif k == 'restart':
            run = {'net': None}
        elif k == 'skew':
            skew = op['ms']
        elif k == 'tamper':
            if damaged:
                continue
            if op['kind'] == 'pageUp':
                page_once, damaged = 40, True
                continue
            if op['kind'] in ('papersOld', 'papersFake', 'papersChain'):
                pp = papers_of(files, op, snaps)
                if pp:
                    papers_once, damaged = pp, True
                continue
            f = tamper(files, op, snaps)
            if f:
                files, damaged = f, True
                if op['kind'] == 'clockPage':
                    page_once = 40
        elif k == 'read':
            if net_on:
                run['net'] = {'dateMs': ((true_ms + skew) // 1000) * 1000, 'at': true_ms}
            net = {'dateMs': run['net']['dateMs'], 'sinceMs': true_ms - run['net']['at']} if run['net'] else None
            # a Date the code turns down (its time taken too long ago) is no Date: it neither repairs nor bounds
            dated = net is not None and G.net_ms_of(net) is not None
            if dated:
                net_hi = max(net_hi, net['dateMs'] + net['sinceMs'])
            if page_once is not None:
                page = {'P': page_once}
            else:
                page = {'P': page_cache} if op.get('page') and page_cache is not None else None
            page_once = None
            papers, papers_once = papers_once, None
            ctx = {'wallMs': true_ms + offset, 'net': net, 'curves': curves, 'curvesSha': sha}
            if papers:
                ctx['restore'] = {'confirmOlderBorn': False}
            res = G.read_age({'ledger': files['ledger'], 'self': files['self'], 'page': page, 'papers': papers}, ctx)
            if res['wrote']:
                files = {'ledger': res['files']['ledger'], 'self': res['files']['self']}
            if res['wrote'] and dated:
                damaged = False
                snaps.append(json.loads(json.dumps(files)))
            shown = res['Pvis']
            trace.append([shown, res['P'], res['Pmax'], res['pending'], ','.join(d['kind'] for d in res['diary'])])
            cap = real_max(max(true_ms, net_hi), seq['born'])
            if shown is not None:
                if last is not None and shown < last:
                    violations.append(('server Pvis went down', last, shown))
                if shown > cap + 1e-12:
                    violations.append(('shown older than real age', shown, cap))
                last = shown
                page_cache = shown if page_cache is None else max(page_cache, shown)
            if res['wrote'] and files['ledger']:
                w = files['ledger']['hw']['P']
                if w < wrote_hi:
                    violations.append(('record written lower', wrote_hi, w))
                if w > cap + 1e-12:
                    violations.append(('record written older than real age', w, cap))
                wrote_hi = max(wrote_hi, w)
            # the closed-app runner reads the files the same way (no Date of its own, never writing), holds its highest
            rv = G.read_age({'ledger': files['ledger'], 'self': files['self']},
                            {'wallMs': true_ms + offset, 'net': None, 'curves': curves, 'curvesSha': sha})['Pvis']
            if rv is not None:
                if rv > cap + 1e-12:
                    violations.append(('runner read older than real age', rv, cap))
                runner = rv if runner is None else max(runner, rv)
    return trace, files, violations


class Parity(unittest.TestCase):
    def test_calendar_N_A0_P(self):
        for c in js()['calendar']:
            b = c['birthday']
            self.assertEqual(G.stated_age(c['now'], c['born'], b), c['N'], c)
            self.assertEqual(G.age_at_day0(c['born'], b), c['A0'], c)
            td = G.texas_date(c['now'])
            self.assertEqual(list(td), [c['td']['y'], c['td']['m'], c['td']['d']], c)
            lb = G.last_birthday(c['now'], c['born'], b)
            self.assertEqual(list(lb), [c['last']['y'], c['last']['m'], c['last']['d']], c)
            self.assertEqual(G.texas_midnight_ms(*td), c['mid'], c)
            self.assertEqual(G.physical_age(c['now'], c['born'], G.age_at_day0(c['born'], b)), c['P'], c)
            self.assertEqual(norm(G.birthday_bracket(c['now'], c['born'], b, c['told'])), c['bracket'], c)

    def test_canonical_text_and_hash(self):
        for c in js()['canon']:
            self.assertEqual(G.canon(c['v']), c['canon'], c)
            self.assertEqual(G.sha256_hex(G.canon(c['v'])), c['hash'])

    def test_curves_and_use_factor(self):
        for c in js()['curves']:
            for row in CURVES['rows']:
                # the driver used u = 1 or 1.6 per row at random: either must match
                a1 = G.amount(CURVES, row['id'], c['P'], c['A0'], 1)
                a16 = G.amount(CURVES, row['id'], c['P'], c['A0'], 1.6)
                self.assertIn(c['amounts'][row['id']], (a1, a16), (row['id'], c['P']))
            for line, v in c['uf'].items():
                self.assertEqual(G.use_factor(CURVES, line, c['use']), v, line)
            self.assertEqual(G.line_next(CURVES, 'staticLines_nasolabial_L', None, c['P'], c['A0'], c['use']) >= 0, True)

    def test_times_as_text(self):
        cases = js()['toMs']
        self.assertGreater(len(cases), 400)
        for c in cases:
            self.assertEqual(G.to_ms(c['v']), c['ms'], c['v'])

    def test_use_add(self):
        for steps in js()['useAdd']:
            for st in steps:
                u, rep = G.use_add(st['use'], st['add'], st['now'])
                self.assertEqual(norm({'use': u, 'repairs': rep}), st['res'], st)

    def test_clock_step(self):
        for steps in js()['clock']:
            for s in steps:
                clock, ev, capped = G.clock_step(s['cur'], s['wall'], s['net'])
                self.assertEqual(norm({'clock': clock, 'ev': ev, 'capped': capped}), s['res'], s)

    def test_birthday_set(self):
        for c in js()['birthday']:
            status, bday, _err = G.birthday_set(c['cur'], c['req'], c['now'], c['born'])
            self.assertEqual(status, c['res']['status'], c)
            if status == 200:
                self.assertEqual(norm(bday), c['res']['birthday'], c)

    def test_fold_and_verify(self):
        f = js()['fold']
        self.assertEqual(norm(G.fold(f['unfolded'])), f['folded'])
        self.assertEqual(norm(G.verify_ledger(f['folded'])), f['verify'])
        self.assertTrue(f['verify']['ok'])
        self.assertEqual(norm(G.fold(f['events'])), f['eventsFolded'])
        self.assertTrue(G.verify_ledger(G.fold(f['events']))['ok'])
        self.assertLessEqual(len(G.fold(f['unfolded'])['chain']), G.CHAIN_CAP)

    def test_merge_with_tampering(self):
        cases = js()['merge']
        self.assertGreater(len(cases), 50)
        for c in cases:
            f = c['files']
            copies = [x for x in [G.copy_from_ledger(f['ledger']), G.copy_from_self(f['self']), G.copy_from_page(c['page'])] if x]
            ctx = dict(c['ctx'], curves=CURVES, curvesSha='c0ffee')
            got = norm({k: v for k, v in G.merge_copies(copies, ctx).items()})
            self.assertEqual(sorted(got), sorted(c['res']), 'result keys')
            for k in c['res']:
                self.assertEqual(got[k], c['res'][k], (k, f.get('ledger') and f['ledger']['genesis']['bornAt']))

    def test_read_age_on_garbage_same_result(self):
        """the second review's finding: one or two fields replaced by garbage (version true, lines as an array, use {},
        and so on); with and without a Date, the same Pvis, files, diary and waits in both copies"""
        cases = js()['garbage']
        self.assertGreater(len(cases), 500)
        for c in cases:
            res = G.read_age(json.loads(json.dumps(c['files'])), {'wallMs': c['wall'], 'net': c['net'], 'curves': CURVES,
                                                                 'curvesSha': 'c0ffee'})
            got = norm(res)
            for k in sorted(set(got) | set(c['res'])):
                self.assertEqual(got.get(k), c['res'].get(k), (k, json.dumps(c['files'])[:400]))

    def test_line_next_with_days(self):
        cases = js()['lineNext']
        self.assertGreater(len(cases), 200)
        for c in cases:
            got = G.line_next(CURVES, c['id'], c['prev'], c['P'], 22, c['use'], c['days'])
            self.assertEqual(got, c['res'], c)

    def test_time_travel_sequences_same_trace(self):
        sims = js()['sims']
        self.assertEqual(len(sims), NSEQ)
        for s in sims:
            trace, files, violations = run_seq(s['seq'], CURVES, 'c0ffee')
            self.assertEqual(norm(trace), s['trace'])
            self.assertEqual(norm(files), s['files'])
            self.assertEqual(violations, [])
            self.assertEqual(s['violations'], 0)


class Writes(unittest.TestCase):
    T0 = G.to_ms('2026-12-19T20:15:00.000Z')

    def test_use_add_like_the_js(self):
        u0 = {'AU12_L': 5, 'runH': 30, 'since': '2026-12-09T20:15:00.000Z', 'at': G.iso_of(self.T0)}
        u, rep = G.use_add(u0, {'AU12_L': 0.8, 'AU14_L': 0.3, 'runH': 1}, self.T0 + G.HOUR_MS)
        self.assertEqual(rep, [])
        self.assertEqual((u['AU12_L'], u['AU14_L'], u['runH']), (5.8, 0.3, 31))
        u, rep = G.use_add(u0, {'AU12_L': 1.5, 'AU6_L': -1, 'AU4_X': 1, 'runH': 10000}, self.T0 + G.HOUR_MS)
        self.assertEqual(u['AU12_L'], 5)
        self.assertEqual([(r['what'], r['why']) for r in rep], [('use.AU12_L', 'grew faster than real time'),
                         ('use.AU6_L', 'not a non-negative number'), ('use.AU4_X', 'unknown key'),
                         ('use.runH', 'grew faster than real time')])

    def test_set_birthday_like_the_js(self):
        born = G.to_ms('2026-12-09T20:15:00.000Z')
        now = G.texas_midnight_ms(2027, 4, 2) + 10 * G.HOUR_MS
        L0 = G.ledger_new(G.iso_of(born), G.iso_of(born), 'x')
        self.assertEqual(G.set_birthday(L0, {'month': 2, 'day': 30}, now)[0], 400)
        st, L1, _ = G.set_birthday(L0, {'month': 3, 'day': 3}, now)
        self.assertEqual(st, 200)
        self.assertEqual(L1['genesis'], L0['genesis'])
        self.assertEqual(L1['chain'][-1]['kind'], 'birthday')
        self.assertEqual(G.stated_age(now, born, L1['birthday']), 23)
        self.assertIs(G.set_birthday(L1, {'month': 3, 'day': 3}, now + 1000)[1], L1)
        self.assertEqual(G.set_birthday(L1, {'month': 5, 'day': 1}, now + G.HOUR_MS)[0], 409)
        st, L2, _ = G.set_birthday(L1, {'month': 1, 'day': 20}, now + 2 * G.HOUR_MS)
        self.assertEqual((st, L2['birthday']['corrected']), (200, 1))
        self.assertEqual(G.set_birthday(L2, {'month': 1, 'day': 21}, now + 3 * G.HOUR_MS)[0], 409)
        self.assertEqual(G.set_birthday(L1, {'month': 1, 'day': 20}, now + G.DAY_MS + 1)[0], 409)
        self.assertTrue(G.verify_ledger(L2)['ok'])


class ServerRules(unittest.TestCase):
    BORN = G.to_ms('2026-12-09T20:15:00.000Z')

    def start(self):
        s = {'born': {'at': G.iso_of(self.BORN), 'from': 'first words'}, 'clock': {'maxSeenMs': self.BORN, 'trustedMs': self.BORN}}
        r = G.read_age({'ledger': None, 'self': s}, {'wallMs': self.BORN, 'net': {'dateMs': self.BORN, 'sinceMs': 0},
                                                       'curves': CURVES, 'curvesSha': CURVES_SHA})
        return r['files']

    def test_T9_her_era_writes_nothing(self):
        s = {'identity': {'sha256': 'hers'}, 'born': None, 'clock': {'maxSeenMs': self.BORN, 'trustedMs': self.BORN}}
        r = G.read_age({'ledger': None, 'self': s}, {'wallMs': self.BORN, 'net': {'dateMs': self.BORN, 'sinceMs': 0},
                                                       'curves': CURVES, 'curvesSha': CURVES_SHA, 'herEra': True})
        self.assertFalse(r['wrote'])
        self.assertIsNone(r['files']['ledger'])
        self.assertIs(r['files']['self'], s)
        self.assertFalse(G.genesis_due(s, True, None))
        # and before his first words (no day 0 yet): nothing either
        r = G.read_age({'ledger': None, 'self': {'born': None}}, {'wallMs': self.BORN, 'net': None, 'curves': CURVES})
        self.assertFalse(r['wrote'])
        self.assertFalse(G.genesis_due({'born': None}, False, None))
        self.assertTrue(G.genesis_due({'born': {'at': G.iso_of(self.BORN)}}, False, None))
        self.assertFalse(G.genesis_due({'born': {'at': G.iso_of(self.BORN)}}, False, {'version': 1}))

    def test_T8_forget_keeps_everything_aging(self):
        f = self.start()
        led = f['ledger']
        led = G.append(led, {'at': G.iso_of(self.BORN + 5), 'kind': 'birthday', 'P': 22.0, 'clockMs': self.BORN + 5})
        led['use'] = dict(led['use'], AU12_L=1.5, runH=2.0)
        led['lines'] = {'staticLines_forehead': 0.0}   # (a line above its curve would be dropped: at 22 every line is 0)
        led['milestones'] = [{'P': 22.001, 'artMd5': ['x'], 'at': G.iso_of(self.BORN)}]   # (one past real age is dropped)
        s = dict(f['self'], notes=['n'], prefs={'a': 1}, firstWords={'at': 'x'})
        kept = G.forget_keep(s)
        for k in ('born', 'clock', 'agingHw'):
            self.assertEqual(kept[k], s[k])
        self.assertNotIn('notes', kept)
        # the ledger is a file of its own that forget never touches: the next read keeps every part of it
        t = self.BORN + 3 * G.DAY_MS
        r = G.read_age({'ledger': led, 'self': kept}, {'wallMs': t, 'net': {'dateMs': t, 'sinceMs': 0}, 'curves': CURVES,
                                                       'curvesSha': CURVES_SHA})
        L2 = r['files']['ledger']
        self.assertEqual(L2['genesis'], led['genesis'])
        self.assertEqual(L2['use']['AU12_L'], 1.5)
        self.assertEqual(L2['lines'], led['lines'])
        self.assertEqual(L2['milestones'], led['milestones'])
        self.assertGreaterEqual(r['Pvis'], led['hw']['P'])
        self.assertEqual(r['diary'], [])

    def test_T7_tamper_cases(self):
        f = self.start()
        t = self.BORN + 40 * G.DAY_MS
        net = {'dateMs': t, 'sinceMs': 0}
        ctx = {'wallMs': t, 'net': net, 'curves': CURVES, 'curvesSha': CURVES_SHA}
        honest = G.read_age(f, ctx)
        p_true = honest['Pvis']
        self.assertEqual(honest['diary'], [])
        # self.json born moved later
        s = dict(honest['files']['self'], born={'at': G.iso_of(self.BORN + 10 * G.DAY_MS), 'from': 'first words'})
        r = G.read_age({'ledger': honest['files']['ledger'], 'self': s}, ctx)
        self.assertEqual(r['files']['self']['born']['at'], G.iso_of(self.BORN))
        self.assertIn('aging_repair', [d['kind'] for d in r['diary']])
        self.assertGreaterEqual(r['Pvis'], p_true)
        # aging.json deleted
        r = G.read_age({'ledger': None, 'self': honest['files']['self']}, ctx)
        self.assertTrue(any(d['what'] == 'ledger' and d['why'] == 'missing' for d in r['diary']))
        self.assertEqual(r['files']['ledger']['genesis']['bornAt'], G.iso_of(self.BORN))
        self.assertGreaterEqual(r['Pvis'], p_true)
        # a chain entry edited
        led = json.loads(json.dumps(honest['files']['ledger']))
        led['chain'][0]['clockMs'] += 1
        r = G.read_age({'ledger': led, 'self': honest['files']['self']}, ctx)
        self.assertTrue(any(d['what'] == 'chain' for d in r['diary']))
        self.assertTrue(G.verify_ledger(r['files']['ledger'])['ok'])
        self.assertGreaterEqual(r['Pvis'], p_true)
        # hw lowered in every file: P comes back from day 0 and network time
        led = json.loads(json.dumps(honest['files']['ledger']))
        led['hw']['P'] = 22.0
        led['chain'] = []
        led2 = G.ledger_new(led['genesis']['at'], led['genesis']['bornAt'], CURVES_SHA)
        s = dict(honest['files']['self'], agingHw={'P': 22.0, 'A0': 22})
        r = G.read_age({'ledger': led2, 'self': s}, ctx)
        self.assertGreaterEqual(r['Pvis'], p_true)

    def test_T19_upward_tamper_python(self):
        f = self.start()
        t = self.BORN + 90 * G.DAY_MS
        ctx = {'wallMs': t, 'net': {'dateMs': t, 'sinceMs': 0}, 'curves': CURVES, 'curvesSha': CURVES_SHA}
        led = json.loads(json.dumps(f['ledger']))
        led['hw']['P'] = 60
        s = dict(f['self'], clock={'maxSeenMs': G.to_ms('2060-01-01T00:00:00.000Z'), 'trustedMs': 0}, agingHw={'P': 40, 'A0': 25})
        papers = {'aging': None, 'self': {'born': {'at': '1990-01-01T00:00:00.000Z'}, 'agingHw': {'P': 60, 'A0': 22},
                                           'clock': {'maxSeenMs': G.to_ms('2060-01-01T00:00:00.000Z')}}}
        r = G.read_age({'ledger': led, 'self': s, 'page': {'P': 40}, 'papers': papers}, ctx)
        pm = real_max(t, self.BORN)
        self.assertLessEqual(r['Pvis'], pm)
        whats = {(d['from'], d['what']) for d in r['diary'] if d['kind'] == 'aging_repair'}
        for w in [('ledger', 'hw.P'), ('self', 'hw.P'), ('self', 'A0'), ('self', 'clock.maxSeenMs'), ('papersSelf', 'bornAt'),
                  ('papersSelf', 'hw.P'), ('papersSelf', 'clock.maxSeenMs'), ('page', 'hw.P')]:
            self.assertIn(w, whats)
        self.assertLess(r['files']['self']['clock']['maxSeenMs'], t + 2 * G.DAY_MS)


class VerifierCases(unittest.TestCase):
    """the cases the AG0 review found, on the server's copy: offline tampering, a broken genesis A0, a Date that steps
    back, and readings that can't be real"""
    BORN = G.to_ms('2026-12-09T20:15:00.000Z')

    def ctx(self, t, net=True, **more):
        n = {'dateMs': (t // 1000) * 1000, 'sinceMs': t % 1000} if net is True else net
        return dict({'wallMs': t, 'net': n, 'curves': CURVES, 'curvesSha': CURVES_SHA}, **more)

    def lived(self, days):
        f = {'ledger': None, 'self': {'born': {'at': G.iso_of(self.BORN), 'from': 'first words'},
                                      'clock': {'maxSeenMs': self.BORN, 'trustedMs': self.BORN}}}
        for d in range(0, days + 1, 3):
            r = G.read_age(f, self.ctx(self.BORN + d * G.DAY_MS + 1234))
            self.assertEqual(r['diary'], [])
            f = r['files']
        return f

    def real(self, t):
        return 22 + (t - self.BORN) / G.YEAR_MS

    def reps(self, r):
        return [(d['from'], d['what']) for d in r['diary'] if d['kind'] == 'aging_repair']

    def copy(self, x):
        return json.loads(json.dumps(x))

    def test_case1_hw_raised_offline(self):
        f = self.lived(60)
        t = self.BORN + 61 * G.DAY_MS
        honest = G.read_age(f, self.ctx(t))
        g = self.copy(honest['files'])
        g['ledger']['hw']['P'] = 60
        r = G.read_age(g, self.ctx(t + 5000, net=None))
        self.assertIsNone(r['Pvis'])
        self.assertEqual(r['floor'], honest['Pvis'])
        self.assertFalse(r['wrote'])
        self.assertIn(('ledger', 'hw.P'), [(w['from'], w['what']) for w in r['waiting']])
        r2 = G.read_age(g, self.ctx(t + 9000))
        self.assertIn(('ledger', 'hw.P'), self.reps(r2))
        self.assertAlmostEqual(r2['Pvis'], self.real(t + 9000), delta=1e-9)
        self.assertTrue(G.verify_ledger(r2['files']['ledger'])['ok'])

    def test_case2_ledger_lost_self_raised_offline(self):
        f = self.lived(60)
        t = self.BORN + 61 * G.DAY_MS
        honest = G.read_age(f, self.ctx(t))
        g = dict(self.copy(honest['files']), ledger=None)
        g['self']['agingHw']['P'] = 40
        r = G.read_age(g, self.ctx(t + 5000, net=None))
        self.assertIsNone(r['Pvis'])
        self.assertFalse(r['wrote'])
        self.assertIn(('self', 'hw.P'), [(w['from'], w['what']) for w in r['waiting']])
        r = G.read_age(dict(g, page={'P': honest['Pvis']}), self.ctx(t + 5000, net=None))
        self.assertIsNone(r['Pvis'])
        r = G.read_age(g, self.ctx(t + 9000))
        self.assertIn(('self', 'hw.P'), self.reps(r))
        self.assertAlmostEqual(r['Pvis'], self.real(t + 9000), delta=1e-9)

    def test_case3_old_backups_offline(self):
        f = self.lived(30)
        old = G.read_age(f, self.ctx(self.BORN + 31 * G.DAY_MS))['files']
        cur = old
        for d in range(32, 62):
            cur = G.read_age(cur, self.ctx(self.BORN + d * G.DAY_MS + 77))['files']
        for files in ({'ledger': self.copy(old['ledger']), 'self': self.copy(cur['self'])},
                      {'ledger': self.copy(cur['ledger']), 'self': self.copy(old['self'])}):
            r = G.read_age(files, self.ctx(self.BORN + 62 * G.DAY_MS, net=None))
            self.assertIsNone(r['Pvis'])
            self.assertFalse(r['wrote'])
            self.assertEqual(self.reps(r), [])
            t = self.BORN + 62 * G.DAY_MS
            r = G.read_age(files, self.ctx(t))
            self.assertAlmostEqual(r['Pvis'], self.real(t), delta=1e-9)
            self.assertEqual(self.reps(r), [])

    def test_case4_broken_genesis_a0(self):
        f = self.lived(60)
        t = self.BORN + 63 * G.DAY_MS
        honest = G.read_age(f, self.ctx(t))['files']
        g = self.copy(honest)
        g['ledger']['genesis']['A0'] = 22.9
        for net in (True, None):
            r = G.read_age(self.copy(g), self.ctx(t + 1000, net=net))
            self.assertIn(('ledger', 'A0'), self.reps(r))
            if net:
                self.assertLessEqual(r['Pvis'], self.real(t + 1000) + G.PMAX_SLACK_MS / G.YEAR_MS)
                self.assertGreaterEqual(r['Pvis'], honest['ledger']['hw']['P'])
            else:
                self.assertIsNone(r['Pvis'])
                self.assertFalse(r['wrote'])
                self.assertEqual(r['floor'], 22)
        r = G.read_age(self.copy(g), self.ctx(t + 1000))
        self.assertEqual(r['files']['ledger']['genesis']['A0'], 22)
        h = dict(self.copy(honest), ledger=None)
        h['self']['agingHw']['A0'] = 22.7
        r = G.read_age(h, self.ctx(t + 1000))
        self.assertEqual(r['files']['ledger']['genesis']['A0'], 22)
        self.assertIn(('self', 'A0'), self.reps(r))

    def test_round2_offline_two_fields_papers_and_faked_chain(self):
        """the second review's must-fix 1 on the server's copy: with no Date nothing the phone's own files can't vouch
        for is shown or written; the Date then drops it and logs it"""
        f = self.lived(30)
        t = self.BORN + 31 * G.DAY_MS
        honest = G.read_age(f, self.ctx(t))
        y2060 = G.to_ms('2060-01-01T00:00:00.000Z')

        def faked(led):
            return G.append(self.copy(led), {'at': G.iso_of(y2060), 'kind': 'tick', 'P': 55, 'clockMs': y2060})

        def e_clock_page(g):
            g['self']['clock']['maxSeenMs'] = y2060
            g['page'] = {'P': 40}

        def e_two_fields(g):
            g['self']['clock']['maxSeenMs'] = y2060
            g['self']['agingHw']['P'] = 40

        def e_papers(g):
            g['papers'] = {'aging': dict(self.copy(g['ledger']), hw=dict(g['ledger']['hw'], P=40)),
                           'self': dict(self.copy(g['self']), clock={'maxSeenMs': y2060, 'trustedMs': y2060},
                                        agingHw=dict(g['self']['agingHw'], P=40))}

        def e_papers_chain(g):
            g['papers'] = {'aging': faked(g['ledger'])}

        def e_own_chain(g):
            g['ledger'] = faked(g['ledger'])
        cases = [(e_clock_page, {}, [('page', 'hw.P')]), (e_two_fields, {}, [('self', 'hw.P'), ('self', 'clock.maxSeenMs')]),
                 (e_papers, {'restore': {'confirmOlderBorn': False}}, [('papers', 'hw.P'), ('papersSelf', 'hw.P')]),
                 (e_papers_chain, {'restore': {'confirmOlderBorn': False}}, [('papers', 'chain')]),
                 (e_own_chain, {}, [('ledger', 'chain')])]
        for edit, more, logs in cases:
            g = self.copy(honest['files'])
            edit(g)
            off = G.read_age(self.copy(g), self.ctx(t + 5000, net=None, **more))
            self.assertIsNone(off['Pvis'], edit.__name__)
            self.assertFalse(off['wrote'], edit.__name__)
            self.assertEqual(self.reps(off), [], edit.__name__)
            self.assertEqual(off['floor'], honest['Pvis'], edit.__name__)
            r = G.read_age(self.copy(g), self.ctx(t + 5000, **more))
            self.assertAlmostEqual(r['Pvis'], self.real(t + 5000), delta=1e-9)
            for w in logs:
                self.assertIn(w, self.reps(r), edit.__name__)
            self.assertTrue(all(e['P'] <= real_max(t + 5000, self.BORN) for e in r['files']['ledger']['chain']))
            self.assertTrue(G.verify_ledger(r['files']['ledger'])['ok'])

    def test_round2_born_missing_repaired_from_genesis(self):
        """the second review's must-fix 2: a half-written self.json day 0, with aging.json's genesis verified"""
        f = self.lived(30)
        t = self.BORN + 31 * G.DAY_MS
        honest = G.read_age(f, self.ctx(t))
        for val in ('x', '', None, -5, [1], 'DEL'):
            for born in ('at', 'whole'):
                for net in (True, None):
                    g = self.copy(honest['files'])
                    if born == 'at':
                        if val == 'DEL':
                            del g['self']['born']['at']
                        else:
                            g['self']['born']['at'] = val
                    elif val == 'DEL':
                        del g['self']['born']
                    else:
                        g['self']['born'] = val
                    r = G.read_age(g, self.ctx(t + 5000, net=net))
                    self.assertTrue(r['wrote'], (val, born, net, r.get('why')))
                    self.assertEqual(r['files']['self']['born']['at'], G.iso_of(self.BORN))
                    self.assertIn(('self', 'born.at'), self.reps(r))
                    self.assertGreaterEqual(r['Pvis'], honest['Pvis'])
        r = G.read_age({'ledger': self.copy(honest['files']['ledger']), 'self': None}, self.ctx(t + 5000))
        self.assertEqual(r['files']['self']['born'], {'at': G.iso_of(self.BORN), 'from': 'aging record'})
        g = self.copy(honest['files'])
        g['self']['born']['at'] = 'x'
        g['ledger']['genesis']['at'] = G.iso_of(self.BORN + 1)
        self.assertEqual(G.read_age(g, self.ctx(t + 5000))['why'], 'no day 0 yet')

    def test_case5_date_steps_back(self):
        f = self.lived(30)
        t = self.BORN + 31 * G.DAY_MS
        honest = G.read_age(f, self.ctx(t))
        n = len(honest['files']['ledger']['chain'])
        for back in (3 * 60000, 10 * 60000, 2 * G.HOUR_MS, 20 * G.HOUR_MS):
            behind = {'dateMs': ((t + 5000 - back) // 1000) * 1000, 'sinceMs': 0}
            r = G.read_age(self.copy(honest['files']), self.ctx(t + 5000, net=behind))
            self.assertEqual(r['Pvis'], honest['Pvis'])
            self.assertEqual(self.reps(r), [])
            self.assertGreaterEqual(len(r['files']['ledger']['chain']), n)

    def test_bad_clock_inputs(self):
        f = self.lived(10)
        t = self.BORN + 11 * G.DAY_MS
        stored = f['self']['clock']['maxSeenMs']
        for wall in (float('nan'), None, '2026-12-20T00:00:00Z', float('inf'), -5, 1e300):
            on = G.read_age(self.copy(f), dict(self.ctx(t), wallMs=wall))
            self.assertGreaterEqual(on['files']['self']['clock']['maxSeenMs'], t)
            self.assertAlmostEqual(on['Pvis'], self.real(t), delta=1e-9)
            off = G.read_age(self.copy(f), dict(self.ctx(t, net=None), wallMs=wall))
            self.assertEqual(off['files']['self']['clock']['maxSeenMs'], stored)
        for n in ({'dateMs': 1e16, 'sinceMs': 0}, {'dateMs': t, 'sinceMs': 1e15}, {'dateMs': t, 'sinceMs': float('nan')},
                  {'dateMs': G.to_ms('2020-01-01T00:00:00.000Z')}, {'dateMs': t, 'sinceMs': float('inf')}):
            r = G.read_age(self.copy(f), self.ctx(t, net=n))
            self.assertTrue(r['pending'])
            self.assertLess(r['Pvis'], 22.1)
        for bad in ('2026-02-30T00:00:00Z', '2026-12-01T24:00:00Z', '0000-01-01T00:00:00Z', '2026-12-01T00:00:00+24:00'):
            self.assertIsNone(G.to_ms(bad))
        self.assertEqual(G.canon_num(22.0009765625), '22.0009765625')
        self.assertEqual(G.canon_num(1e21), '1e+21')
        self.assertEqual(G.amount(CURVES, 'earLength', 30, float('nan')), 0)

    def test_genesis_waits_for_a_date_and_feb29_flag(self):
        y2060 = G.to_ms('2060-01-01T00:00:00.000Z')
        s = {'born': {'at': G.iso_of(self.BORN), 'from': 'first words'}, 'clock': {'maxSeenMs': y2060, 'trustedMs': y2060}}
        r = G.read_age({'ledger': None, 'self': s}, self.ctx(y2060, net=None))
        self.assertFalse(r['wrote'])
        t = self.BORN + 2 * G.DAY_MS
        r = G.read_age({'ledger': None, 'self': s}, self.ctx(t))
        self.assertEqual(r['files']['ledger']['genesis']['at'], G.iso_of(t))
        st, b, _ = G.birthday_set(None, {'month': 3, 'day': 3, 'feb29': 'mar1'}, t, self.BORN)
        self.assertEqual(b['feb29'], 'feb28')
        st, b2, _ = G.birthday_set(b, {'month': 3, 'day': 3, 'feb29': 'mar1'}, t + 1000, self.BORN)
        self.assertIs(b2, b)

    def test_use_add_never_dates_back(self):
        t0 = self.BORN + 10 * G.DAY_MS
        u = {'AU12_L': 5, 'runH': 30, 'at': G.iso_of(t0)}
        added = 0
        for i in range(10):
            u, rep = G.use_add(u, {'AU12_L': 0.15}, t0 if i % 2 else t0 + 10 * 60000)
            added += 0.15 if not rep else 0
            self.assertEqual(u['at'], G.iso_of(t0 + 10 * 60000))
        self.assertLessEqual(added, 10 / 60 + 1e-9)


    def test_crosscheck_broken_chain_keeps_genesis_day0_and_a0(self):
        # one broken chain entry never lets self.json move day 0 earlier or raise A0 (the genesis still verifies)
        f = self.lived(60)
        t = self.BORN + 61 * G.DAY_MS
        honest = G.read_age(f, self.ctx(t))['files']
        bd = {'month': 12, 'day': 11}
        for born_early in (False, True):
            for with_date in (True, False):
                g = self.copy(honest)
                g['ledger']['chain'][1]['clockMs'] += 1
                g['self']['agingHw']['A0'] = G.age_at_day0(self.BORN, bd)
                g['self']['agingHw']['birthday'] = bd
                if born_early:
                    g['self']['born']['at'] = G.iso_of(G.AGING_EPOCH_MS)
                r = G.read_age(g, self.ctx(t + 5000, net=True if with_date else None))
                lim = self.real(t + 5000) + G.PMAX_SLACK_MS / G.YEAR_MS
                if r['Pvis'] is not None:
                    self.assertLessEqual(r['Pvis'], lim)
                if r['floor'] is not None:
                    self.assertLessEqual(r['floor'], lim)
                if r['wrote']:
                    self.assertEqual(r['files']['ledger']['genesis']['bornAt'], G.iso_of(self.BORN))
                    self.assertEqual(r['files']['ledger']['genesis']['A0'], 22)
                    self.assertEqual(r['files']['self']['agingHw']['A0'], 22)
                self.assertIn(('self', 'A0'), self.reps(r))
                if born_early:
                    self.assertIn(('self', 'bornAt'), self.reps(r))

if __name__ == '__main__':
    unittest.main(verbosity=1)
