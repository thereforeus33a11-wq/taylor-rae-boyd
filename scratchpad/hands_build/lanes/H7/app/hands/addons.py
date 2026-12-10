"""His add-ons (the workshop's store; H7, then H16 adds save and put up as routes, H19 the fetch).

data/addons/index.json holds one entry per add-on:
    {id: {kind, name, from, v, versions, live, waiting, slot, lastError, changed, why, by, removed}}
and data/addons/<id>/vNNNN.js each version's code, as he saved it. Limits: 12 add-ons (removed ones not counted), 16 KB
of code each, the last 50 versions kept (the version in use always among them), a removed add-on kept 30 days (then it
and its folder are gone), up to 3 widgets live in his corner, one theme worn at a time.

Routes (the gate in serve.py checks the pairing first):
    GET  /api/addons            -> {index}
    GET  /api/addons/source     ?id&v -> {id, v, code}
    POST /api/addons/owner      {op: off | back | remove | restore | approve | decline, id} -> {index, fact?}
The owner's route answers the fact his page tells him ({key, fills} from js/hands_words.js; the server writes no
words), and the same {index, fact} goes out as the SSE event `addons`.

all_off(by) turns every live add-on off and keeps it on his bench (Reset to plain calls it, H15). save() and
put_up() are the store's side of H16's routes; they hold every limit here so the routes stay thin. Nothing here reads
or writes the owner's house."""
import json
import os
import re
import shutil
import threading

ROUTES = (
    ('GET', '/api/addons', 'r_index', {'pair': True}),
    ('GET', '/api/addons/source', 'r_source', {'pair': True}),
    ('POST', '/api/addons/owner', 'r_owner', {'pair': True}),
)

KINDS = ('widget', 'tool', 'theme')
MAX_ADDONS = 12
MAX_CODE = 16 * 1024            # bytes of UTF-8
MAX_VERSIONS = 50
REMOVED_KEEP_MS = 30 * 24 * 3600_000
CORNER_MAX = 3                  # live widgets in his corner
NAME_MAX = 40
WHY_MAX = 200
ERROR_MAX = 200
OPS = ('off', 'back', 'remove', 'restore', 'approve', 'decline')
ID_RE = re.compile(r'^[a-z0-9][a-z0-9-]{0,39}$')
_CTRL = re.compile('[\u0000-\u001f\u007f-\u009f​-‏‪-‮⁦-⁩﻿]')


def clean(text, n):
    """Plain one-line text: control and direction characters out, whitespace folded, cut to n."""
    t = _CTRL.sub(' ', str(text if text is not None else ''))
    t = re.sub(r'\s+', ' ', t).strip()
    return t[:n]


def vfile(v):
    return 'v%04d.js' % int(v)


