"""His texts to them with the app closed, and their answers back (A2). POST /api/notify comes from the runner (its
lease); the gates run in a fixed order: the owner's pause and texts switch, the fixed line, then only what answered them
(`reply`) or was his own reach (`text`) goes out, his own reach not in quiet hours and within the owner's day count and
gap. The Reply button runs tools/taylor-reply.sh with the typed text on stdin from a quoted heredoc (review, M2), so
nothing in it is ever expanded by a shell. POST /api/reply takes it (the reply token), the fixed line reads it, it lands
in data/inbox.jsonl and goes to whoever holds his mind."""
import json
import os
import secrets
import shlex
import threading
import urllib.parse

INBOX_KEEP = 200
SHOWN_KEEP = 3
TEXT_MAX = 2000

ROUTES = (
    ('POST', '/api/notify', 'r_notify', {'fenced': True}),
    ('POST', '/api/reply', 'r_reply', {'raw': True}),
    ('GET', '/api/inbox', 'r_inbox', {}),
    ('POST', '/api/inbox/ack', 'r_ack', {'fenced': True}),
)


class Notify:
    def __init__(self, api):
        self.api = api
        self.lock = threading.RLock()
        self.nonce = secrets.token_hex(8)       # 16 hex characters, new on each boot

    # --- the owner's numbers ------------------------------------------------------------------------------------
    def _closed(self, house):
        return house.get('closed') if isinstance(house.get('closed'), dict) else {}

    def _state(self):
        s = self.api.read_json(self.api.dp('notify.json'))
        if not isinstance(s, dict):
            s = {}
        s.setdefault('texts', [])
        s.setdefault('shown', [])
        return s

    def _save(self, s):
        with self.api.LOCK:
            self.api.write_json(self.api.dp('notify.json'), s)

    def page_open(self):
        """The app was opened: the next closed text starts a fresh notification."""
        with self.lock:
            s = self._state()
            if s['shown']:
                s['shown'] = []
                self._save(s)

    # --- the notification ---------------------------------------------------------------------------------------
    def argv(self, content):
        port = int(self.api.CFG.port)
        url = 'http://localhost:%d/' % port
        script = os.path.join(self.api.ROOT, 'tools', 'taylor-reply.sh')
        delim = 'TAYLOR_' + self.nonce
        reply = 'TAYLOR_DATA=%s sh %s <<\'%s\'\n$REPLY\n%s' % (shlex.quote(os.path.abspath(self.api.CFG.data)),
                                                             shlex.quote(script), delim, delim)
        return ['termux-notification', '--id', 'taylor-talk', '--group', 'taylor', '--title', 'Taylor',
                '--content', content, '--priority', 'high',
                '--action', 'termux-open-url ' + url,
                '--button1', 'Reply', '--button1-action', reply,
                '--button2', 'Open', '--button2-action', 'termux-open-url ' + url]

    def house(self, text, title="Taylor's house"):
        """The house's own notice (id taylor-house): the spend cap and "His closed life stopped" only."""
        if not self.api.TERMUX.ok('termux-notification'):
            return False
        port = int(self.api.CFG.port)
        out = self.api.TERMUX.run(['termux-notification', '--id', 'taylor-house', '--group', 'taylor', '--title', title,
                                   '--content', text, '--action', 'termux-open-url http://localhost:%d/' % port])
        return out is not None

    def post(self, text, kind, headers):
        api = self.api
        lease = api.alive.lease
        if not lease.is_runner(headers):
            return 403, {'error': 'only his closed life texts you'}
        house = api.load_house()
        if (house.get('switches') or {}).get('mind') == 'paused':
            return 423, {'error': 'paused'}
        if self._closed(house).get('texts') == 'off':
            return 423, {'error': 'texts off'}
        ks = api.kid_state()
        if ks:
            return 451, {'error': 'stepped away', 'kid': True, 'until': ks['until']}
        text = str(text or '').strip()[:TEXT_MAX]
        if not text:
            return 400, {'error': 'nothing to send'}
        if api.kid_hit(text) or (api.minor_here() and api.kid_sexual(text)):
            return 451, {'error': 'not sent', 'kid': True, 'where': 'notify', 'until': api.kid_stop('notify')}
        if kind not in ('reply', 'text'):
            return 204, None
        now = api.now_ms()
        with self.lock:
            s = self._state()
            if kind == 'text':
                if api.quiet_now(house, now):
                    return 423, {'error': 'quiet'}
                # the owner's numbers (review, S15); Free will doubles the day count, as it does in his own Budget
                per_day = int(self._closed(house).get('closedTextsPerDay', 4))
                if (house.get('switches') or {}).get('will') == 'on':
                    per_day *= 2
                gap = int(self._closed(house).get('closedTextGapMin', 90)) * 60_000
                day = [t for t in s['texts'] if isinstance(t, (int, float)) and now - t < 24 * 3_600_000]
                if len(day) >= per_day or (day and now - max(day) < gap):
                    return 429, {'error': 'text cap', 'today': len(day), 'perDay': per_day}
            if not api.TERMUX.ok('termux-notification'):
                return 503, {'error': 'no termux-notification on this phone'}
            shown = (list(s['shown']) + [text])[-SHOWN_KEEP:]
            out = api.TERMUX.run(self.argv('\n'.join(shown)))
            if out is None:
                return 502, {'error': 'termux-notification failed'}
            s['shown'] = shown
            if kind == 'text':
                s['texts'] = [t for t in s['texts'] if isinstance(t, (int, float)) and now - t < 24 * 3_600_000] + [now]
            self._save(s)
        api.diary({'kind': 'notify', 'chars': len(text), 'at': now, 'as': kind})
        return 200, {'ok': True}

    # --- the inbox ----------------------------------------------------------------------------------------------
    def _inbox(self):
        return self.api.read_jsonl(self.api.dp('inbox.jsonl'))

    def _acked(self):
        a = self.api.read_json(self.api.dp('inbox_ack.json'))
        return set(a.get('ids') or []) if isinstance(a, dict) else set()

    def inbox_item(self, rid):
        for it in self._inbox():
            if isinstance(it, dict) and it.get('id') == rid:
                return it
        return None

    def unread(self):
        acked = self._acked()
        return [it for it in self._inbox() if isinstance(it, dict) and it.get('id') not in acked]

    def reply(self, text):
        api = self.api
        ks = api.kid_state()
        if ks:
            return 451, {'error': 'stepped away', 'kid': True, 'until': ks['until']}
        text = str(text or '')
        if text.endswith('\n'):
            text = text[:-1]
        text = text.replace('\r', '')[:TEXT_MAX]
        if not text.strip():
            return 400, {'error': 'nothing came'}
        if api.kid_hit(text) or api.minor_age(text):
            # a minor age also sets the minor flag, as typed text does; either way he steps away and nothing is kept
            minor = bool(api.minor_age(text))
            until = api.flag_minor('said they were under 18', 'heard', 'said') if minor else api.kid_stop('heard')
            return 451, {'error': 'not kept', 'kid': True, 'where': 'heard', 'until': until, **({'minor': True} if minor else {})}
        now = api.now_ms()
        item = {'id': 'in_' + secrets.token_hex(6), 'at': now, 'text': text}
        with api.LOCK:
            items = self._inbox()[-(INBOX_KEEP - 1):] + [item]
            p = api.dp('inbox.jsonl')
            with open(p + '.tmp', 'w', encoding='utf-8') as f:
                for it in items:
                    f.write(json.dumps(it, ensure_ascii=False) + '\n')
            os.replace(p + '.tmp', p)
        api.broadcast('heard', {**item, 'via': 'notification'})
        api.diary({'kind': 'reply_in', 'chars': len(text), 'at': now})
        return 200, {'ok': True, 'id': item['id']}

    def ack(self, ids):
        if not isinstance(ids, list):
            return 400, {'error': 'ids is a list'}
        with self.api.LOCK:
            have = {it.get('id') for it in self._inbox() if isinstance(it, dict)}
            acked = (self._acked() | {i for i in ids if isinstance(i, str)}) & have
            self.api.write_json(self.api.dp('inbox_ack.json'), {'ids': sorted(acked)})
        return 200, {'ok': True}

    # --- routes -------------------------------------------------------------------------------------------------
    def r_notify(self, h, obj):
        return self.post(obj.get('text'), obj.get('kind'), h.headers)

    def r_reply(self, h, raw):
        if not self.api.alive.lease.token_ok('reply', h.headers.get('X-Taylor-Reply')):
            return 403, {'error': 'only his notification answers here'}
        ctype = (h.headers.get('Content-Type') or '').lower()
        text = None
        try:
            if 'json' in ctype:
                j = json.loads(raw.decode('utf-8'))
                text = j.get('text') if isinstance(j, dict) else None
            else:
                q = urllib.parse.parse_qs(raw.decode('utf-8'), keep_blank_values=True)
                text = (q.get('text') or [None])[0]
        except (ValueError, UnicodeDecodeError):
            return 400, {'error': 'bad body'}
        if not isinstance(text, str):
            return 400, {'error': 'text is needed'}
        return self.reply(text)

    def r_inbox(self, h, q):
        return 200, {'items': self.unread()}

    def r_ack(self, h, obj):
        return self.ack(obj.get('ids'))


def init(api):
    return Notify(api)
