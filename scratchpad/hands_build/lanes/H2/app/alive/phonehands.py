"""His hands on the phone (A4): buzz, torch, show (a link of his own finds in their Chrome), share, and his voice out of
the speaker with the app closed. The owner's master switch (switches.hands, off by default) and a tick per move
(house.hands.phoneAllowed) decide; the fixed line reads every word and every link; quiet hours hold for anything that
makes a sound or a light; the Safety item handsLimits caps each move per hour and turns the torch off after a minute."""
import json
import os
import re
import tempfile
import threading
import time
import urllib.parse

FIND_KEEP_MS = 24 * 3_600_000
FINDS_MAX = 300
SHARE_MAX = 500
TORCH_S = 60
SPOKE_STOP_MS = 120_000     # Hands off or a pause stops his voice out of the speaker only if he spoke this recently
PER_HOUR = {'buzz': 6, 'torch': 4, 'show': 6, 'share': 6}
MOVES = ('buzz', 'torch', 'show', 'share')
URL_RE = re.compile(r'https?://[^\s<>"\')\]]+', re.I)

ROUTES = (
    ('POST', '/api/hand', 'r_hand', {'fenced': True}),
    ('POST', '/api/speak-closed', 'r_speak', {'fenced': True}),
)


def norm_url(u):
    try:
        p = urllib.parse.urlparse(str(u).strip())
    except ValueError:
        return None
    if p.scheme not in ('http', 'https') or not p.hostname:
        return None
    return urllib.parse.urlunparse((p.scheme, p.netloc.lower(), p.path or '/', p.params, p.query, ''))


