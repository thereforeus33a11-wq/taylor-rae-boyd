"""His Permissions page (A5): what he has on this phone, what's missing, and the exact fix for each. Probes run with
timeouts and are cached 60 s; camera, mic, location and clipboard are probed only while their switch is on, so a probe
never makes Android ask or lights the mic dot. Some things Android won't tell an app (battery unrestricted, display over
other apps, the child-process killer): those show missing until the owner taps "I did this". The freeze detector
(review, M21) watches for Android stopping him: a wall-clock jump over 60 s between two 5 s ticks."""
import os
import re
import shutil
import subprocess
import tempfile
import threading
import time

CACHE_S = 60
FREEZE_JUMP_MS = 60_000
FREEZE_COUNT_MS = 5 * 60_000
DAY_MS = 24 * 3_600_000
TICK_S = 5

# id, group, name, gives, fix, fixKind, confirm
ITEMS = (
    ('termux-api-pkg', 'Basics', 'Termux:API commands', 'every phone sense and hand', 'pkg install termux-api', 'command', False),
    ('termux-api-app', 'Basics', 'Termux:API app', 'every phone sense and hand',
     'Install Termux:API from F-Droid (same source as Termux)', 'android', False),
    ('node', 'Basics', 'Node.js', 'his life when the app is closed', 'pkg install nodejs-lts', 'command', False),
    ('curl', 'Basics', 'curl', 'answering him from a notification; the shade buttons', 'pkg install curl', 'command', False),
    ('runner', 'Closed life', 'His closed life', 'thinking, searching and texting you with the app closed',
     "the switch \"His life when the app's closed\"; Restart if it stopped", 'switch', False),
    ('notify', 'Closed life', 'Notifications from Termux:API', 'his texts to you',
     'Android Settings → Apps → Termux:API → Notifications → Allow (and the same for Termux)', 'android', True),
    ('overlay', 'Closed life', 'Display over other apps', "the Open button and his links opening Chrome while it's closed",
     'Android Settings → Apps → Termux → Display over other apps → Allow', 'android', True),
    ('battery-opt', 'Staying alive', 'Battery: Unrestricted', 'staying alive with the screen off',
     'Android Settings → Apps → Termux → Battery → Unrestricted; the same for Termux:API', 'android', True),
    ('phantom', 'Staying alive', "Android's child-process killer", 'serve.py, his mind and sensors not being killed',
     'Android 14+: Developer options → Disable child process restrictions. Android 12L/13, from a computer: '
     'adb shell device_config set_sync_disabled_for_tests persistent and '
     'adb shell device_config put activity_manager max_phantom_processes 2147483647', 'android', True),
    ('wakelock', 'Staying alive', 'Wake lock', 'keeps the CPU up for him', 'the switch "Keep the phone awake for him"',
     'switch', False),
    ('boot', 'Staying alive', 'Start at boot', 'he comes back after a restart',
     'install Termux:Boot from F-Droid, open it once, then python setup.py --boot', 'command', False),
    ('watchdog', 'Staying alive', 'The watchdog', 'serve.py restarted if Android kills it', 'python setup.py --boot',
     'command', False),
    ('sensors', 'Senses', 'Motion, light, near', 'HELD, LIGHT AND NEAR', 'none needed; off follows the switches', 'switch', False),
    ('battery', 'Senses', 'Battery and heat', 'POWER', 'none', 'switch', False),
    ('location', 'Senses', 'Place', 'PLACE',
     'Android Settings → Apps → Termux:API → Permissions → Location → Allow all the time; location on', 'android', False),
    ('camera', 'Senses', 'Camera when closed', 'stills on pickup',
     'Android Settings → Apps → Termux:API → Permissions → Camera → Allow. Many phones block it with the screen off',
     'android', False),
    ('mic', 'Senses', 'Mic when closed', '6 s listens on pickup',
     'Android Settings → Apps → Termux:API → Permissions → Microphone → Allow', 'android', False),
    ('notif-read', 'Senses', 'Your notifications', 'what lands on your phone (summaries)',
     'Android Settings → Notifications → Device & app notifications (Notification access) → Termux:API', 'android', False),
    ('clipboard', 'Senses', 'Clipboard', 'what you copied', 'none', 'switch', False),
    ('hands', 'Hands', 'Each move', 'buzz, torch, links, share, voice when closed',
     'the switches in "His hands", On your phone', 'switch', False),
    ('brightness', 'Hands', 'Modify system settings for Termux:API', 'his brightness tick',
     'Android Settings → Apps → Termux:API → Modify system settings → Allow', 'android', True),
    ('wallpaper', 'Hands', 'Wallpaper', 'his wallpaper and lock screen ticks',
     'pkg install termux-api, then the ticks in "His hands", On your phone', 'switch', False),
    ('volume', 'Hands', 'Music volume', 'his music volume tick',
     'pkg install termux-api, then the ticks in "His hands", On your phone', 'switch', False),
    ('media', 'Hands', 'Pausing your music', 'not possible through Termux:API', 'comes with the native app later', 'android', False),
)
HAND_CMDS = {'buzz': 'termux-vibrate', 'torch': 'termux-torch', 'show': 'termux-open-url', 'share': 'termux-share',
             'speak': 'termux-media-player', 'ttsFallback': 'termux-tts-speak',
             # (hands slice 1) the phone's settings in his reach
             'wallpaper': 'termux-wallpaper', 'lockScreen': 'termux-wallpaper', 'brightness': 'termux-brightness',
             'volume': 'termux-volume'}

