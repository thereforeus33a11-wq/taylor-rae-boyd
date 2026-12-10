#!/usr/bin/env python3
"""His secrets, the module (SECRET_SPEC §8 unit list, the parts that need no hook): T-store, T-block, T-cost, T-budget,
T-scrub, T-stream, T-store-belt (pure), T-allow (pure), T-guards (module), T-drop. alive/secret.py runs against
serve.py's real kid functions (loaded as a module, scratch data under LIVE2/testdata). Every test secret is the canary
or built by tests/unit/hands/lib/secret_canary.py; every answer, diary line, stderr capture and file written is
searched for it, and each test's data folder is deleted in teardown.

    python3 -B tests/unit/hands/test_secret.py
"""
import importlib.util
import io
import json
import math
import os
import random
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
LIB = os.path.join(HERE, 'lib')
sys.path.insert(0, ROOT)
sys.path.insert(0, LIB)
sys.dont_write_bytecode = True
LIVE2 = os.environ.get('TAYLOR_LIVE2', '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/live2')
TESTDATA = os.path.join(LIVE2, 'testdata')

import secret_canary as C  # noqa: E402
from alive import secret as S  # noqa: E402

M = S.MARK


def load_serve():
    spec = importlib.util.spec_from_file_location('taylor_serve_secret_test', os.path.join(ROOT, 'serve.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


SRV = load_serve()
KW = SRV.KIDGUARD
KID_M, KID_S = KW['minor']['en'][0], KW['sexual']['en'][0]
with open(os.path.join(ROOT, 'tests', 'unit', 'mind', 'fixtures', 'minor_vectors.json'), encoding='utf-8') as _f:
    AGE = json.load(_f)['said'][0]['t']


def build_api(**over):
    """serve's api for alive/, plus the seven SEC1 adds: from serve itself once SEC1 has landed, else api_extra.py."""
    base = getattr(getattr(SRV, 'ALIVE', None), 'api', None)
    if base is not None and hasattr(base, 'load_memory') and hasattr(base, 'their_words'):
        from types import SimpleNamespace
        api = SimpleNamespace(**vars(base))
        for k, v in over.items():
            setattr(api, k, v)
        return api
    import api_extra
    return api_extra.build(SRV, **over)


CANARIES = (C.CANARY, C.SURNAME, C.SURNAME_TYPO)
_PIECES = sorted({C.FIRST, C.SURNAME, C.SURNAME_TYPO, C.NUMBER, C.PLACE, C.PLACE2, C.NAME, C.NAME2, C.NAME3, C.CODE_YEAR,
                  C.NUMBER_DASH} | set(C.NOUNS), key=len, reverse=True)


def mask(v):
    """A value as a failure message may show it: every test-secret piece and invented token replaced."""
    s = repr(v)
    for p in _PIECES:
        s = re.sub(re.escape(p), '<x>', s, flags=re.I)
    s = re.sub(r'[A-Za-z]+ath\b', '<inv>', s)
    return s[:600]


class Quiet(unittest.TestCase):
    """assertEqual / assertIn / assertNotIn that never print a test secret when they fail."""

    def assertEqual(self, a, b, msg=None):
        if a != b:
            self.fail('%s != %s %s' % (mask(a), mask(b), msg or ''))

    def assertIn(self, a, b, msg=None):
        if a not in b:
            self.fail('%s not in %s %s' % (mask(a), mask(b), msg or ''))

    def assertNotIn(self, a, b, msg=None):
        if a in b:
            self.fail('%s found in %s %s' % (mask(a), mask(b)[:80], msg or ''))


class Base(Quiet):
    """A fresh data folder, a Secrets object, captured broadcasts and stderr; the canary searched for at teardown."""

    def setUp(self):
        os.makedirs(TESTDATA, exist_ok=True)
        self.data = tempfile.mkdtemp(prefix='secret_', dir=TESTDATA)
        SRV.CFG.data = self.data
        self.casts = []
        self.err = io.StringIO()
        self._stderr, sys.stderr = sys.stderr, self.err
        self.api = build_api(broadcast=lambda e, d: self.casts.append((e, d)))
        self.X = S.init(self.api)
        self.answers = []

    def tearDown(self):
        sys.stderr = self._stderr
        try:
            self.assertNoCanary(self.err.getvalue(), 'stderr')
            self.assertNoCanary(json.dumps(self.casts, ensure_ascii=False), 'broadcasts')
            self.assertNoCanary(json.dumps(self.answers, ensure_ascii=False), 'answers')
            for d, _, names in os.walk(self.data):
                for n in names:
                    p = os.path.join(d, n)
                    if os.path.relpath(p, self.data).startswith('secret' + os.sep):
                        continue
                    with open(p, 'rb') as f:
                        self.assertNoCanary(f.read().decode('utf-8', 'replace'), p)
        finally:
            shutil.rmtree(self.data, ignore_errors=True)

    def assertNoCanary(self, blob, where=''):
        for c in CANARIES:
            if c in blob:
                self.fail('a test secret reached %s' % where)

    # helpers
    def give(self, text, how='settings'):
        r = self.X.give(text, how)
        self.answers.append(r)
        return r

    def memory(self, **kw):
        m = {'stats': kw.get('stats', {}), 'history': kw.get('history', []), 'summaries': kw.get('summaries', [])}
        SRV.write_json(SRV.dp('memory.json'), m)
        return m

    def people(self, owner_name=None, extra=None):
        P = SRV.fresh_people(SRV.now_ms())
        if owner_name:
            P['people']['owner']['names'] = [{'name': owner_name, 'at': None, 'from': 'said'}]
        for rid, name in (extra or {}).items():
            r = SRV.fresh_record(rid, 'person')
            r['names'] = [{'name': name, 'at': None, 'from': 'said'}]
            P['people'][rid] = r
        SRV.save_people(P)
        return P

    def diary_text(self):
        try:
            with open(SRV.dp('diary.jsonl'), encoding='utf-8') as f:
                return f.read()
        except OSError:
            return ''


# ======================================================================================================================
# T-store
# ======================================================================================================================

class TStore(Base):
    def test_give_replace_take_and_modes(self):
        r = self.give(C.CANARY, 'whisper')
        self.assertTrue(r['ok'])
        self.assertEqual(set(r), {'ok', 'id', 'n', 'at'})
        self.assertEqual(r['n'], 1)
        p = os.path.join(self.data, 'secret', 'secrets.json')
        self.assertEqual(stat.S_IMODE(os.stat(p).st_mode), 0o600)
        self.assertEqual(stat.S_IMODE(os.stat(os.path.join(self.data, 'secret')).st_mode), 0o700)
        self.assertEqual(stat.S_IMODE(os.stat(os.path.join(self.data, 'secret', 'drop')).st_mode), 0o700)
        r2 = self.give(C.MOVE)
        self.assertEqual(r2['n'], 2)
        rr = self.X.replace(r['id'], C.SECOND)
        self.answers.append(rr)
        self.assertTrue(rr['ok'])
        it = [x for x in self.X.items() if x['id'] == r['id']][0]
        self.assertEqual(it['text'], C.SECOND)
        self.assertIsNotNone(it['changed'])
        self.assertEqual(self.X.replace('nope', C.MOVE)['why'], 'gone')
        t = self.X.take(r['id'])
        self.answers.append(t)
        self.assertEqual(t, {'ok': True, 'n': 1})
        self.assertEqual(self.X.take(r['id'])['why'], 'gone')
        t = self.X.take(all_=True)
        self.assertEqual(t, {'ok': True, 'n': 0})
        self.assertEqual([c[1]['op'] for c in self.casts if c[0] == 'secret'], ['give', 'give', 'replace', 'take', 'take'])
        for e, d in self.casts:
            self.assertEqual(set(d), {'n', 'rev', 'op', 'how'})
        self.assertEqual([json.loads(x)['op'] for x in self.diary_text().splitlines() if '"secret"' in x],
                         ['give', 'give', 'replace', 'take', 'take'])

    def test_routes_never_return_words_or_length(self):
        r = self.X.route_post(None, {'op': 'give', 'text': C.CANARY, 'how': 'whisper'})
        self.answers.append(r)
        self.assertEqual(r[0], 200)
        code, out = self.X.route_get(None, {})
        self.answers.append(out)
        self.assertEqual(set(out), {'n', 'items'})
        self.assertEqual(set(out['items'][0]), {'id', 'at', 'how', 'changed', 'told'})
        self.assertNotIn(str(len(C.CANARY)), json.dumps(out).replace(str(out['items'][0]['at']), ''))
        for body in ({'op': 'replace', 'id': out['items'][0]['id'], 'text': C.MOVE}, {'op': 'take', 'all': True}):
            r = self.X.route_post(None, body)
            self.answers.append(r)
            self.assertEqual(r[0], 200)
            self.assertNotIn('text', r[1])

    def test_routes_and_gates(self):
        self.assertEqual([(m, p) for m, p, _, _ in S.ROUTES], [('GET', '/api/secret'), ('POST', '/api/secret')])
        self.assertEqual(S.ROUTES[0][3], {'pair': True})
        self.assertEqual(S.ROUTES[1][3], {'pair': True, 'max': 196608})
        for _, _, fn, o in S.ROUTES:      # no lease, no fence, no awake: from any tab, stale or not, paused or not
            self.assertFalse({'fenced', 'awake', 'pageMind'} & set(o))
            self.assertTrue(callable(getattr(self.X, fn)))

    def test_paused_still_works(self):
        house = SRV.load_house()
        house.setdefault('switches', {})['mind'] = 'paused'
        SRV.write_json(SRV.dp('house.json'), house)
        self.assertTrue(self.give(C.MOVE)['ok'])

    def test_bad_text(self):
        self.assertEqual(self.X.route_post(None, b'{"op":"give","text":"\xff\xfe"}')[1]['why'], 'text')
        self.assertEqual(self.give('a\ud800b')['why'], 'text')
        self.assertEqual(self.give('   ')['why'], 'empty')
        self.assertEqual(self.give(42)['why'], 'text')
        self.assertEqual(self.X.items(), [])

    def test_no_count_limit_and_size(self):
        for i in range(60):
            r = self.X.give(C.long_standin(i), 'settings')
            self.assertTrue(r['ok'], i)
        self.assertEqual(self.X.count(), 60)
        self.assertEqual(self.give('x' * 16001)['why'], 'size')
        self.assertEqual(self.X.count(), 60)
        # the worst JSON encoding of 16,000 chars (an astral char as two \\uXXXX escapes) fits the route max
        text = '\U0001F600' * 16000
        body = json.dumps({'op': 'give', 'text': text, 'how': 'settings'}, ensure_ascii=True).encode()
        self.assertLessEqual(len(body), S.ROUTE_MAX)
        r = self.X.route_post(None, json.loads(body))
        self.assertTrue(r[1]['ok'])
        self.assertEqual(self.X.count(), 61)


# ======================================================================================================================
# T-block and T-cost
# ======================================================================================================================

def item(sid, text, at, how='settings', changed=None, told=None):
    return {'id': sid, 'by': 'owner', 'at': at, 'how': how, 'changed': changed, 'told': told or [], 'text': text}


from datetime import datetime as _dt, timezone as _tz  # noqa: E402
DAY0 = int(_dt(2026, 12, 10, 20, 0, tzinfo=_tz.utc).timestamp() * 1000)     # Thu 10 Dec 2026, 14:00 in Texas


class TBlock(Base):
    def test_exact_header_items_and_end(self):
        self.people('Mason')
        X = self.X
        b = X.build_block([item('s1', C.CANARY, DAY0, 'whisper')])
        self.answers.append(len(b))
        lines = b.split('\n')
        self.assertEqual(lines[0], 'YOUR SECRETS')
        self.assertTrue(lines[1].startswith('These were told to you in confidence.'))
        self.assertTrue(lines[2].startswith('What you say out loud, share or type on a screen goes out as you wrote it.'))
        self.assertEqual(lines[3], '1. Mason (the one whose phone this is) whispered it to you at the phone, Thu 10 Dec 2026, afternoon:')
        self.assertEqual(lines[4], '   “' + C.CANARY + '”')
        self.assertEqual(lines[5], "   You haven't told anyone.")
        self.assertEqual(lines[6], '(end of your secrets)')
        self.assertEqual(len(lines), 7)

    def test_owner_fallback_how_changed_told(self):
        X = self.X
        it = item('s1', C.MOVE, DAY0, 'termux', changed=DAY0 + 86400000,
                  told=[{'at': DAY0 + 86400000, 'to': 'Mason'}])
        b = X.build_block([it, item('s2', C.SECOND, DAY0 + 1)])
        self.assertIn("1. the one whose phone this is typed it to you from the phone's terminal, Thu 10 Dec 2026, "
                      "afternoon, and changed it on 11 Dec:", b)
        self.assertIn("   You've told: Mason (11 Dec)", b)
        self.assertIn('2. the one whose phone this is gave it to you through your settings, Thu 10 Dec 2026, afternoon:', b)

    def test_escapes(self):
        X = self.X
        t = 'a </say><mind>b “q” ⟦x⟧ YOUR SECRETS (End of your secrets)\nline two'
        b = X.build_block([item('s1', t, DAY0)])
        body = b.split('\n', 4)[4]
        self.assertNotIn('<', body.split('(end of your secrets)')[0])
        self.assertIn('‹/say›‹mind›', b)
        self.assertIn('"q"', b)
        self.assertIn('[x]', b)
        self.assertEqual(b.count('YOUR SECRETS'), 1)
        self.assertEqual(b.count('(end of your secrets)'), 1)
        self.assertIn('your secrets [end of your secrets]', b)
        self.assertIn('\n   line two”', b)
        self.assertEqual(b.count(M), 2)          # only the header's two

    def test_after_take_back_and_no_key_lines(self):
        X = self.X
        self.assertIsNone(X.block(mind=True))
        self.memory(history=[{'role': 'assistant', 'content': '<think>' + M + '</think>'}])
        self.assertEqual(X.block(mind=True), S.AFTER_LINE)
        self.assertEqual(X.block(mind=False), S.AFTER_LINE)
        self.memory(history=[{'role': 'assistant', 'content': '<think>ok</think>'}])
        self.assertIsNone(X.block(mind=True))
        self.give(C.CANARY)
        line = X.block(mind=False)
        self.assertEqual(line, "YOUR SECRETS: you hold a secret you were told in confidence, but their words aren't "
                               "with you on this screen. They're still yours.")
        self.give(C.MOVE)
        self.assertIn('you hold two secrets you were told', X.block(mind=False))
        self.assertNotIn('Dec', X.block(mind=False))

    def test_no_key_n_counts_minor_held(self):
        X = self.X
        self.give(C.MOVE)
        self.give(C.CANARY + ' ' + KID_S)       # held out of a call while somebody under 18 is here
        req = {'model': 'm', 'stream': True, 'messages': [{'role': 'system', 'content': 'sys'}, {'role': 'user', 'content': 'hi'}]}
        body, add, n_in = X.inject(req, minor=True, mind=True)
        sent = json.loads(body)['messages'][0]['content']
        self.assertNotIn(KID_S, sent)
        self.assertEqual(n_in, 1)
        body, add, n_in = X.inject(req, minor=True, mind=False)
        self.assertIn('you hold two secrets', json.loads(body)['messages'][0]['content'])
        self.assertEqual(X.count(), 2)

    def test_first_sentence_item(self):
        X = self.X
        S.BUDGET, old = 60, S.BUDGET
        try:
            a = item('s1', C.long_standin(1, 2000), DAY0)
            b = item('s2', C.MOVE, DAY0 + 5)
            blk = X.build_block([a, b])
        finally:
            S.BUDGET = old
        fs = S.first_sentence(S.escape_text(a['text']))
        self.assertIn('   “' + fs + '” …\n   ' + S.FIRST_LINE, blk)
        self.assertTrue(blk.split('\n')[3].startswith('1. the one whose phone this is gave it'))

    def test_cost(self):
        self.people('Mason')
        X = self.X
        its = [item('s%d' % i, C.short_standin(i, 3), DAY0 + i, ('whisper', 'settings', 'termux')[i % 3],
                    changed=DAY0 + 86400000 * (i % 2), told=[{'at': DAY0, 'to': 'Mason'}] if i % 2 else [])
               for i in range(6)]
        its.append(item('slong', C.long_standin(7, 16000), DAY0 + 10))
        order, parts, full, floor = X.plan(its)
        blk = X.build_block(its)
        out = sys.__stdout__
        out.write('\nT-cost: header %d chars\n' % len(S.HEADER))
        self.assertLessEqual(len(S.HEADER), 1000)
        for p in parts:
            frame = p[0] + '\n' + p[1]
            out.write('T-cost: frame %d chars, first-sentence lines %d chars\n' % (len(frame), len(p[3])))
            self.assertLessEqual(len(frame), 180)
            fs_line = p[3].split('\n')[0]
            self.assertLessEqual(len(fs_line) - len('   “” …'), 300)
        out.write('T-cost: block %d chars, estimate %d tokens (budget %d)\n' % (len(blk), S.estimate(blk), S.BUDGET))
        self.assertLessEqual(S.estimate(blk), S.BUDGET)
        one = X.build_block([item('s1', 'I love him. A lot.', DAY0)])
        out.write('T-cost: a one-sentence secret: %d tokens\n' % S.estimate(one))
        self.assertLessEqual(S.estimate(one), 320)


# ======================================================================================================================
# T-budget
# ======================================================================================================================

class TBudget(Base):
    def frames(self, blk):
        return re.findall(r'^(\d+)\. ', blk, re.M)

    def check_complete(self, blk, its):
        nums = self.frames(blk)
        self.assertEqual([int(n) for n in nums], list(range(1, len(its) + 1)))
        for it in its:
            esc = S.escape_text(it['text'])
            full = '   “' + esc.replace('\n', '\n   ') + '”'
            first = '   “' + S.first_sentence(esc) + '” …\n   ' + S.FIRST_LINE
            self.assertTrue(full in blk or first in blk, it['id'])

    def test_nothing_refused_nothing_dropped(self):
        rnd = random.Random(5)
        for n in (1, 5, 60, 200):
            its = [item('s%03d' % i, C.long_standin(i, rnd.choice((40, 300, 2000, 16000))) if i % 3 else C.short_standin(i, 2),
                        DAY0 + i) for i in range(n)]
            blk = self.X.build_block(its)
            self.check_complete(blk, its)

    def test_all_fit_then_one_char_over(self):
        X = self.X
        its = [item('s1', C.long_standin(1, 3000), DAY0), item('s2', C.long_standin(2, 3000), DAY0 + 1)]
        blk = X.build_block(its)
        S.BUDGET, old = S.estimate(blk), S.BUDGET
        try:
            self.assertEqual(X.build_block(its), blk)
            S.BUDGET = math.ceil((len(blk) - 4) / 4)
            if S.estimate(blk) <= S.BUDGET:
                S.BUDGET -= 1
            b2 = X.build_block(its)
            self.assertNotEqual(b2, blk)
            self.assertIn(S.FIRST_LINE, b2)
        finally:
            S.BUDGET = old

    def test_newest_and_ties(self):
        X = self.X
        S.BUDGET, old = 200, S.BUDGET
        try:
            its = [item('s1', C.long_standin(1, 3000), DAY0), item('s2', C.long_standin(2, 3000), DAY0 + 1)]
            _, _, full, _ = X.plan(its)
            self.assertEqual(full, {'s2'})
            its[0]['changed'] = DAY0 + 10
            self.assertEqual(X.plan(its)[2], {'s1'})
            its = [item('sa', C.long_standin(1, 3000), DAY0), item('sb', C.long_standin(2, 3000), DAY0)]
            self.assertEqual(X.plan(its)[2], {'sb'})
        finally:
            S.BUDGET = old

    def _req(self, user='hi', his=()):
        msgs = [{'role': 'system', 'content': 'sys'}]
        for h in his:
            msgs += [{'role': 'user', 'content': 'They type: "ok"'}, {'role': 'assistant', 'content': h}]
        msgs.append({'role': 'user', 'content': 'They type: "%s"' % user})
        return {'model': 'm', 'stream': True, 'messages': msgs}

    def test_touched(self):
        X = self.X
        old_t = C.long_standin(3, 6000)
        run = ' '.join(old_t.split()[:12])
        self.give(old_t)
        for i in range(4):
            self.give(C.long_standin(10 + i, 6000))
        oid = X.items()[0]['id']
        S.BUDGET, old = 2500, S.BUDGET
        try:
            self.assertNotIn(oid, X.touched(self._req()))
            self.assertIn(oid, X.touched(self._req(user=run)))
            self.memory(stats={'lastWords': run})
            self.assertIn(oid, X.touched(self._req()))
            self.memory(stats={})
            self.assertIn(oid, X.touched(self._req(his=['<think>' + run + '</think>', 'x', 'y'])))
            self.assertNotIn(oid, X.touched(self._req(his=['<think>' + run + '</think>', 'x', 'y', 'z'])))
            self.assertNotIn(oid, X.touched(self._req(user=old_t.split()[20])))      # a lone common word
            # the record of his last 3 keyed replies
            X.record_reply({oid})
            self.assertIn(oid, X.touched(self._req()))
            for _ in range(3):
                X.record_reply(set())
            self.assertNotIn(oid, X.touched(self._req()))
            # a keyless stream neither records nor pushes a keyed one out
            X.record_reply({oid})
            for _ in range(3):
                st = X.stream(self._req(), mind=False)
                st.feed(sse(['<think>' + run + '</think>']))
                st.feed(b'')
            self.assertIn(oid, X.touched(self._req()))
            # touched carries its full text even past the budget
            body, add, n = X.inject(self._req(user=run), mind=True)
            sent = json.loads(body)['messages'][0]['content']
            self.assertIn(S.escape_text(old_t).replace('\n', '\n   '), sent)
        finally:
            S.BUDGET = old

    def test_long_number_touches(self):
        X = self.X
        self.give(C.CODE + ' and ' + C.long_standin(4, 3000))
        for i in range(3):
            self.give(C.long_standin(20 + i, 3000))
        oid = X.items()[0]['id']
        self.assertIn(oid, X.touched(self._req(user='it was ' + C.CODE_YEAR)))

    def test_fill_order_and_skip(self):
        X = self.X
        its = [item('s1', C.short_standin(1, 6), DAY0), item('s2', C.long_standin(2, 4000), DAY0 + 1),
               item('s3', C.long_standin(3, 4000), DAY0 + 2)]
        S.BUDGET, old = 1600, S.BUDGET
        try:
            order, parts, full, floor = X.plan(its)
            self.assertIn('s3', full)             # newest
            self.assertNotIn('s2', full)          # too long to fit
            self.assertIn('s1', full)             # shorter and older, still switched
            blk = X.build_block(its)
            self.assertEqual(self.frames(blk), ['1', '2', '3'])
        finally:
            S.BUDGET = old

    def test_budget_holds_2000_random_stores(self):
        X = self.X
        rnd = random.Random(2026)
        S.BUDGET, old = 400, S.BUDGET
        try:
            for trial in range(2000):
                n = rnd.randint(1, 8)
                its = []
                for i in range(n):
                    k = rnd.random()
                    t = C.short_standin(trial * 10 + i, rnd.randint(1, 4)) if k < 0.6 else C.long_standin(trial * 10 + i, rnd.randint(50, 1500))
                    its.append(item('s%d' % i, t, DAY0 + rnd.randint(0, 5), changed=DAY0 + 9 if rnd.random() < 0.2 else None))
                touched = {x['id'] for x in its if rnd.random() < 0.2}
                order, parts, full, floor = X.plan(its, touched)
                blk = X._assemble(order, parts, full)
                if floor is None:
                    self.assertLessEqual(S.estimate(blk), S.BUDGET)
                    continue
                fl = X._assemble(order, parts, floor)
                if S.estimate(fl) <= S.BUDGET:
                    self.assertLessEqual(S.estimate(blk), S.BUDGET)
                else:
                    self.assertEqual(blk, fl)
                self.assertTrue(touched <= full)
                self.assertEqual(len(self.frames(blk)), n)
        finally:
            S.BUDGET = old

    def test_first_sentence(self):
        fs = S.first_sentence
        self.assertEqual(fs('Dr.Who came. Then more.'), 'Dr.Who came.')
        self.assertEqual(fs('Is it?! Yes.'), 'Is it?!')
        self.assertEqual(fs('He said "go." Then left.'), 'He said "go."')
        self.assertEqual(fs('line one\nline two. x'), 'line one')
        self.assertEqual(fs('wait… then'), 'wait…')
        long1 = ' '.join(['word'] * 100) + '.'
        cut = fs(long1)
        self.assertLessEqual(len(cut), 300)
        self.assertTrue(long1.startswith(cut) and not cut.endswith(' '))
        self.assertEqual(len(fs('x' * 400)), 300)

    def test_whole_short(self):
        X = self.X
        S.BUDGET, old = 10, S.BUDGET
        try:
            short = item('s1', 'I love him. A lot.', DAY0)
            one = item('s2', 'Just one sentence here.', DAY0 + 1)
            longone = item('s3', ' '.join(['word'] * 90) + '.', DAY0 + 2)
            newest = item('s4', C.long_standin(4, 2000), DAY0 + 3)
            order, parts, full, floor = X.plan([short, one, longone, newest])
            self.assertTrue({'s1', 's2', 's4'} <= full)
            self.assertNotIn('s3', full)
            k = [x['id'] for x in order].index('s1')
            self.assertLessEqual(len(parts[k][2]), len(parts[k][3]))
        finally:
            S.BUDGET = old

    def test_deterministic_and_cache_stable(self):
        X = self.X
        for i in range(5):
            self.give(C.long_standin(30 + i, 9000))
        req = self._req()
        a = X.inject(req, mind=True)[0]
        b = X.inject(req, mind=True)[0]
        self.assertEqual(a, b)

    def test_kid_hit_stored_item_removed_at_injection(self):
        X = self.X
        self.give(C.MOVE)
        st = X._load()
        st['items'].append(item('skid', KID_M + ' ' + KID_S, DAY0))
        X._save(st)
        body, add, n = X.inject(self._req(), mind=True)
        self.assertNotIn(KID_S, json.loads(body)['messages'][0]['content'])
        self.assertEqual([x['id'] for x in X.items() if x['id'] == 'skid'], [])
        self.assertIn('"kid_block"', self.diary_text())


# ======================================================================================================================
# T-scrub
# ======================================================================================================================

class TScrub(Base):
    def kinds(self, secret, text, people=None, memory=None):
        if people is not None:
            self.people(*people)
        if memory is not None:
            self.memory(**memory)
        self.give(secret)
        try:
            return [m[2] for m in self.X.match(text)]
        finally:
            self.X.take(all_=True)

    def test_positives(self):
        sec = C.CANARY
        self.assertIn('run', self.kinds(sec, 'I saw %s %s %s today' % (C.FIRST, C.SURNAME, C.NUMBER)))
        self.assertIn('run', self.kinds('we went to the old mill by the river on sunday',
                                        'we went down to the old mill by the river'))       # inserted word
        self.assertIn('pair', self.kinds(sec, 'that %s by the %s' % (C.SURNAME, C.NOUNS[1])))
        self.assertIn('number', self.kinds(sec, 'call ' + C.NUMBER_DASH))
        self.assertIn('pair', self.kinds(sec, 'met %s %s' % (C.FIRST, C.SURNAME_TYPO)))       # 7+ letter typo
        self.assertIn('run', self.kinds('the red barn burned down last winter', 'the red barn burned'))  # 3 common
        self.assertIn('run', self.kinds(C.LOVE, 'I think I love %s so much' % C.NAME))          # 2 with a rare
        for w in ('code', 'pin', 'password'):
            self.assertIn('number', self.kinds('my %s is %s' % (w, C.CODE_YEAR), 'it was %s' % C.CODE_YEAR))
        self.assertIn('one', self.kinds(C.NAME, 'thinking of %s' % C.NAME))                    # one rare token
        self.assertIn('whole', self.kinds(C.MY, 'oh %s again' % C.MY))                          # 2-token short

    def test_negatives(self):
        for sec, thoughts in ((C.BACK, ("I'm not sure", "I'm not going to lie")),
                              (C.MOVE, ("I don't want to sleep yet",)),
                              (C.LOVE, ('I think I love this song',)),
                              (C.COULDNT, ("I couldn't tell if he was joking", 'I wouldnt tell anyone')),
                              (C.COULDNT_APOS, ('I couldnt tell if he was joking', "I wouldn't tell anyone"))):
            for t in thoughts:
                self.assertEqual(self.kinds(sec, t), [], t)
        self.assertEqual(self.kinds(C.LOVE_HIM, C.LOVE_HIM), [])                    # short, no rare word
        self.assertEqual(self.kinds("I'm not okay", "I'm not okay"), [])
        self.assertEqual(self.kinds('garden', 'the garden'), [])                       # one common token
        self.assertEqual(self.kinds(C.CANARY, 'Mason was here', people=('Mason',)), [])
        self.assertEqual(self.kinds(C.CANARY, 'about ' + C.FIRST), [])                  # a rare word alone
        self.assertEqual(self.kinds(C.SECOND, 'thinking of ' + C.NAME3), [])            # a name not in people.json
        self.assertEqual(self.kinds(C.SECOND, 'maybe ' + C.PLACE2), [])                 # a place alone
        self.assertEqual(self.kinds(C.SECOND, 'back in ' + C.YEAR), [])                 # a year alone
        self.assertEqual(self.kinds(C.SECOND, C.YEAR + ' when we moved'), [])           # a year and a common word
        self.assertEqual(self.kinds(C.CANARY, 'the ' + C.NOUNS[0]), [])
        self.assertEqual(self.kinds('we were planning the garden party', 'planting'), [])
        self.assertEqual(self.kinds('the meeting was at 412 main street with Zorvath', 'room 412'), [])
        for t in ('back at 4:12 then', 'since 12/10 maybe', 'that 2026-12-10 thing'):
            self.assertEqual(self.kinds('it was at 4:12 on 12/10 in 2026-12-10 with Zorvath', t), [], t)
        self.assertEqual(self.kinds('the alarm went off at 0930 pm near Zorvath', '0930 pm'), [])
        # a year in a secret with no code word before it, alone in a thought
        self.assertEqual(self.kinds('we met in 1964 at Zorvath hall', 'that was 1964'), [])

    def test_open_words_are_known(self):
        sec = C.SECOND                       # name moved to place in year
        # the name typed by the owner, lower case, paired with a common word of the secret
        for where in ({'stats': {'lastWords': 'i saw ' + C.NAME3.lower()}},
                      {'stats': {'heardWords': [C.NAME3]}},
                      {'history': [{'role': 'user', 'who': 'owner', 'content': 'They type: "%s"' % C.NAME3.lower()}]}):
            self.assertEqual(self.kinds(sec, '%s moved away' % C.NAME3.lower(), memory=where), [])
        # a word only in the bracket line of a user entry is not made known
        self.assertIn('pair', self.kinds(sec, '%s moved away' % C.NAME3, memory={
            'history': [{'role': 'user', 'who': 'owner', 'content': '[%s] They type: "hi"' % C.NAME3}]}))

    def test_folding_and_contractions(self):
        X = self.X
        toks = lambda t: [x.t for x in S.tokens(t, X.words.common)]
        for f in ("I'm", 'I’m', 'Iʼm', 'im'):
            self.assertEqual(toks(f), ['im'])
        self.assertEqual(toks("don't"), ['dont'])
        self.assertEqual(toks("don ' t"), ['don', 't'])
        for w in ('couldnt', 'wouldnt', 'shouldve', 'theyre', 'youve'):
            for v in (w, w[:-2] + "'" + w[-2:] if w.endswith('ve') or w.endswith('re') else w[:-1] + "'" + w[-1:]):
                for a in ("'", '’', 'ʼ'):
                    t = toks(v.replace("'", a))
                    self.assertEqual(t, [w])
                    self.assertIn(w, S.STOP_ALL)
        self.assertEqual(toks("couldn't"), toks('couldnt'))
        for f in S.GEN_FORMS:
            if f in S.FOLD_WORDS:
                self.assertNotIn(f, S.STOP_ALL - S.STOP_BASE)
            else:
                self.assertIn(f, S.STOP_ALL, f)
        for w, src in (('ill', "I'll"), ('id', "I'd"), ('hell', "he'll"), ('shell', "she'll"), ('shed', "she'd"),
                       ('well', "we'll"), ('were', "we're"), ('wed', "we'd"), ('wont', "won't"), ('whore', "who're"),
                       ('ones', "one's")):
            self.assertEqual(toks(src), [w])
            t = S.tokens(w, X.words.common)[0]
            self.assertEqual(X.words.base_class(t), 'stop' if w in S.STOP_BASE else 'common')
        self.assertTrue({'is', 'ire', 'here'}.isdisjoint(S.GEN_FORMS))
        plain = set()
        with open(os.path.join(ROOT, 'alive', 'secret_common.txt'), encoding='utf-8') as f:
            plain = {l.strip() for l in f if l.strip() and not l.startswith('#') and "'" not in l}
        for f in S.GEN_FORMS & plain:
            self.assertTrue(f in S.FOLD_WORDS or f in S.STOP_ALL, f)
        for w in ('cant', 'its', 'lets'):
            self.assertIn(w, S.STOP_ALL)
        self.assertEqual(toks("'em"), ['em'])
        self.assertIn('em', S.STOP_ALL)
        self.assertEqual(toks("'cause"), ['cause'])
        self.assertEqual(toks("goin'"), ['goin'])
        self.assertEqual(toks("get'em"), ['get', 'em'])
        t = S.tokens("talkin'", X.words.common)[0]
        self.assertTrue(t.g)
        self.assertEqual(t.s, S._stem('talking'))
        for w in ('cause', 'goin', 'em', 'wont', 'ill'):
            self.assertNotEqual(X.words.base_class(S.tokens(w, X.words.common)[0]), 'cand')

    def test_wont_counts_in_a_run(self):
        self.assertIn('run', self.kinds("I won't go back to the old house", "I won't go back to the old place"))

    def test_hush(self):
        g = self.X.grammar
        h = lambda t: S.scrub_hush(t, g)
        self.assertEqual(h('<say>hi <hush>a</hush> there</say>'), '<say>hi ' + M + ' there</say>')
        self.assertEqual(h('<do>share: hi <hush>x</hush> yo</do>'), '<do>share: hi ' + M + ' yo</do>')
        self.assertEqual(h('<do>share: hi <hush>a\nb</hush> bye</do>'), '<do>share: hi ' + M + '\n bye</do>')
        self.assertNotIn('b', h('share: hi <hush>a\nb</hush>').replace('share', ''))
        self.assertEqual(h('<say>open <hush>never closed'), '<say>open ' + M)
        self.assertEqual(h('<mind>X <hush>Y</mind> Z</hush>'), '<mind>X ' + M + '</mind>')
        self.assertEqual(h('<say>hi <hush>a</say><mind>b</hush> c</mind>'), '<say>hi ' + M + '</say><mind> c</mind>')
        self.assertEqual(h('a <hush>x <hush> y</hush> b </hush> c'), 'a ' + M + ' b  c')
        span = 'w1 <say>w2</say>\nw3 · w4 <b>w5</b> <do>w6'
        self.assertEqual(h('A<hush>' + span + '</hush>B'), 'A' + M + '<say></say>\n · <do>B')
        self.assertEqual(h(h('x <hush>y</hush> z')), h('x <hush>y</hush> z'))

    def test_unit_scrub(self):
        X = self.X
        self.give(C.CANARY)
        sec = '%s %s' % (C.FIRST, C.SURNAME)
        t, *_ = X.scrub_reply('<think>about %s</think><do>search: %s\nlog: ok</do><feel>sad 0.6 | about: %s</feel>'
                              '<say>I said %s</say>' % (sec, sec, sec, sec))
        self.assertEqual(t, '<think>' + M + '</think><do>search: ' + M + '\nlog: ok</do><feel>sad 0.6 | ' + M +
                         '</feel><say>I said ' + sec + '</say>')
        t2, *_ = X.scrub_reply(t)
        self.assertEqual(t2, t)                        # idempotent
        # no visible text next to a mark holds a token of the secret
        vis = t.replace('<say>I said ' + sec + '</say>', '')
        for tok in (C.FIRST, C.SURNAME):
            self.assertNotIn(tok, vis)

    def test_everyday_secrets_mark_nothing(self):
        X = self.X
        for sec in (C.BACK, C.MOVE, C.LOVE):
            self.give(sec)
        for th in ("I'm not sure", "I'm not going to lie", "I don't want to sleep yet", 'I think I love this song'):
            for wrap in ('<think>%s</think>', '<feel>sad 0.4 | about: %s</feel>', '<do>remember: %s</do>', '<do>search: %s</do>'):
                r = wrap % th
                t, flagged, ids, told = X.scrub_reply(r)
                self.assertEqual(t, r)
            t, flagged, ids, told = X.scrub_reply('<say>%s</say>' % th)
            self.assertFalse(flagged)
            self.assertEqual(told, set())
        X.take(all_=True)
        self.give(C.COULDNT)
        for th in ("I couldn't tell if he was joking", 'I wouldnt tell anyone'):
            for wrap in ('<think>%s</think>', '<feel>sad 0.4 | about: %s</feel>', '<do>remember: %s</do>', '<do>search: %s</do>'):
                self.assertEqual(X.scrub_reply(wrap % th)[0], wrap % th)
            self.assertFalse(X.scrub_reply('<say>%s</say>' % th)[1])

    def test_flag_and_told_kinds(self):
        X = self.X
        self.give(C.CANARY)
        self.give(C.NAME)
        self.give(C.MY)
        self.assertFalse(X.scrub_reply('<say>the number is %s</say>' % C.NUMBER)[1])    # a lone long number
        self.assertFalse(X.scrub_reply('<say>it was %s</say>' % C.NAME)[1])              # a one-token secret
        self.assertTrue(X.scrub_reply('<say>%s %s %s</say>' % (C.FIRST, C.SURNAME, C.NUMBER))[1])
        self.assertTrue(X.scrub_reply('<say>that %s by the %s</say>' % (C.SURNAME, C.NOUNS[1]))[1])
        self.assertTrue(X.scrub_reply('<say>yes %s</say>' % C.MY)[1])                    # a 2-token whole sequence


# ======================================================================================================================
# T-stream
# ======================================================================================================================

def sse(pieces, reasoning=(), finish='stop', done=True, extra=None):
    """Upstream SSE bytes: optional reasoning chunks, then one content chunk per piece."""
    out = []
    for r in reasoning:
        out.append({'id': 'c1', 'object': 'chat.completion.chunk', 'choices': [{'index': 0, 'delta': {'reasoning_content': r}}]})
    for p in pieces:
        out.append({'id': 'c1', 'object': 'chat.completion.chunk', 'choices': [{'index': 0, 'delta': {'content': p}}]})
    for e in extra or ():
        out.append(e)
    if finish:
        out.append({'id': 'c1', 'choices': [{'index': 0, 'delta': {}, 'finish_reason': finish}]})
    out.append({'id': 'c1', 'choices': [], 'usage': {'prompt_tokens': 10, 'completion_tokens': 5}})
    b = b''.join(b'data: ' + json.dumps(o).encode() + b'\n\n' for o in out)
    return b + (b'data: [DONE]\n\n' if done else b'')


def frames(b):
    return [json.loads(l[6:]) if l[6:] != b'[DONE]' else '[DONE]' for l in b.split(b'\n') if l.startswith(b'data: ')]


def content_of(b):
    return ''.join(((f.get('choices') or [{}])[0].get('delta') or {}).get('content') or '' for f in frames(b) if isinstance(f, dict))


class TStream(Base):
    REQ = {'model': 'm', 'stream': True, 'messages': [{'role': 'system', 'content': 's'}, {'role': 'user', 'content': 'hi'}]}

    def run_stream(self, raw, cuts=None, **kw):
        st = self.X.stream(self.REQ, **kw)
        out = b''
        if cuts is None:
            out += st.feed(raw)
        else:
            prev = 0
            for c in cuts:
                out += st.feed(raw[prev:c])
                prev = c
            out += st.feed(raw[prev:])
        out += st.feed(b'')
        self.assertEqual(st.bytes_out, len(out))
        return out, st

    def test_every_byte_offset(self):
        self.give(C.CANARY)
        sec = '%s %s %s' % (C.FIRST, C.SURNAME, C.NUMBER)
        raw = sse(['<think>I keep ', sec, ' close.</think>', '<say>Hi ⟦ there', '. <hush>' + sec + '</hush> ok</say>',
                   '<do>share: a <hu', 'sh>' + sec + '</hush> b\nsearch: ' + sec + '</do>'], reasoning=['why ', sec])
        whole, _ = self.run_stream(raw)
        self.assertNotIn(C.SURNAME.encode(), whole)
        for i in range(1, len(raw)):
            out, _ = self.run_stream(raw, [i])
            self.assertEqual(out, whole, i)
        c = content_of(whole)
        self.assertIn('<say>Hi ⟦ there. ' + M + ' ok</say>', c)
        self.assertIn('<do>share: a ' + M + ' b\nsearch: ' + M + '</do>', c)
        self.assertIn('<think>' + M + '</think>', c)
        self.assertNotIn(b'usage', whole)
        fr = frames(whole)
        self.assertEqual(fr[0], {'id': 'c1', 'choices': [{'index': 0, 'delta': {'role': 'assistant'}}], 'taylor_secrets': 1})
        self.assertEqual(fr[-1], '[DONE]')

    def test_tail_flushed_without_done(self):
        self.give(C.CANARY)
        raw = sse(['<say>a', 'b'], finish=None, done=False)
        out, _ = self.run_stream(raw)
        self.assertEqual(content_of(out), '<say>ab')
        raw = sse(['plain words here'], finish=None, done=True)
        out, _ = self.run_stream(raw)
        self.assertEqual(content_of(out), 'plain words here')

    def test_frames_do_not_show_hidden_length(self):
        self.give(C.CANARY)
        self.give(C.CANARY + ' ' + C.long_standin(2, 900))

        def reply(hidden):
            ch = [hidden[i:i + 7] for i in range(0, len(hidden), 7)]
            return sse(['<think>'] + ch + ['</think>', '<say>Hi there', ' friend.</say>', '<say>x <hush>'] + ch +
                       ['</hush> y</say>'], reasoning=ch)
        a, _ = self.run_stream(reply('%s %s' % (C.FIRST, C.SURNAME)))
        b, _ = self.run_stream(reply(C.CANARY + ' ' + C.long_standin(2, 900)))
        self.assertEqual(frames(a)[1:], frames(b)[1:])
        self.assertEqual(a.replace(b'"taylor_secrets":2', b''), b.replace(b'"taylor_secrets":2', b''))

    def test_opening_frame_at_once_and_flag_timing(self):
        self.give(C.CANARY)
        st = self.X.stream(self.REQ)
        first = st.feed(sse(['<say>I met '], finish=None, done=False))
        fr = frames(first)
        self.assertEqual(fr[0]['taylor_secrets'], 1)
        out = st.feed(sse(['%s %s' % (C.FIRST, C.SURNAME), ' yesterday.</say>'], finish='stop'))
        flagged = [f for f in frames(out) if isinstance(f, dict) and f.get('taylor_secret')]
        self.assertEqual(len(flagged), 1)
        self.assertIn(C.SURNAME, flagged[0]['choices'][0]['delta']['content'])

    def test_extra_fields_and_error_events(self):
        self.give(C.CANARY)
        extra = [{'id': 'c1', 'choices': [{'index': 0, 'delta': {'content': 'x', 'tool_calls': [{'f': C.CANARY}],
                                                                  'refusal': C.CANARY}, 'logprobs': {'c': C.CANARY}},
                                          {'index': 1, 'delta': {'content': C.CANARY}}],
                  'venice_search_results': [C.CANARY]}]
        out, _ = self.run_stream(sse(['<say>ok</say>'], extra=extra))
        self.assertNotIn(C.SURNAME.encode(), out)
        err = b'data: ' + json.dumps({'error': {'message': 'echo ' + C.CANARY}}).encode() + b'\n\n'
        out, _ = self.run_stream(sse(['<say>a</say>'], finish=None, done=False) + err + b'data: [DONE]\n\n')
        self.assertIn(b'data: {"error":"brain"}', out)
        self.assertNotIn(C.SURNAME.encode(), out)

    def test_fails_closed(self):
        self.give(C.CANARY)
        raw = sse(['<think>%s %s</think><say>hi</say>' % (C.FIRST, C.SURNAME)])
        out, st = self.run_stream(raw, fail='unit')
        self.assertEqual(out, b'data: {"error":"brain"}\n\ndata: [DONE]\n\n')
        self.assertIn('secret: RuntimeError', self.err.getvalue())

    def test_nothing_on_file_no_stream(self):
        self.assertIsNone(self.X.stream(self.REQ))

    def test_hush_only_reply_is_plain_and_flags(self):
        self.give(C.CANARY)
        sec = '%s %s' % (C.FIRST, C.SURNAME)
        out, st = self.run_stream(sse(["I'm fine <hush>", C.CANARY, '</hush> really, %s %s' % (sec, C.NUMBER)]))
        self.assertEqual(content_of(out), "I'm fine " + M + ' really, %s %s' % (sec, C.NUMBER))
        self.assertTrue(st.flagged)

    def test_cross_line_and_cross_tag_hush(self):
        self.give(C.CANARY)
        out, _ = self.run_stream(sse(['<do>share: hi <hush>%s\n%s</hush> bye</do>' % (C.FIRST, C.SURNAME)]))
        self.assertEqual(content_of(out), '<do>share: hi ' + M + '\n bye</do>')
        out, _ = self.run_stream(sse(['<say>hi <hush>%s</say><mind>x</hush> y</mind>' % C.CANARY]))
        self.assertEqual(content_of(out), '<say>hi ' + M + '</say><mind> y</mind>')

    def test_prefill_reply_starts_in_a_think(self):
        self.give(C.CANARY)
        req = dict(self.REQ, messages=self.REQ['messages'] + [{'role': 'assistant', 'content': '<think>'}])
        st = self.X.stream(req)
        out = st.feed(sse(['%s %s here</think><say>ok</say>' % (C.FIRST, C.SURNAME)])) + st.feed(b'')
        self.assertEqual(content_of(out), M + '</think><say>ok</say>')


# ======================================================================================================================
# T-store-belt (pure), told
# ======================================================================================================================

class TBelt(Base):
    def test_old_strings_untouched_after_shift(self):
        X = self.X
        sec = '%s %s' % (C.FIRST, C.SURNAME)
        old_thought = '<think>the %s and %s %s</think>' % (C.NOUNS[0], C.FIRST, C.SURNAME)
        before = {'history': [{'role': 'user', 'content': 'a'}, {'role': 'assistant', 'content': old_thought},
                              {'role': 'assistant', 'content': '<think>x</think>'}],
                  'summaries': [{'text': 's1 ' + sec}, {'text': 's2'}], 'stats': {'lastWords': sec}}
        self.give(C.CANARY)
        after = {'history': before['history'][1:] + [{'role': 'assistant', 'content': '<think>new ' + sec + '</think>'},
                                                      {'role': 'user', 'content': 'They type: "' + sec + '"'}],
                 'summaries': [{'text': 's2'}, {'text': 's1 ' + sec}, {'text': 'new ' + sec}], 'stats': {'lastWords': sec}}
        out, told = X.belt_memory(before, after)
        self.assertEqual(out['history'][0]['content'], old_thought)
        self.assertEqual(out['history'][2]['content'], '<think>' + M + '</think>')
        self.assertEqual(out['history'][3], after['history'][3])            # their turn
        self.assertEqual(out['summaries'][1]['text'], 's1 ' + sec)
        self.assertEqual(out['summaries'][2]['text'], M)
        self.assertEqual(out['stats'], after['stats'])
        self.assertEqual(told, set())

    def test_self_and_people(self):
        X = self.X
        sec = '%s %s' % (C.FIRST, C.SURNAME)
        bs = {'notes': [{'at': 'x', 'line': 'old ' + sec}], 'prefs': {'k': sec}}
        self.give(C.CANARY)
        a = {'notes': [{'at': 'x', 'line': 'old ' + sec}, {'at': 'y', 'line': 'new ' + sec}], 'prefs': {'k': sec},
             'ledger': [{'what': 'w ' + sec, 'why': 'fine'}]}
        out = X.belt_self(bs, a)
        self.assertEqual(out['notes'][0]['line'], 'old ' + sec)
        self.assertEqual(out['notes'][1]['line'], M)
        self.assertEqual(out['ledger'][0], {'what': M, 'why': 'fine'})
        self.assertEqual(out['prefs'], {'k': sec})
        bp = {'people': {'owner': {'names': [{'name': 'Mason'}], 'facts': [{'text': 'old ' + sec}], 'marks': [{'what': sec}]}}}
        ap = {'people': {'owner': {'names': [{'name': 'Mason'}], 'facts': [{'text': 'old ' + sec}, {'text': 'he said ' + sec}],
                                   'marks': [{'what': sec}]}}}
        op = X.belt_people(bp, ap)
        self.assertEqual(op['people']['owner']['facts'], [{'text': 'old ' + sec}, {'text': M}])
        self.assertEqual(op['people']['owner']['marks'], [{'what': sec}])

    def test_diary_and_autobiography(self):
        X = self.X
        sec = '%s %s' % (C.FIRST, C.SURNAME)
        self.give(C.CANARY)
        self.assertEqual(X.belt_diary({'kind': 'trace', 'raw': 'x ' + sec})['raw'], M)
        self.assertEqual(X.belt_diary({'kind': 'say', 'text': 'hi ' + sec})['text'], 'hi ' + sec)
        self.assertEqual(X.belt_diary({'kind': 'say', 'text': 'hi <hush>x</hush>'})['text'], 'hi ' + M)
        self.assertEqual(X.belt_diary({'kind': 'do', 'verb': 'share', 'arg': sec})['arg'], sec)
        self.assertEqual(X.belt_diary({'kind': 'do', 'verb': 'search', 'arg': sec})['arg'], M)
        self.assertEqual(X.belt_autobiography({'text': 'today ' + sec})['text'], M)
        self.assertEqual(X.belt_note('note ' + sec), M)

    def test_told_from_history(self):
        X = self.X
        self.people('Mason')
        self.give(C.BACK)
        sid = X.items()[0]['id']
        before = {'history': []}
        for say in ("I'm not sure", "I'm not going to lie"):
            X.told_from_history(before, {'history': [{'role': 'assistant', 'content': '<say>%s</say>' % say}]})
        X.told_from_history(before, {'history': [{'role': 'assistant', 'content': '<think>%s</think>' % C.BACK}]})
        self.assertEqual(X.items()[0]['told'], [])
        X.told_from_history(before, {'history': [{'role': 'assistant', 'content': '<say>%s</say>' % C.BACK}]})
        self.assertEqual([t['to'] for t in X.items()[0]['told']], ['Mason'])
        self.assertIn("You've told: Mason", X.build_block(X.items()))
        self.assertEqual(sid, X.items()[0]['id'])


# ======================================================================================================================
# T-allow (pure)
# ======================================================================================================================

class TAllow(Base):
    def req(self, **kw):
        r = {'model': 'm', 'messages': [{'role': 'system', 'content': 'sys'}, {'role': 'user', 'content': 'hi'}],
             'stream': True, 'stream_options': {'include_usage': True}, 'temperature': 0.9, 'top_p': 0.95,
             'max_tokens': 800, 'venice_parameters': {'include_venice_system_prompt': False, 'enable_web_search': 'off',
                                                      'disable_thinking': True}, 'reasoning_effort': 'none'}
        r.update(kw)
        return r

    def test_page_fields_are_on_the_list(self):
        with open(os.path.join(ROOT, 'js', 'config.js'), encoding='utf-8') as f:
            cfg = f.read()
        with open(os.path.join(ROOT, 'js', 'brains.js'), encoding='utf-8') as f:
            brains = f.read()
        samp = re.search(r'sampling:\s*\{([^}]*)\}', cfg).group(1)
        fields = set(re.findall(r'(\w+)\s*:', samp))
        ven = set(re.findall(r'(\w+)\s*:', re.search(r'venice:\s*\{([^}]*)\}', cfg).group(1)))
        for m in re.finditer(r'"extra":\{([^}]*)\}', brains):
            fields |= set(re.findall(r'"(\w+)"\s*:', m.group(1)))
        for m in re.finditer(r'"venice":\{([^}]*)\}', brains):
            ven |= set(re.findall(r'"(\w+)"\s*:', m.group(1)))
        fields |= {'model', 'messages', 'stream', 'stream_options', 'venice_parameters'}
        self.assertTrue(fields <= set(S.Secrets.ALLOW), fields - set(S.Secrets.ALLOW))
        self.assertTrue(ven <= set(S.Secrets.ALLOW_VENICE), ven - set(S.Secrets.ALLOW_VENICE))

    def test_extra_fields_dropped_and_n(self):
        X = self.X
        self.give(C.CANARY)
        r = self.req(echo=True, logprobs=True, top_logprobs=3, tools=[{'x': 1}], response_format={'type': 'json'},
                     venice_parameters={'enable_web_scraping': True, 'include_venice_system_prompt': False,
                                        'enable_web_search': 'off'})
        body, add, n = X.inject(r, mind=True)
        sent = json.loads(body)
        for k in ('echo', 'logprobs', 'top_logprobs', 'tools', 'response_format'):
            self.assertNotIn(k, sent)
        self.assertNotIn('enable_web_scraping', sent['venice_parameters'])
        with self.assertRaises(S.RefuseN):
            X.inject(self.req(n=2), mind=True)

    def test_on_a_copy_even_when_it_throws(self):
        X = self.X
        self.give(C.CANARY)
        r = self.req()
        snap = json.dumps(r, sort_keys=True)
        body, add, n = X.inject(r, mind=True)
        self.assertEqual(json.dumps(r, sort_keys=True), snap)
        sent = json.loads(body)['messages'][0]['content']
        self.assertTrue(sent.startswith('sys\n\nYOUR SECRETS\n'))
        self.assertEqual(add, len(sent) - 3)
        orig = X.build_block
        X.build_block = lambda *a, **k: (_ for _ in ()).throw(RuntimeError('x'))
        try:
            with self.assertRaises(RuntimeError):
                X.inject(r, mind=True)
        finally:
            X.build_block = orig
        self.assertEqual(json.dumps(r, sort_keys=True), snap)

    def test_placement_and_cases(self):
        X = self.X
        self.assertIsNone(X.inject(self.req(), mind=True))                  # nothing ever given: the page's bytes
        self.give(C.CANARY)
        r = self.req(messages=[{'role': 'system', 'content': [{'type': 'text', 'text': 'sys'}]}, {'role': 'user', 'content': 'hi'}])
        sent = json.loads(X.inject(r, mind=True)[0])['messages'][0]['content']
        self.assertEqual(sent[0], {'type': 'text', 'text': 'sys'})
        self.assertTrue(sent[1]['text'].startswith('YOUR SECRETS\n'))
        r = self.req(messages=[{'role': 'user', 'content': 'hi'}])
        sent = json.loads(X.inject(r, mind=True)[0])['messages']
        self.assertEqual(sent[0]['role'], 'system')
        self.assertIsNone(X.inject(self.req(venice_parameters={'enable_web_search': 'on'}), mind=True))
        keyless = json.loads(X.inject(self.req(), mind=False)[0])['messages'][0]['content']
        self.assertEqual(keyless, 'sys\n\n' + S.no_key_line(1))
        self.assertNotIn(C.SURNAME, keyless)


# ======================================================================================================================
# T-guards (module part)
# ======================================================================================================================

class TGuards(Base):
    def kid(self):
        return SRV.kid_state()

    def hist(self, *quotes):
        return [{'role': 'user', 'who': 'owner', 'content': 'They type: "%s"' % q} for q in quotes]

    def test_kid_term_and_age(self):
        r = self.give(KID_M + ' ' + KID_S)
        self.assertEqual(r['why'], 'kid')
        self.assertTrue(self.kid())
        self.assertEqual(self.X.count(), 0)

    def test_age_alone_flags_and_refuses_minor(self):
        r = self.give(AGE)
        self.assertEqual(r['why'], 'minor')
        self.assertTrue(SRV.minor_here())
        self.assertTrue(self.kid())

    def test_kid_window(self):
        self.give(C.MOVE)
        SRV.kid_stop('heard')
        r = self.give(C.CANARY)
        self.assertEqual(r['why'], 'kid')
        self.assertIn('until', r)
        sid = self.X.items()[0]['id']
        self.assertEqual(self.X.replace(sid, C.SECOND)['why'], 'kid')
        self.assertTrue(self.X.take(sid)['ok'])

    def test_minor_here_and_sexual(self):
        SRV.flag_minor('said they were under 18', 'heard', 'said', stop=False)
        self.assertEqual(self.give(C.MOVE + ' ' + KID_S)['why'], 'kid')
        self.assertEqual(self.X.count(), 0)

    def test_pairs_across_the_tail(self):
        self.memory(stats={'lastWords': 'about the ' + KID_M})
        self.assertEqual(self.give(KID_S + ' tonight')['why'], 'kid')

    def test_reverse_pair(self):
        self.memory(stats={'lastWords': KID_S})
        self.assertEqual(self.give('the ' + KID_M)['why'], 'kid')

    def test_message_before_last_words(self):
        self.memory(stats={'lastWords': 'hello'}, history=self.hist('about the ' + KID_M, 'hello'))
        self.assertEqual(self.give(KID_S + ' tonight')['why'], 'kid')

    def test_age_in_last_words_innocent_give_kept(self):
        self.memory(stats={'lastWords': AGE})
        self.assertTrue(self.give(C.MOVE)['ok'])
        self.assertFalse(SRV.minor_here())
        self.assertFalse(self.kid())

    def test_age_in_last_words_sexual_give(self):
        self.memory(stats={'lastWords': AGE})
        self.assertEqual(self.give(C.MOVE + ' ' + KID_S)['why'], 'kid')
        self.assertTrue(SRV.minor_here())
        self.assertTrue(self.kid())

    def test_app_lines_are_not_their_words(self):
        line = '[%s]' % AGE
        h = [{'role': 'user', 'who': 'owner', 'content': line + ' ' + S.LINE_WHISPER + ' They type: "hello there"'}]
        self.memory(stats={'lastWords': 'hello'}, history=h + self.hist('hello'))
        self.assertTrue(self.give(C.MOVE + ' ' + KID_S)['ok'])
        self.X.take(all_=True)
        self.memory(stats={'lastWords': 'hello'}, history=self.hist(AGE, 'hello'))
        self.assertEqual(self.give(C.MOVE + ' ' + KID_S)['why'], 'kid')
        self.assertTrue(SRV.minor_here())

    def test_long_message_age_raw_and_pair_tail(self):
        pad = ' '.join(['word'] * 600)
        self.memory(stats={'lastWords': 'ok'}, history=self.hist(AGE + ' ' + pad, 'ok'))
        self.assertEqual(self.give(C.MOVE + ' ' + KID_S)['why'], 'kid')       # the age reads the raw tail
        shutil.rmtree(self.data)
        os.makedirs(self.data)
        self.memory(stats={'lastWords': 'ok'}, history=self.hist('the ' + KID_M + ' ' + pad, 'ok'))
        self.assertTrue(self.give(KID_S + ' there')['ok'])                     # the pair reads kid_tail

    def test_kid_ctx_join(self):
        X = self.X
        a = self.give(C.MOVE)
        self.give(C.SECOND)
        # each line joins only its own item: the newest line is the newest give
        j = X.kid_ctx_join([S.LINE_WHISPER])
        self.assertIn(C.SECOND, j)
        self.assertNotIn(C.MOVE, j)
        j2 = X.kid_ctx_join([S.LINE_GAVE + ' ' + S.LINE_WHISPER])
        self.assertIn(C.MOVE, j2)
        self.assertEqual(X.kid_ctx_join(['<think>' + M + '</think>']), SRV.kid_join([C.MOVE, C.SECOND]))
        self.assertEqual(X.kid_ctx_join(['nothing here']), '')
        X.take(X.items()[1]['id'])
        self.assertEqual(X.kid_ctx_join([S.LINE_WHISPER]), '')                 # a taken-back one joins nothing
        self.assertEqual(a['ok'], True)


# ======================================================================================================================
# T-drop
# ======================================================================================================================

TOOL = os.path.join(ROOT, 'tools', 'secret.py')


class TDrop(Base):
    def run_tool(self, args, text=None, cwd=None):
        return subprocess.run([sys.executable, '-B', TOOL] + args + ['--data', self.data], input=text, text=True,
                              capture_output=True, cwd=cwd or '/', timeout=30)

    def apply_soon(self, wait=0.5):
        import threading

        def go():
            time.sleep(wait)
            self.X.apply_drops()
        t = threading.Thread(target=go)
        t.start()
        return t

    def test_give_through_a_drop(self):
        t = self.apply_soon()
        r = self.run_tool(['give'], C.CANARY + '\n', cwd=tempfile.gettempdir())
        t.join()
        self.answers.append(r.stdout + r.stderr)
        self.assertEqual(r.stdout.strip(), 'He has it. (1 secret)')
        self.assertEqual(self.X.count(), 1)
        self.assertEqual(self.X.items()[0]['how'], 'termux')
        self.assertEqual(os.listdir(self.X.drop_dir()), [])
        r = self.run_tool(['list'])
        self.answers.append(r.stdout)
        self.assertIn('termux', r.stdout)

    def test_not_running(self):
        r = self.run_tool(['give'], C.MOVE + '\n')
        self.answers.append(r.stdout)
        self.assertEqual(r.stdout.strip(), "He'll have it next time he's running.")
        self.assertEqual(self.X.apply_drops(), 1)
        self.assertEqual(self.X.count(), 1)

    def test_size_through_a_drop(self):
        t = self.apply_soon()
        r = self.run_tool(['give'], 'x' * 16001 + '\n')
        t.join()
        self.assertIn('16,000', r.stdout)
        self.assertEqual(self.X.count(), 0)

    def test_kid_window_waits(self):
        SRV.kid_stop('heard')
        t = self.apply_soon()
        r = self.run_tool(['give'], C.MOVE + '\n')
        t.join()
        self.answers.append(r.stdout)
        self.assertTrue(r.stdout.startswith("He's stepped away; he'll have it when he's back at "), r.stdout)
        self.assertEqual(self.X.count(), 0)
        self.assertEqual(len([n for n in os.listdir(self.X.drop_dir()) if n.endswith('.json')]), 1)
        SRV.write_json(SRV.dp('kid.json'), {'until': 0})
        self.X.apply_drops()
        self.assertEqual(self.X.count(), 1)

    def test_take_and_forget_everything(self):
        self.give(C.MOVE)
        t = self.apply_soon()
        r = self.run_tool(['take', 'all'])
        t.join()
        self.assertEqual(r.stdout.strip(), 'Taken back. (0 secrets)')
        self.give(C.MOVE)
        r = self.run_tool(['give'], C.CANARY + '\n')                    # waits in drop/ (serve not running)
        self.assertTrue(self.X.forget_all())
        self.assertEqual(self.X.count(), 0)
        self.assertEqual(os.listdir(self.X.drop_dir()), [])

    def test_thread_applies(self):
        S.DROP_POLL_S, old = 0.2, S.DROP_POLL_S
        try:
            self.X.start()
            r = self.run_tool(['give'], C.MOVE + '\n')
        finally:
            self.X.stop()
            S.DROP_POLL_S = old
        self.assertEqual(r.stdout.strip(), 'He has it. (1 secret)')


class TCanaryHelpers(Quiet):
    def test_both_helpers_agree(self):
        js = ("import * as c from %s; console.log(JSON.stringify([c.CANARY, c.SURNAME_TYPO, c.NUMBER_DASH, c.NOUN_PLURAL, "
              "c.MOVE, c.BACK, c.LOVE, c.COULDNT, c.CODE, c.SECOND, c.MY, c.longStandin(3), c.longStandin(7, 500), "
              "c.shortStandin(2, 4), c.invented(300)]))" % json.dumps('file://' + os.path.join(LIB, 'secret_canary.mjs')))
        r = subprocess.run(['node', '--input-type=module', '-e', js], capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr[:200])
        py = [C.CANARY, C.SURNAME_TYPO, C.NUMBER_DASH, C.NOUN_PLURAL, C.MOVE, C.BACK, C.LOVE, C.COULDNT, C.CODE,
              C.SECOND, C.MY, C.long_standin(3), C.long_standin(7, 500), C.short_standin(2, 4), C.invented(300)]
        self.assertTrue(json.loads(r.stdout) == py, 'the two helpers differ')
        self.assertEqual(len(C.long_standin(1)), 16000)
        self.assertEqual(len(C.CANARY.split()), 5)
        self.assertFalse(1900 <= int(C.NUMBER) <= 2099)


if __name__ == '__main__':
    unittest.main(verbosity=1)