class Addons:
    def __init__(self, ctx):
        self.ctx = ctx
        self._lock = threading.RLock()

    # --- the place --------------------------------------------------------------------------------------------------
    def _dir(self, *p):
        return self.ctx.dp('addons', *p)

    def _now(self, now=None):
        return int(now if now is not None else self.ctx.now_ms())

    def _write(self, path, data):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = '%s.%d.tmp' % (path, threading.get_ident())
        with open(tmp, 'wb') as f:
            f.write(data)
        os.replace(tmp, path)

    def _load(self):
        try:
            with open(self._dir('index.json'), encoding='utf-8') as f:
                obj = json.load(f)
        except (OSError, ValueError):
            return {}
        if not isinstance(obj, dict):
            return {}
        return {k: v for k, v in obj.items() if ID_RE.match(str(k)) and isinstance(v, dict) and v.get('kind') in KINDS}

    def _save(self, idx):
        self._write(self._dir('index.json'), json.dumps(idx, ensure_ascii=False, indent=1).encode('utf-8'))

    def _purge(self, idx, now):
        """Removed more than 30 days ago: gone, with its folder."""
        gone = [k for k, e in idx.items() if e.get('removed') and now - int(e['removed']) >= REMOVED_KEEP_MS]
        for k in gone:
            idx.pop(k, None)
            folder = self._dir(k)
            if os.path.isdir(folder) and os.path.dirname(os.path.abspath(folder)) == os.path.abspath(self._dir()):
                shutil.rmtree(folder, ignore_errors=True)
        return bool(gone)

    def _read(self, now=None):
        idx = self._load()
        if self._purge(idx, self._now(now)):
            self._save(idx)
        return idx

    # --- reading ----------------------------------------------------------------------------------------------------
    def index(self, now=None):
        with self._lock:
            return json.loads(json.dumps(self._read(now)))

    def source(self, aid, v=None):
        """One version's code (the one in use when v is None), or None."""
        with self._lock:
            e = self._read().get(str(aid))
            if not e:
                return None
            v = e.get('v') if v is None else v
            try:
                v = int(v)
            except (TypeError, ValueError):
                return None
            if v not in (e.get('versions') or []):
                return None
            try:
                with open(self._dir(aid, vfile(v)), encoding='utf-8') as f:
                    return f.read()
            except OSError:
                return None

    def live_widgets(self, idx=None):
        idx = self._read() if idx is None else idx
        return [k for k, e in idx.items() if e.get('kind') == 'widget' and e.get('live') and not e.get('removed')]

    def worn_theme(self, idx=None):
        """The id of the theme he wears (live, not removed), or None: what a theme apply's `theme:<id>` must name."""
        idx = self._read() if idx is None else idx
        for k, e in idx.items():
            if e.get('kind') == 'theme' and e.get('live') and not e.get('removed'):
                return k
        return None

    # --- the store's side of H16's save and put up ------------------------------------------------------------------
    def save(self, aid, kind, name, code, why='', frm=None, by='him', now=None):
        """A new version of an add-on (a new add-on when the id is new) -> {v} or {refused, reason}. Never goes live."""
        aid = str(aid or '')
        if not ID_RE.match(aid):
            return {'refused': True, 'reason': 'id'}
        if kind not in KINDS:
            return {'refused': True, 'reason': 'kind'}
        if not isinstance(code, str):
            return {'refused': True, 'reason': 'code'}
        if len(code.encode('utf-8')) > MAX_CODE:
            return {'refused': True, 'reason': 'size'}
        name = clean(name, NAME_MAX)
        if not name:
            return {'refused': True, 'reason': 'name'}
        now = self._now(now)
        with self._lock:
            idx = self._read(now)
            e = idx.get(aid)
            if e and e.get('removed'):
                return {'refused': True, 'reason': 'removed'}
            if e and e.get('kind') != kind:
                return {'refused': True, 'reason': 'kind'}
            if not e and sum(1 for x in idx.values() if not x.get('removed')) >= MAX_ADDONS:
                return {'refused': True, 'reason': 'count'}
            versions = list((e or {}).get('versions') or [])
            v = (max(versions) if versions else 0) + 1
            self._write(self._dir(aid, vfile(v)), code.encode('utf-8'))
            versions.append(v)
            keep = (e or {}).get('v')
            while len(versions) > MAX_VERSIONS:
                old = next((x for x in versions if x != keep), None)
                if old is None:
                    break
                versions.remove(old)
                try:
                    os.remove(self._dir(aid, vfile(old)))
                except OSError:
                    pass
            e = dict(e or {'kind': kind, 'live': False, 'waiting': False, 'slot': None, 'removed': None,
                           'from': clean(frm, NAME_MAX) or None})
            e.update({'name': name, 'v': v, 'versions': versions, 'lastError': None, 'changed': now,
                      'why': clean(why, WHY_MAX), 'by': by})
            idx[aid] = e
            self._save(idx)
            return {'v': v}

    def put_up(self, aid, up, ask=False, now=None):
        """Put up (or take down) -> {live}, {waiting} or {refused, reason}. ask: the owner wants to see it first."""
        now = self._now(now)
        with self._lock:
            idx = self._read(now)
            e = idx.get(str(aid))
            if not e or e.get('removed'):
                return {'refused': True, 'reason': 'missing'}
            if not up:
                e.update({'live': False, 'waiting': False, 'changed': now})
                self._save(idx)
                return {'live': False}
            if e.get('kind') == 'widget' and not e.get('live') and len(self.live_widgets(idx)) >= CORNER_MAX:
                return {'refused': True, 'reason': 'corner'}
            if ask:
                e.update({'waiting': True, 'changed': now})
                self._save(idx)
                return {'waiting': True}
            self._go_live(idx, str(aid), now)
            self._save(idx)
            return {'live': True}

    def _go_live(self, idx, aid, now):
        e = idx[aid]
        if e.get('kind') == 'theme':            # one theme worn at a time
            for k, o in idx.items():
                if k != aid and o.get('kind') == 'theme' and o.get('live'):
                    o.update({'live': False, 'changed': now})
        if e.get('kind') == 'widget' and not e.get('slot'):
            used = {o.get('slot') for o in idx.values() if o.get('kind') == 'widget' and o.get('live')}
            e['slot'] = next((s for s in range(1, CORNER_MAX + 1) if s not in used), None)
        e.update({'live': True, 'waiting': False, 'changed': now})

    def set_error(self, aid, msg, now=None):
        """The last error his Try or his corner saw (one plain line), or None once it runs clean."""
        with self._lock:
            idx = self._read(now)
            e = idx.get(str(aid))
            if not e:
                return False
            e['lastError'] = clean(msg, ERROR_MAX) or None
            self._save(idx)
            return True

    # --- the owner --------------------------------------------------------------------------------------------------
    def all_off(self, by='owner', now=None):
        """Every live add-on off, kept on his bench (Reset to plain). -> the ids turned off."""
        now = self._now(now)
        with self._lock:
            idx = self._read(now)
            off = [k for k, e in idx.items() if e.get('live')]
            for k in off:
                idx[k].update({'live': False, 'changed': now})
            if off:
                self._save(idx)
        if off:
            self.ctx.diary({'kind': 'addon', 'op': 'all_off', 'ids': off, 'by': str(by)[:20], 'at': now})
            self._broadcast(None)
        return off

    def owner(self, op, aid, now=None):
        """The owner's op -> (code, {index, fact?}) or (4xx, {error})."""
        if op not in OPS:
            return 400, {'error': 'op is off, back, remove, restore, approve or decline'}
        aid = str(aid or '')
        now = self._now(now)
        with self._lock:
            idx = self._read(now)
            e = idx.get(aid)
            if not e:
                return 404, {'error': 'no such add-on'}
            fills = {'kind': e.get('kind'), 'name': e.get('name') or ''}
            key = None
            if op == 'off':
                e.update({'live': False, 'waiting': False})
                key = 'addon_off'
            elif op == 'back':
                older = [x for x in (e.get('versions') or []) if x < int(e.get('v') or 0)]
                if not older:
                    return 409, {'error': 'no earlier version'}
                e['v'] = max(older)
                e['lastError'] = None
                key = 'addon_back'
            elif op == 'remove':
                if e.get('removed'):
                    return 409, {'error': 'already removed'}
                e.update({'live': False, 'waiting': False, 'removed': now})
                key = 'addon_remove'
            elif op == 'restore':
                if not e.get('removed'):
                    return 409, {'error': 'not removed'}
                if sum(1 for x in idx.values() if not x.get('removed')) >= MAX_ADDONS:
                    return 409, {'error': 'twelve add-ons already'}
                e['removed'] = None
            elif op == 'approve':
                if not e.get('waiting'):
                    return 409, {'error': 'not waiting'}
                if e.get('kind') == 'widget' and len(self.live_widgets(idx)) >= CORNER_MAX:
                    return 409, {'error': 'his corner holds three'}
                self._go_live(idx, aid, now)
                key = 'addon_ok'
            elif op == 'decline':
                if not e.get('waiting'):
                    return 409, {'error': 'not waiting'}
                e['waiting'] = False
                key = 'addon_no'
            e['changed'] = now
            self._save(idx)
            index = json.loads(json.dumps(idx))
        fact = {'key': key, 'fills': fills} if key else None
        self.ctx.diary({'kind': 'addon', 'op': op, 'id': aid, 'v': e.get('v'), 'by': 'owner', 'at': now})
        self._broadcast(fact, index)
        out = {'index': index}
        if fact:
            out['fact'] = fact
        return 200, out

    def _broadcast(self, fact, index=None):
        data = {'index': self.index() if index is None else index}
        if fact:
            data['fact'] = fact
        try:
            self.ctx.broadcast('addons', data)
        except Exception:
            pass

    # --- routes -----------------------------------------------------------------------------------------------------
    def r_index(self, h, q):
        return 200, {'index': self.index()}

    def r_source(self, h, q):
        aid = (q.get('id') or [''])[0]
        v = (q.get('v') or [None])[0]
        code = self.source(aid, v)
        if code is None:
            return 404, {'error': 'no such version'}
        e = self.index().get(aid) or {}
        return 200, {'id': aid, 'v': int(v) if v not in (None, '') else e.get('v'), 'code': code}

    def r_owner(self, h, obj):
        return self.owner(obj.get('op'), obj.get('id'))


def init(ctx):
    return Addons(ctx)