ROUTES = (
    ('GET', '/api/permissions', 'r_list', {}),
    ('POST', '/api/permissions/confirm', 'r_confirm', {}),
    ('POST', '/api/permissions/recheck', 'r_recheck', {}),
)


def clock_words(ms):
    t = time.localtime(ms / 1000)
    h = t.tm_hour % 12 or 12
    return '%d:%02d %s' % (h, t.tm_min, 'AM' if t.tm_hour < 12 else 'PM')


class Perms:
    def __init__(self, api):
        self.api = api
        self.lock = threading.RLock()
        self.cache = None
        self.cache_at = 0.0
        self.prev_wall = None
        self.running = False
        self.thread = None
        self.wake_ran = None
        self.notify_last = None

    def timeout(self):
        try:
            return min(8.0, float(os.environ.get('TAYLOR_PROBE_TIMEOUT_S') or 8))
        except ValueError:
            return 8.0

    def probe(self, args, timeout=None):
        """-> stdout text, or None (missing, failed or hung). Never touches TERMUX.fails."""
        if not shutil.which(args[0]):
            return None
        try:
            # (review, M4) the same built-from-scratch environment as every phone command: never the key
            env = self.api.termux_env() if hasattr(self.api, 'termux_env') else {'PATH': os.environ.get('PATH', '')}
            r = subprocess.run(args, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                               timeout=timeout or self.timeout(), env=env)
        except (subprocess.TimeoutExpired, OSError):
            return None
        return r.stdout.decode('utf-8', 'replace') if r.returncode == 0 else None

    # --- what's on record -----------------------------------------------------------------------------------------
    def _conf(self):
        c = self.api.read_json(self.api.dp('perms.json'))
        return c if isinstance(c, dict) else {}

    def confirm(self, pid):
        if pid not in [i[0] for i in ITEMS if i[6]]:
            return 400, {'error': 'nothing to confirm there'}
        with self.api.LOCK:
            c = self._conf()
            c.setdefault('confirmed', {})[pid] = self.api.now_ms()
            self.api.write_json(self.api.dp('perms.json'), c)
        with self.lock:
            self.cache = None
        return 200, self.view(force=False)

    def recheck(self):
        self.api.TERMUX.fails.clear()
        self.api.alive.supervisor.check_node(force=True)
        with self.lock:
            self.cache = None
        return 200, self.view(force=True)

    # --- the freeze detector (review, M21) ------------------------------------------------------------------------------
    def tick(self, wall_ms=None):
        wall_ms = self.api.now_ms() if wall_ms is None else wall_ms
        prev, self.prev_wall = self.prev_wall, wall_ms
        if prev is None or wall_ms - prev <= FREEZE_JUMP_MS:
            return None
        ev = {'from': int(prev), 'to': int(wall_ms)}
        self.api.add_events([{'kind': 'frozen', 'ts': wall_ms, 'ttlClass': 'party', 'source': 'house', 'data': ev}])
        self.api.alive.lease.note_frozen(prev, wall_ms)
        self.api.diary({'kind': 'frozen', **ev})
        return ev

    def last_freeze(self, now=None):
        now = self.api.now_ms() if now is None else now
        fr = [f for f in self.api.alive.lease.frozen()
              if isinstance(f, dict) and now - int(f.get('to') or 0) <= DAY_MS and int(f['to']) - int(f['from']) > FREEZE_COUNT_MS]
        return fr[-1] if fr else None

    def _loop(self):
        while self.running:
            try:
                self.tick()
            except Exception:
                pass
            time.sleep(TICK_S)

    def start(self):
        if self.thread is not None:
            return
        self.running = True
        self.thread = threading.Thread(target=self._loop, daemon=True)
        self.thread.start()

    def stop(self):
        self.running = False

    # --- the probes ------------------------------------------------------------------------------------------------
    def _probes(self, force=False):
        api = self.api
        h = api.load_house()
        se = h.get('senses') or {}
        sw = h.get('switches') or {}
        closed = h.get('closed') or {}
        worked = api.alive.senses.worked
        out = {}

        def put(pid, state, detail=''):
            out[pid] = (state, detail)

        jobs = {}

        def job(name, fn):
            t = threading.Thread(target=lambda: jobs.__setitem__(name, fn()), daemon=True)
            t.start()
            return t

        threads = [job('battery', lambda: self.probe(['termux-battery-status'])),
                   job('sensors', lambda: self.probe(['termux-sensor', '-l']) if any(se.get(k) == 'on' for k in ('motion', 'light', 'near')) else '')]
        if se.get('place') == 'on':
            threads.append(job('location', lambda: self.probe(['termux-location', '-p', 'network', '-r', 'last'], 10)))
        if se.get('camClosed') == 'on':
            threads.append(job('camera', self._camera_probe))
        if se.get('micClosed') == 'on':
            threads.append(job('mic', self._mic_probe))
        if se.get('clipboard') == 'on':
            threads.append(job('clipboard', lambda: self.probe(['termux-clipboard-get'])))
        if h.get('notifications', {}).get('enabled'):
            threads.append(job('notif-read', lambda: self.probe(['termux-notification-list'])))
        if closed.get('texts') != 'off' and (force or self.notify_last is None):
            # (review, S12) only when the page opens and on Check again: a probe notification each minute would be noise
            threads.append(job('notify', self._notify_probe))
        for t in threads:
            t.join(self.timeout() + 12)

        put('termux-api-pkg', 'granted' if shutil.which('termux-battery-status') else 'missing')
        b = jobs.get('battery')
        put('termux-api-app', 'granted' if b and '{' in b else 'missing',
            '' if b else ("Termux:API didn't answer in 8 s" if shutil.which('termux-battery-status') else ''))
        node = api.alive.supervisor.check_node()
        if node['major'] >= 20:
            put('node', 'granted', node.get('version') or '')
        else:
            put('node', 'missing', 'this phone has %s; he needs 20 or later' % node['version'] if node.get('version') else '')
        put('curl', 'granted' if shutil.which('curl') else 'missing')
        rv = api.alive.supervisor.view()
        if closed.get('life') == 'off':
            put('runner', 'off')
        elif rv['state'] == 'stopped':
            put('runner', 'missing', 'His closed life stopped' + (': ' + rv['lastErr'] if rv['lastErr'] else ''))
        elif rv['state'] in ('no node', 'identity', 'setup', 'no key'):
            put('runner', 'missing', {'no node': 'needs Node.js 20 or later', 'identity': 'waits for you to accept his identity file',
                                      'setup': 'waits for you to finish setup', 'no key': 'no Venice key'}[rv['state']])
        else:
            # (verify fix) past the owner's day cap his own closed moments are done till midnight: the row says so
            sp = getattr(api.alive, 'spend', None)
            capped = False
            try:
                capped = sp is not None and sp.today('runner') >= sp.cap()
            except Exception:
                capped = False
            if capped:
                put('runner', 'granted', "today's spend cap reached (%.2f USD)" % sp.cap())
            else:
                put('runner', 'granted', 'running now' if rv['state'] == 'running' else 'waits while the app is open')
        if closed.get('texts') == 'off':
            put('notify', 'off')
        else:
            n = jobs['notify'] if 'notify' in jobs else self.notify_last
            self.notify_last = n
            put('notify', 'granted' if n == 'listed' else 'missing',
                '' if n == 'listed' else 'Android may be blocking it' if n == 'sent' else 'termux-notification did not run')
        put('overlay', 'missing')
        put('battery-opt', 'missing')
        put('phantom', 'missing')
        aw = (h.get('awake') or {}).get('wakeLock')
        put('wakelock', 'off' if aw == 'off' else 'granted' if self.wake_ran else 'missing',
            '' if aw == 'off' or self.wake_ran else 'termux-wake-lock did not run')
        home = os.path.expanduser('~')
        put('boot', 'granted' if os.path.exists(os.path.join(home, '.termux', 'boot', 'taylor')) else 'missing')
        put('watchdog', 'granted' if os.path.exists(os.path.join(home, '.termux', 'taylor-watchdog.sh')) else 'missing')
        if not any(se.get(k) == 'on' for k in ('motion', 'light', 'near')):
            put('sensors', 'off')
        else:
            s = jobs.get('sensors') or ''
            ok = bool(s) and re.search(r'accel', s, re.I)
            if ok and worked.get('motion') is False:
                put('sensors', 'missing', 'the sensors answered empty: this phone may stop them in the background')
            else:
                put('sensors', 'granted' if ok else 'missing')
        if se.get('battery') != 'on' and se.get('heat') != 'on':
            put('battery', 'off')
        else:
            put('battery', 'granted' if b and 'temperature' in b else 'missing')
        if se.get('place') != 'on':
            put('location', 'off')
        else:
            loc = jobs.get('location') or ''
            put('location', 'granted' if 'latitude' in loc else 'missing')
        if se.get('camClosed') != 'on':
            put('camera', 'off')
        else:
            c = jobs.get('camera')
            put('camera', 'granted' if c == 'ok' else 'missing', 'works only while open' if c == 'empty' else '')
        if se.get('micClosed') != 'on':
            put('mic', 'off')
        else:
            put('mic', 'granted' if jobs.get('mic') == 'ok' else 'missing')
        if not h.get('notifications', {}).get('enabled'):
            put('notif-read', 'off')
        else:
            put('notif-read', 'granted' if jobs.get('notif-read') is not None else 'missing')
        if se.get('clipboard') != 'on':
            put('clipboard', 'off')
        else:
            c = jobs.get('clipboard')
            put('clipboard', 'granted' if c and c.strip() else 'missing', '' if c and c.strip() else 'works only while open')
        if sw.get('hands') != 'on':
            put('hands', 'off')
        else:
            pa = (h.get('hands') or {}).get('phoneAllowed') or {}
            lack = [k for k, cmd in HAND_CMDS.items() if pa.get(k) is True and not shutil.which(cmd)]
            put('hands', 'missing' if lack else 'granted', ('not on this phone: ' + ', '.join(lack)) if lack else '')
        put('media', 'missing', 'comes with the native app later')
        self._phoneset_rows(h, sw, put)
        return out

    def _phoneset_rows(self, h, sw, put):
        """(hands slice 1) the phone's settings: off unless Hands is on and the row's tick is; the command missing is
        missing; brightness is a confirm item (Android won't tell an app whether Termux:API may write settings), probed
        by `settings get system screen_brightness` for its detail."""
        pa = (h.get('hands') or {}).get('phoneAllowed') or {}
        on = sw.get('hands') == 'on'
        if not on or pa.get('brightness') is not True:
            put('brightness', 'off')
        elif not shutil.which('termux-brightness'):
            put('brightness', 'missing', 'not on this phone: termux-brightness')
        else:
            got = (self.probe(['settings', 'get', 'system', 'screen_brightness']) or '').strip()
            put('brightness', 'missing', ('the screen reads %s of 255; ' % got if got.isdigit() else '') +
                "Android won't say whether Termux:API may change it")
        if not on or not (pa.get('wallpaper') is True or pa.get('lockScreen') is True):
            put('wallpaper', 'off')
        else:
            put('wallpaper', 'granted' if shutil.which('termux-wallpaper') else 'missing',
                '' if shutil.which('termux-wallpaper') else 'not on this phone: termux-wallpaper')
        if not on or pa.get('volume') is not True:
            put('volume', 'off')
        else:
            m = self.probe(['termux-volume'])
            put('volume', 'granted' if m and 'music' in m else 'missing',
                '' if m and 'music' in m else "termux-volume didn't answer")

    def _notify_probe(self):
        if not shutil.which('termux-notification'):
            return None
        if self.probe(['termux-notification', '--id', 'taylor-probe', '--title', "Taylor's house",
                       '--content', 'Checking notifications', '--priority', 'low']) is None:
            return None
        lst = self.probe(['termux-notification-list'])
        self.probe(['termux-notification-remove', 'taylor-probe'])
        return 'listed' if lst and 'taylor-probe' in lst else 'sent'

    def _camera_probe(self):
        if self.probe(['termux-camera-info']) is None:
            return None
        d = self.api.dp('tmp')
        os.makedirs(d, exist_ok=True)
        fd, p = tempfile.mkstemp(suffix='.jpg', dir=d)
        os.close(fd)
        os.remove(p)
        try:
            self.probe(['termux-camera-photo', '-c', '1', p], 15)
            n = os.path.getsize(p) if os.path.exists(p) else 0
        finally:
            if os.path.exists(p):
                os.remove(p)
        return 'ok' if n > 0 else 'empty'

    def _mic_probe(self):
        d = self.api.dp('tmp')
        os.makedirs(d, exist_ok=True)
        fd, p = tempfile.mkstemp(suffix='.m4a', dir=d)
        os.close(fd)
        os.remove(p)
        try:
            if self.probe(['termux-microphone-record', '-f', p, '-l', '1']) is None:
                return None
            time.sleep(1.5)
            self.probe(['termux-microphone-record', '-q'])
            return 'ok' if os.path.exists(p) else None
        finally:
            if os.path.exists(p):
                os.remove(p)

    def view(self, force=False):
        with self.lock:
            if force or self.cache is None or time.time() - self.cache_at > CACHE_S:
                self.cache, self.cache_at = self._probes(force or self.cache is None), time.time()
            got = dict(self.cache)
        conf = self._conf().get('confirmed') or {}
        fr = self.last_freeze()
        items = []
        for pid, group, name, gives, fix, kind, confirm in ITEMS:
            state, detail = got.get(pid, ('missing', ''))
            confirmed = bool(confirm and pid in conf)
            if confirmed and state == 'missing':
                state, detail = 'granted', 'you said'
            if pid == 'battery-opt' and fr:
                mins = max(1, round((fr['to'] - fr['from']) / 60_000))
                state, detail = 'missing', 'Android froze him for %d min at %s' % (mins, clock_words(fr['from']))
            it = {'id': pid, 'group': group, 'name': name, 'state': state, 'gives': gives, 'fix': fix,
                  'fixKind': kind, 'confirm': bool(confirm), 'confirmed': confirmed, 'detail': detail}
            if pid == 'runner':
                # the supervisor's state is read live (the probes are cached): the Restart button follows it
                it['restart'] = self.api.alive.supervisor.view()['state'] == 'stopped'
            items.append(it)
        return {'at': self.api.now_ms(), 'items': items}

    def r_list(self, h, q):
        return 200, self.view()

    def r_confirm(self, h, obj):
        return self.confirm(obj.get('id'))

    def r_recheck(self, h, obj):
        return self.recheck()


def init(api):
    return Perms(api)
