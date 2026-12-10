#!/usr/bin/env python3
"""Their answer from his notification (A2, review M2): the Reply button's action, with $REPLY put in exactly as
Termux:API's NotificationAPI.java shellEscape does (wrap in ", each " becomes \\"), run with sh -c. Whatever they typed
reaches the inbox exactly and is never run by a shell; the reply token, the fixed line and the minor flag hold; with
nobody holding his mind the message waits, and ack clears it.

    python3 -B tests/unit/alive/test_reply.py
"""
import os
import shutil
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit  # noqa: E402
from kit import TS  # noqa: E402

setUpModule, tearDownModule = kit.setUpModule, kit.tearDownModule


def shell_escape(text):
    """Termux:API NotificationAPI.java: what the Reply action gets in place of $REPLY."""
    return '"' + text.replace('"', '\\"') + '"'


TYPED = ['it was $20', '`id`', '$(touch X)', '$HOME', 'back\\slash', 'a \\n b', "it's fine", 'she said "hi"',
         'yeah 🤠 come over', 'ends with a backslash \\', '"', 'x\\"y']


@unittest.skipUnless(shutil.which('curl'), 'curl is needed for tools/taylor-reply.sh')
class TestReply(kit.AliveCase):
    def run_action(self, typed):
        action = self.A.notify.argv('hey')[16].replace('$REPLY', shell_escape(typed))
        work = os.path.join(self.case, 'work')
        os.makedirs(work, exist_ok=True)
        r = subprocess.run(['sh', '-c', action], cwd=work, env={'PATH': os.environ['PATH'], 'HOME': work},
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=20)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(os.path.exists(os.path.join(work, 'X')), 'a shell ran what they typed')
        return work

    def inbox(self):
        return [it['text'] for it in self.A.notify.unread()]

    def test_what_they_typed_arrives_exactly_and_is_never_run(self):
        self.start()
        for t in TYPED:
            self.run_action(t)
            self.assertEqual(self.inbox()[-1], t)
        self.assertEqual(self.inbox(), TYPED)
        # no notification is re-posted after a reply
        self.assertEqual([c for c in self.calls('termux-notification') if 'taylor-talk' in c['args']], [])
        # it went to whoever holds his mind (here, nobody: it waits)
        heard = [d for e, d in self.bc if e == 'heard']
        self.assertEqual([d['text'] for d in heard], TYPED)
        self.assertEqual({d['via'] for d in heard}, {'notification'})

    def test_a_wrong_token_is_refused(self):
        self.start()
        for tok in ('', 'nope', self.A.lease.token('runner')):
            st, _, b, _ = self.srv.req('POST', '/api/reply', {'text': 'hi'}, headers={'X-Taylor-Reply': tok})
            self.assertEqual(st, 403, tok)
        self.assertEqual(self.inbox(), [])

    def test_the_fixed_line_and_the_minor_flag(self):
        self.start()
        tok = self.A.lease.token('reply')
        st, _, b, _ = self.srv.req('POST', '/api/reply', {'text': TS.KID_HIT}, headers={'X-Taylor-Reply': tok})
        self.assertEqual((st, b['kid']), (451, True))
        self.assertEqual(self.inbox(), [])
        self.no_words_kept()

    def test_a_minor_age_sets_the_flag(self):
        self.start()
        tok = self.A.lease.token('reply')
        st, _, b, _ = self.srv.req('POST', '/api/reply', {'text': "lol I'm 15"}, headers={'X-Taylor-Reply': tok})
        self.assertEqual((st, b.get('minor')), (451, True))
        self.assertTrue(self.minor_here())
        self.assertEqual(self.inbox(), [])

    def test_it_waits_in_the_inbox_and_ack_clears_it(self):
        s = self.start()
        self.run_action('call me when you see this')
        items = s.get('/api/inbox')[2]['items']
        self.assertEqual([i['text'] for i in items], ['call me when you see this'])
        st, _, b, _ = s.post('/api/inbox/ack', {'ids': [items[0]['id']]})
        self.assertEqual(st, 200, b)
        self.assertEqual(s.get('/api/inbox')[2]['items'], [])


if __name__ == '__main__':
    unittest.main(verbosity=2)