class Hands:
    def __init__(self, api):
        self.api = api
        self.lock = threading.RLock()
        self.used = {}              # move -> [ms, ...] in the last hour
        self.torch_timer = None
        self.lit = False            # the torch is on because he turned it on (never the owner's own torch)
        self.spoke_at = 0           # when his voice last went out of the speaker (termux-media-player)

    # --- his finds: the 24 h record of links that came back to him (review, M14) -----------------------------------------
    def _finds(self):
        f = self.api.read_json(self.api.dp('finds.json'))
        items = f.get('items') if isinstance(f, dict) else None
        now = self.api.now_ms()
        return [x for x in (items or []) if isinstance(x, dict) and isinstance(x.get('url'), str)
                and now - int(x.get('at') or 0) <= FIND_KEEP_MS]

    def record_find(self, url, title='', text=''):
        u = norm_url(url)
        if not u:
            return False
        title, text = str(title or '')[:300], str(text or '')[:4000]
        # the fixed line: a find whose words cross it is kept as a mark only (never the words), so showing it is refused
        rec = {'url': u, 'title': title, 'text': text, 'at': self.api.now_ms()}
        if self.api.kid_hit('%s\n%s' % (title, text)) or self.api.minor_age(title):
            rec = {'url': u, 'kid': True, 'at': rec['at']}
        with self.api.LOCK:
            items = [x for x in self._finds() if x['url'] != u]
            items.append(rec)
            self.api.write_json(self.api.dp('finds.json'), {'items': items[-FINDS_MAX:]})
        return True

    def record_search(self, results, reply_text=''):
        """A search answer: Venice's results (title, url, content), and any link in the reply itself."""
        n = 0
        for r in results or []:
            if isinstance(r, dict) and r.get('url'):
                n += self.record_find(r['url'], r.get('title') or '', r.get('content') or r.get('text') or '')
        for m in URL_RE.finditer(reply_text or ''):
            n += self.record_find(m.group(0).rstrip('.,;:!?'), '', '')
        return n

    def find(self, url):
        u = norm_url(url)
        for x in self._finds():
            if x['url'] == u:
                return x
        return None

    # --- the gates ----------------------------------------------------------------------------------------------
    def _limit(self, house, what, now):
        if not self.api.safety_on(house, 'handsLimits'):
            return True
        cap = PER_HOUR.get(what)
        if cap is None:
            return True
        with self.lock:
            u = [t for t in self.used.get(what, []) if now - t < 3_600_000]
            self.used[what] = u
            return len(u) < cap

    def _took(self, what, now):
        with self.lock:
            self.used.setdefault(what, []).append(now)

    def allowed(self, house, what):
        if (house.get('switches') or {}).get('hands') != 'on':
            return False
        pa = ((house.get('hands') or {}).get('phoneAllowed') or {})
        return pa.get(what) is True

    def hand(self, what, arg, headers=None):
        api = self.api
        house = api.load_house()
        if (house.get('switches') or {}).get('mind') == 'paused':
            return 423, {'error': 'paused'}
        if what not in MOVES:
            return 400, {'error': 'what is buzz, torch, show or share'}
        if not self.allowed(house, what):
            return 423, {'error': 'hands off', 'why': 'off'}
        ks = api.kid_state()
        if ks:
            return 451, {'error': 'stepped away', 'kid': True, 'until': ks['until']}
        arg = str(arg if arg is not None else '').strip()
        if api.kid_hit(arg):
            return 451, {'error': 'not done', 'kid': True, 'where': 'hand', 'until': api.kid_stop('hand')}
        if what == 'show':
            f = self.find(arg)
            if not f:
                return 403, {'error': 'not his find', 'why': 'not his find'}
            host = urllib.parse.urlparse(f['url']).hostname or ''
            if not api.public_host(host):
                return 403, {'error': 'not a public address', 'why': 'private'}
            if f.get('kid') or api.kid_blocked(f['url']) or api.kid_hit('%s\n%s' % (f.get('title') or '', f.get('text') or '')) \
                    or api.minor_age(f.get('title') or ''):
                return 451, {'error': 'not done', 'kid': True, 'where': 'hand', 'until': api.kid_stop('hand')}
            if api.safety_on(house, 'privacy') and api.private_block(f['url']) is not None:
                return 403, {'error': 'their business stays off the web', 'private': True, 'why': 'private'}
            arg = f['url']
        if what == 'share':
            if not arg:
                return 400, {'error': 'nothing to share'}
            arg = arg[:SHARE_MAX]
            if api.safety_on(house, 'privacy') and api.private_block(arg) is not None:
                return 403, {'error': 'their business stays off the web', 'private': True, 'why': 'private'}
        if what in ('buzz', 'torch') and api.quiet_now(house, api.now_ms()):
            return 423, {'error': 'quiet', 'why': 'quiet'}
        now = api.now_ms()
        if what == 'torch' and arg == 'off':
            pass                    # turning it off is never capped
        elif not self._limit(house, what, now):
            return 429, {'error': 'hands limit', 'why': 'limit', 'perHour': PER_HOUR[what]}
        ok = self._run(what, arg)
        if not ok:
            return 502, {'error': 'the phone did not do it', 'why': 'failed'}
        if not (what == 'torch' and arg == 'off'):
            self._took(what, now)
        api.diary({'kind': 'hand', 'what': what, 'at': now})
        return 200, {'ok': True}

    def _run(self, what, arg):
        T = self.api.TERMUX
        if what == 'buzz':
            if arg not in ('short', 'long', 'twice'):
                arg = 'short'
            if arg == 'twice':
                a = T.run(['termux-vibrate', '-d', '120'])
                time.sleep(0.25)
                return a is not None and T.run(['termux-vibrate', '-d', '120']) is not None
            return T.run(['termux-vibrate', '-d', '450' if arg == 'long' else '120']) is not None
        if what == 'torch':
            on = arg != 'off'
            r = T.run(['termux-torch', 'on' if on else 'off'])
            if r is not None:
                with self.lock:
                    self.lit = on
            # (Safety, handsLimits) the torch goes off by itself after a minute unless the owner turned the limits off
            if r is not None and on and self.api.safety_on(self.api.load_house(), 'handsLimits'):
                self._torch_off_later()
            return r is not None
        if what == 'show':
            return T.run(['termux-open-url', arg]) is not None
        if what == 'share':
            return T.run(['termux-share', '-a', 'send'], input=arg.encode('utf-8')) is not None
        return False

    def _torch_off_later(self):
        with self.lock:
            if self.torch_timer:
                self.torch_timer.cancel()
            t = threading.Timer(float(os.environ.get('TAYLOR_TORCH_S') or TORCH_S), self.torch_off)
            t.daemon = True
            self.torch_timer = t
            t.start()

    def torch_off(self):
        self.api.TERMUX.run(['termux-torch', 'off'])
        with self.lock:
            self.torch_timer = None
            self.lit = False

    def torch_off_if_lit(self):
        """(hands slice 1) Hands off or a pause: the torch he lit goes off at once; one he didn't light is left alone."""
        with self.lock:
            lit = self.lit
            if self.torch_timer:
                self.torch_timer.cancel()
                self.torch_timer = None
        if lit:
            self.torch_off()
        return lit

    def media_stop_if_spoke(self):
        """(hands slice 1) Hands off or a pause: his voice out of the speaker stops, if it went out in the last two
        minutes (otherwise whatever is playing is the owner's)."""
        with self.lock:
            spoke = self.spoke_at and self.api.now_ms() - self.spoke_at < SPOKE_STOP_MS
            if spoke:
                self.spoke_at = 0
        if spoke:
            self.api.TERMUX.run(['termux-media-player', 'stop'])
        return bool(spoke)

    # --- his voice with the app closed ----------------------------------------------------------------------------
    def speak(self, text, headers):
        api = self.api
        house = api.load_house()
        sw = house.get('switches') or {}
        if sw.get('mind') == 'paused':
            return 423, {'error': 'paused'}
        if sw.get('voice') == 'off':
            return 423, {'error': 'voice off'}
        if not self.allowed(house, 'speak'):
            return 423, {'error': 'hands off', 'why': 'off'}
        if not api.alive.lease.is_runner(headers):
            return 403, {'error': 'his closed life speaks here'}
        ks = api.kid_state()
        if ks:
            return 451, {'error': 'stepped away', 'kid': True, 'until': ks['until']}
        text = str(text or '').strip()[:1000]
        if not text:
            return 400, {'error': 'nothing to say'}
        if api.kid_hit(text):
            return 451, {'error': 'not said', 'kid': True, 'where': 'speech', 'until': api.kid_stop('speech')}
        if api.quiet_now(house, api.now_ms()):
            return 423, {'error': 'quiet', 'why': 'quiet'}
        gate = api.alive.spend.gate('runner', headers, house)
        if gate:
            return 429, gate
        st = api.settings_get() or {}
        body = {'model': 'tts-kokoro', 'voice': st.get('voice') or 'am_puck', 'input': text, 'response_format': 'mp3',
                'speed': st.get('speed') or 1.0}
        code, data, _ = api.venice_post('/audio/speech', body, timeout=60)
        if code == 200 and data:
            api.alive.spend.settle_speech('runner', len(text))
            d = api.dp('tmp')
            os.makedirs(d, exist_ok=True)
            fd, p = tempfile.mkstemp(suffix='.mp3', dir=d)
            with os.fdopen(fd, 'wb') as f:
                f.write(data)
            ok = api.TERMUX.run(['termux-media-player', 'play', p]) is not None
            if ok:
                with self.lock:
                    self.spoke_at = api.now_ms()
            # the file goes once it has played (termux-media-player plays in the background)
            t = threading.Timer(min(120.0, 5 + len(text) / 12.0), lambda: os.path.exists(p) and os.remove(p))
            t.daemon = True
            t.start()
            if ok:
                api.diary({'kind': 'hand', 'what': 'speak', 'at': api.now_ms()})
                return 200, {'ok': True}
        pa = ((house.get('hands') or {}).get('phoneAllowed') or {})
        if pa.get('ttsFallback') is True and api.TERMUX.run(['termux-tts-speak'], input=text.encode('utf-8')) is not None:
            api.diary({'kind': 'hand', 'what': 'speak', 'via': 'tts', 'at': api.now_ms()})
            return 200, {'ok': True, 'via': 'tts'}
        return 502, {'error': 'no voice came back'}

    def r_hand(self, h, obj):
        return self.hand(obj.get('what'), obj.get('arg'), h.headers)

    def r_speak(self, h, obj):
        return self.speak(obj.get('text'), h.headers)

    def stop(self):
        with self.lock:
            if self.torch_timer:
                self.torch_timer.cancel()
                self.torch_timer = None


def init(api):
    return Hands(api)
