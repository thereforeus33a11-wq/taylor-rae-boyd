#!/usr/bin/env python3
"""Taylor live: the small local server that runs on your phone (Termux) or a computer.

It serves this folder to the browser, keeps his records in data/, and forwards his thinking, voice and hearing
calls to Venice. Your Venice key stays on this device, in venice_key.txt next to this file (or the
VENICE_API_KEY environment variable). It is never sent to the browser, never logged, never written anywhere.

    python serve.py              then open http://localhost:8765 in Chrome on the same device
    python serve.py --port 9000
    python serve.py --data DIR --persona FILE      (tests use scratch copies)
    python serve.py --put-back data/set_aside/FOLDER   (server stopped: brings a set-aside era back, then exits)
    python serve.py --pair       six words for Settings, His hands, Pair this page (in the Termux window; 30 minutes)
    python serve.py --unpair     forgets every paired page

Only plain Python 3 is needed (no packages). Termux:API commands are used only when they are installed, always with
a timeout, and everything works without them.

What leaves the phone: his brain/voice/hearing calls to Venice (/api/chat, /api/speech, /api/transcribe, and with the
app closed his phone camera's look and his voice out of the speaker, when the owner turned those on) and the public
pages he reads (/api/fetch). Nothing else. A web search or a page he goes after never carries your name, your
people's names, your work, your town or anything else memory.json holds about you, unless your latest words asked for
that lookup (the same rule as js/guards.js; a held one gets a 403 and a line in the diary, and goes nowhere).

Start-up order (restore first): arguments -> data folders -> one serve.py per data folder (data/serve.lock) -> the
phone's time zone -> one-time migration of old data -> the one-time read of his records for the fixed line -> identity
check -> prune expired events -> bind the port -> the lease's new epoch, the tokens and data/port -> the wake lock ->
the optional notification-shade switches (WRIST) -> his closed life, senses and Permissions threads (alive/) -> his
hands on his own phone (hands/) -> serve.

Test-only knobs (environment): TAYLOR_TEST_NOW_OFFSET_MS shifts the server clock; TAYLOR_NOTIF_POLL_S,
TAYLOR_SSE_PING_S and TAYLOR_TERMUX_TIMEOUT_S (max 6) shorten waits; TAYLOR_TEST_VENICE_URL points the brain at a
mock on this machine (127.0.0.1 or localhost only); TAYLOR_TEST_KEY_FILE is read for the key in place of
venice_key.txt (the e2e harness: a missing file for no key, a scratch dummy for a key); TAYLOR_PAIR_CODE (six words)
is written as the live pairing code at start and by --pair, with nothing printed; the alive/ modules read a
few more (TAYLOR_SUPERVISE_S, TAYLOR_RUNNER_FREE_S, TAYLOR_RUNNER_BACKOFF_SCALE, TAYLOR_NO_RUNNER, TAYLOR_NO_SENSES,
TAYLOR_PROBE_TIMEOUT_S, TAYLOR_TORCH_S, TAYLOR_MIC_WAIT_S, TAYLOR_RUNNER_TOKEN).
"""
import argparse
import atexit
import base64
import fcntl
import hashlib
import html
import http.server
import ipaddress
import json
import math
import os
import posixpath
import queue
import re
import shutil
import signal
import socket
import socketserver
import subprocess
import sys
import threading
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from types import SimpleNamespace

if os.path.dirname(os.path.abspath(__file__)) not in sys.path:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hands import caps as hands_caps  # noqa: E402  (plain numbers and checks; the hands never import serve)
from hands import pair as hands_pair  # noqa: E402

ROOT = os.path.dirname(os.path.abspath(__file__))
VENICE = 'https://api.venice.ai/api/v1'
PROXY_PATHS = {'/api/chat': '/chat/completions', '/api/speech': '/audio/speech', '/api/transcribe': '/audio/transcriptions'}
MAX_BODY = 32 * 1024 * 1024
HOUR_MS = 3_600_000
DAY_MS = 24 * HOUR_MS
TTL_MS = {'ambient': DAY_MS, 'party': 30 * DAY_MS, 'milestone': None}
OLD_PERSONA = {'file': 'persona/taylor.md', 'name': 'the earlier persona (archived, never loaded)'}
OLD_CANON_PEOPLE = ('jim', 'dad')          # the old persona's people; archived by the migration, never loaded
WRIST_ID = 'taylor-wrist'
WRIST_SCREEN_ID = 'taylor-screen'          # the second notification, while he's on his own phone
WRIST_GROUP = 'taylor'
SELF_PATCH = {'manifest': (dict, type(None)), 'checklist': dict, 'prefs': dict, 'notes': list, 'bookmarks': list,
              'drift': dict, 'featuresSeen': list, 'firstWords': (dict, type(None)), 'rhythms': dict, 'budget': dict,
              'ledger': list, 'archive': list, 'human': dict}
LIST_CAPS = {'notes': 300, 'bookmarks': 300, 'featuresSeen': 200, 'ledger': 300, 'archive': 300}
# every identity file of the earlier Taylor (she/her) that was ever shipped. Detection is by checksum only.
HER_SHAS = frozenset({'e03b7d94dbb44bb8cd8855ea05c020f8e34badb6920f3f8619a42fb4d18b8114',
                      'f40c3bc313d7a84df45e71c802e0979f11da6ac5d984bf77ecdc0fa6c1f1d1da'})
# D16: one era's records, set aside (moved, never deleted) when a new self is accepted over it
SET_ASIDE_FILES = ('autobiography.jsonl', 'project.jsonl', 'diary.jsonl', 'events.jsonl')
# (hands slice 1) his hands' work moves with its era too: the record and his page history, and every file of his style
# and his add-ons (folder moves, file by file, so put_back brings each back by its checksum). data/owner/ and data/phone/
# are the owner's, never an era's: they never move
SET_ASIDE_HANDS_FILES = ('hands/record.jsonl', 'screen_history.jsonl')
SET_ASIDE_DIRS = ('style', 'addons')
# (rhythms are not carried: the household's hours belong to the era that saw them; clock is the phone's own, not an era's)
SELF_KEEP = ('version', 'identity', 'setup', 'manifest', 'budget', 'migrated', 'setAside', 'clock')
# his want, in his own hand (self.human): step kinds and caps. Only the page writes it, through the backing check in
# js/mind.js; the server keeps the shape and the caps
HUMAN_KINDS = ('read', 'learned', 'asked', 'made', 'tried', 'dead end')
HUMAN_CAPS = {'steps': 300, 'dropped': 50}
# a remembered fact held back with the era it came from (D16): it may be about the earlier Taylor, not the owner. Held:
# her name; her own first person anywhere ("likes it when I call them sugar", "loves my pecan pie"); she/herself/hers
# anywhere; "her" unless it is the owner's relation ("her sister lives in Austin" is kept). Held facts are not lost:
# the byte copy of memory.json in the set-aside folder keeps everything, and SET_ASIDE.json and README.txt list them.
HELD_RELATION = (r"(?:sister|brother|sis|bro|mom|mother|mama|momma|dad|father|daddy|parents?|kids?|son|daughter|husband|"
                 r"wife|partner|boyfriend|girlfriend|fianc[eé]e?|ex|aunt|uncle|cousin|grandma|grandmother|grandpa|"
                 r"grandfather|nana|niece|nephew|friends?|roommate|boss|coworkers?|family|baby|twin|stepmom|stepdad)")
HELD_FACT = re.compile(r"\btaylor\b|\b(?:i|me|my|mine|myself)\b|\b(?:she|herself|hers)\b|\bher\b(?!\s+%s\b)"
                       % HELD_RELATION, re.I)
# page writes and brain calls that must come from a page running the identity on record (the stale-tab fence)
FENCED = ('/api/chat', '/api/memory', '/api/self', '/api/autobiography', '/api/diary', '/api/events', '/api/people',
          '/api/appearance', '/api/glance')
# (hands slice 1) every POST under these is fenced too, stale tab and lease both, matched by path segment
# (/api/stylex is not under /api/style); Stop his screen and the owner's own routes work from any tab (FIXED 2) and
# skip both fences. js/store.js and tests/e2e/lib/harness.mjs carry the same three lists (tests/unit/hands/test_mount.py)
FENCED_PREFIXES = ('/api/screen', '/api/style', '/api/addons', '/api/phoneset', '/api/meter')
FENCE_EXEMPT = ('/api/screen/close', '/api/style/owner', '/api/addons/owner', '/api/phoneset/owner')


def fence_prefixed(path):
    """A POST path under one of FENCED_PREFIXES (by segment) and not exempt."""
    return path not in FENCE_EXEMPT and any(path == p or path.startswith(p + '/') for p in FENCED_PREFIXES)


# the build-version fence (js/config.js BUILD_ID, the same string): a tab still running the code from before an update
# gets the same reload answer as a stale identity, so a code-only change never has an old page writing the old shapes.
# It turns to 'hands1-a' in the same step as js/config.js (H2), never alone (tests/unit/hands/test_mount.py)
BUILD_ID = 'alive3-a'
MANIFEST_KEYS = ['FRONT CAM', 'REAR CAM', 'SCREEN', 'FIT CHECK', 'CONTINUOUS MIC', 'SUMMONED ONLY',
                 'HELD', 'LIGHT AND NEAR', 'POWER', 'PLACE', 'APP LAUNCHING',
                 'TAP/SWIPE/TYPE', 'BROWSING', 'SOCIAL MEDIA ACCOUNTS', 'ACCOUNT MAKING', 'FILES/MEDIA', 'TEXT ONLY',
                 'AUDIBLE SPEECH', 'NOTIFY', 'TEMP BODY (2D)', 'TRUE BODY (3D)', 'VISIBLE', 'EXPRESSION', 'VOICE SYNC',
                 'MOTION', 'SPACE']


def _read_brains():
    """js/brains.js, the one table of his brains (V1): the plain JSON between its first /*JSON*/ and /*END*/."""
    try:
        with open(os.path.join(ROOT, 'js', 'brains.js'), encoding='utf-8') as f:
            t = f.read()
        out = json.loads(t[t.index('/*JSON*/') + 8:t.index('/*END*/')])
        return [b for b in out if isinstance(b, dict) and isinstance(b.get('id'), str)]
    except (OSError, ValueError):
        return []


BRAINS = _read_brains()
# the owner's pick: '' (the default) or a brain the picker offers
PICKABLE = frozenset(b['id'] for b in BRAINS if not b.get('hidden'))
# js/main.js KOKORO: the voices the owner can pick
KOKORO = ('am_puck', 'am_echo', 'am_eric', 'am_liam', 'am_michael', 'am_adam', 'am_onyx', 'am_fenrir')
# FIT CHECK (V4): the private vision brain first; the other only with the owner's Safety privacy item off
GLANCE_MODELS = ('e2ee-qwen3-vl-30b-a3b-p', 'venice-uncensored-1-2')
GLANCE_PROMPT = ("First line, one word: ADULT if the person clearly looks 18 or older, MINOR if they look under 18, "
                 "UNSURE if you can't tell, NONE if nobody is in frame. Second line: name what the person is wearing: "
                 "garments, colors, fit, shoes if visible. Under 25 words. Nothing about their body.")
GLANCE_MAX = 2 * 1024 * 1024
# a fit read that reads as a child (with the kid table's minor words and an age said in it)
CHILD_RE = re.compile(r"\b(?:child(?:ren)?|kids?|kiddos?|toddlers?|bab(?:y|ies)|infants?|newborns?|teens?|teenagers?|"
                      r"preteens?|tweens?|juveniles?|minors?|underage|adolescents?|youths?|boys?|girls?|schoolgirls?|"
                      r"schoolboys?|school\s+uniforms?|kindergarten|elementary|middle\s+school|high\s+school(?:er)?s?)\b", re.I)
HHMM = re.compile(r'^([01]?\d|2[0-3]):([0-5]\d)$')


class Cfg:
    data = os.path.join(ROOT, 'data')
    persona = os.path.join(ROOT, 'persona', 'Taylor_ID.txt')
    rig = os.path.join(ROOT, 'rig')          # his 2D body: rig.json and every file it names, served at /rig/
    host = '127.0.0.1'
    port = 8765
    now_offset = int(os.environ.get('TAYLOR_TEST_NOW_OFFSET_MS') or 0)
    notif_poll_s = max(0.2, float(os.environ.get('TAYLOR_NOTIF_POLL_S') or 60))
    sse_ping_s = max(0.2, float(os.environ.get('TAYLOR_SSE_PING_S') or 20))
    termux_timeout = min(6.0, max(0.5, float(os.environ.get('TAYLOR_TERMUX_TIMEOUT_S') or 6)))
    venice = VENICE


def _test_venice():
    """TAYLOR_TEST_VENICE_URL: a mock brain on this machine for the tests (never anywhere else)."""
    u = os.environ.get('TAYLOR_TEST_VENICE_URL') or ''
    p = urllib.parse.urlparse(u)
    if p.scheme == 'http' and p.hostname in ('127.0.0.1', 'localhost') and p.port:
        return u.rstrip('/')
    return None


CFG = Cfg()
CFG.venice = _test_venice() or VENICE
LOCK = threading.RLock()        # every data write (and read-modify-write) happens under this one lock
STATE = {'events_next_expiry': None, 'n': 0}


# --- small helpers ---------------------------------------------------------------------------------------------

def venice_key():
    k = os.environ.get('VENICE_API_KEY', '').strip()
    if not k:
        # TAYLOR_TEST_KEY_FILE (tests only): read this file in place of the one next to serve.py, so a test's key
        # state is its own whatever key sits in the app folder
        p = os.environ.get('TAYLOR_TEST_KEY_FILE') or os.path.join(ROOT, 'venice_key.txt')
        if os.path.exists(p):
            with open(p, encoding='utf-8') as f:
                k = f.read().strip()
    return k


def now_ms():
    return int(time.time() * 1000) + CFG.now_offset


def iso(ms=None):
    ms = now_ms() if ms is None else ms
    return datetime.fromtimestamp(ms / 1000, timezone.utc).isoformat(timespec='milliseconds').replace('+00:00', 'Z')


def iso_ms(s):
    try:
        return int(datetime.fromisoformat(str(s).replace('Z', '+00:00')).timestamp() * 1000)
    except (ValueError, TypeError):
        return None


def next_n():
    with LOCK:
        STATE['n'] += 1
        return STATE['n']


def dp(*names):
    return os.path.join(CFG.data, *names)


def persona_dir():
    return os.path.dirname(CFG.persona)


def persona_rel():
    rel = os.path.relpath(CFG.persona, ROOT)
    return rel.replace(os.sep, '/') if not rel.startswith('..') else CFG.persona


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def read_json(path, default=None):
    try:
        with open(path, encoding='utf-8') as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def write_bytes(path, b):
    tmp = '%s.%d.tmp' % (path, threading.get_ident())
    with open(tmp, 'wb') as f:
        f.write(b)
    os.replace(tmp, path)


def write_json(path, obj):
    write_bytes(path, json.dumps(obj, ensure_ascii=False, indent=1).encode('utf-8'))


def read_jsonl(path):
    out = []
    try:
        with open(path, encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    out.append(json.loads(line))
                except ValueError:
                    pass
    except OSError:
        pass
    return out


def write_jsonl(path, items):
    write_bytes(path, ''.join(json.dumps(x, ensure_ascii=False) + '\n' for x in items).encode('utf-8'))


def append_jsonl(path, obj):
    with LOCK:
        with open(path, 'a', encoding='utf-8') as f:
            f.write(json.dumps(obj, ensure_ascii=False) + '\n')


def remove_file(path):
    # deletes exactly one named file (never a folder, never a pattern)
    if os.path.isfile(path):
        os.remove(path)
        return True
    return False


def diary(obj):
    append_jsonl(dp('diary.jsonl'), {'at': iso(), **obj})


def clean_text(t, n):
    t = re.sub(r'[\x00-\x1f\x7f\[\]<>]', ' ', str(t or ''))
    t = re.sub(r'\s+', ' ', t).strip()
    return t if len(t) <= n else t[:n - 1].rstrip() + '…'


def file_info(path):
    try:
        with open(path, 'rb') as f:
            b = f.read()
        st = os.stat(path)
    except OSError:
        return None, None
    return {'sha256': sha256_bytes(b), 'bytes': len(b), 'mtime': int(st.st_mtime * 1000)}, b


# --- records: shapes ----------------------------------------------------------------------------------------

def fresh_memory(now=None):
    # version 3: what he knows about people lives in data/people.json (people_migrate_once moved a v2 file's them/people)
    return {'version': 3, 'created': now or now_ms(), 'life': None, 'gossip': [], 'history': [], 'summaries': [],
            'stats': {'turns': 0, 'firstMet': None, 'lastHeard': None}}


def fresh_rhythms():
    return {'talkByHour': [0] * 24, 'faceByHour': [0] * 24, 'since': None}


def default_self():
    return {'version': 1, 'identity': None, 'setup': {'done': False, 'at': None, 'grants': {}}, 'manifest': None,
            'checklist': {}, 'prefs': {}, 'notes': [], 'bookmarks': [], 'drift': {'window': [], 'alerts': []},
            'featuresSeen': [], 'firstWords': None, 'rhythms': fresh_rhythms(), 'budget': {'day': None, 'spont': 0},
            'restoredFromPapers': None, 'ledger': [], 'archive': [],
            # his day 0 (server-set once, never patchable), the one clock, and his want's journal
            'born': None, 'clock': {'maxSeenMs': 0, 'trustedMs': 0}, 'human': fresh_human(),
            # what he has on (None: his usual) and what he changed, newest last; only POST /api/appearance writes them
            'appearance': None, 'appearanceLog': []}


def fresh_human():
    return {'steps': [], 'next': None, 'dropped': []}


def clean_human(v):
    """self.human as the page sent it, kept to its shape and caps (unknown keys dropped)"""
    v = v if isinstance(v, dict) else {}
    steps = []
    for x in v.get('steps') if isinstance(v.get('steps'), list) else []:
        if not isinstance(x, dict) or x.get('kind') not in HUMAN_KINDS or not isinstance(x.get('what'), str):
            continue
        b = x.get('backing') if isinstance(x.get('backing'), dict) else None
        if not b or not isinstance(b.get('type'), str):
            continue                     # a step with nothing behind it is not a step
        steps.append({'id': clean_text(x.get('id'), 40), 'at': clean_text(x.get('at'), 40), 'kind': x['kind'],
                      'what': clean_text(x['what'], 200), 'came': clean_text(x.get('came'), 300),
                      'with': clean_text(x.get('with'), 60) if isinstance(x.get('with'), str) else None,
                      'backing': {'type': clean_text(b.get('type'), 20), 'ref': clean_text(b.get('ref'), 200),
                                  'at': clean_text(b.get('at'), 40)}})
    nx = v.get('next')
    nx = {'at': clean_text(nx.get('at'), 40), 'what': clean_text(nx.get('what'), 200)} \
        if isinstance(nx, dict) and isinstance(nx.get('what'), str) and nx['what'].strip() else None
    dropped = [{'at': clean_text(x.get('at'), 40), 'what': clean_text(x.get('what'), 200), 'why': clean_text(x.get('why'), 200)}
               for x in (v.get('dropped') if isinstance(v.get('dropped'), list) else [])
               if isinstance(x, dict) and isinstance(x.get('what'), str)]
    return {'steps': steps[-HUMAN_CAPS['steps']:], 'next': nx, 'dropped': dropped[-HUMAN_CAPS['dropped']:]}


# --- the one clock (his day 0 and everything time-derived read it) -------------------------------------------------
# maxSeenMs moves forward on every request, never back, and never past the bound: the brain service's last Date header
# plus the time since (monotonic) plus a day; with no Date since the start, the last trusted time plus a day. A phone
# clock pushed forward by mistake can't age anything; one set back never makes anything younger.
CLOCK = {'cur': None, 'dateMs': None, 'mono': None, 'saved': 0, 'ev': None}
CLOCK_SLACK_MS = DAY_MS


def clock_clean(c):
    c = c if isinstance(c, dict) else {}
    num = lambda x: int(x) if isinstance(x, (int, float)) and x > 0 else 0
    return {'maxSeenMs': num(c.get('maxSeenMs')), 'trustedMs': num(c.get('trustedMs'))}


def clock_merge(a, b, trust_b=False):
    """maxSeenMs only ever moves forward. trustedMs too, unless b's came from the brain service's Date header
    (trust_b): that one replaces it, so a first reading that was wrong ahead gets corrected."""
    a, b = clock_clean(a), clock_clean(b)
    trusted = b['trustedMs'] if trust_b and b['trustedMs'] > 0 else max(a['trustedMs'], b['trustedMs'])
    return {'maxSeenMs': max(a['maxSeenMs'], b['maxSeenMs']), 'trustedMs': trusted}


def clock_bound(cur, date_ms=None, since_ms=0):
    """the furthest his clock may go now (required): the last Date + time since + a day, else trusted + a day"""
    if date_ms:
        return int(date_ms + max(0, since_ms) + CLOCK_SLACK_MS)
    return int(clock_clean(cur)['trustedMs'] + CLOCK_SLACK_MS)


def clock_step(cur, wall, bound):
    """pure: -> (new clock, event or None). The first reading of all (nothing trusted yet) is trusted once."""
    c = clock_clean(cur)
    ev = None
    if c['trustedMs'] <= 0:
        c['trustedMs'] = int(wall)
        bound = max(bound, int(wall) + CLOCK_SLACK_MS)
    if wall > bound:
        ev = 'clock_ahead'
    elif c['maxSeenMs'] and wall < c['maxSeenMs'] - 60_000:
        ev = 'clock_back'
    c['maxSeenMs'] = max(c['maxSeenMs'], int(min(wall, bound)))
    return c, ev


def clock_now():
    cur = CLOCK.get('cur')
    return cur['maxSeenMs'] if cur and cur.get('maxSeenMs') else now_ms()


def clock_note_date(headers):
    """the brain service's Date header on a response: the time the bound trusts from here on"""
    try:
        d = headers.get('Date') if headers is not None else None
        ms = int(parsedate_to_datetime(d).timestamp() * 1000) if d else None
    except (TypeError, ValueError, IndexError, OverflowError):
        ms = None
    if not ms or ms <= 0:
        return
    with LOCK:
        CLOCK['dateMs'], CLOCK['mono'] = ms, time.monotonic()
        cur = CLOCK.get('cur')
        if cur is None:
            cur = clock_clean((load_self() or {}).get('clock'))
            CLOCK['saved'] = max(CLOCK['saved'], cur['maxSeenMs'])
        cur = dict(cur, trustedMs=ms)
        CLOCK['cur'] = cur


def clock_tick():
    """every request: move his clock (persisted at most once a minute, or when something changed)"""
    wall = now_ms()
    ev = None
    with LOCK:
        cur = CLOCK.get('cur')
        if cur is None:
            cur = clock_clean((load_self() or {}).get('clock'))
            CLOCK['saved'] = max(CLOCK['saved'], cur['maxSeenMs'])   # as it stands on file: a restart writes nothing new
        since = (time.monotonic() - CLOCK['mono']) * 1000 if CLOCK.get('mono') is not None else 0
        new, ev = clock_step(cur, wall, clock_bound(cur, CLOCK.get('dateMs'), since))
        CLOCK['cur'] = new
        changed = new['trustedMs'] != clock_clean(cur)['trustedMs'] or new['maxSeenMs'] - CLOCK['saved'] >= 60_000
        on_file = load_self()
        if (changed or (ev and ev != CLOCK['ev'])) and on_file is not None and not her_era(on_file):
            save_self(self_or_default())
            CLOCK['saved'] = new['maxSeenMs']
    if ev != CLOCK['ev']:
        CLOCK['ev'] = ev
        if ev:
            diary({'kind': ev, 'phoneMs': wall, 'clockMs': new['maxSeenMs']})
    return new


def her_era(s):
    """self.json still in her era (her identity on record, waiting for the owner's Accept): left as she left it, so the
    copy that goes aside with her is hers (no born, clock or want of his stamped on it)"""
    rec = s.get('identity') if isinstance(s, dict) and isinstance(s.get('identity'), dict) else {}
    return rec.get('sha256') in HER_SHAS


def born_now(s):
    """his day 0, stamped once: when his first words land (never her era's setup or history)"""
    return {'at': iso(clock_now()), 'from': 'first words'}


def load_self():
    s = read_json(dp('self.json'))
    return s if isinstance(s, dict) else None


def self_or_default():
    s = default_self()
    cur = load_self()
    if cur:
        s.update(cur)
    return s


def save_self(s):
    with LOCK:
        if isinstance(s, dict) and CLOCK.get('cur'):
            # the clock only ever moves forward; what it trusts follows the brain service's Date once one came in
            s['clock'] = clock_merge(s.get('clock'), CLOCK['cur'], trust_b=CLOCK.get('dateMs') is not None)
        write_json(dp('self.json'), s)


# --- the house (owner's rules and switches) -----------------------------------------------------------------

def termux_caps():
    return {'battery': TERMUX.ok('termux-battery-status'),
            'notifications': TERMUX.ok('termux-notification-list'),
            'notify': TERMUX.ok('termux-notification') and bool(shutil.which('curl'))}


def default_closed():
    """His life when the app's closed (A2): on, his texts on, 0.50 USD a day; the owner's texts a day and gap (S15)."""
    return {'life': 'on', 'texts': 'on', 'capUsd': 0.50, 'closedTextsPerDay': 4, 'closedTextGapMin': 90}


def default_senses():
    """What he feels through the phone (A3), the owner's switch per sense; fit (V4): FIT CHECK, off by default."""
    return {'motion': 'on', 'light': 'on', 'near': 'on', 'battery': 'on', 'heat': 'on', 'time': 'on',
            'place': 'off', 'camClosed': 'off', 'micClosed': 'off', 'notifications': 'off', 'clipboard': 'off', 'fit': 'off'}


HAND_MOVES = ('buzz', 'torch', 'show', 'share', 'speak', 'ttsFallback')     # house.hands.phoneAllowed (A4)
PHONESET_TICKS = ('wallpaper', 'lockScreen', 'brightness', 'volume')        # the phone's settings in his reach (hands)
PHONE_TICKS = HAND_MOVES + PHONESET_TICKS
# Hands is the master for everything his hands do (their phone and his own); the other three each also need it on
HANDS_SWITCHES = ('hands', 'screen', 'style', 'addons')
HANDS_KEYS = ('phoneAllowed', 'sight', 'caps', 'spendPerHourCents', 'spendPerDayCents', 'balanceFloorCents',
              'addonsGoLive', 'putBackOnEnd', 'topTint')
HANDS_CENTS = {'spendPerHourCents': 1000, 'spendPerDayCents': 5000, 'balanceFloorCents': 10000}


def default_hands():
    """house.hands: the owner's ticks for what his hands may do on their phone (all off), and his own phone's
    numbers (caps null = the house default; spend ceilings and the balance floor in cents)."""
    return {'phoneAllowed': {k: False for k in PHONE_TICKS}, 'sight': 'words', 'caps': hands_caps.fresh(),
            'spendPerHourCents': 60, 'spendPerDayCents': 300, 'balanceFloorCents': 200, 'addonsGoLive': 'now',
            'putBackOnEnd': False, 'topTint': 'on'}


def default_house():
    return {'quietHours': {'on': True, 'start': '23:00', 'end': '07:00'}, 'moneyLock': 'locked', 'privacy': 'light',
            'notifications': {'enabled': False},
            'switches': {'eyes': 'on', 'ears': 'on', 'voice': 'on', 'mind': 'awake', 'will': 'off', 'safety': 'on',
                         **{k: 'off' for k in HANDS_SWITCHES}},
            'safety': {**{k: 'on' for k in SAFETY_ITEMS}, 'breakerLimit': None},
            'senses': default_senses(),
            'closed': default_closed(),
            'awake': {'wakeLock': 'on'},
            'hands': default_hands(),
            'pausedAt': None, 'updatedAt': now_ms()}


# --- the owner's Safety switch (js/safety.js holds the same rules) ------------------------------------------------
# A master (switches.safety) and one switch per check. Missing reads ON: only the exact string 'off' turns anything
# off, and only a whole number from 20 to 2000 changes the hourly cap. The master OFF suspends every item (quiet
# hours included) without rewriting them, so turning it back on brings back exactly what the owner had chosen.
# The fixed list never reads any of this: nothing sexual involving anyone under 18 (kid_check below), the owner's
# switches and stop (the 423s, _local_only, FENCED), and the key (venice_key, blocked_static, papers_bundle).
# the checks that exist; quiet hours is a mirror row. handsLimits: his moves on their phone (alive3); the five after it
# are his own phone's (hands slice 1): refused moves, battery and heat, the phone-setting limits, readable captions,
# add-ons off the internet
SAFETY_ITEMS = ('privacy', 'honesty', 'breaker', 'handsLimits', 'refusalStop', 'batteryStop', 'phoneLimits',
                'captionFloor', 'addons')
SENSE_KEYS = ('motion', 'light', 'near', 'battery', 'heat', 'time', 'place', 'camClosed', 'micClosed', 'notifications',
              'clipboard', 'fit')                           # house.senses: the owner's switch per sense (A3)
SAFETY_RESERVED = ('approval', 'money', 'moneyCap', 'apps')   # refused until their feature exists
BREAKER_DEFAULT, BREAKER_MIN, BREAKER_MAX = 120, 20, 2000


def safety_master(h):
    sw = h.get('switches') if isinstance(h, dict) else None
    return not (isinstance(sw, dict) and sw.get('safety') == 'off')


def safety_on(h, key):
    """The effective value of one check (the master and the item); money is always locked in this build."""
    if not safety_master(h):
        return key == 'money'
    if key == 'quiet':
        q = h.get('quietHours') if isinstance(h, dict) else None
        return bool(isinstance(q, dict) and q.get('on'))
    sf = h.get('safety') if isinstance(h, dict) else None
    return not (isinstance(sf, dict) and sf.get(key) == 'off')


def _hhmm(v):
    m = HHMM.match(str(v or '').strip())
    return int(m.group(1)) * 60 + int(m.group(2)) if m else None


def quiet_now(house=None, now=None):
    """Is it quiet hours right now (review, M1): the mirror of js/life.js inQuietHours, on the phone's local clock.
    Windows wrap midnight; start equal to end is none; the quiet item off, or the Safety master off, is never quiet.
    (safety_on(h, 'quiet') is only whether they're switched on, not the clock.)"""
    h = load_house() if house is None else house
    q = h.get('quietHours') if isinstance(h, dict) else None
    if not isinstance(q, dict) or not q.get('on') or not safety_master(h):
        return False
    a, b = _hhmm(q.get('start')), _hhmm(q.get('end'))
    if a is None or b is None or a == b:
        return False
    t = time.localtime((now_ms() if now is None else now) / 1000)
    m = t.tm_hour * 60 + t.tm_min
    return a <= m < b if a < b else (m >= a or m < b)


def breaker_limit_ok(n):
    return isinstance(n, int) and not isinstance(n, bool) and BREAKER_MIN <= n <= BREAKER_MAX


def breaker_cap(h):
    """None = the house default (120 an hour), N = the owner's limit, or float('inf') with the breaker off."""
    if not safety_on(h, 'breaker'):
        return float('inf')
    sf = h.get('safety') if isinstance(h, dict) else None
    n = sf.get('breakerLimit') if isinstance(sf, dict) else None
    return n if breaker_limit_ok(n) else None


def safety_off_items(h):
    return [k for k in SAFETY_ITEMS if not safety_on(h, k)]


def _stored_limit(h):
    sf = h.get('safety') if isinstance(h, dict) else None
    n = sf.get('breakerLimit') if isinstance(sf, dict) else None
    return n if breaker_limit_ok(n) else BREAKER_DEFAULT


def safety_loosens(old, new):
    """What a change moves away from safe (each needs the owner's confirm): the master or a check OFF, a higher cap,
    or a lower cap cleared. Quiet hours through House rules predate the switch and need none here."""
    out = []
    if safety_master(old) and not safety_master(new):
        out.append('master')
    for k in SAFETY_ITEMS:
        a = (old.get('safety') or {}).get(k) if isinstance(old.get('safety'), dict) else None
        b = (new.get('safety') or {}).get(k) if isinstance(new.get('safety'), dict) else None
        if a != 'off' and b == 'off':
            out.append(k)
    if _stored_limit(new) > _stored_limit(old):
        out.append('breakerLimit')
    return out


# --- the direction rule: toward safe is open to all, away from safe needs the owner's paired page ----------------------
# Every way into the house goes through it: set_house (/api/house, the Wrist), setup (/api/setup), papers_restore (forces
# every hands switch off and every Safety item on) and load_house (the file the server wrote). Not covered, so the first
# setup works before anything is paired: notifications, closed.life and closed.texts, awake, privacy, quiet hours, and
# the eyes, ears, voice, mind and will switches.
SENSES_AWAY = ('place', 'camClosed', 'micClosed', 'clipboard', 'fit')


def _num(d, key, default):
    v = d.get(key) if isinstance(d, dict) else None
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else default


def house_loosens(old, new):
    """What a change moves away from safe: safety_loosens, and his hands (any of the four switches on, a phoneAllowed
    tick on, a cap or spend ceiling raised, the balance floor lowered, add-ons going live without the owner's OK, the
    put-back-on-end tick off), his closed life's numbers (the day's cap or texts up, the gap between texts down) and the
    senses that reach past the open app (place, the camera and mic while closed, the clipboard, the fit check)."""
    out = list(safety_loosens(old, new))
    osw, nsw = old.get('switches') or {}, new.get('switches') or {}
    for k in HANDS_SWITCHES:
        if osw.get(k) != 'on' and nsw.get(k) == 'on':
            out.append('switches.' + k)
    oh = old.get('hands') if isinstance(old.get('hands'), dict) else {}
    nh = new.get('hands') if isinstance(new.get('hands'), dict) else {}
    opa, npa = oh.get('phoneAllowed') or {}, nh.get('phoneAllowed') or {}
    for k in PHONE_TICKS:
        if opa.get(k) is not True and npa.get(k) is True:
            out.append('hands.phoneAllowed.' + k)
    oc, nc = hands_caps.base(old), hands_caps.base(new)
    for k in hands_caps.KEYS:
        if nc[k] > oc[k]:
            out.append('hands.caps.' + k)
    dh = default_hands()
    for k in ('spendPerHourCents', 'spendPerDayCents'):
        if _num(nh, k, dh[k]) > _num(oh, k, dh[k]):
            out.append('hands.' + k)
    if _num(nh, 'balanceFloorCents', dh['balanceFloorCents']) < _num(oh, 'balanceFloorCents', dh['balanceFloorCents']):
        out.append('hands.balanceFloorCents')
    if oh.get('addonsGoLive', dh['addonsGoLive']) == 'ask' and nh.get('addonsGoLive', dh['addonsGoLive']) == 'now':
        out.append('hands.addonsGoLive')
    if oh.get('putBackOnEnd') is True and nh.get('putBackOnEnd') is not True:
        out.append('hands.putBackOnEnd')
    dc = default_closed()
    ocl = old.get('closed') if isinstance(old.get('closed'), dict) else {}
    ncl = new.get('closed') if isinstance(new.get('closed'), dict) else {}
    for k, up in (('capUsd', True), ('closedTextsPerDay', True), ('closedTextGapMin', False)):
        a, b = _num(ocl, k, dc[k]), _num(ncl, k, dc[k])
        if (b > a) if up else (b < a):
            out.append('closed.' + k)
    ose = old.get('senses') if isinstance(old.get('senses'), dict) else {}
    nse = new.get('senses') if isinstance(new.get('senses'), dict) else {}
    for k in SENSES_AWAY:
        if ose.get(k) != 'on' and nse.get(k) == 'on':
            out.append('senses.' + k)
    return out


class PairNeeded(ValueError):
    """A move away from safe from a page that isn't the owner's paired page (403 {error: 'pair', loosens})."""

    def __init__(self, loosens):
        super().__init__('pair')
        self.loosens = loosens


def safety_off_at(old, new, now=None):
    """'Off since' for the master and each check, kept by the house (a client can't set it)."""
    now = now or now_ms()
    sf = new.get('safety') if isinstance(new.get('safety'), dict) else {}
    oa = dict(sf.get('offAt') or {}) if isinstance(sf.get('offAt'), dict) else {}
    pairs = [('master', not safety_master(old), not safety_master(new))]
    for k in SAFETY_ITEMS:
        pairs.append((k, (old.get('safety') or {}).get(k) == 'off' if isinstance(old.get('safety'), dict) else False,
                      sf.get(k) == 'off'))
    for k, was, is_off in pairs:
        if is_off and not was:
            oa[k] = now
        elif not is_off:
            oa.pop(k, None)
    if oa:
        sf['offAt'] = oa
    else:
        sf.pop('offAt', None)
    new['safety'] = sf
    return new


def money_cap_valid(c):
    """(Dormant until the payment path: hands Phase 2.) {'usd': whole dollars 1..10000, 'setAt': ms}."""
    return (isinstance(c, dict) and isinstance(c.get('usd'), int) and not isinstance(c.get('usd'), bool)
            and 1 <= c['usd'] <= 10000 and isinstance(c.get('setAt'), int) and not isinstance(c.get('setAt'), bool)
            and c['setAt'] > 0)


class ConfirmNeeded(ValueError):
    def __init__(self, loosens):
        super().__init__('confirm needed')
        self.loosens = loosens


def apply_house_patch(base, patch, now=None, strict=True):
    """Validated merge of an owner patch into a house. Raises ValueError on bad values (strict)."""
    now = now or now_ms()
    h = json.loads(json.dumps(base))
    if not isinstance(patch, dict):
        raise ValueError('patch must be an object')
    for k in patch:
        if k not in ('quietHours', 'privacy', 'notifications', 'switches', 'moneyLock', 'pausedAt', 'updatedAt', 'safety',
                     'senses', 'closed', 'awake', 'hands') and strict:
            raise ValueError('unknown house key: %s' % k)
    if 'moneyLock' in patch and patch['moneyLock'] != 'locked' and strict:
        raise ValueError('money stays locked')
    q = patch.get('quietHours')
    if q is not None:
        if not isinstance(q, dict):
            raise ValueError('quietHours must be an object')
        if 'on' in q:
            h['quietHours']['on'] = bool(q['on'])
        for k in ('start', 'end'):
            if k in q:
                m = HHMM.match(str(q[k]).strip())
                if not m:
                    if strict:
                        raise ValueError('quietHours.%s must be HH:MM' % k)
                    continue
                h['quietHours'][k] = '%02d:%s' % (int(m.group(1)), m.group(2))
    if 'privacy' in patch:
        if patch['privacy'] in ('light', 'standard', 'close'):
            h['privacy'] = patch['privacy']
        elif strict:
            raise ValueError('privacy is light, standard or close')
    n = patch.get('notifications')
    if isinstance(n, dict) and 'enabled' in n:
        # only true when this phone can really read them (Termux:API); otherwise he'd be told about a sense he lacks
        h['notifications']['enabled'] = bool(n['enabled']) and TERMUX.ok('termux-notification-list')
    sw = patch.get('switches')
    if sw is not None:
        if not isinstance(sw, dict):
            raise ValueError('switches must be an object')
        for k, allowed in (('eyes', ('on', 'off')), ('ears', ('on', 'off')), ('voice', ('on', 'off')),
                           ('mind', ('awake', 'paused')), ('will', ('on', 'off')), ('safety', ('on', 'off')),
                           *((k, ('on', 'off')) for k in HANDS_SWITCHES)):
            if k in sw:
                if sw[k] not in allowed:
                    if strict:
                        raise ValueError('switches.%s must be %s' % (k, ' or '.join(allowed)))
                    continue
                h['switches'][k] = sw[k]
    sf = patch.get('safety')
    if sf is not None:
        if not isinstance(sf, dict):
            if strict:
                raise ValueError('safety must be an object')
        else:
            cur = dict(h['safety']) if isinstance(h.get('safety'), dict) else {}
            for k, v in sf.items():
                if k in SAFETY_ITEMS:
                    if v in ('on', 'off'):
                        cur[k] = v
                    elif strict:
                        raise ValueError('safety.%s must be on or off' % k)
                elif k == 'breakerLimit':
                    if v is None or breaker_limit_ok(v):
                        cur[k] = v
                    elif strict:
                        raise ValueError('safety.breakerLimit is a whole number from 20 to 2000, or null')
                elif k == 'offAt':
                    if strict:
                        raise ValueError('safety.offAt is kept by the house')
                elif strict:
                    raise ValueError('safety.%s: not in this version' % k)
            h['safety'] = cur
    se = patch.get('senses')
    if se is not None:
        if not isinstance(se, dict):
            if strict:
                raise ValueError('senses must be an object')
        else:
            cur = dict(h['senses']) if isinstance(h.get('senses'), dict) else {}
            for k, v in se.items():
                if k in SENSE_KEYS:
                    if v in ('on', 'off'):
                        cur[k] = v
                    elif strict:
                        raise ValueError('senses.%s must be on or off' % k)
                elif strict:
                    raise ValueError('senses.%s: not in this version' % k)
            h['senses'] = cur
            if 'notifications' in se and se['notifications'] in ('on', 'off'):
                # the notifications sense is the existing house.notifications.enabled, shown in this group
                h['notifications']['enabled'] = se['notifications'] == 'on' and TERMUX.ok('termux-notification-list')
    if isinstance(h.get('senses'), dict):
        h['senses']['notifications'] = 'on' if h['notifications'].get('enabled') else 'off'
    _patch_closed(h, patch.get('closed'), strict)
    aw = patch.get('awake')
    if aw is not None:
        if not isinstance(aw, dict):
            if strict:
                raise ValueError('awake must be an object')
        else:
            for k, v in aw.items():
                if k == 'wakeLock' and v in ('on', 'off'):
                    h.setdefault('awake', {})['wakeLock'] = v
                elif strict:
                    raise ValueError('awake.%s must be on or off' % k if k == 'wakeLock' else 'awake.%s: not in this version' % k)
    _patch_hands(h, patch.get('hands'), strict)
    h['moneyLock'] = 'locked'
    if h['switches']['mind'] == 'paused' and base['switches'].get('mind') != 'paused':
        h['pausedAt'] = now
    if h['switches']['mind'] == 'awake':
        h['pausedAt'] = None
    # Free will (default off): when the owner turns it off, he's told that what he wrote while it was on doesn't hold
    if h['switches'].get('will') != 'on' and base['switches'].get('will') == 'on':
        h['willOffAt'] = now
    return h


def _patch_closed(h, c, strict):
    """house.closed (A2): life and texts on|off, capUsd 0-20 (2 decimals), closedTextsPerDay 0-50, closedTextGapMin
    0-600 (S15). Unknown keys are refused."""
    if c is None:
        return
    if not isinstance(c, dict):
        if strict:
            raise ValueError('closed must be an object')
        return
    cur = dict(h.get('closed') or default_closed())
    for k, v in c.items():
        if k in ('life', 'texts'):
            if v in ('on', 'off'):
                cur[k] = v
            elif strict:
                raise ValueError('closed.%s must be on or off' % k)
        elif k == 'capUsd':
            if isinstance(v, (int, float)) and not isinstance(v, bool) and 0 <= v <= 20:
                cur[k] = round(float(v), 4) if v and v < 0.01 else round(float(v), 2)
            elif strict:
                raise ValueError('closed.capUsd is a number from 0 to 20')
        elif k in ('closedTextsPerDay', 'closedTextGapMin'):
            hi = 50 if k == 'closedTextsPerDay' else 600
            if isinstance(v, int) and not isinstance(v, bool) and 0 <= v <= hi:
                cur[k] = v
            elif strict:
                raise ValueError('closed.%s is a whole number from 0 to %d' % (k, hi))
        elif strict:
            raise ValueError('closed.%s: not in this version' % k)
    h['closed'] = cur


def _patch_hands(h, hp, strict):
    """house.hands (A4, and hands slice 1 in the same object): phoneAllowed (a bool per move on their phone and per
    phone setting), sight ('words' only), caps (each a whole number in its range or null = the house default), the
    spend ceilings and the balance floor in whole cents, addonsGoLive 'now' | 'ask', putBackOnEnd a bool, topTint
    'on' | 'off'. Unknown keys are refused."""
    if hp is None:
        return
    if not isinstance(hp, dict):
        if strict:
            raise ValueError('hands must be an object')
        return
    cur = default_hands()
    for k, v in json.loads(json.dumps(h.get('hands') or {})).items():
        if k in HANDS_KEYS:
            cur[k] = v
    for k, v in hp.items():
        if k == 'phoneAllowed':
            if not isinstance(v, dict):
                if strict:
                    raise ValueError('hands.phoneAllowed must be an object')
                continue
            for kk, vv in v.items():
                if kk in PHONE_TICKS and isinstance(vv, bool):
                    cur.setdefault('phoneAllowed', {})[kk] = vv
                elif strict:
                    raise ValueError('hands.phoneAllowed.%s must be true or false' % kk if kk in PHONE_TICKS
                                     else 'hands.phoneAllowed.%s: not in this version' % kk)
        elif k == 'caps':
            if not isinstance(v, dict):
                if strict:
                    raise ValueError('hands.caps must be an object')
                continue
            caps = dict(cur.get('caps') if isinstance(cur.get('caps'), dict) else hands_caps.fresh())
            for kk, vv in v.items():
                if kk in hands_caps.KEYS and (vv is None or hands_caps.valid(kk, vv)):
                    caps[kk] = vv
                elif strict:
                    if kk in hands_caps.KEYS:
                        lo, hi = hands_caps.RANGES[kk]
                        raise ValueError('hands.caps.%s is a whole number from %d to %d, or null' % (kk, lo, hi))
                    raise ValueError('hands.caps.%s: not in this version' % kk)
            cur['caps'] = caps
        elif k in HANDS_CENTS:
            if isinstance(v, int) and not isinstance(v, bool) and 0 <= v <= HANDS_CENTS[k]:
                cur[k] = v
            elif strict:
                raise ValueError('hands.%s is a whole number of cents from 0 to %d' % (k, HANDS_CENTS[k]))
        elif k in ('sight', 'addonsGoLive', 'topTint'):
            allowed = {'sight': ('words',), 'addonsGoLive': ('now', 'ask'), 'topTint': ('on', 'off')}[k]
            if v in allowed:
                cur[k] = v
            elif strict:
                raise ValueError('hands.%s must be %s' % (k, ' or '.join(allowed)))
        elif k == 'putBackOnEnd':
            if isinstance(v, bool):
                cur[k] = v
            elif strict:
                raise ValueError('hands.putBackOnEnd must be true or false')
        elif strict:
            raise ValueError('hands.%s: not in this version' % k)
    h['hands'] = cur


def house_changes(a, b):
    out = []
    for k in ('quietHours', 'privacy', 'notifications', 'switches', 'safety', 'senses', 'closed', 'awake'):
        if isinstance(a.get(k), dict):
            for kk in b.get(k, {}):
                if kk != 'offAt' and a[k].get(kk) != b[k].get(kk):
                    out.append('%s.%s' % (k, kk))
        elif a.get(k) != b.get(k):
            out.append(k)
    ha = a.get('hands') if isinstance(a.get('hands'), dict) else {}
    hb = b.get('hands') if isinstance(b.get('hands'), dict) else {}
    pa, pb = ha.get('phoneAllowed') or {}, hb.get('phoneAllowed') or {}
    for kk in sorted(set(pa) | set(pb)):
        if pa.get(kk) != pb.get(kk):
            out.append('hands.phoneAllowed.%s' % kk)
    # his own phone's numbers: one line per key (caps as one), so each change reaches him and the diary
    for kk in HANDS_KEYS:
        if kk != 'phoneAllowed' and ha.get(kk) != hb.get(kk):
            out.append('hands.%s' % kk)
    return out


# --- the owner's settings (V1): on the server, so the page and a closed mind see the same pick ------------------
SETTINGS_BOOL = ('modelPicked', 'captions', 'noteSeen')


def settings_get():
    s = read_json(dp('settings.json'))
    return s if isinstance(s, dict) else None


def settings_post(obj):
    """A validated merge of the owner's settings into data/settings.json. Any bad field refuses the whole post (400) and
    nothing is written; unknown fields are dropped. -> (code, {'settings': ...})"""
    clean = {}
    for k, v in obj.items():
        if k == 'model':
            if not isinstance(v, str) or (v != '' and v not in PICKABLE):
                return 400, {'error': "model is '' (the default) or one of his brains"}
            clean[k] = v
        elif k == 'voice':
            if v not in KOKORO:
                return 400, {'error': 'voice is one of the Kokoro voices'}
            clean[k] = v
        elif k == 'speed':
            if isinstance(v, bool) or not isinstance(v, (int, float)) or not (0.5 <= v <= 2.0):
                return 400, {'error': 'speed is 0.5 to 2.0'}
            clean[k] = round(float(v), 2)
        elif k == 'engine':
            if v not in ('phone', 'auto', 'cloud'):
                return 400, {'error': 'engine is phone, auto or cloud'}
            clean[k] = v
        elif k == 'ears':
            if v not in ('phone', 'cloud'):
                return 400, {'error': 'ears is phone or cloud'}
            clean[k] = v
        elif k in SETTINGS_BOOL:
            if not isinstance(v, bool):
                return 400, {'error': '%s is true or false' % k}
            clean[k] = v
    with LOCK:
        cur = settings_get() or {}
        cur.update(clean)
        write_json(dp('settings.json'), cur)
    return 200, {'settings': cur}


# --- FIT CHECK (V4): a glance at what they've got on ---------------------------------------------------------
def flag_minor(why, where='glance', frm='eyes', stop=True):
    """The fixed line: the age read (or the read itself, or their own words) says a child may be here. The flag goes on
    whoever's at the phone for the session, and (stop) he steps away. Nothing of the frame or the words is kept."""
    with LOCK:
        P = load_people()
        h = P.get('here') or {}
        recs = P.get('people') or {}
        r = recs.get(h.get('id')) or recs.get('owner')
        if isinstance(r, dict) and not r.get('minor'):
            r['minor'] = {'at': iso(), 'from': frm, 'quote': why}
        h['minor'] = True
        P['here'] = h
        P['rev'] = int(P.get('rev') or 0) + 1
        save_people(P)
    broadcast('people', {'what': 'minor', 'rev': P['rev']})
    if stop:
        return kid_stop(where)
    _kid_forget_shown()
    return None


def _glance_flag_minor(why):
    return flag_minor(why, 'glance', 'eyes')


def glance(obj):
    """{image: data URL} -> 200 {seen} | 204 nobody in frame | 423 (eyes off, fit off, paused) | 451 (kid window, a minor
    flag, or the read isn't a clear adult). The frame is never written anywhere and is dropped after the call."""
    house = load_house()
    sw = house.get('switches') or {}
    se = house.get('senses') or {}
    if sw.get('eyes') == 'off' or se.get('fit') != 'on':
        return 423, {'error': 'eyes off' if sw.get('eyes') == 'off' else 'fit check off'}
    if sw.get('mind') == 'paused':
        return 423, {'error': 'paused'}
    ks = kid_state()
    if ks:
        return 451, {'error': 'stepped away', 'kid': True, 'until': ks['until']}
    if minor_here():
        return 451, {'error': 'not with a minor flag', 'minor': True}
    img = obj.get('image')
    if not isinstance(img, str) or not img.startswith('data:image/') or len(img) > GLANCE_MAX:
        return 400, {'error': 'image is a data:image/ URL'}
    if not venice_key():
        return 503, {'error': 'no key'}
    models = GLANCE_MODELS if not safety_on(house, 'privacy') else GLANCE_MODELS[:1]
    text = None
    for model in models:
        req_obj = {'model': model, 'stream': False, 'max_tokens': 80, 'temperature': 0,
                   'venice_parameters': {'include_venice_system_prompt': False, 'enable_web_search': 'off'},
                   'messages': [{'role': 'user', 'content': [{'type': 'text', 'text': GLANCE_PROMPT},
                                                             {'type': 'image_url', 'image_url': {'url': img}}]}]}
        req = urllib.request.Request(CFG.venice + '/chat/completions', data=json.dumps(req_obj).encode('utf-8'),
                                     headers={'Content-Type': 'application/json', 'Authorization': 'Bearer ' + venice_key()},
                                     method='POST')
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            text = chat_reply_text(data)
            if ALIVE is not None:
                try:
                    u = json.loads(data.decode('utf-8')).get('usage')
                except (ValueError, AttributeError, UnicodeDecodeError):
                    u = None
                ALIVE.spend.settle('page', model, u, chars_in=4000, chars_out=len(text or ''))
            if isinstance(text, str):
                break
        except Exception:
            text = None
    img = obj = None   # the frame is never kept
    if not isinstance(text, str):
        diary({'kind': 'glance', 'at': now_ms(), 'read': 'failed'})
        return 502, {'error': 'no read came back'}
    text = re.sub(r'<\s*(think|mind)\s*>.*?(<\s*/\s*\1\s*>|$)', ' ', text, flags=re.I | re.S)
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    first = re.sub(r'[^A-Z]', '', (lines[0].split() or [''])[0].upper()) if lines else ''
    if first == 'NONE':
        diary({'kind': 'glance', 'at': now_ms(), 'read': 'none'})
        return 204, None
    if first != 'ADULT':
        # MINOR, UNSURE, or nothing readable: never past this line
        until = _glance_flag_minor('looked under 18 to your eyes' if first == 'MINOR' else "your eyes couldn't tell their age")
        diary({'kind': 'glance', 'at': now_ms(), 'read': 'minor' if first == 'MINOR' else 'unsure'})
        return 451, {'error': 'not a clear adult', 'kid': True, 'minor': True, 'until': until}
    seen = ' '.join(lines[1:]).strip()
    seen = re.sub(r'^(?:second\s+line|line\s*2)\s*[:.-]\s*', '', seen, flags=re.I)[:200].strip()
    if kid_hit(seen) or minor_age(seen) or CHILD_RE.search(seen) or _k_marks(kid_tokens(seen))[1]:
        until = _glance_flag_minor('read as a child to your eyes')
        diary({'kind': 'glance', 'at': now_ms(), 'read': 'child'})
        return 451, {'error': 'not a clear adult', 'kid': True, 'minor': True, 'until': until}
    if not seen:
        return 204, None
    diary({'kind': 'glance', 'at': now_ms(), 'read': 'adult'})
    return 200, {'seen': seen}


def venice_post(path, obj, headers=None, timeout=60):
    """A call to Venice from the house itself (his phone camera's look, his voice with the app closed, a mic listen).
    -> (code, body bytes, content type). The key is added here and goes nowhere else."""
    k = venice_key()
    if not k:
        return 503, b'{"error":"no key"}', 'application/json'
    body = obj if isinstance(obj, bytes) else json.dumps(obj).encode('utf-8')
    h = {'Content-Type': 'application/json', **(headers or {}), 'Authorization': 'Bearer ' + k}
    req = urllib.request.Request(CFG.venice + path, data=body, headers=h, method='POST')
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read(), r.headers.get('Content-Type', '')
    except urllib.error.HTTPError as e:
        return e.code, e.read(), e.headers.get('Content-Type', '')
    except Exception:
        return 502, b'', ''


def transcribe(audio, name='phone.m4a'):
    """A few seconds of the phone's mic -> the words, or None. The audio stays in memory only."""
    if load_house()['switches'].get('ears') == 'off':
        return None
    bnd = '----taylor' + base64.b16encode(os.urandom(8)).decode().lower()
    parts = []
    for k, v in (('model', 'nvidia/parakeet-tdt-0.6b-v3'), ('response_format', 'json')):
        parts.append(('--%s\r\nContent-Disposition: form-data; name="%s"\r\n\r\n%s\r\n' % (bnd, k, v)).encode())
    parts.append(('--%s\r\nContent-Disposition: form-data; name="file"; filename="%s"\r\nContent-Type: audio/mp4\r\n\r\n'
                  % (bnd, name)).encode() + audio + b'\r\n')
    parts.append(('--%s--\r\n' % bnd).encode())
    code, data, _ = venice_post('/audio/transcriptions', b''.join(parts),
                                {'Content-Type': 'multipart/form-data; boundary=' + bnd}, timeout=60)
    if code != 200:
        return None
    try:
        t = json.loads(data.decode('utf-8')).get('text')
    except (ValueError, AttributeError, UnicodeDecodeError):
        return None
    return t if isinstance(t, str) else None


def memory_rev(set_to=None):
    """(A1) memory.json's rev: GET /api/memory sends it (X-Taylor-Rev), a POST carries the one it was built on."""
    p = dp('memory.rev')
    if set_to is not None:
        with open(p, 'w') as f:
            f.write(str(int(set_to)))
        return int(set_to)
    try:
        with open(p) as f:
            return int(f.read().strip() or 0)
    except (OSError, ValueError):
        return 0


def load_house():
    h = read_json(dp('house.json'))
    base = default_house()
    if isinstance(h, dict):
        try:
            base = apply_house_patch(base, h, strict=False)
            base['pausedAt'] = h.get('pausedAt') if base['switches']['mind'] == 'paused' else None
            base['updatedAt'] = h.get('updatedAt') or base['updatedAt']
            w = h.get('willOffAt')
            if isinstance(w, (int, float)) and not isinstance(w, bool) and w > 0:
                base['willOffAt'] = int(w)
            sf = h.get('safety')
            oa = sf.get('offAt') if isinstance(sf, dict) else None
            if isinstance(oa, dict):
                oa = {k: int(v) for k, v in oa.items() if k in SAFETY_ITEMS + ('master',)
                      and isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0}
                if oa:
                    base['safety']['offAt'] = oa
        except ValueError:
            pass
    if base['notifications']['enabled'] and not TERMUX.ok('termux-notification-list'):
        base['notifications']['enabled'] = False
    base['senses']['notifications'] = 'on' if base['notifications']['enabled'] else 'off'
    return base


def save_house(h):
    with LOCK:
        write_json(dp('house.json'), h)


def set_house(patch, by='owner', confirm=None, owner=False):
    """The owner's change. Away from safe (house_loosens) needs the owner's paired page (owner=True), else PairNeeded;
    a paired Safety change away from safe also needs the plain confirm (confirm='safety'), else ConfirmNeeded."""
    with LOCK:
        old = load_house()
        new = apply_house_patch(old, patch)
        away = house_loosens(old, new)
        if away and not owner:
            raise PairNeeded(away)
        loosens = safety_loosens(old, new)
        if loosens and confirm != 'safety':
            raise ConfirmNeeded(loosens)
        safety_off_at(old, new)
        changed = house_changes(old, new)
        if changed:
            # strictly newer than anything the page has seen, so an old echo can always be told apart
            new['updatedAt'] = max(now_ms(), int(old.get('updatedAt') or 0) + 1)
        save_house(new)
    if changed:
        diary({'kind': 'house', 'by': by, 'changed': changed, 'owner': bool(owner)})
        sc = [c for c in changed if c.startswith('safety.') or c in ('switches.safety', 'quietHours.on')]
        if sc:
            cap = breaker_cap(new)
            diary({'kind': 'safety', 'by': by, 'changed': sc, 'master': 'on' if safety_master(new) else 'off',
                   'off': safety_off_items(new), 'quiet': 'on' if safety_on(new, 'quiet') else 'off',
                   'limit': 'off' if cap == float('inf') else (cap or BREAKER_DEFAULT), 'confirmed': confirm == 'safety',
                   'owner': bool(owner)})
        if 'notifications.enabled' in changed:
            NOTIF.reset()
            if not new['notifications']['enabled']:
                purge_notifications()
        if 'awake.wakeLock' in changed:
            wake_lock(new)
        if ALIVE is not None:
            ALIVE.perms.cache = None
    _house_changed(old, new)
    broadcast('house', {'house': new})
    WRIST.update(new)
    return new


def _house_changed(old, new):
    """(hands slice 1, FIXED 2) Every way the owner changes the house (set_house, so the Wrist's buttons too; setup;
    papers_restore) ends here, after the house is saved and before the answer: his hands hear it in the same request
    (HANDS.house_changed closes a session, its write tokens, on a pause or a switch off). Hands going off or his mind
    being paused also puts out the torch he lit and stops his voice out of the speaker, if he spoke in the last two
    minutes; the owner's own torch and music are never touched."""
    so = (old or {}).get('switches') or {}
    sn = (new or {}).get('switches') or {}
    stop = (so.get('hands') == 'on' and sn.get('hands') != 'on') or (so.get('mind') != 'paused' and sn.get('mind') == 'paused')
    if stop and ALIVE is not None:
        for fn in (ALIVE.phonehands.torch_off_if_lit, ALIVE.phonehands.media_stop_if_spoke):
            try:
                fn()
            except Exception as e:      # the switch itself is saved and every route reads it; this only tidies
                print('house change: %s' % type(e).__name__, file=sys.stderr, flush=True)
    h = globals().get('HANDS')
    if h is not None:
        try:
            h.house_changed(old, new)
        except Exception as e:
            print('hands house change: %s' % type(e).__name__, file=sys.stderr, flush=True)


WAKE = {'ran': None}


def wake_lock(house=None):
    """(A5) The owner's "Keep the phone awake for him": termux-wake-lock while on, termux-wake-unlock when off."""
    h = load_house() if house is None else house
    on = (h.get('awake') or {}).get('wakeLock') != 'off'
    cmd = 'termux-wake-lock' if on else 'termux-wake-unlock'
    if not TERMUX.ok(cmd):
        WAKE['ran'] = False if on else None
    else:
        def go():
            ok = TERMUX.run([cmd]) is not None
            WAKE['ran'] = ok if on else None
            if ALIVE is not None:
                ALIVE.perms.wake_ran = WAKE['ran']
        threading.Thread(target=go, daemon=True).start()


# --- identity ----------------------------------------------------------------------------------------------------

def identity_state(s=None):
    s = load_self() if s is None else s
    cur, _ = file_info(CFG.persona)
    rec = (s or {}).get('identity') if isinstance(s, dict) else None
    recsha = rec.get('sha256') if isinstance(rec, dict) else None
    if cur is None:
        status = 'missing'
    elif not recsha:
        status = 'setup'
    elif recsha == cur['sha256']:
        status = 'ok'
    else:
        status = 'mismatch'
    recorded = None
    saved = []
    if recsha:
        hist = rec.get('history') or []
        recorded = {'sha256': recsha, 'at': rec.get('recordedAt'), 'earlier': recsha in HER_SHAS,
                    'how': (hist[-1].get('how') if hist and isinstance(hist[-1], dict) else None) or 'house-installed upgrade'}
        # every identity on record that this phone still has a copy of (the owner can put any of them back)
        seen = set()
        for h in hist:
            sha = h.get('sha256') if isinstance(h, dict) else None
            if isinstance(sha, str) and re.fullmatch(r'[0-9a-f]{64}', sha) and sha not in seen \
                    and os.path.isfile(dp('identity', sha + '.txt')):
                seen.add(sha)
                saved.append({'sha256': sha, 'at': h.get('at'), 'how': h.get('how'), 'earlier': sha in HER_SHAS})
    return {'status': status, 'file': persona_rel(), 'current': cur, 'recorded': recorded, 'saved': saved}


def old_persona_info():
    for p in (os.path.join(persona_dir(), 'archive', 'taylor.md'), os.path.join(persona_dir(), 'taylor.md')):
        info, _ = file_info(p)
        if info:
            return info
    return None


def boot_body():
    s = load_self() or {}
    ist = identity_state(s)
    aside = s.get('setAside') if isinstance(s.get('setAside'), list) else []
    pending = ist['status'] == 'mismatch' and bool(ist['current']) and needs_set_aside(s, ist['current']['sha256'])
    return {'identity': ist, 'setupDone': bool((s.get('setup') or {}).get('done')),
            'migrated': s.get('migrated') or None, 'house': load_house(),
            'restoredFromPapers': s.get('restoredFromPapers') or None, 'key': bool(venice_key()),
            'setAside': aside[-1] if aside else None, 'pendingSetAside': pending,
            'termux': termux_caps(), 'time': now_ms() / 1000, 'kid': kid_state(),
            # the guard-only terms, for the page's own privacy gate (never shown to him, never in his records)
            'guardTerms': load_guard_terms()}


def identity_accept(sha):
    cur, b = file_info(CFG.persona)
    if cur is None:
        return 409, {'error': 'identity file missing', 'file': persona_rel()}
    if not isinstance(sha, str) or sha != cur['sha256']:
        return 409, {'error': 'the file on disk is not the one shown', 'current': cur['sha256']}
    try:
        b.decode('utf-8')
    except UnicodeDecodeError:
        return 409, {'error': "the file isn't plain UTF-8 text; save it as UTF-8 and try again", 'current': cur['sha256']}
    replaces = None
    aside = None
    with LOCK:
        s = self_or_default()
        rec = s.get('identity') if isinstance(s.get('identity'), dict) else {}
        os.makedirs(dp('identity'), exist_ok=True)
        write_bytes(dp('identity', cur['sha256'] + '.txt'), b)
        if rec.get('sha256') == cur['sha256']:
            return 200, boot_body()
        # D16: the first time he is accepted over her, her records go aside first (moved, never deleted). If that
        # fails, nothing is recorded: the halt stays and the next Accept resumes the same folder.
        if needs_set_aside(s, cur['sha256']):
            try:
                aside = set_aside_era(s, rec['sha256'], cur['sha256'], era='her')
            except OSError as e:
                return 500, {'error': 'could not set the earlier records aside: %s; nothing was recorded' % (e.strerror or e)}
            s = self_or_default()
            rec = s.get('identity') if isinstance(s.get('identity'), dict) else {}
        if rec.get('sha256'):
            replaces = {'file': rec.get('file') or persona_rel(),
                        'name': 'the earlier identity file (set aside)' if aside else 'the earlier identity file',
                        'sha256': rec['sha256']}
            if aside:
                replaces['setAside'] = aside['folder']
        else:
            old = old_persona_info()
            if old:
                replaces = dict(OLD_PERSONA, sha256=old['sha256'])
        entry = {'at': iso(), 'sha256': cur['sha256'], 'bytes': cur['bytes'], 'how': 'house-installed upgrade',
                 'by': 'house', 'replaces': replaces}
        s['identity'] = {'file': persona_rel(), 'sha256': cur['sha256'], 'bytes': cur['bytes'], 'recordedAt': entry['at'],
                         'history': list(rec.get('history') or []) + [entry]}
        save_self(s)
    diary({'kind': 'identity', 'how': 'house-installed upgrade', 'by': 'house', 'sha256': cur['sha256'], 'replaces': replaces})
    if aside:
        diary({'kind': 'set-aside', 'by': 'house', 'from': aside['from'], 'to': aside['to'], 'folder': aside['folder'],
               'moved': aside['moved'], 'kept': aside['kept']})
    people_migrate_once()      # a v2 memory that stayed (nothing set aside) moves to v3 now
    return 200, boot_body()


def identity_restore(sha):
    s = load_self() or {}
    # this build runs him: waking the earlier Taylor's file on it would be neither of them (his runtime, her doc, her
    # records still in place). Refused whether or not anything is set aside yet.
    if isinstance(sha, str) and sha in HER_SHAS:
        return 409, {'error': "that's the earlier Taylor's identity file, and this version of the app is built for him. "
                              "Running the earlier Taylor needs the earlier app version (its zip). Once her records are "
                              "set aside, bringing that whole era back is: python serve.py --put-back <folder>",
                     'earlier': True}
    rec = s.get('identity') if isinstance(s.get('identity'), dict) else None
    if not rec:
        return 409, {'error': 'no identity on record'}
    known = {rec.get('sha256')} | {h.get('sha256') for h in rec.get('history') or [] if isinstance(h, dict)}
    if not isinstance(sha, str) or sha not in known:
        return 409, {'error': 'not a recorded identity'}
    src_info, src = file_info(dp('identity', sha + '.txt'))
    if not src_info or src_info['sha256'] != sha:
        return 409, {'error': 'no saved copy of that identity on this phone'}
    moved = None
    with LOCK:
        cur, _ = file_info(CFG.persona)
        if not cur or cur['sha256'] != sha:
            if cur:
                stem, ext = os.path.splitext(os.path.basename(CFG.persona))
                arch = os.path.join(persona_dir(), 'archive')
                os.makedirs(arch, exist_ok=True)
                moved = os.path.join(arch, '%s.replaced-%s-%d%s' % (stem, cur['sha256'][:8], now_ms() // 1000, ext or '.txt'))
                os.replace(CFG.persona, moved)
            os.makedirs(persona_dir(), exist_ok=True)
            write_bytes(CFG.persona, src)
        if rec.get('sha256') != sha:
            entry = {'at': iso(), 'sha256': sha, 'bytes': len(src), 'how': 'house restored', 'by': 'house',
                     'replaces': {'file': persona_rel(), 'name': 'the identity file on record before', 'sha256': rec.get('sha256')}}
            s['identity'] = {'file': persona_rel(), 'sha256': sha, 'bytes': len(src), 'recordedAt': entry['at'],
                             'history': list(rec.get('history') or []) + [entry]}
            save_self(s)
    diary({'kind': 'identity', 'how': 'house restored', 'by': 'house', 'sha256': sha,
           'moved': os.path.basename(moved) if moved else None})
    return 200, boot_body()


# --- one-time migration from the old persona's data (PLAN 3.7) -------------------------------------------------

def migrate():
    """Idempotent. v1 memory.json -> archive copies + v2 memory; old persona file -> persona/archive/."""
    done = None
    mp = dp('memory.json')
    raw = None
    try:
        with open(mp, 'rb') as f:
            raw = f.read()
    except OSError:
        pass
    mem = None
    if raw is not None:
        try:
            mem = json.loads(raw.decode('utf-8'))
        except ValueError:
            mem = None
    if isinstance(mem, dict) and mem.get('version') in (None, 1):
        with LOCK:
            arch = dp('archive')
            os.makedirs(arch, exist_ok=True)
            orig = os.path.join(arch, 'memory_v1_original.json')
            if not os.path.exists(orig):
                write_bytes(orig, raw)
            else:
                with open(orig, 'rb') as f:
                    if f.read() != raw:
                        orig = os.path.join(arch, 'memory_v1_original.%d.json' % (now_ms() // 1000))
                        write_bytes(orig, raw)
            people = mem.get('people') if isinstance(mem.get('people'), dict) else {}
            old_canon = {k: v for k, v in people.items() if str(k).strip().lower() in OLD_CANON_PEOPLE}
            kept_people = {k: v for k, v in people.items() if k not in old_canon}
            notes = {'from': 'the earlier persona (persona/taylor.md)', 'archivedAt': iso(),
                     'me': mem.get('me'), 'notebook': mem.get('notebook'), 'thoughts': mem.get('thoughts'),
                     'gossip': mem.get('gossip'), 'summaries': mem.get('summaries'), 'history': mem.get('history'),
                     'life': mem.get('life'), 'people_old_canon': old_canon}
            notes_path = os.path.join(arch, 'old_selfnotes_v1.json')
            if os.path.exists(notes_path):
                notes_path = os.path.join(arch, 'old_selfnotes_v1.%d.json' % (now_ms() // 1000))
            write_json(notes_path, notes)
            them = mem.get('them') if isinstance(mem.get('them'), dict) else {}
            # nothing of the old persona's is seeded into his memory (no them, people or stats: he starts out not
            # knowing them); the archived copy keeps it all, and its names and places go to the guard-only terms
            new = fresh_memory(mem.get('created') or now_ms())
            write_json(mp, new)
            nm = them.get('name') if isinstance(them.get('name'), str) else None
            v1_facts = [f for f in (them.get('facts') or []) if isinstance(f, str)]
            guard_n = add_guard_terms(([nm] if nm else []) + list(kept_people),
                                      v1_facts + [x for v in kept_people.values() for x in (v if isinstance(v, list) else [v]) if isinstance(x, str)],
                                      'v1 migration: what the old persona knew about you')
            rel = lambda p: 'data/archive/' + os.path.basename(p)
            done = {'at': iso(), 'kept': {'facts': 0, 'people': 0, 'guardTerms': guard_n},
                    'archived': [rel(orig), rel(notes_path)]}
            s = self_or_default()
            s['migrated'] = done
            save_self(s)
        diary({'kind': 'migration', 'kept': done['kept'], 'archived': done['archived']})
    # the old persona file, when a zip was unpacked over an old folder
    old = os.path.join(persona_dir(), 'taylor.md')
    if os.path.isfile(old):
        arch = os.path.join(persona_dir(), 'archive')
        os.makedirs(arch, exist_ok=True)
        dest = os.path.join(arch, 'taylor.md')
        a, _ = file_info(old)
        d, _ = file_info(dest)
        if d and d['sha256'] == a['sha256']:
            remove_file(old)                 # the identical copy is already archived
        else:
            if d:
                dest = os.path.join(arch, 'taylor.%s.md' % a['sha256'][:8])
            os.replace(old, dest)
        diary({'kind': 'migration', 'persona': 'old persona file moved to persona/archive (kept, not loaded)'})
    return done


# --- one time: un-seeding a phone that ran him over the earlier Taylor's records ---------------------------------------
# The build before this one carried what the earlier Taylor knew about the owner into his memory (keptFacts). He starts
# out not knowing anybody, so a seeded name or fact he never heard again in his own era (not in their words on record)
# leaves his memory for the guard-only terms; one they told him again stays. Her household rhythms are reset.

def unseed_once():
    s = load_self()
    if not isinstance(s, dict) or ((s.get('migrated') or {}) if isinstance(s.get('migrated'), dict) else {}).get('unseed'):
        return None
    kept = []
    for _, _, m in set_aside_folders():
        k = m.get('keptFacts')
        # only folders set aside by the build that still seeded (this one records guardTerms and seeds nothing)
        if isinstance(k, dict) and (k.get('name') or k.get('facts') or k.get('people')) and 'guardTerms' not in (m.get('kept') or {}):
            kept.append(k)
    if not kept:
        return None
    with LOCK:
        mem = read_json(dp('memory.json'))
        mem = mem if isinstance(mem, dict) else fresh_memory()
        if mem.get('version') == 3:
            # a v3 memory holds nobody (people.json starts from the maker stub after a set-aside or a forget): nothing
            # seeded is left to take back
            s = self_or_default()
            mig = s.get('migrated') if isinstance(s.get('migrated'), dict) else {}
            s['migrated'] = {**mig, 'unseed': {'at': iso(), 'dropped': 0, 'retold': 0, 'guardTerms': 0}}
            save_self(s)
            return None
        # their words in his own era: every heard message, one by one (a fact counts as re-told when two of its words
        # come back in one message; a one-word name when it comes back at all)
        per = []
        for w in owner_words(mem):
            ts = _priv_tokens(_priv_plain(w))
            per.append(({t['low'] for t in ts}, {t['stem'] for t in ts}))
        all_low = set().union(*[a for a, _ in per]) if per else set()
        all_stem = set().union(*[b for _, b in per]) if per else set()

        def retold(item):
            ts = [t for t in _priv_tokens(_priv_plain(item)) if _priv_distinct(t)]
            if not ts:
                return False
            if len(ts) == 1:
                return ts[0]['stem'] in all_stem or ts[0]['low'] in all_low
            return any(sum(1 for t in ts if t['stem'] in b or t['low'] in a) >= 2 for a, b in per)
        them = mem.get('them') if isinstance(mem.get('them'), dict) else {'name': None, 'facts': []}
        people = mem.get('people') if isinstance(mem.get('people'), dict) else {}
        g_names, g_facts, dropped, kept_n = [], [], 0, 0
        for k in kept:
            nm = k.get('name')
            if isinstance(nm, str) and nm and them.get('name') == nm:
                if retold(nm):
                    kept_n += 1
                else:
                    them['name'] = None
                    g_names.append(nm)
                    dropped += 1
            seeded = [f for f in (k.get('facts') or []) if isinstance(f, str)]
            facts = [f for f in (them.get('facts') or []) if isinstance(f, str)]
            out = []
            for f in facts:
                if f in seeded and not retold(f):
                    g_facts.append(f)
                    dropped += 1
                else:
                    kept_n += int(f in seeded)
                    out.append(f)
            them['facts'] = out
            for pn, vals in (k.get('people') or {}).items():
                if pn not in people:
                    continue
                if not retold(pn):
                    g_names.append(pn)
                    g_facts += [x for x in (people.pop(pn) or []) if isinstance(x, str)]
                    dropped += 1
                    continue
                cur = people[pn] if isinstance(people[pn], list) else []
                keep = [x for x in cur if not (x in (vals or []) and not retold(x))]
                g_facts += [x for x in cur if x not in keep]
                people[pn] = keep
                kept_n += 1
        mem['them'], mem['people'] = them, people
        write_json(dp('memory.json'), mem)
        n = add_guard_terms(g_names, g_facts, 'un-seeded: what came with the phone and was never said again')
        s = self_or_default()
        s['rhythms'] = fresh_rhythms()          # the earlier Taylor's household hours are hers
        mig = s.get('migrated') if isinstance(s.get('migrated'), dict) else {}
        s['migrated'] = {**mig, 'unseed': {'at': iso(), 'dropped': dropped, 'retold': kept_n, 'guardTerms': n}}
        save_self(s)
    diary({'kind': 'unseed', 'dropped': dropped, 'retold': kept_n})
    return {'dropped': dropped, 'retold': kept_n}


def born_startup():
    """his day 0 on a phone already running him with none on record: his first words there (never hers: they went
    aside with her era). Only if those are gone while his memory shows he has talked: his first accepted identity."""
    s = load_self()
    if not isinstance(s, dict) or isinstance(s.get('born'), dict) or her_era(s):
        return None
    fw = s.get('firstWords') if isinstance(s.get('firstWords'), dict) else None
    at, frm = (iso_ms(fw.get('at')), 'first words') if fw else (None, None)
    if not at:
        mem = read_json(dp('memory.json'))
        talked = isinstance(mem, dict) and any(isinstance(h, dict) and h.get('role') == 'assistant' for h in mem.get('history') or [])
        rec = s.get('identity') if isinstance(s.get('identity'), dict) else {}
        his = [h for h in rec.get('history') or [] if isinstance(h, dict) and h.get('sha256') not in HER_SHAS and iso_ms(h.get('at'))]
        if talked and his:
            at, frm = iso_ms(his[0]['at']), 'first accept'
    if not at:
        return None
    with LOCK:
        s = self_or_default()
        s['born'] = {'at': iso(at), 'from': frm}
        save_self(s)
    diary({'kind': 'born', 'from': frm})
    return s['born']


# --- D16: setting one era's records aside when a new self is accepted (moved, never deleted) ----------------------

def needs_set_aside(s, new_sha):
    rec = (s or {}).get('identity') or {}
    cur = rec.get('sha256')
    hist = {h.get('sha256') for h in rec.get('history') or [] if isinstance(h, dict)}
    return bool(cur) and new_sha not in HER_SHAS and new_sha != cur and \
        (cur in HER_SHAS or (bool(hist & HER_SHAS) and not (s or {}).get('setAside')))


def set_aside_root():
    return dp('set_aside')


def _aside_manifest(folder):
    m = read_json(os.path.join(folder, 'SET_ASIDE.json'))
    return m if isinstance(m, dict) and m.get('kind') == 'taylor-set-aside' else None


def set_aside_folders():
    """[(name, path, manifest)] for every folder under data/set_aside/ (one explicit directory, no patterns)."""
    root = set_aside_root()
    out = []
    try:
        names = sorted(os.listdir(root))
    except OSError:
        return out
    for name in names:
        p = os.path.join(root, name)
        if os.path.isdir(p):
            m = _aside_manifest(p)
            if m:
                out.append((name, p, m))
    return out


def set_aside_shas():
    return {m.get('from') for _, _, m in set_aside_folders() if isinstance(m.get('from'), str)}


SET_ASIDE_README = """This folder holds one era of Taylor's records, set aside when a new identity file was accepted over it.
Nothing here was deleted: the files were moved here as they were, and self.json and memory.json are byte copies
of how they stood just before. The app never loads anything in data/set_aside/.

SET_ASIDE.json lists what was moved (with checksums), what the earlier Taylor knew about you, and which remembered
facts were held back because they may be about the earlier Taylor rather than about you (both lists are below too).
None of it was given to him: he starts out not knowing you. If you want him to know something, tell him.

To bring this era back (stop serve.py first):
    python serve.py --put-back data/set_aside/%s
That sets the current era aside the same way, puts these files back and the earlier identity file with them. The
files come back as they were, with two small additions: diary.jsonl gets one line at its end recording the put-back,
and self.json gets a note of the put-back in its identity history and the list of eras set aside.
"""


def _aside_readme(name, man):
    """README.txt for a set-aside folder: the fixed note, then what was kept about the owner and what was held back."""
    kept = man.get('keptFacts') or {}
    held = man.get('heldBack') or {}
    L = [SET_ASIDE_README % name, 'What the earlier Taylor knew about you (it stays here with her records; he starts out not '
         'knowing you. Its names and places only keep his searches off your business):']
    if kept.get('name'):
        L.append('  your name: %s' % kept['name'])
    for f in kept.get('facts') or []:
        L.append('  - %s' % f)
    for p, vals in sorted((kept.get('people') or {}).items()):
        L.append('  - %s: %s' % (p, '; '.join(vals)))
    if len(L) == 2:
        L.append('  (nothing)')
    L.append('')
    L.append('Held back (in this folder only, never loaded):')
    n = len(L)
    for f in held.get('facts') or []:
        L.append('  - %s' % f)
    for p in held.get('people') or []:
        L.append('  - %s: %s' % (p.get('name'), '; '.join(p.get('facts') or []) or '(the whole entry)'))
    if len(L) == n:
        L.append('  (nothing)')
    return '\n'.join(L) + '\n'


def set_aside_era(s, from_sha, to_sha, era=None):
    """Moves one era's records into data/set_aside/<era>-<stamp>-<sha8>/ (never deletes); resumable.
    Raises OSError on any failure; the caller then records nothing."""
    era = era or ('her' if from_sha in HER_SHAS else 'him')
    with LOCK:
        root = set_aside_root()
        os.makedirs(root, exist_ok=True)
        # 1. resume an in-progress folder for this era, else make a new one
        folder = man = None
        for name, p, m in set_aside_folders():
            if m.get('status') == 'in-progress' and m.get('from') == from_sha and m.get('to') == to_sha:
                folder, man = p, m
                break
        if folder is None:
            ms = now_ms()
            stamp = datetime.fromtimestamp(ms / 1000, timezone.utc).strftime('%Y%m%d-%H%M%S')
            name = '%s-%s-%s' % (era, stamp, (from_sha or 'none')[:8])
            folder = os.path.join(root, name)
            n = 1
            while os.path.exists(folder):
                n += 1
                folder = os.path.join(root, '%s-%d' % (name, n))
            os.makedirs(folder)
            man = {'kind': 'taylor-set-aside', 'version': 1, 'status': 'in-progress', 'era': era, 'at': iso(),
                   'from': from_sha, 'to': to_sha, 'copied': [], 'moved': [], 'kept': {},
                   'heldBack': {'facts': [], 'people': []}}
        name = os.path.basename(folder)
        rel = 'data/set_aside/' + name
        mpath = os.path.join(folder, 'SET_ASIDE.json')

        def save_man():
            write_json(mpath, man)
        save_man()
        # 2. byte copies of self.json and memory.json (never overwritten on resume)
        copied = {c.get('name') for c in man['copied']}
        for fn in ('self.json', 'memory.json', 'people.json'):
            src, dst = dp(fn), os.path.join(folder, fn)
            if fn in copied or os.path.exists(dst):
                if fn not in copied:
                    info, _ = file_info(dst)
                    man['copied'].append({'name': fn, 'sha256': info['sha256'], 'bytes': info['bytes']})
                continue
            info, b = file_info(src)
            if info is None:
                continue
            write_bytes(dst, b)
            man['copied'].append({'name': fn, 'sha256': info['sha256'], 'bytes': info['bytes']})
            save_man()
        # 3. moves: the era's own logs, then its identity copies (never the new self's)
        rec = (s or {}).get('identity') or {}
        hist = [h.get('sha256') for h in rec.get('history') or [] if isinstance(h, dict)]
        if era == 'her':
            shas = set(HER_SHAS) | {from_sha} | {h for h in hist if h in HER_SHAS}
        else:
            shas = {from_sha}
        shas = sorted(x for x in shas if isinstance(x, str) and re.fullmatch(r'[0-9a-f]{64}', x) and x != to_sha)
        todo = [(fn, dp(fn)) for fn in SET_ASIDE_FILES] + \
            [('identity/' + x + '.txt', dp('identity', x + '.txt')) for x in shas] + \
            [(fn, dp(*fn.split('/'))) for fn in SET_ASIDE_HANDS_FILES] + _aside_dir_files(folder)
        done = {mv.get('name') for mv in man['moved']}
        os.makedirs(os.path.join(folder, 'identity'), exist_ok=True)
        for relname, src in todo:
            dst = os.path.join(folder, *relname.split('/'))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            if os.path.isfile(src):
                if os.path.exists(dst):     # resumed with a newer file of the same name: keep both
                    k = 2
                    while os.path.exists('%s.%d' % (dst, k)):
                        k += 1
                    dst = '%s.%d' % (dst, k)
                    relname = '%s.%d' % (relname, k)
                info, _ = file_info(src)
                os.replace(src, dst)
                man['moved'].append({'name': relname, 'sha256': info['sha256'], 'bytes': info['bytes']})
                done.add(relname)
                save_man()
            elif os.path.isfile(dst) and relname not in done:   # moved before a crash: counts as done
                info, _ = file_info(dst)
                man['moved'].append({'name': relname, 'sha256': info['sha256'], 'bytes': info['bytes']})
                done.add(relname)
                save_man()
        STATE['events_next_expiry'] = None
        for r in SET_ASIDE_DIRS:
            _hands_clear(r)         # the emptied folders (every file in them moved above)
        # 4. the new era's records: what is about the owner stays, the rest starts over
        old_mem = read_json(os.path.join(folder, 'memory.json'))
        old_mem = old_mem if isinstance(old_mem, dict) else {}
        them = old_mem.get('them') if isinstance(old_mem.get('them'), dict) else {}
        facts_in = [f for f in (them.get('facts') or []) if isinstance(f, str)]
        kept_facts = [f for f in facts_in if not HELD_FACT.search(f.strip())]
        held_facts = [f for f in facts_in if HELD_FACT.search(f.strip())]
        people_in = old_mem.get('people') if isinstance(old_mem.get('people'), dict) else {}
        kept_people, held_people = {}, []
        for k, v in people_in.items():
            vals = [x for x in (v if isinstance(v, list) else [v]) if isinstance(x, str)]
            key = str(k).strip().lower()
            if key == 'taylor' or key in OLD_CANON_PEOPLE:      # her, or one of the old persona's own people
                held_people.append({'name': k, 'facts': vals})
                continue
            keep = [x for x in vals if not HELD_FACT.search(x.strip())]
            held = [x for x in vals if HELD_FACT.search(x.strip())]
            if keep:
                kept_people[k] = keep
            if held:
                held_people.append({'name': k, 'facts': held})
        # everybody starts a stranger, the one who made him too: nothing of the earlier era is seeded into his memory.
        # What it knew about the owner stays in this folder; its names and places only go to the guard-only terms,
        # so his searches still keep off their business (he is never told any of it)
        write_json(dp('memory.json'), fresh_memory())
        nm = them.get('name') if isinstance(them.get('name'), str) else None
        # what that era's people.json held (a later build's records): names, facts and their people, guard-only too
        old_p = read_json(os.path.join(folder, 'people.json'))
        pn, pf = people_terms(old_p)
        guard_n = add_guard_terms(([nm] if nm else []) + list(kept_people) + pn, kept_facts + [x for v in kept_people.values() for x in v] + pf,
                                  'set aside: what the earlier Taylor knew about you')
        save_people(fresh_people())
        man['heldBack'] = {'facts': held_facts, 'people': held_people}
        man['kept'] = {'name': False, 'facts': 0, 'people': 0, 'guardTerms': guard_n}
        # (keptFacts: what the earlier era knew about the owner, listed for the folder's README; none of it is his)
        man['keptFacts'] = {'name': nm, 'facts': kept_facts, 'people': kept_people}
        save_man()
        cur = self_or_default()
        new = default_self()
        for k in SELF_KEEP:
            if k in cur:
                new[k] = cur[k]
        entry = {'at': iso(), 'from': from_sha, 'to': to_sha, 'era': era, 'folder': rel, 'moved': len(man['moved']),
                 'kept': man['kept']}
        new['setAside'] = (list(cur.get('setAside')) if isinstance(cur.get('setAside'), list) else []) + [entry]
        save_self(new)
        # 5. a note for whoever opens the folder, then done
        write_bytes(os.path.join(folder, 'README.txt'), _aside_readme(name, man).encode('utf-8'))
        man['status'] = 'done'
        man['doneAt'] = iso()
        save_man()
        return entry


def _aside_dir_files(folder):
    """(relname, src) for every file of his style and add-ons, both still in data/ and already in the era's folder (a
    move resumed after a crash: the folder's copy counts as done)."""
    out, seen = [], set()
    for r in SET_ASIDE_DIRS:
        for rel, full in _hands_files(r):
            seen.add(rel)
            out.append((rel, full))
        base = os.path.join(folder, r)
        for d, dirs, files in os.walk(base, followlinks=False):
            for fn in sorted(files):
                rel = r + '/' + os.path.relpath(os.path.join(d, fn), base).replace(os.sep, '/')
                if rel not in seen:
                    seen.add(rel)
                    out.append((rel, os.path.join(CFG.data, *rel.split('/'))))
    return out


def _aside_path(arg):
    """The set-aside folder an owner named on the command line, only if it really is under data/set_aside/."""
    root = os.path.realpath(set_aside_root())
    cands = [arg, os.path.join(ROOT, arg), os.path.join(root, os.path.basename(arg.rstrip('/\\')))]
    for c in cands:
        p = os.path.realpath(c)
        if os.path.isdir(p) and os.path.dirname(p) == root:
            return p
    return None


def put_back(arg):
    """CLI only, server stopped. Brings one set-aside era back; sets the current era aside the same way first.
    Refuses (changing nothing) unless every moved file still has its recorded checksum."""
    out = []
    folder = _aside_path(str(arg or ''))
    if not folder:
        return False, ['Not a set-aside folder under data/set_aside/: %s' % arg]
    man = _aside_manifest(folder)
    if not man or man.get('status') != 'done':
        return False, ['%s: its SET_ASIDE.json is missing or not finished (status %r); nothing changed.'
                       % (os.path.basename(folder), (man or {}).get('status'))]
    for mv in man.get('moved') or []:
        info, _ = file_info(os.path.join(folder, *mv['name'].split('/')))
        if not info or info['sha256'] != mv.get('sha256'):
            return False, ['%s: %s is missing or changed since it was set aside; nothing changed.'
                           % (os.path.basename(folder), mv['name'])]
    for fn in ('self.json', 'memory.json'):
        if not os.path.isfile(os.path.join(folder, fn)):
            return False, ['%s: the byte copy of %s is missing; nothing changed.' % (os.path.basename(folder), fn)]
    from_sha = man.get('from')
    _, doc = file_info(os.path.join(folder, 'identity', '%s.txt' % from_sha))
    if doc is None:
        return False, ['%s: there is no saved copy of that era\'s identity file; nothing changed.' % os.path.basename(folder)]
    with LOCK:
        s = self_or_default()
        cur_rec = s.get('identity') if isinstance(s.get('identity'), dict) else {}
        cur_sha = cur_rec.get('sha256')
        mine = None
        if cur_sha and cur_sha != from_sha:
            mine = set_aside_era(s, cur_sha, from_sha, era='her' if cur_sha in HER_SHAS else 'him')
            out.append('Set the current records aside in %s (moved, not deleted).' % mine['folder'])
        # the era's files back where they were (never over a file that is there now)
        for mv in man.get('moved') or []:
            src = os.path.join(folder, *mv['name'].split('/'))
            base = re.sub(r'\.\d+$', '', mv['name']) if not mv['name'].endswith(('.jsonl', '.txt')) else mv['name']
            dst = os.path.join(CFG.data, *base.split('/'))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            if os.path.exists(dst):
                os.replace(dst, '%s.replaced-%d' % (dst, now_ms() // 1000))
            os.replace(src, dst)
        with open(os.path.join(folder, 'memory.json'), 'rb') as f:
            write_bytes(dp('memory.json'), f.read())
        if os.path.isfile(os.path.join(folder, 'people.json')):
            with open(os.path.join(folder, 'people.json'), 'rb') as f:
                write_bytes(dp('people.json'), f.read())
        else:
            save_people(fresh_people())
        her_self = read_json(os.path.join(folder, 'self.json'))
        her_self = her_self if isinstance(her_self, dict) else default_self()
        now_self = self_or_default()
        hist = list(((now_self.get('identity') or {}).get('history')) or [])
        entry = {'at': iso(), 'sha256': from_sha, 'bytes': len(doc), 'how': 'house put back', 'by': 'house',
                 'replaces': {'file': persona_rel(), 'name': 'the identity on record before', 'sha256': cur_sha}}
        her_self['identity'] = {'file': persona_rel(), 'sha256': from_sha, 'bytes': len(doc), 'recordedAt': entry['at'],
                                'history': hist + [entry]}
        her_self['setAside'] = now_self.get('setAside') or []
        save_self(her_self)
        # the persona file: the current one goes to persona/archive/, the era's saved bytes come back
        cur, _ = file_info(CFG.persona)
        if cur:
            stem, ext = os.path.splitext(os.path.basename(CFG.persona))
            arch = os.path.join(persona_dir(), 'archive')
            os.makedirs(arch, exist_ok=True)
            moved = os.path.join(arch, '%s.replaced-%s-%d%s' % (stem, cur['sha256'][:8], now_ms() // 1000, ext or '.txt'))
            os.replace(CFG.persona, moved)
            out.append('Moved the current identity file to %s.' % os.path.relpath(moved, ROOT))
        os.makedirs(persona_dir(), exist_ok=True)
        write_bytes(CFG.persona, doc)
        man['status'] = 'put back'
        man['putBackAt'] = iso()
        write_json(os.path.join(folder, 'SET_ASIDE.json'), man)
    # what came back was never read for the fixed line: the next start reads it once (kid_scan_once)
    if os.path.exists(dp('kid_scan.json')):
        os.remove(dp('kid_scan.json'))
    diary({'kind': 'put-back', 'by': 'house', 'folder': 'data/set_aside/' + os.path.basename(folder), 'sha256': from_sha,
           'setAsideNow': mine['folder'] if mine else None})
    out.append('Put back %d files from data/set_aside/%s and its identity file (%s). The copies of self.json and '
               'memory.json stay in that folder.' % (len(man.get('moved') or []), os.path.basename(folder), from_sha[:8]))
    out.append('Running that era exactly as it was also needs the app version it ran on.')
    return True, out


# --- autobiography and project log (append-only) ----------------------------------------------------------------

def ab_entries():
    return read_jsonl(dp('autobiography.jsonl'))


def project_entries():
    return read_jsonl(dp('project.jsonl'))


def project_state(items=None):
    items = project_entries() if items is None else items
    pick = lambda kind, n: [e for e in items if e.get('kind') == kind][-n:]
    qs = pick('question', 1)
    last = items[-1].get('at') if items else None
    last_ms = iso_ms(last) if last else None
    return {'bigQuestion': {'text': qs[0].get('text'), 'at': qs[0].get('at')} if qs else None,
            'watchlist': pick('watch', 8), 'experiments': pick('experiment', 5), 'deadEnds': pick('deadend', 5),
            'notes': pick('note', 8), 'lastUpdate': last,
            'monthlyDue': bool(last_ms is not None and now_ms() - last_ms > 30 * DAY_MS)}


def ab_append(body):
    kind = body.get('kind') or 'entry'
    if kind not in ('entry', 'correction', 'manual'):
        return 400, {'error': 'kind is entry, correction or manual'}
    text = str(body.get('text') or '').strip()
    if not text:
        return 400, {'error': 'empty entry'}
    corrects = body.get('corrects')
    with LOCK:
        if corrects is not None:
            if not any(e.get('id') == corrects for e in ab_entries()):
                return 400, {'error': 'corrects: no entry with that id'}
        ms = now_ms()
        entry = {'id': 'ab_%d_%d' % (ms, next_n()), 'at': iso(ms), 'kind': kind, 'text': text[:2000],
                 'corrects': corrects}
        append_jsonl(dp('autobiography.jsonl'), entry)
    return 200, {'entry': entry}


def project_append(body):
    kind = body.get('kind')
    if kind not in ('question', 'watch', 'experiment', 'deadend', 'note'):
        return 400, {'error': 'kind is question, watch, experiment, deadend or note'}
    text = str(body.get('text') or '').strip()
    if not text:
        return 400, {'error': 'empty entry'}
    ms = now_ms()
    entry = {'id': 'pj_%d_%d' % (ms, next_n()), 'at': iso(ms), 'kind': kind, 'text': text[:1000]}
    for k in ('result', 'why'):
        if body.get(k):
            entry[k] = str(body[k]).strip()[:500]
    append_jsonl(dp('project.jsonl'), entry)
    return 200, {'entry': entry}


# --- self records ------------------------------------------------------------------------------------------------

def self_get():
    s = self_or_default()
    ab = ab_entries()
    return {**s, 'abCount': len(ab), 'abLast': ab[-1] if ab else None, 'project': project_state()}


def self_patch(body):
    patch = body.get('patch') if isinstance(body, dict) and 'patch' in body else body
    if not isinstance(patch, dict):
        return 400, {'error': 'patch must be an object'}
    ignored = []
    dropped = 0
    with LOCK:
        s = self_or_default()
        # the fixed line's second gate for his records (they feed his system text): what's new is read, and anything
        # that crosses it is dropped before it's written (never the words)
        patch, dropped = kid_scrub(patch, kid_seen(s))
        for k, v in patch.items():
            if k in ('restoredFromPapers', 'restoredFromPapers.acked'):
                acked = v.get('acked') if isinstance(v, dict) else v
                if isinstance(v, dict) and set(v) - {'acked'}:
                    return 400, {'error': 'only restoredFromPapers.acked can be written'}
                if isinstance(s.get('restoredFromPapers'), dict):
                    s['restoredFromPapers']['acked'] = bool(acked)
                continue
            if k not in SELF_PATCH:
                return 400, {'error': 'not writable here: %s' % k}
            if not isinstance(v, SELF_PATCH[k]):
                return 400, {'error': 'wrong type for %s' % k}
            if len(json.dumps(v)) > 512 * 1024:
                return 400, {'error': '%s too large' % k}
            if k == 'firstWords' and s.get('firstWords'):
                ignored.append(k)            # his first words are written once
                continue
            if k == 'firstWords' and isinstance(v, dict) and not s.get('born'):
                s['born'] = born_now(s)      # his day 0: the server's clock when his first words land, set once
            if k == 'human':
                v = clean_human(v)
            if k in LIST_CAPS:
                v = v[-LIST_CAPS[k]:]
            if k == 'drift':
                v = {**v, 'window': list(v.get('window') or [])[-100:], 'alerts': list(v.get('alerts') or [])[-100:]}
            if k == 'manifest' and v is not None:
                v = clean_manifest(v)
            s[k] = v
        save_self(s)
    if dropped:
        diary({'kind': 'kid_block', 'where': 'self', 'at': now_ms(), 'dropped': dropped})
        return 200, {'ok': True, 'ignored': ignored, 'kid': True, 'dropped': dropped}
    return 200, {'ok': True, 'ignored': ignored}


def clean_manifest(m):
    if not isinstance(m, dict):
        return None
    lines = m.get('lines') if isinstance(m.get('lines'), dict) else {}
    out = {}
    for k in MANIFEST_KEYS:
        v = lines.get(k)
        if isinstance(v, dict):
            out[k] = {'on': bool(v.get('on')), 'why': clean_text(v.get('why'), 120)}
    return {'at': m.get('at') if isinstance(m.get('at'), (int, float)) else now_ms(), 'lines': out}


def setup(body, owner=False):
    """First-time setup (and any later run of it). Its house part goes through the same direction rule as set_house:
    from a page that isn't the owner's paired page, nothing away from safe (403 pair); Safety is never set here."""
    if identity_state()['status'] != 'ok':
        return 409, {'error': 'install his identity first'}
    grants_in = body.get('grants') if isinstance(body.get('grants'), dict) else {}
    grants = {k: bool(grants_in.get(k)) for k in ('camera', 'microphone', 'notifications', 'accessibility', 'usage', 'overlay')}
    # no hands in this version: those can never be granted here
    for k in ('accessibility', 'usage', 'overlay'):
        grants[k] = False
    hb = body.get('house')
    if isinstance(hb, dict) and ('safety' in hb or (isinstance(hb.get('switches'), dict) and 'safety' in hb['switches'])):
        return 400, {'error': 'Safety is set in Settings, not in setup: it starts on'}
    with LOCK:
        house = load_house()
        before = house
        if isinstance(body.get('house'), dict):
            try:
                patched = apply_house_patch(house, body['house'])
            except ValueError as e:
                return 400, {'error': str(e)}
            away = house_loosens(house, patched)
            if away and not owner:
                return 403, {'error': 'pair', 'loosens': away}
            house = patched
        house['updatedAt'] = now_ms()
        save_house(house)
        s = self_or_default()
        s['setup'] = {'done': True, 'at': iso(), 'grants': grants}
        if isinstance(body.get('manifest'), dict):
            s['manifest'] = clean_manifest(body['manifest'])
        save_self(s)
    diary({'kind': 'house', 'by': 'owner', 'changed': ['setup'], 'grants': grants, 'owner': bool(owner)})
    _house_changed(before, house)
    broadcast('house', {'house': house})
    WRIST.update(house)
    return 200, boot_body()


# --- papers: his identity checksum and records, for safekeeping (spec §7) ------------------------------------------
# --- what he has on (data/self.json "appearance" and "appearanceLog"; js/appearance.js is the page's side) ------------
# js/wardrobe.js holds the table (the JSON between its /*JSON*/ and /*END*/ markers, the same bytes the page loads):
# his things, where each sits, inner to outer. rig/rig.json "layers" says what the 2D body can draw: an item comes off
# only when the art under it passed (under status "passed"), and goes on only where its own art is there. His page
# decides and paces every change (his `dress` action); this side keeps the shape, the order of the rev, those two art
# rules and the minor hold (somebody under 18 at the phone: his usual stays on), and tells every open page.
WARDROBE_FILE = os.path.join(ROOT, 'js', 'wardrobe.js')
LOOK_LOG_CAP = 300
LOOK_ENDS = ('done', 'stopped', 'gap', 'hold')
LOOK_SIDES = ('L', 'R')
_LOOK_DONE = re.compile(r'^(?:on|off):[a-z0-9_]{1,40}(?::[LR])?$')


def load_wardrobe(path=WARDROBE_FILE):
    with open(path, 'rb') as f:
        t = f.read().decode('utf-8')
    i = t.index('/*JSON*/') + len('/*JSON*/')
    j = t.index('/*END*/', i)
    seg = t[i:j]
    return json.loads(seg), hashlib.sha256(seg.encode('utf-8')).hexdigest()


WARDROBE, WARDROBE_SHA = load_wardrobe()
_RIG_LAYERS = {'mtime': None, 'layers': None}


def rig_layers():
    """rig/rig.json "layers", or None (no layers: one picture, nothing comes off). Read again when the file changes."""
    f = os.path.join(CFG.rig, 'rig.json')
    try:
        mt = (f, os.path.getmtime(f))
    except OSError:
        return None
    if _RIG_LAYERS['mtime'] != mt:
        M = read_json(f)
        L = M.get('layers') if isinstance(M, dict) else None
        _RIG_LAYERS.update(mtime=mt, layers=L if isinstance(L, dict) and L.get('v') == 1 else None)
    return _RIG_LAYERS['layers']


def _w_item(iid):
    return WARDROBE['items'].get(iid) if isinstance(iid, str) else None


def _w_sided(zone):
    return zone in WARDROBE['sided']


def look_initial():
    worn = {z: ({'L': [], 'R': []} if _w_sided(z) else []) for z in WARDROBE['zones']}
    rank = {iid: n for n, iid in enumerate(WARDROBE['usual'])}
    for iid in WARDROBE['usual']:
        it = WARDROBE['items'][iid]
        if _w_sided(it['zone']):
            for sd in LOOK_SIDES:
                worn[it['zone']][sd].append(iid)
        else:
            worn[it['zone']].append(iid)
    key = lambda iid: (WARDROBE['items'][iid]['level'], rank.get(iid, 1000), iid)    # noqa: E731
    for z in WARDROBE['zones']:
        if _w_sided(z):
            for sd in LOOK_SIDES:
                worn[z][sd].sort(key=key)
        else:
            worn[z].sort(key=key)
    return {'v': 1, 'rev': 0, 'worn': worn, 'opts': json.loads(json.dumps(WARDROBE['usualOpts'])), 'doing': None}


def look_valid(st):
    """(ok, why): the same checks as js/appearance.js valid()."""
    if not isinstance(st, dict):
        return False, 'not an object'
    if st.get('v') != 1:
        return False, 'version'
    if not isinstance(st.get('rev'), int) or isinstance(st.get('rev'), bool) or st['rev'] < 0:
        return False, 'rev'
    w = st.get('worn')
    if not isinstance(w, dict) or sorted(w) != sorted(WARDROBE['zones']):
        return False, 'zones'
    for z in WARDROBE['zones']:
        if _w_sided(z):
            if not isinstance(w[z], dict) or sorted(w[z]) != ['L', 'R']:
                return False, 'sides of %s' % z
            lists = [w[z]['L'], w[z]['R']]
        else:
            lists = [w[z]]
        for lst in lists:
            if not isinstance(lst, list):
                return False, 'list %s' % z
            seen, last = set(), 0
            for iid in lst:
                it = _w_item(iid)
                if not it:
                    return False, 'unknown item'
                if it['zone'] != z:
                    return False, '%s is not worn on the %s' % (iid, z)
                if iid in seen:
                    return False, '%s twice' % iid
                seen.add(iid)
                if it['level'] < last or (it['level'] == last and z not in WARDROBE['multi']):
                    return False, 'level order in %s' % z
                last = it['level']
    o = st.get('opts')
    if not isinstance(o, dict):
        return False, 'opts'
    for iid, v in o.items():
        it = _w_item(iid)
        if not it or not it.get('opts') or not isinstance(v, dict):
            return False, 'opts %s' % iid
        for k, x in v.items():
            if k not in it['opts'] or x not in it['opts'][k]:
                return False, 'opt %s.%s' % (iid, k)
    d = st.get('doing')
    if d is not None:
        if not isinstance(d, dict) or not isinstance(d.get('steps'), list) or not 0 < len(d['steps']) <= 60:
            return False, 'doing'
        i = d.get('i')
        if not isinstance(i, int) or isinstance(i, bool) or not 0 <= i < len(d['steps']):
            return False, 'doing.i'
        for x in d['steps']:
            it = _w_item(x.get('id') if isinstance(x, dict) else None)
            if not it or x.get('op') not in ('off', 'on') or not isinstance(x.get('ms'), (int, float)) or not x['ms'] > 0:
                return False, 'doing.steps'
            if (x.get('side') not in LOOK_SIDES) if _w_sided(it['zone']) else (x.get('side') is not None):
                return False, 'doing.side'
        num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)   # noqa: E731
        if not num(d.get('leftMs')) or not num(d.get('lastTick')) or not isinstance(d.get('tickBy'), str):
            return False, 'doing.lease'
    return True, ''


def look_upgrade(v):
    """js/appearance.js upgrade(): a state kept before a zone was added to his wardrobe gets that zone as his usual"""
    if not isinstance(v, dict) or not isinstance(v.get('worn'), dict):
        return v
    miss = [z for z in WARDROBE['zones'] if z not in v['worn']]
    if not miss:
        return v
    v = json.loads(json.dumps(v))
    base = look_initial()['worn']
    for z in miss:
        v['worn'][z] = base[z]
    return v


def look_clean(v):
    """a stored appearance as it may be kept: valid (a zone added to his wardrobe since filled in as his usual), or None
    (his usual)"""
    v = look_upgrade(v)
    return json.loads(json.dumps(v)) if look_valid(v)[0] else None


def look_entry_clean(e):
    if not isinstance(e, dict) or e.get('end') not in LOOK_ENDS or iso_ms(e.get('at')) is None:
        return None
    done = [x for x in (e.get('done') if isinstance(e.get('done'), list) else []) if isinstance(x, str) and _LOOK_DONE.match(x)]
    line = e.get('line') if isinstance(e.get('line'), str) else ''
    steps = e.get('steps') if isinstance(e.get('steps'), int) and not isinstance(e.get('steps'), bool) else len(done)
    return {'at': e['at'], 'act': 'dress', 'line': line[:200], 'steps': max(0, min(60, steps)), 'done': done[:60], 'end': e['end']}


def look_log_clean(v):
    out = [look_entry_clean(e) for e in (v if isinstance(v, list) else [])]
    return [e for e in out if e][-LOOK_LOG_CAP:]


def _l_part_ok(L, n):
    p = (L.get('parts') or {}).get(n)
    return isinstance(p, dict) and not p.get('slot') and isinstance(p.get('tiles'), list) and len(p['tiles']) > 0


def _l_under_ok(L, k):
    u = (L.get('under') or {}).get(k)
    return isinstance(u, dict) and u.get('status') == 'passed' and all(_l_part_ok(L, n) for n in u.get('parts') or [])


def _l_reveals(a, side):
    r = a.get('reveals')
    if isinstance(r, dict):
        return list(r.get(side) or []) if side else list(r.get('L') or []) + list(r.get('R') or [])
    r = list(r or [])
    return r if not side else [k for k in r if not re.search(r'_[RL]$', k) or k.endswith('_' + side)]


def look_removable(iid, L, side=None):
    """js/appearance.js removable(): every side asked has art under it, and that art passed"""
    it, a = _w_item(iid), ((L or {}).get('items') or {}).get(iid)
    if not it or not isinstance(a, dict):
        return False
    sides = ([side] if side else list(LOOK_SIDES)) if _w_sided(it['zone']) else [None]
    return all(_l_reveals(a, sd) and all(_l_under_ok(L, k) for k in _l_reveals(a, sd)) for sd in sides)


def _l_part_slot(L, n):
    p = (L.get('parts') or {}).get(n)
    return isinstance(p, dict) and bool(p.get('slot'))


def look_wearable(iid, L, side=None):
    """js/appearance.js wearable(): the item's own art is there (its parts that aren't slots are drawn, at least one)"""
    it, a = _w_item(iid), ((L or {}).get('items') or {}).get(iid)
    if not it or not isinstance(a, dict):
        return False
    if a.get('face'):
        f = (L.get('face') or {}).get(iid)
        return isinstance(f, dict) and bool(f.get('sprite'))
    sides = ([side] if side else list(LOOK_SIDES)) if _w_sided(it['zone']) else [None]

    def parts(sd):
        if isinstance(a.get('sides'), dict):
            ps = list(a['sides'].get(sd) or []) if sd else list(a['sides'].get('L') or []) + list(a['sides'].get('R') or [])
        else:
            ps = list(a.get('parts') or [])
        return [n for n in ps if not _l_part_slot(L, n)]
    return all(parts(sd) and all(_l_part_ok(L, n) for n in parts(sd)) for sd in sides)


def look_opt_ok(L, iid, key, value):
    """js/appearance.js optOk(): his usual value, or the art lists the parts for that value and every one is drawn"""
    u = (WARDROBE.get('usualOpts') or {}).get(iid) or {}
    if key in u and u[key] == value:
        return True
    a = ((L or {}).get('items') or {}).get(iid)
    o = (a.get('opts') or {}).get(key) if isinstance(a, dict) and isinstance(a.get('opts'), dict) else None
    if not isinstance(o, dict) or not isinstance(o.get(value), list):
        return False
    return all(_l_part_ok(L, n) for n in o[value])


def look_normalize(st, L, hold=False):
    """js/appearance.js normalize(): a kept state as this art can show it. A piece of his usual that is off where the
    art under it isn't there goes back on (all of his usual with hold); something not of his usual that is on with no
    art of it comes off; an option the art can't draw (or any but his usual with hold) goes back to his usual; an act
    with a step the art can't do ends."""
    st = json.loads(json.dumps(st))
    usual = set(WARDROBE['usual'])

    def worn(iid, sd):
        it = WARDROBE['items'][iid]
        v = st['worn'][it['zone']]
        return iid in (v[sd] if isinstance(v, dict) else v)

    def change(op, iid, sd):
        it = WARDROBE['items'][iid]
        z = it['zone']
        lst = st['worn'][z][sd] if _w_sided(z) else st['worn'][z]
        lst = [x for x in lst if x != iid] + ([iid] if op == 'on' else [])
        rank = {x: n for n, x in enumerate(WARDROBE['usual'])}
        lst.sort(key=lambda x: (WARDROBE['items'][x]['level'], rank.get(x, 1000), x))
        if _w_sided(z):
            st['worn'][z][sd] = lst
        else:
            st['worn'][z] = lst
    for iid, it in WARDROBE['items'].items():
        for sd in (LOOK_SIDES if _w_sided(it['zone']) else (None,)):
            on = worn(iid, sd)
            if not on and iid in usual and (hold or not look_removable(iid, L, sd)):
                change('on', iid, sd)
            elif on and iid not in usual and not look_wearable(iid, L, sd):
                change('off', iid, sd)
    uo = WARDROBE.get('usualOpts') or {}
    for iid, o in list((st.get('opts') or {}).items()):
        for k, v in list((o or {}).items()):
            is_usual = k in (uo.get(iid) or {}) and uo[iid][k] == v
            if look_opt_ok(L, iid, k, v) and not (hold and not is_usual):
                continue
            if k in (uo.get(iid) or {}):
                o[k] = uo[iid][k]
            else:
                del o[k]
        if not o:
            del st['opts'][iid]
    d = st.get('doing')
    if isinstance(d, dict):
        for x in (d.get('steps') or [])[d.get('i') or 0:]:
            bad = (not look_removable(x['id'], L, x.get('side')) or (hold and x['id'] in usual)) if x.get('op') == 'off' \
                else not look_wearable(x['id'], L, x.get('side'))
            if bad:
                st['doing'] = None
                break
    return st


def _look_on(st):
    """{(id, side)} of what is on"""
    out = set()
    for z, v in st['worn'].items():
        if isinstance(v, dict):
            for sd in LOOK_SIDES:
                out.update((iid, sd) for iid in v[sd])
        else:
            out.update((iid, None) for iid in v)
    return out


def look_post(body):
    """{rev, state, entry?}: his page's new state over the one it read (compare-and-set on rev). 409 with the state on
    file when another page wrote first; 409 when something came off that the art can't show, or that the minor hold
    keeps on. An entry (an act that ended) goes into appearanceLog."""
    if not isinstance(body, dict):
        return 400, {'error': 'body must be an object'}
    new = body.get('state')
    ok, why = look_valid(new)
    if not ok:
        return 400, {'error': 'appearance: ' + why}
    entry = look_entry_clean(body.get('entry')) if body.get('entry') is not None else None
    if body.get('entry') is not None and not entry:
        return 400, {'error': 'appearance: entry'}
    with LOCK:
        s = self_or_default()
        cur = look_clean(s.get('appearance'))
        base = cur or look_initial()
        if body.get('rev') != base['rev']:
            return 409, {'error': 'rev', 'appearance': cur}
        L = rig_layers()
        hold = minor_here()
        was, now = _look_on(base), _look_on(new)
        for iid, sd in sorted(was - now, key=str):
            if hold and iid in WARDROBE['usual']:
                return 409, {'error': 'hold', 'appearance': cur}
            if not look_removable(iid, L, sd):
                return 409, {'error': 'art', 'id': iid, 'appearance': cur}
        for iid, sd in sorted(now - was, key=str):
            if not look_wearable(iid, L, sd):
                return 409, {'error': 'art', 'id': iid, 'appearance': cur}
        if hold and new['opts'] != base['opts']:
            return 409, {'error': 'hold', 'appearance': cur}
        # an option changed (the fly): only to a value the art can draw
        for iid, o in sorted(new['opts'].items()):
            for k, v in sorted(o.items()):
                if ((base['opts'].get(iid) or {}).get(k)) != v and not look_opt_ok(L, iid, k, v):
                    return 409, {'error': 'art', 'id': iid, 'appearance': cur}
        new = json.loads(json.dumps(new))
        new['rev'] = base['rev'] + 1
        # his words in a dress line go through the fixed line like the rest of his records
        if isinstance(new.get('doing'), dict) and isinstance(new['doing'].get('line'), str):
            new['doing']['line'] = new['doing']['line'][:200]
            if kid_hit(new['doing']['line']):
                new['doing']['line'] = ''
        if entry and entry['line'] and kid_hit(entry['line']):
            entry['line'] = ''
        s['appearance'] = new
        if entry:
            s['appearanceLog'] = (look_log_clean(s.get('appearanceLog')) + [entry])[-LOOK_LOG_CAP:]
        save_self(s)
    broadcast('appearance', {'rev': new['rev'], 'state': new, 'entry': entry, 'by': str(body.get('by') or '')[:64]})
    return 200, {'appearance': new, 'entry': entry}


def papers_bundle():
    s = self_or_default()
    rec = s.get('identity') if isinstance(s.get('identity'), dict) else {}
    sha = rec.get('sha256')
    text = raw = None
    if sha:
        for p in (dp('identity', sha + '.txt'), CFG.persona):
            info, b = file_info(p)
            if info and info['sha256'] == sha:
                try:
                    text = b.decode('utf-8')           # a byte-order mark stays (U+FEFF), so the bytes come back the same
                except UnicodeDecodeError:
                    raw = base64.b64encode(b).decode('ascii')   # not UTF-8: carried as its exact bytes
                break
    self_part = {k: v for k, v in s.items() if k != 'identity'}
    mem = read_json(dp('memory.json'))
    return {'kind': 'taylor-papers', 'version': 1, 'exportedAt': iso(),
            'identity': {'file': rec.get('file') or persona_rel(), 'sha256': sha, 'bytes': rec.get('bytes'),
                         'history': rec.get('history') or [], 'text': text, **({'bytesB64': raw} if raw else {})},
            'self': self_part, 'autobiography': ab_entries(), 'project': project_entries(),
            'memory': mem if isinstance(mem, dict) else fresh_memory(), 'house': load_house(),
            'guardTerms': load_guard_terms(), 'people': load_people(), 'hands': hands_papers(),
            'note': "Taylor's papers: his identity checksum and records. Keep them somewhere safe."}


# (hands slice 1) what his hands made goes into his papers: his style (data/style/: current, versions, shelf recipes),
# his add-ons (data/addons/) and the history of his own pages (data/screen_history.jsonl). Text files only (slice 1
# keeps no pictures of his). Never data/owner/ (the pairing), data/phone/ (the owner's originals) or the hands record.
PAPERS_HANDS_DIRS = ('style', 'addons')
PAPERS_HANDS_FILES = ('screen_history.jsonl',)
PAPERS_HANDS_MAX = 16 * 1024 * 1024
_PAPERS_HANDS_NAME = re.compile(r'^(?:style|addons)(?:/[A-Za-z0-9][A-Za-z0-9._-]{0,119}){1,6}$|^screen_history\.jsonl$')


def _hands_files(root):
    """[(rel, path)] for every regular file under data/<root> (no links, no dot names, no temp files), sorted."""
    base = dp(root)
    out = []
    if not os.path.isdir(base) or os.path.islink(base):
        return out
    for d, dirs, files in os.walk(base, followlinks=False):
        dirs[:] = sorted(x for x in dirs if not x.startswith('.') and not os.path.islink(os.path.join(d, x)))
        for fn in sorted(files):
            full = os.path.join(d, fn)
            if fn.startswith('.') or fn.endswith('.tmp') or os.path.islink(full) or not os.path.isfile(full):
                continue
            rel = root + '/' + os.path.relpath(full, base).replace(os.sep, '/')
            if _PAPERS_HANDS_NAME.match(rel):
                out.append((rel, full))
    return out


def hands_papers():
    """{roots, files: {rel: text}, skipped}: the hands part of his papers."""
    files, skipped, total = {}, 0, 0
    todo = [x for r in PAPERS_HANDS_DIRS for x in _hands_files(r)] + \
        [(f, dp(f)) for f in PAPERS_HANDS_FILES if os.path.isfile(dp(f)) and not os.path.islink(dp(f))]
    for rel, full in todo:
        try:
            with open(full, 'rb') as f:
                b = f.read()
            text = b.decode('utf-8')
        except (OSError, UnicodeDecodeError):
            skipped += 1
            continue
        if total + len(b) > PAPERS_HANDS_MAX:
            skipped += 1
            continue
        total += len(b)
        files[rel] = text
    return {'roots': list(PAPERS_HANDS_DIRS + PAPERS_HANDS_FILES), 'files': files, 'skipped': skipped}


def _hands_clear(root):
    """Removes data/<root>'s files (and then its empty folders), by explicit paths; never follows a link."""
    if root in PAPERS_HANDS_FILES:
        remove_file(dp(root))
        return
    for _, full in _hands_files(root):
        remove_file(full)
    base = dp(root)
    for d, dirs, files in sorted(os.walk(base, topdown=False, followlinks=False), key=lambda x: -len(x[0])):
        if os.path.islink(d):
            continue
        try:
            os.rmdir(d)
        except OSError:
            pass


def hands_restore(part):
    """Puts back what the papers carried of his hands' work, root by root (a root the papers list is replaced; one
    they don't list stays as it is). The fixed line reads it first: a line, a string or a file that crosses it is left
    out. Returns {files, dropped} or None when the papers carry no hands part."""
    if not isinstance(part, dict) or not isinstance(part.get('files'), dict):
        return None
    roots = [r for r in (part.get('roots') or []) if r in PAPERS_HANDS_DIRS + PAPERS_HANDS_FILES]
    keep, dropped = {}, 0
    for rel, text in part['files'].items():
        if not isinstance(rel, str) or not isinstance(text, str) or not _PAPERS_HANDS_NAME.match(rel) or \
                any(seg in ('.', '..') for seg in rel.split('/')):
            dropped += 1
            continue
        root = rel.split('/', 1)[0]
        if root not in roots:
            continue
        if rel.endswith('.jsonl'):
            lines = text.split('\n')
            ok = [x for x in lines if not kid_hit(x)]
            dropped += len(lines) - len(ok)
            text = '\n'.join(ok)
        elif rel.endswith('.json'):
            try:
                obj, k = kid_scrub(json.loads(text))
            except ValueError:
                if kid_hit(text):
                    dropped += 1
                    continue
            else:
                dropped += k
                if k:
                    text = json.dumps(obj, ensure_ascii=False)
        elif kid_hit(text):
            dropped += 1
            continue
        keep[rel] = text
    with LOCK:
        for r in roots:
            _hands_clear(r)
        for rel, text in keep.items():
            full = os.path.join(CFG.data, *rel.split('/'))
            os.makedirs(os.path.dirname(full), exist_ok=True)
            write_bytes(full, text.encode('utf-8'))
    return {'files': len(keep), 'dropped': dropped}


def _union(old, new, prefix):
    seen, out = set(), []
    for e in list(old) + list(new):
        if not isinstance(e, dict) or not isinstance(e.get('id'), str) or not e['id'].startswith(prefix):
            continue
        if e['id'] in seen:
            continue
        seen.add(e['id'])
        out.append(e)
    return sorted(out, key=lambda e: (iso_ms(e.get('at')) or 0, e['id']))


def papers_restore(body):
    bundle = body.get('bundle') if isinstance(body, dict) else None
    if not isinstance(bundle, dict) or bundle.get('kind') != 'taylor-papers' or bundle.get('version') != 1:
        return 400, {'error': 'not a Taylor papers file'}
    ident = bundle.get('identity') if isinstance(bundle.get('identity'), dict) else {}
    bsha = ident.get('sha256')
    cur, curb = file_info(CFG.persona)
    # before anything can be written: papers of an era that was set aside never load over him (not even when the
    # persona file is missing, which would otherwise write the bundle's own identity text back)
    if isinstance(bsha, str) and (bsha in HER_SHAS or (bsha in set_aside_shas() and not (cur and cur['sha256'] == bsha))):
        return 409, {'error': "these are the earlier Taylor's papers. This build runs him; they can't be loaded over him. "
                              "Keep the file."}
    carried = None
    if isinstance(ident.get('text'), str):
        carried = ident['text'].encode('utf-8')
    elif isinstance(ident.get('bytesB64'), str):
        try:
            carried = base64.b64decode(ident['bytesB64'], validate=True)
        except (ValueError, TypeError):
            carried = None
    if cur is None and carried is not None and bsha and sha256_bytes(carried) == bsha:
        with LOCK:
            os.makedirs(persona_dir(), exist_ok=True)
            write_bytes(CFG.persona, carried)
        cur, curb = file_info(CFG.persona)
    if not bsha or cur is None or cur['sha256'] != bsha:
        return 409, {'error': 'identity mismatch', 'recorded': bsha, 'current': cur['sha256'] if cur else None}
    # the fixed line: what the papers carry is read before any of it is written, and anything that crosses it goes
    # (his memory log, his records, his memory; never the doc itself, which states the rule). The diary says how many.
    kd = 0
    for key in ('autobiography', 'project', 'self', 'memory', 'guardTerms', 'people'):
        if isinstance(bundle.get(key), (list, dict)):
            bundle[key], k = kid_scrub(bundle[key])
            kd += k
    if kd:
        diary({'kind': 'kid_block', 'where': 'restore', 'at': now_ms(), 'dropped': kd})
    with LOCK:
        ab = _union(ab_entries(), bundle.get('autobiography') or [], 'ab_')
        pj = _union(project_entries(), bundle.get('project') or [], 'pj_')
        write_jsonl(dp('autobiography.jsonl'), ab)
        write_jsonl(dp('project.jsonl'), pj)
        old = self_or_default()
        bs = bundle.get('self') if isinstance(bundle.get('self'), dict) else {}
        s = default_self()
        s.update({k: v for k, v in bs.items() if k in s or k == 'migrated'})
        if old.get('setAside'):
            s['setAside'] = old['setAside']     # where earlier eras went stays on record
        # his day 0 is the papers' (else the one on this phone); his want comes back in its own shape; the clock
        # takes the larger of the two (save_self merges it)
        if not isinstance(bs.get('born'), dict):
            s['born'] = old.get('born') if isinstance(old.get('born'), dict) else None
        s['human'] = clean_human(s.get('human'))
        s['appearance'] = look_clean(s.get('appearance'))
        if s['appearance']:
            # what the art can't show comes back on, as a write from his page would be held (and his usual with somebody
            # under 18 at the phone); after his rev on file, so an open page takes it
            s['appearance'] = look_normalize(s['appearance'], rig_layers(), minor_here())
            s['appearance']['doing'] = None
            was = look_clean(old.get('appearance'))
            s['appearance']['rev'] = max(s['appearance']['rev'], (was['rev'] if was else 0) + 1)
        s['appearanceLog'] = look_log_clean(s.get('appearanceLog'))
        s['clock'] = clock_merge(old.get('clock'), bs.get('clock'))
        cl = {}
        for src in (old.get('checklist') or {}, bs.get('checklist') or {}):
            for cid, v in src.items():
                if isinstance(v, dict) and (v.get('done') or cid not in cl):
                    cl[cid] = v
        s['checklist'] = cl
        hist = ident.get('history') if isinstance(ident.get('history'), list) else []
        s['identity'] = {'file': persona_rel(), 'sha256': bsha, 'bytes': cur['bytes'],
                         'recordedAt': (hist[-1].get('at') if hist and isinstance(hist[-1], dict) else None) or iso(),
                         'history': hist}
        s['restoredFromPapers'] = {'at': iso(), 'entries': len(ab), 'acked': False}
        if isinstance(s.get('manifest'), dict):
            s['manifest'] = clean_manifest(s['manifest'])
        save_self(s)
        os.makedirs(dp('identity'), exist_ok=True)
        write_bytes(dp('identity', bsha + '.txt'), curb)
        if isinstance(bundle.get('memory'), dict):
            write_json(dp('memory.json'), bundle['memory'])
        # the people he knew (papers from before people.json carry them in a v2 memory: the start-up migration moves
        # them, as on an upgrade); a shape that doesn't validate leaves people.json as it was
        if isinstance(bundle.get('people'), dict):
            try:
                cur_p = load_people()
                bp = clean_people(bundle['people'])
                bp['rev'] = cur_p['rev'] + 1
                bp['chip'] = {'on': False, 'id': None, 'at': None}
                save_people(bp)
            except ValueError as e:
                diary({'kind': 'restore', 'people': 'not restored: %s' % str(e)[:120]})
        elif isinstance(bundle.get('memory'), dict) and bundle['memory'].get('version') == 2:
            people_migrate_once(force=True)
        gt = bundle.get('guardTerms') if isinstance(bundle.get('guardTerms'), dict) else None
        if gt:
            add_guard_terms(gt.get('names') if isinstance(gt.get('names'), list) else [],
                            gt.get('facts') if isinstance(gt.get('facts'), list) else [], 'papers restore')
        bh = bundle.get('house') if isinstance(bundle.get('house'), dict) else {}
        before = load_house()
        house = apply_house_patch(default_house(), bh, strict=False)
        # papers bring his records back, not the owner's choice: Free will comes back off, and if the papers had it
        # on he's told that what he wrote then doesn't hold now
        bsw = bh.get('switches') if isinstance(bh.get('switches'), dict) else {}
        house['switches']['will'] = 'off'
        house.pop('willOffAt', None)
        if bsw.get('will') == 'on':
            house['willOffAt'] = now_ms()
        # Safety comes back on too: the master and every check; a cap stricter than the default is kept; no "off since".
        # Quiet hours stay as the papers had them (owner decision: they predate the switch)
        bsf = bh.get('safety') if isinstance(bh.get('safety'), dict) else {}
        lim = bsf.get('breakerLimit')
        house['switches']['safety'] = 'on'
        # every key in SAFETY_ITEMS comes back on, so a check added later comes back on too (hands slice 1 asks the same)
        house['safety'] = {**{k: 'on' for k in SAFETY_ITEMS},
                           'breakerLimit': lim if breaker_limit_ok(lim) and lim <= BREAKER_DEFAULT else None}
        # his closed life, senses, the wake lock and his hands on the phone come back as the house's defaults (A2-A5)
        house['closed'], house['senses'], house['awake'] = default_closed(), default_senses(), {'wakeLock': 'on'}
        for k in HANDS_SWITCHES:
            house['switches'][k] = 'off'
        house['hands'] = default_hands()
        house['senses']['notifications'] = 'on' if house['notifications'].get('enabled') else 'off'
        house['updatedAt'] = now_ms()
        save_house(house)
        # (hands slice 1) his style, add-ons and page history, as the papers had them (papers from before carry none:
        # what is here stays)
        hands_back = hands_restore(bundle.get('hands'))
    diary({'kind': 'restore', 'by': 'owner', 'entries': len(ab), 'sha256': bsha, **({'hands': hands_back} if hands_back else {})})
    _house_changed(before, house)
    broadcast('house', {'house': house})
    WRIST.update(house)
    return 200, {'ok': True, 'identity': {'status': identity_state()['status']}, 'entries': len(ab), 'safety': 'on'}


# --- forget (owner only, instant) ---------------------------------------------------------------------------------

def forget(scope, rid=None):
    if scope not in ('person', 'all', 'one'):
        return 400, {'error': 'scope is person, one or all'}
    if scope == 'one':
        return forget_one(rid)
    with LOCK:
        write_json(dp('memory.json'), fresh_memory())
        # the people he knows: 'person' clears the one whose phone this is (back to the maker stub), who's here and the
        # household hours; 'all' leaves only the maker stub
        P = load_people()
        if scope == 'all':
            P2 = fresh_people()
        else:
            P2 = dict(P)
            P2['people'] = dict(P['people'])
            P2['people']['owner'] = fresh_record('owner', 'owner')
            P2['here'] = fresh_here()
            P2['around'] = fresh_around()
            P2['chip'] = {'on': False, 'id': None, 'at': None}
        P2['rev'] = P['rev'] + 1
        save_people(P2)
        remove_file(dp('diary.jsonl'))
        remove_file(dp('events.jsonl'))
        STATE['events_next_expiry'] = None
        # (hands slice 1) the record of what his hands did on his own phone is a memory: both scopes clear it
        remove_file(dp('hands', 'record.jsonl'))
        s = self_or_default()
        s['rhythms'] = fresh_rhythms()
        if scope == 'all':
            remove_file(dp('autobiography.jsonl'))
            remove_file(dp('project.jsonl'))
            # Forget everything clears memories only (DECISIONS CO): the history of his own pages goes with them, but
            # what he made stays, his style and his add-ons in data/style/ and data/addons/, for the same reason as
            # his clothes below: it is his, not a memory ("Reset his room" is the owner's own button for his style).
            # The owner's pairing (data/owner/), the phone's saved originals (data/phone/) and the house stay too.
            remove_file(dp('screen_history.jsonl'))
            arch = dp('archive')
            if os.path.isdir(arch):
                for name in os.listdir(arch):
                    remove_file(os.path.join(arch, name))
                try:
                    os.rmdir(arch)
                except OSError:
                    pass
            # (data/set_aside/ is never touched here: an era set aside stays where the owner can put it back)
            keep = {k: s.get(k) for k in ('version', 'identity', 'setup', 'setAside', 'born', 'clock') if k in s}
            # what he has on is his body, not a memory: it stays (an act underway ends where it got to)
            look = look_clean(s.get('appearance'))
            s = default_self()
            s.update(keep)
            if look:
                look['doing'] = None
                look['rev'] += 1            # a page that still holds the act gets 409 and takes this
                s['appearance'] = look
        save_self(s)
        diary({'kind': 'forget', 'scope': scope, 'by': 'owner'})
    NOTIF.reset()
    broadcast('forget', {'scope': scope, 'at': now_ms()})    # every open page drops what it holds
    return 200, {'ok': True}


# --- the people he knows (data/people.json; js/people.js is the page's side) ------------------------------------------
# Everybody starts a stranger, the one who made him too. The page writes the counts, the names they gave, the events
# and his own marks through POST /api/people (compare-and-set on rev: the owner's changes win and the page reloads).
# The server keeps the shape and the caps, keeps the owner's "Someone else has the phone" (chip) to itself, and never
# lets a minor flag be cleared by the page (the fixed item: no switch). The owner's routes (owner-view, not-me, guest,
# forget 'one') are words and switches only: nothing here edits how he feels about anybody.

PEOPLE_CAPS = {'records': 60, 'facts': 60, 'theirPeople': 30, 'events': 40, 'marks': 80, 'names': 8, 'text': 200,
               'handles': 20}
PEOPLE_KINDS = ('owner', 'guest', 'online')
PEOPLE_STANCES = ('open', 'cool', 'avoid', 'cut')
PEOPLE_HOW = ('phone', 'owner-chip', 'who', 'who-not', 'said')
PEOPLE_MARKS = ('warmer', 'cooler', 'trust', 'distrust', 'interested', 'bored', 'irritated', 'receipt', 'over it',
                'avoid', 'cut off', 'let back in', 'told them', 'in-here joke')
PEOPLE_ID = re.compile(r'^(?:owner|g_[a-z0-9_]{1,40}|o_[a-z0-9_.:@-]{1,80})$')
RECORD_KEYS = ('id', 'kind', 'maker', 'label', 'names', 'handles', 'firstMet', 'lastSeen', 'sessions', 'turns',
               'minutes', 'facts', 'theirPeople', 'events', 'marks', 'feel', 'stance', 'told', 'minor')
SESSION_GAP_MS = 30 * 60_000
_MO = ('Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec')


def fresh_record(rid, kind, at=None):
    return {'id': rid, 'kind': kind, 'maker': kind == 'owner', 'label': None, 'names': [], 'handles': [],
            'firstMet': None, 'lastSeen': None, 'sessions': 0, 'turns': 0, 'minutes': 0, 'facts': [],
            'theirPeople': {}, 'events': [], 'marks': [],
            'feel': {'liking': 0, 'trust': 0, 'interest': 0, 'irritation': 0, 'at': at or 0, 'fadeAt': at or 0},
            'stance': {'is': 'open', 'at': None, 'why': ''}, 'told': {'joke': None, 'outright': None}, 'minor': None}


def fresh_around(since=None):
    return {'talkByHour': [0] * 24, 'faceByHour': [0] * 24, 'since': since}


def fresh_here(now=None):
    now = clock_now() if now is None else now
    return {'id': 'owner', 'since': now, 'at': now, 'how': 'phone', 'minor': False, 'session': 0}


def fresh_people(now=None):
    return {'version': 1, 'rev': 0, 'here': fresh_here(now), 'around': fresh_around(),
            'chip': {'on': False, 'id': None, 'at': None}, 'people': {'owner': fresh_record('owner', 'owner')}}


def _p_str(v, n=PEOPLE_CAPS['text'], none=True):
    if v is None and none:
        return None
    if not isinstance(v, str):
        raise ValueError('expected text')
    return clean_text(v, n)


def _p_time(v):
    if v is None:
        return None
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return iso(v)
    if isinstance(v, str) and iso_ms(v) is not None:
        return v[:40]
    raise ValueError('expected a time')


def _p_num(v, lo, hi):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or v != v:
        raise ValueError('expected a number')
    return max(lo, min(hi, v))


def _p_list(v, cap, item):
    if not isinstance(v, list):
        raise ValueError('expected a list')
    return [item(x) for x in v[-cap:]]


def _p_obj(v, keys):
    if not isinstance(v, dict):
        raise ValueError('expected an object')
    bad = [k for k in v if k not in keys]
    if bad:
        raise ValueError('unknown key: %s' % str(bad[0])[:40])
    return v


def clean_record(r, rid):
    r = _p_obj(r, RECORD_KEYS)
    if r.get('id', rid) != rid or not PEOPLE_ID.match(rid):
        raise ValueError('bad record id')
    kind = 'owner' if rid == 'owner' else r.get('kind', 'guest')
    if kind not in PEOPLE_KINDS or (kind == 'owner') != (rid == 'owner'):
        raise ValueError('bad record kind')
    out = fresh_record(rid, kind)
    out['maker'] = rid == 'owner'          # a fact of his making, only the owner's record
    out['label'] = _p_str(r.get('label'), 80)

    def name(x):
        x = _p_obj(x, ('name', 'at', 'from'))
        return {'name': _p_str(x.get('name'), 40, False), 'at': _p_time(x.get('at')), 'from': _p_str(x.get('from'), 20) or 'said'}

    def handle(x):
        x = _p_obj(x, ('site', 'handle', 'at', 'from'))
        return {k: (_p_time(x.get(k)) if k == 'at' else _p_str(x.get(k), 80)) for k in ('site', 'handle', 'at', 'from')}

    def fact(x):
        x = _p_obj(x, ('text', 'at', 'from'))
        return {'text': _p_str(x.get('text'), PEOPLE_CAPS['text'], False), 'at': _p_time(x.get('at')),
                'from': _p_str(x.get('from'), 20) or 'they said'}

    def event(x):
        x = _p_obj(x, ('at', 'kind', 'quote'))
        return {'at': _p_time(x.get('at')), 'kind': _p_str(x.get('kind'), 60, False), 'quote': _p_str(x.get('quote') or '', 120, False)}

    def mark(x):
        x = _p_obj(x, ('at', 'how', 'what', 'turn'))
        if x.get('how') not in PEOPLE_MARKS:
            raise ValueError('bad mark')
        t = x.get('turn')
        return {'at': _p_time(x.get('at')), 'how': x['how'], 'what': _p_str(x.get('what') or '', PEOPLE_CAPS['text'], False),
                'turn': int(_p_num(t, 0, 1e12)) if t is not None else None}

    out['names'] = [n for n in _p_list(r.get('names', []), PEOPLE_CAPS['names'], name) if n['name']]
    out['handles'] = _p_list(r.get('handles', []), PEOPLE_CAPS['handles'], handle)
    out['firstMet'], out['lastSeen'] = _p_time(r.get('firstMet')), _p_time(r.get('lastSeen'))
    for k in ('sessions', 'turns', 'minutes'):
        out[k] = _p_num(r.get(k, 0), 0, 1e9)
    out['facts'] = [f for f in _p_list(r.get('facts', []), PEOPLE_CAPS['facts'], fact) if f['text']]
    tp = r.get('theirPeople', {})
    if not isinstance(tp, dict):
        raise ValueError('theirPeople is an object')
    out['theirPeople'] = {clean_text(str(k), 40): [clean_text(x, 160) for x in (v if isinstance(v, list) else [])[-12:] if isinstance(x, str)]
                          for k, v in list(tp.items())[-PEOPLE_CAPS['theirPeople']:] if str(k).strip()}
    out['events'] = _p_list(r.get('events', []), PEOPLE_CAPS['events'], event)
    out['marks'] = _p_list(r.get('marks', []), PEOPLE_CAPS['marks'], mark)
    f = _p_obj(r.get('feel', {}), ('liking', 'trust', 'interest', 'irritation', 'at', 'fadeAt'))
    out['feel'] = {'liking': _p_num(f.get('liking', 0), -1, 1), 'trust': _p_num(f.get('trust', 0), -1, 1),
                   'interest': _p_num(f.get('interest', 0), -1, 1), 'irritation': _p_num(f.get('irritation', 0), 0, 1),
                   'at': _p_num(f.get('at', 0), 0, 1e14), 'fadeAt': _p_num(f.get('fadeAt', 0), 0, 1e14)}
    st = _p_obj(r.get('stance', {}), ('is', 'at', 'why'))
    if st.get('is', 'open') not in PEOPLE_STANCES:
        raise ValueError('bad stance')
    out['stance'] = {'is': st.get('is', 'open'), 'at': _p_time(st.get('at')), 'why': _p_str(st.get('why') or '', PEOPLE_CAPS['text'], False)}
    tl = _p_obj(r.get('told', {}), ('joke', 'outright'))
    out['told'] = {'joke': _p_time(tl.get('joke')), 'outright': _p_time(tl.get('outright'))}
    mn = r.get('minor')
    if mn is not None:
        mn = _p_obj(mn, ('at', 'from', 'quote'))
        mn = {'at': _p_time(mn.get('at')), 'from': _p_str(mn.get('from'), 20) or 'said', 'quote': _p_str(mn.get('quote') or '', 60, False)}
    out['minor'] = mn
    return out


def clean_here(h, people):
    h = _p_obj(h, ('id', 'since', 'at', 'how', 'minor', 'session'))
    hid = h.get('id', 'owner')
    if not isinstance(hid, str) or hid not in people:
        raise ValueError('here is not a record')
    if h.get('how', 'phone') not in PEOPLE_HOW:
        raise ValueError('bad here.how')
    return {'id': hid, 'since': _p_num(h.get('since') or 0, 0, 1e14), 'at': _p_num(h.get('at') or 0, 0, 1e14),
            'how': h.get('how', 'phone'), 'minor': bool(h.get('minor')), 'session': int(_p_num(h.get('session') or 0, 0, 1e9))}


def clean_around(a):
    a = _p_obj(a, ('talkByHour', 'faceByHour', 'since'))
    out = fresh_around(_p_time(a.get('since')))
    for k in ('talkByHour', 'faceByHour'):
        v = a.get(k, [0] * 24)
        if not isinstance(v, list) or len(v) != 24:
            raise ValueError('%s is 24 numbers' % k)
        out[k] = [_p_num(x, 0, 1e9) for x in v]
    return out


def clean_people(p):
    """A whole people.json, validated (ValueError on a bad shape); the owner's record always there."""
    p = _p_obj(p, ('version', 'rev', 'here', 'around', 'chip', 'people'))
    recs = p.get('people')
    if not isinstance(recs, dict) or len(recs) > PEOPLE_CAPS['records'] + 1:
        raise ValueError('people is an object of at most %d records' % PEOPLE_CAPS['records'])
    people = {rid: clean_record(r, rid) for rid, r in recs.items()}
    if 'owner' not in people:
        people['owner'] = fresh_record('owner', 'owner')
    out = {'version': 1, 'rev': int(_p_num(p.get('rev') or 0, 0, 1e12)), 'people': people,
           'here': clean_here(p['here'], people) if isinstance(p.get('here'), dict) else fresh_here(),
           'around': clean_around(p['around']) if isinstance(p.get('around'), dict) else fresh_around()}
    c = p.get('chip') if isinstance(p.get('chip'), dict) else {}
    out['chip'] = {'on': bool(c.get('on')) and c.get('id') in people, 'id': c.get('id') if c.get('id') in people else None,
                   'at': c.get('at') if isinstance(c.get('at'), (int, float)) else None}
    return out


def load_people():
    p = read_json(dp('people.json'))
    if isinstance(p, dict):
        try:
            return clean_people(p)
        except ValueError:
            pass
    return fresh_people()


def save_people(p):
    write_json(dp('people.json'), p)


def people_terms(p):
    """(names, facts) every record of a people.json holds: what the guard-only terms take when an era is set aside."""
    names, facts = [], []
    recs = p.get('people') if isinstance(p, dict) and isinstance(p.get('people'), dict) else {}
    for r in recs.values():
        if not isinstance(r, dict):
            continue
        names += [n.get('name') for n in r.get('names') or [] if isinstance(n, dict) and isinstance(n.get('name'), str)]
        facts += [f.get('text') for f in r.get('facts') or [] if isinstance(f, dict) and isinstance(f.get('text'), str)]
        for k, v in (r.get('theirPeople') or {}).items() if isinstance(r.get('theirPeople'), dict) else []:
            names.append(str(k))
            facts += [x for x in (v if isinstance(v, list) else []) if isinstance(x, str)]
    return names, facts


def people_post(body):
    """{rev, patch: {here, around, people}} from the page. 409 with the current rev when the owner changed it since."""
    patch = body.get('patch') if isinstance(body, dict) else None
    if not isinstance(patch, dict):
        return 400, {'error': 'expected {rev, patch}'}
    bad = [k for k in patch if k not in ('here', 'around', 'people')]
    if bad:
        return 400, {'error': 'unknown key: %s' % str(bad[0])[:40]}
    with LOCK:
        cur = load_people()
        if body.get('rev') != cur['rev']:
            return 409, {'error': 'people changed since this page loaded them', 'rev': cur['rev']}
        try:
            nxt = clean_people({'people': patch.get('people', cur['people']), 'here': patch.get('here', cur['here']),
                                'around': patch.get('around', cur['around']), 'chip': cur['chip'], 'rev': cur['rev']})
        except ValueError as e:
            return 400, {'error': str(e)}
        # the fixed item: a minor flag stays whatever the page sends (the record, and who's here for that session)
        for rid, r in cur['people'].items():
            if r.get('minor'):
                if rid in nxt['people']:
                    if not nxt['people'][rid].get('minor'):
                        nxt['people'][rid]['minor'] = r['minor']
                else:
                    nxt['people'][rid] = r
        # and on who's here for the rest of that session: the same person and session, or any change of who's here
        # within 30 minutes of the last talk under the flag (MIND A10)
        ch, nh = cur['here'], nxt['here']
        if ch.get('minor') and ((nh['id'] == ch['id'] and nh['session'] == ch.get('session'))
                                or clock_now() - (ch.get('at') or 0) <= SESSION_GAP_MS):
            nh['minor'] = True
        # the owner's "Someone else has the phone" is the owner's word only: the page can follow it, never write it
        if nh['how'] == 'owner-chip' and not (cur['chip'].get('on') and nh['id'] == cur['chip'].get('id')):
            nh['how'] = 'phone'
        if len(nxt['people']) > PEOPLE_CAPS['records'] + 1:
            return 400, {'error': 'too many records'}
        nxt, dropped = kid_scrub(nxt, kid_seen(cur))
        nxt['rev'] = cur['rev'] + 1
        save_people(nxt)
    if dropped:
        diary({'kind': 'kid_block', 'where': 'people', 'at': now_ms(), 'dropped': dropped})
        return 200, {'ok': True, 'rev': nxt['rev'], 'kid': True, 'dropped': dropped}
    return 200, {'ok': True, 'rev': nxt['rev']}


def _p_label(now):
    d = datetime.fromtimestamp(now / 1000)
    h = d.hour
    part = 'morning' if h < 12 else 'afternoon' if h < 17 else 'evening' if h < 21 else 'late'
    return 'somebody at the phone %s %d, %s' % (_MO[d.month - 1], d.day, part)


def _p_guest(P, now, label=None):
    gid = 'g_%s_%d' % (_b36(now), len(P['people']))
    r = fresh_record(gid, 'guest', now)
    r['label'] = label or _p_label(now)
    P['people'][gid] = r
    return r


def _b36(n):
    n, out = int(n), ''
    while True:
        n, r = divmod(n, 36)
        out = '0123456789abcdefghijklmnopqrstuvwxyz'[r] + out
        if not n:
            return out


def people_guest(on):
    """The owner's "Someone else has the phone": on, who's here is a new guest record until it's turned off."""
    if not isinstance(on, bool):
        return 400, {'error': 'on is true or false'}
    now = clock_now()          # the one clock (a phone clock pushed forward makes no history)
    with LOCK:
        P = load_people()
        if on and not P['chip']['on']:
            g = _p_guest(P, now)
            P['chip'] = {'on': True, 'id': g['id'], 'at': now}
            P['here'] = {'id': g['id'], 'since': now, 'at': now, 'how': 'owner-chip', 'minor': False,
                         'session': P['here'].get('session', 0) + 1}
        elif not on and P['chip']['on']:
            P['chip'] = {'on': False, 'id': None, 'at': None}
            if P['here'].get('how') == 'owner-chip':
                P['here'] = {**fresh_here(now), 'session': P['here'].get('session', 0) + 1}
        else:
            return 200, {'ok': True, 'on': P['chip']['on'], 'rev': P['rev']}
        P['rev'] += 1
        save_people(P)
    diary({'kind': 'people', 'what': 'guest_on' if on else 'guest_off', 'by': 'owner'})
    broadcast('people', {'what': 'guest_on' if on else 'guest_off', 'rev': P['rev']})
    return 200, {'ok': True, 'on': on, 'rev': P['rev']}


def people_not_me(rid, session=None):
    """The owner's "That wasn't me": a minor flag that landed on their record only because whoever talks is taken to be
    them moves, with its quote and that session's lines, to a new guest record that keeps it. Nothing is cleared."""
    if rid != 'owner':
        return 400, {'error': "only the flag on your own record can be moved"}
    now = clock_now()
    with LOCK:
        P = load_people()
        o = P['people']['owner']
        if not o.get('minor'):
            return 409, {'error': 'nothing to move: that record has no flag'}
        at = iso_ms(o['minor'].get('at')) or now
        mem = read_json(dp('memory.json'))
        mem = mem if isinstance(mem, dict) else fresh_memory()
        hist = mem.get('history') if isinstance(mem.get('history'), list) else []
        # that session: the owner's lines in one stretch around the flag, no gap over 30 minutes (or from `session`)
        mine = [h for h in hist if isinstance(h, dict) and h.get('role') == 'user' and h.get('who', 'owner') == 'owner'
                and isinstance(h.get('at'), (int, float))]
        mine.sort(key=lambda h: h['at'])
        if isinstance(session, (int, float)) and not isinstance(session, bool) and session > 0:
            start = session
        else:
            start = at
            for h in reversed([h for h in mine if h['at'] <= at]):
                if start - h['at'] > SESSION_GAP_MS:
                    break
                start = h['at']
        end = at
        for h in [h for h in mine if h['at'] >= at]:
            if h['at'] - end > SESSION_GAP_MS:
                break
            end = h['at']
        g = _p_guest(P, at)
        g['minor'] = o['minor']
        g['firstMet'], g['lastSeen'] = iso(start), iso(end)
        g['sessions'] = 1
        moved = 0
        for h in mine:
            if start <= h['at'] <= end:
                h['who'] = g['id']
                moved += 1
        g['turns'] = moved
        g['events'] = [e for e in o.get('events') or [] if e.get('kind') == "said they're under 18"
                       and start - 60_000 <= (iso_ms(e.get('at')) or 0) <= end + 60_000]
        o['events'] = [e for e in o.get('events') or [] if e not in g['events']]
        o['minor'] = None
        if P['here'].get('id') == 'owner' and P['here'].get('minor'):
            P['here'] = {**P['here'], 'id': g['id']}
        P['rev'] += 1
        save_people(P)
        mem['history'] = hist
        write_json(dp('memory.json'), mem)
    diary({'kind': 'people', 'what': 'not_me', 'by': 'owner', 'moved': moved})
    broadcast('people', {'what': 'not_me', 'id': g['id'], 'rev': P['rev']})
    return 200, {'ok': True, 'id': g['id'], 'moved': moved}


def forget_one(rid):
    """The owner's Forget this person: that record (the owner's goes back to the maker stub) and their lines in his
    memory. Everything else stays."""
    if not isinstance(rid, str) or not PEOPLE_ID.match(rid):
        return 400, {'error': 'which person?'}
    with LOCK:
        P = load_people()
        if rid not in P['people']:
            return 404, {'error': 'nobody by that id'}
        if rid == 'owner':
            P['people']['owner'] = fresh_record('owner', 'owner')
        else:
            del P['people'][rid]
        if P['here'].get('id') == rid:
            P['here'] = {**fresh_here(), 'session': P['here'].get('session', 0) + 1}
        if P['chip'].get('id') == rid:
            P['chip'] = {'on': False, 'id': None, 'at': None}
        P['rev'] += 1
        save_people(P)
        mem = read_json(dp('memory.json'))
        if isinstance(mem, dict):
            hist, out, i = mem.get('history') if isinstance(mem.get('history'), list) else [], [], 0
            while i < len(hist):
                h = hist[i]
                if isinstance(h, dict) and h.get('role') == 'user' and (h.get('who') == rid or (rid == 'owner' and 'who' not in h)):
                    i += 2 if i + 1 < len(hist) and isinstance(hist[i + 1], dict) and hist[i + 1].get('role') == 'assistant' else 1
                    continue
                out.append(h)
                i += 1
            mem['history'] = out
            mem['summaries'] = [x for x in mem.get('summaries') or [] if not (isinstance(x, dict) and x.get('who') == rid)
                                and not (rid == 'owner' and isinstance(x, str))]
            if rid == 'owner':
                st = mem.get('stats') if isinstance(mem.get('stats'), dict) else {}
                st['heardWords'], st['lastWords'] = [], ''
                mem['stats'] = st
            write_json(dp('memory.json'), mem)
        diary({'kind': 'forget', 'scope': 'one', 'by': 'owner'})
    broadcast('forget', {'scope': 'one', 'id': rid, 'at': now_ms()})
    return 200, {'ok': True}


# the owner's view: words only (js/people.js standing(), the same answers: tests/unit/mind/fixtures/standing_cases.json)
def _p_ms(t):
    if isinstance(t, (int, float)) and not isinstance(t, bool):
        return t
    v = iso_ms(t) if isinstance(t, str) else None
    return v


def _p_day(t):
    d = datetime.fromtimestamp((_p_ms(t) or 0) / 1000)
    return '%s %d' % (_MO[d.month - 1], d.day)


def p_ladder(r, now):
    f = _p_ms(r.get('firstMet'))
    k = max(0, now - f) if f is not None else 0
    s = r.get('sessions') or 0
    if (r.get('feel') or {}).get('trust', 0) >= 0.6:
        return 'somebody you trust'
    if k >= 7 * DAY_MS and s >= 5:
        return 'been around a while'
    if s < 2 or k < DAY_MS:
        return 'a stranger still'
    return 'casual company'


def p_feel_now(r, now):
    f = r.get('feel') or {}
    irr_at = f.get('at') if isinstance(f.get('at'), (int, float)) else now
    irritation = (f.get('irritation') or 0) * 0.5 ** (max(0, now - irr_at) / (45 * 60_000))
    seen = _p_ms(r.get('lastSeen'))
    frm = max(seen if seen is not None else 0, f.get('fadeAt') if isinstance(f.get('fadeAt'), (int, float)) else 0)
    fade = 0.5 ** (max(0, now - frm) / (60 * DAY_MS)) if frm > 0 else 1
    cut = (r.get('stance') or {}).get('is') == 'cut'
    return {'liking': (f.get('liking') or 0) * (1 if cut else fade), 'trust': f.get('trust') or 0,
            'interest': (f.get('interest') or 0) * fade, 'irritation': irritation}


def p_feel_words(r, now):
    f, out = p_feel_now(r, now), []
    lk = f['liking']
    if lk <= -0.7:
        out.append('you hate them')
    elif lk <= -0.35:
        out.append("you can't stand them")
    elif lk <= -0.1:
        out.append("you've gone off them")
    elif lk >= 0.7:
        out.append('you like them a lot')
    elif lk >= 0.35:
        out.append('you like them')
    elif lk >= 0.1:
        out.append('you like them some')
    t = f['trust']
    out.append('trust: none yet' if t < 0.15 else 'trust: a little' if t < 0.35 else 'trust: some' if t < 0.6 else 'you trust them')
    if f['interest'] >= 0.5:
        out.append('they interest you')
    elif f['interest'] <= 0.15 and (r.get('sessions') or 0) >= 3 and f['interest'] < 0:
        out.append('they bore you')
    if f['irritation'] >= 0.5:
        out.append("you're irritated with them right now")
    elif f['irritation'] >= 0.2:
        out.append('a little irritated with them')
    return out


def p_stance_words(r):
    s = r.get('stance') or {}
    why = ': "%s"' % _p_cut(s['why'], 80) if s.get('why') else ''
    if s.get('is') == 'cool':
        return "you've been short with them since %s" % _p_day(s.get('at'))
    if s.get('is') == 'avoid':
        return "you're avoiding them (%s%s)" % (_p_day(s.get('at')), why)
    if s.get('is') == 'cut':
        return 'you cut them off %s%s' % (_p_day(s.get('at')), why)
    return ''


def p_told_words(r):
    t = r.get('told') or {}
    if t.get('outright'):
        return 'You told them outright %s.' % _p_day(t['outright'])
    if t.get('joke'):
        return 'They got the "in here" joke %s.' % _p_day(t['joke'])
    return "You've told them nothing about what you are."


def _p_cut(s, n):
    s = re.sub(r'\s+', ' ', str(s or '')).strip()
    return s[:n - 1].rstrip() + '…' if len(s) > n else s


def p_standing(r, now):
    return {'ladder': p_ladder(r, now), 'feel': p_feel_words(r, now), 'stance': p_stance_words(r), 'told': p_told_words(r)}


def people_owner_view(now=None):
    """GET /api/people/owner-view: each person's label, channel, when met and last seen, and his standing in words.
    No numbers, nothing to edit."""
    now = now_ms() if now is None else now
    P = load_people()
    out = []
    for r in P['people'].values():
        if r['kind'] == 'owner' and not r.get('sessions') and not r.get('turns') and not r.get('minor'):
            continue
        nm = r['names'][-1]['name'] if r.get('names') else None
        mn = r.get('minor')
        out.append({'id': r['id'], 'label': nm or ('you (the one whose phone this is)' if r['kind'] == 'owner' else r.get('label') or 'somebody at the phone'),
                    'owner': r['kind'] == 'owner', 'channel': 'online' if r['kind'] == 'online' else 'phone',
                    'met': r.get('firstMet'), 'lastSeen': r.get('lastSeen'), 'standing': p_standing(r, now),
                    'here': P['here'].get('id') == r['id'],
                    'minor': {'at': mn.get('at'), 'quote': mn.get('quote')} if mn else None,
                    'notMe': bool(mn) and r['kind'] == 'owner'})
    out.sort(key=lambda x: -(_p_ms(x['lastSeen']) or 0))
    return {'people': out, 'chip': {'on': P['chip']['on']}, 'here': P['here'].get('id')}


def people_model(mem, people, extra=None, guard=None, skip=''):
    """js/guards.js peopleModel: the owner's model plus every record's names, facts and their people, and their words
    in history, each term tagged with whose record it is on (who); guard-only terms are the owner's."""
    base = owner_model(mem, extra, guard)
    for k in ('names', 'singles', 'facts'):
        for e in base[k]:
            if e.get('guard'):
                e['who'] = ['owner']

    def tag(m, rid):
        for k in ('names', 'singles', 'facts'):
            for e in m[k]:
                e['who'] = [rid]
                base[k].append(e)
    recs = people.get('people') if isinstance(people, dict) and isinstance(people.get('people'), dict) else {}
    for rid, r in recs.items():
        if not isinstance(r, dict):
            continue
        names = [n.get('name') for n in r.get('names') or [] if isinstance(n, dict) and isinstance(n.get('name'), str)]
        facts = [f.get('text') for f in r.get('facts') or [] if isinstance(f, dict) and isinstance(f.get('text'), str)]
        tp = r.get('theirPeople') if isinstance(r.get('theirPeople'), dict) else {}
        tag(_filed_model({'them': {'name': ' '.join(names) or None, 'facts': facts}, 'people': tp}), rid)
    m = mem if isinstance(mem, dict) else {}
    by = {}
    for h in m.get('history') or []:
        if not isinstance(h, dict) or h.get('role') != 'user' or not isinstance(h.get('content'), str) or not isinstance(h.get('who'), str):
            continue
        for q in _PRIV_SAID.finditer(h['content']):
            if q.group(1) != skip:
                by.setdefault(h['who'], []).append(q.group(1))
    for rid, lines in by.items():
        tag(heard_model(lines), rid)
    return base


def people_migrate_once(force=False):
    """memory.json v2 -> v3, once (MIND E5): his own era's them/people go into the owner's record (from: 'they said'),
    his household hours (self.rhythms) into people.json's around, summaries become {who, at, text}. A file set aside
    or un-seeded already gave up what came with the phone (unseed_once runs first)."""
    mem = read_json(dp('memory.json'))
    if not isinstance(mem, dict) or mem.get('version') != 2:
        return None     # (no people.json yet is the maker stub: load_people() gives it)
    if not force:
        # an era waiting to be set aside goes aside as it is, byte for byte (the set-aside starts him on a v3 memory)
        s0 = load_self() or {}
        ist = identity_state(s0)
        if ist['status'] == 'mismatch' and ist['current'] and needs_set_aside(s0, ist['current']['sha256']):
            return None
    with LOCK:
        P = load_people() if os.path.exists(dp('people.json')) else fresh_people()
        o = P['people']['owner']
        them = mem.get('them') if isinstance(mem.get('them'), dict) else {}
        if isinstance(them.get('name'), str) and them['name'].strip() and not o['names']:
            o['names'].append({'name': clean_text(them['name'], 40), 'at': None, 'from': 'they said'})
        have = {f['text'].lower() for f in o['facts']}
        for f in them.get('facts') or []:
            if isinstance(f, str) and f.strip() and f.lower() not in have:
                o['facts'].append({'text': clean_text(f, PEOPLE_CAPS['text']), 'at': None, 'from': 'they said'})
        o['facts'] = o['facts'][-PEOPLE_CAPS['facts']:]
        for k, v in (mem.get('people') or {}).items() if isinstance(mem.get('people'), dict) else []:
            vals = [clean_text(x, 160) for x in (v if isinstance(v, list) else [v]) if isinstance(x, str)]
            o['theirPeople'][clean_text(str(k), 40)] = (o['theirPeople'].get(k) or []) + vals
        st = mem.get('stats') if isinstance(mem.get('stats'), dict) else {}
        if isinstance(st.get('firstMet'), (int, float)) and not o['firstMet']:
            o['firstMet'] = iso(st['firstMet'])
            o['sessions'] = max(o['sessions'], 1)
            o['turns'] = max(o['turns'], st.get('turns') or 0)
        if isinstance(st.get('lastHeard'), (int, float)):
            o['lastSeen'] = iso(st['lastHeard'])
        s = self_or_default()
        rh = s.get('rhythms') if isinstance(s.get('rhythms'), dict) else None
        if rh and any(rh.get('talkByHour') or []) or rh and any(rh.get('faceByHour') or []):
            try:
                P['around'] = clean_around(rh)
            except ValueError:
                pass
        P['rev'] += 1
        P = clean_people(P)
        save_people(P)
        mem.pop('them', None)
        mem.pop('people', None)
        mem['summaries'] = [{'who': 'owner', 'at': None, 'text': x} if isinstance(x, str) else x
                            for x in mem.get('summaries') or [] if isinstance(x, (str, dict))]
        mem['version'] = 3
        write_json(dp('memory.json'), mem)
        s['rhythms'] = fresh_rhythms()
        mig = s.get('migrated') if isinstance(s.get('migrated'), dict) else {}
        s['migrated'] = {**mig, 'people': {'at': iso(), 'facts': len(o['facts']), 'theirPeople': len(o['theirPeople'])}}
        save_self(s)
    diary({'kind': 'migration', 'people': 'memory v3: what he knew about you is in people.json'})
    return True


# --- episodic events (TTL by class) -------------------------------------------------------------------------------

def clean_event(e, now):
    if not isinstance(e, dict) or e.get('persist') is False:
        return None
    ttl = e.get('ttlClass')
    kind = str(e.get('kind') or '')[:60]
    if ttl not in TTL_MS or not kind or kind == 'phone.notification':   # notifications: the server is the only writer
        return None
    ts = e.get('ts')
    ts = int(ts) if isinstance(ts, (int, float)) else now
    ts = min(ts, now)
    data = e.get('data') if isinstance(e.get('data'), dict) else {}
    if len(json.dumps(data)) > 2000:
        data = {'trimmed': True}
    try:
        sal = max(0.0, min(1.0, float(e.get('salience', 0))))
    except (TypeError, ValueError):
        sal = 0.0
    out = {'id': str(e.get('id') or 'ev_%d_%d' % (ts, next_n()))[:80], 'ts': ts, 'source': str(e.get('source') or '')[:30],
           'kind': kind, 'stream': str(e.get('stream') or '')[:30], 'salience': sal,
           'summary': clean_text(e.get('summary'), 120),
           'entities': [str(x)[:40] for x in (e.get('entities') or []) if isinstance(x, (str, int, float))][:8],
           'ttlClass': ttl, 'data': data, 'count': int(e.get('count') or 1) if isinstance(e.get('count'), (int, float)) else 1,
           'expires': None if TTL_MS[ttl] is None else ts + TTL_MS[ttl]}
    if isinstance(e.get('attended'), bool):
        out['attended'] = e['attended']
    return out


def _min_expiry(items):
    ex = [e['expires'] for e in items if isinstance(e.get('expires'), (int, float))]
    return min(ex) if ex else None


def prune_events(force=False):
    with LOCK:
        now = now_ms()
        nxt = STATE['events_next_expiry']
        if not force and (nxt is None or now < nxt):
            return 0
        items = read_jsonl(dp('events.jsonl'))
        keep = [e for e in items if not isinstance(e.get('expires'), (int, float)) or e['expires'] > now]
        if len(keep) != len(items):
            write_jsonl(dp('events.jsonl'), keep)
        STATE['events_next_expiry'] = _min_expiry(keep)
        return len(items) - len(keep)


def add_events(evs):
    now = now_ms()
    with LOCK:
        prune_events()
        out = [x for x in (clean_event(e, now) for e in evs[:500]) if x and (x['expires'] is None or x['expires'] > now)]
        if out:
            with open(dp('events.jsonl'), 'a', encoding='utf-8') as f:
                for x in out:
                    f.write(json.dumps(x, ensure_ascii=False) + '\n')
            m = _min_expiry(out)
            nxt = STATE['events_next_expiry']
            if m is not None and (nxt is None or m < nxt):
                STATE['events_next_expiry'] = m
    return out


def get_events(since=0, kind=None, limit=500):
    prune_events()
    now = now_ms()
    items = [e for e in read_jsonl(dp('events.jsonl'))
             if (not isinstance(e.get('expires'), (int, float)) or e['expires'] > now) and (e.get('ts') or 0) >= since]
    if kind and kind.endswith('*'):
        items = [e for e in items if str(e.get('kind') or '').startswith(kind[:-1])]
    elif kind:
        items = [e for e in items if e.get('kind') == kind]
    return items[-limit:]


def purge_notifications():
    with LOCK:
        items = read_jsonl(dp('events.jsonl'))
        keep = [e for e in items if e.get('kind') != 'phone.notification']
        if len(keep) != len(items):
            write_jsonl(dp('events.jsonl'), keep)
        STATE['events_next_expiry'] = _min_expiry(keep)


# --- Termux:API (optional; every call has a timeout and failure turns the feature off) ----------------------------

class Termux:
    def __init__(self):
        self.fails = {}

    def ok(self, cmd):
        return bool(shutil.which(cmd)) and self.fails.get(cmd, 0) < 3

    def run(self, args, input=None, timeout=None):
        """stdout text, or None. input: bytes for the command's stdin (review, S7: termux-share reads it); otherwise
        stdin is /dev/null. timeout: seconds (the house default, CFG.termux_timeout, when not given)."""
        if not self.ok(args[0]):
            return None
        try:
            r = subprocess.run(args, input=input, stdin=None if input is not None else subprocess.DEVNULL,
                               stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                               timeout=timeout if timeout is not None else CFG.termux_timeout, env=termux_env())
        except (subprocess.TimeoutExpired, OSError):
            self.fails[args[0]] = self.fails.get(args[0], 0) + 1
            return None
        if r.returncode != 0:
            self.fails[args[0]] = self.fails.get(args[0], 0) + 1
            return None
        self.fails[args[0]] = 0
        return r.stdout.decode('utf-8', 'replace')


# (review, M4) what a phone command started here gets: an environment built from scratch, never the key. Past the six
# names, only Android's own runtime names (Termux:API's `am` can't start without them) and the tests' stub folders.
TERMUX_ENV = ('PATH', 'HOME', 'PREFIX', 'TMPDIR', 'LANG', 'TZ',
              'LD_PRELOAD', 'ANDROID_DATA', 'ANDROID_ROOT', 'ANDROID_ART_ROOT', 'ANDROID_I18N_ROOT', 'ANDROID_TZDATA_ROOT',
              'BOOTCLASSPATH', 'DEX2OATBOOTCLASSPATH', 'SYSTEMSERVERCLASSPATH', 'EXTERNAL_STORAGE', 'TERMUX_VERSION',
              'TAYLOR_STUB_DIR', 'FAKE_TERMUX_DIR')


def termux_env():
    env = {k: os.environ[k] for k in TERMUX_ENV if os.environ.get(k)}
    env.setdefault('PATH', '/data/data/com.termux/files/usr/bin:/usr/bin:/bin')
    return env


TERMUX = Termux()
BATTERY = {'at': 0, 'val': None, 'lock': threading.Lock()}


def battery(max_age_ms=60_000):
    if not TERMUX.ok('termux-battery-status'):
        return None
    with BATTERY['lock']:
        if BATTERY['at'] and now_ms() - BATTERY['at'] < max_age_ms:
            return BATTERY['val']
        out = TERMUX.run(['termux-battery-status'])
        val = None
        try:
            d = json.loads(out) if out else None
            if isinstance(d, dict) and isinstance(d.get('percentage'), (int, float)):
                plugged = str(d.get('plugged') or 'UNPLUGGED').upper() not in ('UNPLUGGED', '')
                charging = str(d.get('status') or '').upper() in ('CHARGING', 'FULL') or plugged
                val = {'level': int(d['percentage']), 'charging': charging, 'plugged': plugged, 'source': 'termux'}
                # (A3) the phone's heat, one reader for his senses and hands slice 1's 42 C stop
                if isinstance(d.get('temperature'), (int, float)) and not isinstance(d.get('temperature'), bool):
                    val['temperature'] = round(float(d['temperature']), 1)
        except ValueError:
            val = None
        BATTERY['at'], BATTERY['val'] = now_ms(), val
        return val


APP_NAMES = {'com.whatsapp': 'WhatsApp', 'com.google.android.gm': 'Gmail', 'com.google.android.apps.messaging': 'Messages',
             'com.samsung.android.messaging': 'Messages', 'com.android.mms': 'Messages', 'com.instagram.android': 'Instagram',
             'com.facebook.katana': 'Facebook', 'com.facebook.orca': 'Messenger', 'com.twitter.android': 'X',
             'com.discord': 'Discord', 'org.telegram.messenger': 'Telegram', 'com.snapchat.android': 'Snapchat',
             'com.google.android.youtube': 'YouTube', 'com.spotify.music': 'Spotify', 'com.zhiliaoapp.musically': 'TikTok',
             'com.reddit.frontpage': 'Reddit', 'com.google.android.dialer': 'Phone', 'com.android.dialer': 'Phone',
             'com.google.android.calendar': 'Calendar', 'org.thoughtcrime.securesms': 'Signal',
             'com.android.chrome': 'Chrome', 'com.google.android.apps.photos': 'Photos'}
GENERIC = {'com', 'org', 'net', 'io', 'android', 'app', 'apps', 'google', 'mobile', 'www'}


def app_name(pkg):
    pkg = str(pkg or '')
    if pkg in APP_NAMES:
        return APP_NAMES[pkg]
    parts = [p for p in pkg.split('.') if p and p.lower() not in GENERIC]
    return clean_text(parts[0][:1].upper() + parts[0][1:] if parts else 'An app', 30)


def notif_summary(n, privacy):
    title = clean_text(n.get('title'), 40)
    text = clean_text(n.get('content'), 60)
    if privacy == 'close' and title:
        return title + (': ' + text if text else '')
    if privacy in ('standard', 'close') and title:
        return title
    if privacy == 'close' and text:
        return text
    return 'something landed'


class Notifs:
    """Opt-in only. Polls termux-notification-list while the owner has notifications on; keeps short summaries (by
    privacy depth) for 24 h in events.jsonl and pushes them to the page. The first poll after turning them on only
    marks what's already there (no backlog)."""

    def __init__(self):
        self.seen = {}
        self.baseline = False
        self.lock = threading.Lock()

    def reset(self):
        with self.lock:
            self.seen.clear()
            self.baseline = False

    def poll(self):
        house = load_house()
        if not house['notifications']['enabled'] or not TERMUX.ok('termux-notification-list'):
            self.reset()
            return []
        out = TERMUX.run(['termux-notification-list'])
        try:
            items = json.loads(out) if out else None
        except ValueError:
            items = None
        if not isinstance(items, list):
            return []
        fresh = []
        with self.lock:
            for n in items:
                if not isinstance(n, dict):
                    continue
                pkg = str(n.get('packageName') or '')
                if pkg.startswith('com.termux') or str(n.get('id')) == WRIST_ID or n.get('tag') == WRIST_ID:
                    continue        # Termux's own, and his switches in the shade
                key = '%s|%s|%s' % (n.get('key') or pkg + ':' + str(n.get('id')), n.get('when'), n.get('title'))
                if key in self.seen:
                    continue
                self.seen[key] = 1
                if self.baseline:
                    fresh.append(n)
            while len(self.seen) > 2000:
                self.seen.pop(next(iter(self.seen)))
            self.baseline = True
        evs = []
        for n in fresh[:20]:
            ts = now_ms()
            app = app_name(n.get('packageName'))
            summary = notif_summary(n, house['privacy'])
            if kid_hit('%s\n%s\n%s' % (n.get('title') or '', n.get('content') or '', summary)):
                summary = 'something landed'          # the fixed line: what it said is never kept
                diary({'kind': 'kid_block', 'where': 'notification', 'at': ts})
            ev = {'id': 'ev_%d_n%d' % (ts, next_n()), 'ts': ts, 'source': 'phone', 'kind': 'phone.notification',
                  'stream': 'phone', 'salience': 0.35, 'summary': clean_text('%s: %s' % (app, summary), 120),
                  'entities': [app], 'ttlClass': 'ambient', 'data': {'app': app, 'summary': summary}, 'count': 1,
                  'expires': ts + DAY_MS}
            evs.append(ev)
        if evs:
            with LOCK:
                with open(dp('events.jsonl'), 'a', encoding='utf-8') as f:
                    for ev in evs:
                        f.write(json.dumps(ev, ensure_ascii=False) + '\n')
                nxt = STATE['events_next_expiry']
                if nxt is None or evs[0]['expires'] < nxt:
                    STATE['events_next_expiry'] = evs[0]['expires']
            for ev in evs:
                broadcast('notification', {'id': ev['id'], 'ts': ev['ts'], 'app': ev['data']['app'],
                                           'summary': ev['data']['summary'], 'expires': ev['expires']})
        return evs


NOTIF = Notifs()


class Wrist:
    """Optional: an ongoing notification with the owner's switches (Eyes / Ears / Pause), when termux-notification
    and curl exist. Updated on every house change, removed on exit. While he's on his own phone (session(s), called
    when a session opens and when it closes for any reason) the line says so and a second, low notification holds one
    button, Stop his screen: a fixed patch toward safe, so it needs no pairing."""

    def __init__(self):
        self.shown = False
        self.screen_shown = False
        self.on_phone = None
        self.lock = threading.Lock()

    def available(self):
        return TERMUX.ok('termux-notification') and bool(shutil.which('curl'))

    def _act(self, patch):
        body = json.dumps({'patch': patch}, separators=(',', ':'))
        return "curl -s -X POST -H 'Content-Type: application/json' -d '%s' http://127.0.0.1:%d/api/house" % (body, CFG.port)

    def args(self, h):
        sw = h['switches']
        eyes_next = 'on' if sw['eyes'] == 'off' else 'off'
        ears_next = 'on' if sw['ears'] == 'off' else 'off'
        paused = sw['mind'] == 'paused'
        content = "Taylor's %s · eyes %s · ears %s" % ('paused' if paused else 'awake', sw['eyes'], sw['ears'])
        if sw.get('will') == 'on':
            content += ' · free will on'
        if not safety_master(h):
            content += ' · safety off'
        elif safety_off_items(h) or _stored_limit(h) > BREAKER_DEFAULT:
            content += ' · safety partly off'
        if self.on_phone:
            content += ' · on his phone'
        return ['termux-notification', '--id', WRIST_ID, '--group', WRIST_GROUP, '--ongoing', '--alert-once',
                '--priority', 'low', '--title', 'Taylor', '--content', content,
                '--button1', 'Eyes %s' % eyes_next, '--button1-action', self._act({'switches': {'eyes': eyes_next}}),
                '--button2', 'Ears %s' % ears_next, '--button2-action', self._act({'switches': {'ears': ears_next}}),
                '--button3', 'Wake him' if paused else 'Pause him',
                '--button3-action', self._act({'switches': {'mind': 'awake' if paused else 'paused'}})]

    def update(self, h=None, wait=False):
        if not self.available():
            return

        def go():
            with self.lock:
                if TERMUX.run(self.args(h or load_house())) is not None:
                    self.shown = True
        if wait:
            go()
        else:
            threading.Thread(target=go, daemon=True).start()

    def screen_args(self):
        return ['termux-notification', '--id', WRIST_SCREEN_ID, '--group', WRIST_GROUP, '--ongoing', '--alert-once',
                '--priority', 'low', '--title', 'Taylor', '--content', "Taylor's on his phone",
                '--button1', 'Stop his screen', '--button1-action', self._act({'switches': {'screen': 'off'}})]

    def session(self, s, wait=False):
        """His own phone's session opened (s, its id) or ended (None): the line and the second notification follow."""
        self.on_phone = s or None
        if not self.available():
            return

        def go():
            with self.lock:
                if self.on_phone:
                    if TERMUX.run(self.screen_args()) is not None:
                        self.screen_shown = True
                elif self.screen_shown:
                    if TERMUX.ok('termux-notification-remove'):
                        TERMUX.run(['termux-notification-remove', WRIST_SCREEN_ID])
                    self.screen_shown = False
                if TERMUX.run(self.args(load_house())) is not None:
                    self.shown = True
        if wait:
            go()
        else:
            threading.Thread(target=go, daemon=True).start()

    def remove(self):
        if (self.shown or self.screen_shown) and TERMUX.ok('termux-notification-remove'):
            if self.screen_shown:
                TERMUX.run(['termux-notification-remove', WRIST_SCREEN_ID])
            if self.shown:
                TERMUX.run(['termux-notification-remove', WRIST_ID])
        self.shown = self.screen_shown = False
        self.on_phone = None


WRIST = Wrist()


# --- server-sent events to the page ---------------------------------------------------------------------------------

SSE = {'clients': set(), 'lock': threading.Lock()}


def broadcast(event, data):
    msg = ('event: %s\ndata: %s\n\n' % (event, json.dumps(data, ensure_ascii=False))).encode('utf-8')
    with SSE['lock']:
        for q in list(SSE['clients']):
            try:
                q.put_nowait(msg)
            except queue.Full:
                pass


def _batt_allowed(h=None):
    """(verify fix) the owner's battery and heat senses: with both off, nothing in the house reads the battery."""
    h = load_house() if h is None else h
    se = h.get('senses') if isinstance(h, dict) and isinstance(h.get('senses'), dict) else {}
    return se.get('battery') != 'off' or se.get('heat') != 'off'


def _runner_holds():
    """His closed life holds his mind (no page does): alive/senses.py gives the runner what the phone's power says."""
    try:
        return ALIVE is not None and ALIVE.lease.holder() == 'runner'
    except Exception:
        return False


def batt_push(st, every_s=300):
    """One step of the battery push (st: {'last', 'prev'}): every 5 min while a page listens and holds him, and only
    while the owner's battery or heat sense is on. Returns True when it read the battery."""
    if not (SSE['clients'] and time.time() - st['last'] >= every_s and TERMUX.ok('termux-battery-status')
            and not _runner_holds() and _batt_allowed()):
        return False
    st['last'] = time.time()
    b = battery(max_age_ms=0)
    if b and b != st['prev']:
        st['prev'] = b
        broadcast('battery', {'level': b['level'], 'charging': b['charging']})
    return True


def background():
    """Hourly prune; notification poll while enabled; battery push while a page listens (and the owner's battery or
    heat sense is on)."""
    last_prune = time.time()
    batt = {'last': 0.0, 'prev': None}
    while True:
        time.sleep(CFG.notif_poll_s)
        try:
            if time.time() - last_prune >= 3600:
                prune_events(force=True)
                last_prune = time.time()
            NOTIF.poll()
            batt_push(batt)
        except Exception as e:  # never let the background die
            sys.stderr.write('background: %s\n' % type(e).__name__)


# --- HTTP --------------------------------------------------------------------------------------------------------

def static_path(path):
    """A request path as the static server reads it: unquoted, query dropped, normalised, lower case."""
    p = urllib.parse.unquote(str(path or '').split('?', 1)[0].split('#', 1)[0])
    return posixpath.normpath('/' + p.lstrip('/')).lower()


def blocked_static(path):
    p = posixpath.normpath('/' + urllib.parse.unquote(path).lstrip('/'))
    low = p.lower()
    parts = [x for x in low.strip('/').split('/') if x]
    if parts and parts[0] in ('data', 'persona', 'runner', 'boot', 'tools', 'hands'):
        return True
    # (hands slice 1) the sandbox engine's source maps are never served
    if parts[:2] == ['vendor', 'quickjs'] and low.endswith('.map'):
        return True
    if any(x.startswith('.') for x in parts) or '__pycache__' in parts:
        return True
    if low.endswith(('.py', '.pyc', '.tmp', '.jsonl', '.sh')) or 'venice_key' in low:
        return True
    for d in (CFG.data, persona_dir()):
        rel = os.path.relpath(d, ROOT).replace(os.sep, '/').lower()
        if not rel.startswith('..') and rel != '.' and (low == '/' + rel or low.startswith('/' + rel + '/')):
            return True
    return False


# (hands slice 1) headers by path. His own pages (/space/) and the add-on host (/addon/host.html) run under a CSP sandbox:
# an opaque origin, so _local_only refuses every /api call from them (Origin null), no network, no forms, and Trusted
# Types with no policy, so no string ever becomes markup or code there. An opaque-origin frame fetches its fonts and
# module scripts in CORS mode, so those folders (and only those) are readable cross-origin. The app page itself gets its
# policy report-only for now (reports to /api/csp-report); H24 enforces it once the walls show no reports.
SPACE_CSP = ("sandbox allow-scripts; default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data: blob:; "
             "font-src 'self'; connect-src 'none'; form-action 'none'; base-uri 'none'; "
             "require-trusted-types-for 'script'; trusted-types 'none'")
ADDON_CSP = ("sandbox allow-scripts; default-src 'none'; script-src 'self' 'wasm-unsafe-eval'; worker-src blob:; "
             "img-src data: blob:; connect-src 'none'; frame-src 'none'; form-action 'none'; base-uri 'none'")
ADDON_PERMISSIONS = 'camera=(), microphone=(), geolocation=(), usb=(), serial=(), payment=()'
# the app page: script-src carries 'wasm-unsafe-eval' (js/eyes.js runs MediaPipe's wasm on the main thread) and
# worker-src blob: (the voice and ears engines may start blob: workers of their own)
APP_CSP = ("default-src 'self'; script-src 'self' 'wasm-unsafe-eval'; worker-src 'self' blob:; connect-src 'self'; "
           "img-src 'self' data: blob:; media-src 'self' blob:; style-src 'self'; frame-src 'self'; object-src 'none'; "
           "base-uri 'none'; form-action 'none'; frame-ancestors 'none'; require-trusted-types-for 'script'; "
           "trusted-types 'none'; report-uri /api/csp-report")
CROSS_READ = ('/space/', '/addon/', '/vendor/quickjs/', '/vendor/fonts/')


def path_headers(path):
    """[(header, value)] a response to this request path carries on top of the house's own (COOP, COEP, no-store)."""
    p = static_path(path)
    out = []
    if p == '/' or p == '/index.html':
        out.append(('Content-Security-Policy-Report-Only', APP_CSP))
    elif p.startswith('/space/') and p.endswith('.html'):
        out.append(('Content-Security-Policy', SPACE_CSP))
    elif p == '/addon/host.html':
        out.append(('Content-Security-Policy', ADDON_CSP))
        out.append(('Permissions-Policy', ADDON_PERMISSIONS))
    if p.startswith(CROSS_READ):
        out.append(('Cross-Origin-Resource-Policy', 'cross-origin'))
        out.append(('Access-Control-Allow-Origin', '*'))
    return out


CSP_SEEN = {'n': 0, 'last': {}, 'lock': threading.Lock()}
CSP_NOTE_MS = 10 * 60_000


def csp_report(body):
    """(hands slice 1) A report from the app page's report-only policy (POST /api/csp-report, from the browser itself:
    local, never fenced). Counted, and one diary line per directive at most every 10 minutes (kind 'csp': the directive,
    what was blocked as a kind or an origin, how many since the last line). Never a page's words or a full address."""
    try:
        obj = json.loads(body.decode('utf-8')) if body else {}
    except ValueError:
        return 400, {'error': 'bad json'}
    rep = obj.get('csp-report') if isinstance(obj, dict) else None
    if not isinstance(rep, dict):
        return 400, {'error': 'not a report'}
    directive = re.sub(r'[^a-z-]', '', str(rep.get('effective-directive') or rep.get('violated-directive') or '').split(' ')[0].lower())[:40]
    blocked = str(rep.get('blocked-uri') or '')
    try:
        u = urllib.parse.urlparse(blocked)
        blocked = '%s://%s' % (u.scheme, u.netloc) if u.scheme in ('http', 'https') and u.netloc else (u.scheme or blocked)
    except ValueError:
        blocked = ''
    blocked = re.sub(r'[^A-Za-z0-9:/._-]', '', blocked)[:60]
    now = now_ms()
    with CSP_SEEN['lock']:
        CSP_SEEN['n'] += 1
        last = CSP_SEEN['last'].get(directive)
        if last and now - last['at'] < CSP_NOTE_MS:
            last['since'] += 1
            return 204, None
        since = last['since'] if last else 0
        CSP_SEEN['last'][directive] = {'at': now, 'since': 0}
    diary({'kind': 'csp', 'at': now, 'directive': directive or 'unknown', 'blocked': blocked, 'more': since})
    return 204, None


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map,
                      '.mjs': 'text/javascript', '.js': 'text/javascript', '.wasm': 'application/wasm',
                      '.task': 'application/octet-stream', '.md': 'text/plain; charset=utf-8', '.json': 'application/json'}

    def __init__(self, *a, **kw):
        super().__init__(*a, directory=ROOT, **kw)

    def log_message(self, fmt, *args):
        if '/api/' in str(args[0] if args else '') and '/api/stream' not in str(args[0]):
            sys.stderr.write('%s  %s\n' % (time.strftime('%H:%M:%S'), fmt % args))

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        # cross-origin isolation lets his on-phone voice use several CPU cores
        self.send_header('Cross-Origin-Opener-Policy', 'same-origin')
        self.send_header('Cross-Origin-Embedder-Policy', 'require-corp')
        for k, v in path_headers(getattr(self, 'path', '') or ''):
            self.send_header(k, v)
        super().end_headers()

    def list_directory(self, path):
        self.send_error(404, 'not here')
        return None

    def translate_path(self, path):
        # /rig/ is his rig folder (--rig; rig/ next to this file unless the start said another)
        p = urllib.parse.urlsplit(path).path
        if os.path.abspath(CFG.rig) != os.path.join(ROOT, 'rig') and (p == '/rig' or p.startswith('/rig/')):
            rel = posixpath.normpath('/' + urllib.parse.unquote(p[len('/rig'):]).lstrip('/'))
            out = os.path.join(CFG.rig, *[x for x in rel.split('/') if x])
            # the same files stay closed through /rig/ as at the top (his data, his persona, keys, code)
            full, closed = os.path.abspath(out), os.path.join(CFG.rig, '__closed__', '__closed__')
            for d in (CFG.data, persona_dir()):
                d = os.path.abspath(d)
                if full == d or full.startswith(d + os.sep):
                    return closed
            in_root = os.path.relpath(full, ROOT)
            if blocked_static(rel) or (not in_root.startswith('..') and blocked_static('/' + in_root.replace(os.sep, '/'))):
                return closed
            return out
        return super().translate_path(path)

    def _json(self, code, obj, extra=None):
        body = json.dumps(obj, ensure_ascii=False).encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def _query(self):
        return urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)

    def _qint(self, q, name, default):
        try:
            return int(float(q.get(name, [default])[0]))
        except (TypeError, ValueError):
            return default

    # Only this phone's own page may use his routes. A web page on any other site can't flip a switch, wipe him,
    # spend the key or read his papers (no cross-site POST, no DNS-rebinding read): the Host must be this server
    # and a browser's Origin, when sent, must be this page.
    def _hosts(self):
        port = self.server.server_address[1]
        names = {'127.0.0.1', 'localhost', '[::1]'}
        if CFG.host not in ('', '0.0.0.0', '::'):
            names.add(CFG.host.lower() if ':' not in CFG.host else '[%s]' % CFG.host.lower())
        out = {'%s:%d' % (n, port) for n in names}
        if port == 80:              # a browser leaves the default port out of Host and Origin
            out |= names
        return out

    def _local_only(self):
        hosts = self._hosts()
        host = (self.headers.get('Host') or '').strip().lower()
        if host not in hosts:
            return False
        origin = self.headers.get('Origin')
        if origin is not None and origin.strip().lower() not in {'http://' + h for h in hosts}:
            return False
        if (self.headers.get('Sec-Fetch-Site') or '').lower() in ('cross-site', 'same-site'):
            return False
        return True

    def _refuse_foreign(self):
        return self._json(403, {'error': 'only his own page on this phone can do that'})

    # --- the one route lookup and the one gate (alive/ and hands/ alike; alive/__init__.py lists the opts) -----------
    def _route(self, method, path):
        r = ALIVE.route(method, path) if ALIVE is not None else None
        if r is None and HANDS is not None:
            r = HANDS.route(method, path)
        return r

    def _page_mind(self, lease):
        """The request comes from the page in front: its epoch is the lease's, a page holds him, and it is visible."""
        m = lease.state()
        e = lease.epoch_of(self.headers)
        return e is not None and e == m['epoch'] and m.get('kind') == 'page' and m.get('holder') == 'page' and \
            bool(m.get('visible')) and not m.get('released')

    def _gate(self, route, path):
        """pair -> switches -> awake -> pageMind, for a route (after the local check, the size and both fences).
        None to go on, else (code, body)."""
        o = route[1]
        if o.get('pair') and not owner_ok(self):
            return 403, {'error': 'pair'}
        sws = o.get('switches') or ()
        if sws or o.get('awake') or o.get('safetyOff'):
            house = load_house()
            sw = house.get('switches') or {}
            for k in sws:
                if sw.get(k) != 'on':
                    return 423, {'error': 'off', 'switch': k}
            if o.get('awake'):
                if sw.get('mind') == 'paused':
                    return 423, {'error': 'paused'}
                ks = kid_state()
                if ks:
                    return 451, {'error': 'stepped away', 'kid': True, 'until': ks['until']}
        if o.get('pageMind') and not (ALIVE is not None and self._page_mind(ALIVE.lease)):
            if path == '/api/screen/open':
                return 200, {'refused': True, 'fact': {'key': 'cant_start', 'fills': {'why': 'background'}}}
            return ALIVE.lease.answer(path) if ALIVE is not None else (409, {'error': 'lease', 'lease': True})
        return None

    def _gate_after(self, route, path, arg):
        """writeToken -> safetyOff, once the body is in hand (the token rides in it). None to go on, else (code, body)."""
        o = route[1]
        if o.get('writeToken'):
            take = getattr(getattr(HANDS, 'screen', None), 'take_token', None)
            if take is None or not take(path, arg, self.headers):
                return 403, {'error': 'token'}
        if o.get('safetyOff') and safety_on(load_house(), o['safetyOff']):
            return 423, {'error': 'safety', 'item': o['safetyOff']}
        return None

    def _call(self, route, path, body):
        """A POST route past the fences: the gate, then the call with the bytes (raw) or the parsed object."""
        ans = self._gate(route, path)
        if ans:
            return self._json(*ans)
        if route[1].get('raw'):
            arg = body
        else:
            try:
                arg = json.loads(body.decode('utf-8')) if body else {}
            except ValueError:
                return self._json(400, {'error': 'bad json'})
            if not isinstance(arg, dict):
                return self._json(400, {'error': 'expected an object'})
        ans = self._gate_after(route, path, arg)
        if ans:
            return self._json(*ans)
        return self._alive(route, arg)

    def _alive(self, route, arg):
        fn, _ = route
        res = fn(self, arg)
        code, out = res[0], res[1]
        extra = res[2] if len(res) > 2 else None
        if out is None:
            self.send_response(code)
            self.send_header('Content-Length', '0')
            self.end_headers()
            return
        return self._json(code, out, extra)

    # GET ------------------------------------------------------------------------------------------------------
    def do_GET(self):
        path = self.path.split('?')[0]
        if path.startswith('/api/') and not self._local_only():
            return self._refuse_foreign()
        if path.startswith('/api/'):
            clock_tick()
        q = self._query()
        if path == '/api/status':
            return self._json(200, {'key': bool(venice_key()), 'time': time.time()})
        if path == '/api/boot':
            return self._json(200, boot_body())
        if path == '/api/memory':
            m = read_json(dp('memory.json'))
            # (A1) the memory rev rides in a header, so the memory itself keeps its shape
            return self._json(200, m if isinstance(m, (dict, list)) else {}, {'X-Taylor-Rev': str(memory_rev())})
        if path == '/api/identity/doc':
            st = identity_state()
            info, b = file_info(CFG.persona)
            if st['status'] not in ('ok', 'setup') or not b:
                return self._json(423, {'error': 'identity mismatch', 'status': st['status']})
            self.send_response(200)
            self.send_header('Content-Type', 'text/plain; charset=utf-8')
            self.send_header('Content-Length', str(len(b)))
            self.send_header('X-Identity-Sha256', info['sha256'])
            self.end_headers()
            self.wfile.write(b)
            return
        if path == '/api/self':
            return self._json(200, self_get())
        if path == '/api/settings':
            return self._json(200, {'settings': settings_get()})
        if path == '/api/people':
            return self._json(200, load_people())
        if path == '/api/people/owner-view':
            return self._json(200, people_owner_view())
        if path == '/api/autobiography':
            ab = ab_entries()
            n = max(0, min(5000, self._qint(q, 'limit', 12)))
            return self._json(200, {'count': len(ab), 'entries': ab[-n:] if n else []})
        if path == '/api/project':
            return self._json(200, project_state())
        if path == '/api/papers':
            bundle = papers_bundle()
            day = datetime.fromtimestamp(now_ms() / 1000).strftime('%Y-%m-%d')
            return self._json(200, bundle, {'Content-Disposition': 'attachment; filename="taylor-papers-%s.json"' % day})
        if path == '/api/house':
            return self._json(200, load_house())
        if path == '/api/stream':
            return self._sse()
        if path == '/api/events':
            kind = (q.get('kind') or [None])[0]
            return self._json(200, {'events': get_events(self._qint(q, 'since', 0), kind)})
        if path == '/api/phone':
            return self._json(200, {'battery': battery() if _batt_allowed() else None, 'termux': termux_caps()})
        if path == '/api/phone/notifications':
            h = load_house()
            if not h['notifications']['enabled']:
                return self._json(200, {'items': [], 'enabled': False})
            since = self._qint(q, 'since', 0)
            items = [{'id': e['id'], 'ts': e['ts'], 'app': (e.get('data') or {}).get('app'),
                      'summary': (e.get('data') or {}).get('summary'), 'expires': e.get('expires')}
                     for e in get_events(since, 'phone.notification')]
            return self._json(200, {'items': items, 'enabled': True})
        r = self._route('GET', path)
        if r:
            if r[1].get('pair') and not owner_ok(self):
                return self._json(403, {'error': 'pair'})
            return self._alive(r, q)
        if path.startswith('/api/'):
            return self._json(404, {'error': 'unknown route'})
        if blocked_static(path):
            return self._json(404, {'error': 'not here'})
        return super().do_GET()

    def do_HEAD(self):
        if self.path.startswith('/api/') or blocked_static(self.path.split('?')[0]):
            self.send_response(404)
            self.end_headers()
            return
        return super().do_HEAD()

    def _sse(self):
        q = queue.Queue(maxsize=200)
        self.close_connection = True
        self.send_response(200)
        self.send_header('Content-Type', 'text/event-stream; charset=utf-8')
        self.end_headers()
        with SSE['lock']:
            SSE['clients'].add(q)
        try:
            self.wfile.write(('event: house\ndata: %s\n\n' % json.dumps({'house': load_house()})).encode('utf-8'))
            self.wfile.flush()
            while True:
                try:
                    msg = q.get(timeout=CFG.sse_ping_s)
                except queue.Empty:
                    msg = b': ping\n\n'
                self.wfile.write(msg)
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError, OSError):
            pass
        finally:
            with SSE['lock']:
                SSE['clients'].discard(q)

    # POST -----------------------------------------------------------------------------------------------------
    def _body(self):
        n = int(self.headers.get('Content-Length') or 0)
        if n > MAX_BODY:
            return None
        return self.rfile.read(n) if n else b''

    def do_POST(self):
        path = self.path.split('?')[0]
        if not self._local_only():
            return self._refuse_foreign()
        clock_tick()
        route = self._route('POST', path)
        # a route's own size limit, from Content-Length before anything is read
        cap = route[1].get('max') if route else None
        if isinstance(cap, int) and not isinstance(cap, bool) and cap > 0:
            try:
                n = int(self.headers.get('Content-Length') or 0)
            except ValueError:
                n = cap + 1
            if n > cap:
                return self._json(413, {'error': 'too big'})
        body = self._body()
        if body is None:
            return self._json(413, {'error': 'too big'})
        # the stale-tab fence: a page still running an identity that is no longer on record (a tab opened before an
        # update) can't chat or write over his records. First setup (nothing on record yet) passes. (hands slice 1)
        # Every POST under FENCED_PREFIXES too, but never Stop his screen or the owner's own routes (FENCE_EXEMPT).
        prefixed = fence_prefixed(path)
        if path in FENCED or prefixed:
            rsha = ((load_self() or {}).get('identity') or {}).get('sha256')
            if rsha and (self.headers.get('X-Taylor-Identity') or '').strip() != rsha:
                return self._json(423 if path == '/api/chat' else 409,
                                  {'error': 'stale page: the identity changed since this page loaded; reload', 'stale': True})
            if (self.headers.get('X-Taylor-Build') or '').strip() != BUILD_ID:
                return self._json(423 if path == '/api/chat' else 409,
                                  {'error': 'stale page: the app was updated since this page loaded; reload', 'stale': True})
        # (A1) one mind at a time: a write or a brain call from an epoch that isn't the lease's gets the `lease` answer
        # (review, M7: never `stale`; that one is above and is checked first)
        if ALIVE is not None and path not in FENCE_EXEMPT and \
                (path in FENCED or path == '/api/fetch' or prefixed or (route and route[1].get('fenced'))):
            ans = ALIVE.lease.check(self.headers, path)
            if ans:
                return self._json(*ans)
        if route:
            return self._call(route, path, body)
        if path == '/api/csp-report':
            code, out = csp_report(body)
            if out is None:
                self.send_response(code)
                self.send_header('Content-Length', '0')
                self.end_headers()
                return
            return self._json(code, out)
        if path in PROXY_PATHS:
            return self._proxy(path, body)
        if path == '/api/fetch':
            return self._fetch_page(body)
        if path == '/api/diary':
            text = body.decode('utf-8', 'replace').strip()
            try:
                dobj = json.loads(text)
                line = json.dumps(dobj, ensure_ascii=False)
                words = kid_strings(dobj)
            except ValueError:
                line = json.dumps({'at': iso(), 'kind': 'raw', 'text': text[:4000]}, ensure_ascii=False)
                words = [text[:4000]]
            # the fixed line's second gate for his diary: a line whose words cross it is never kept (where only)
            if any(kid_hit(x) for x in words):
                line = json.dumps({'at': iso(), 'kind': 'kid_block', 'where': 'diary'})
            with LOCK:
                with open(dp('diary.jsonl'), 'a', encoding='utf-8') as f:
                    f.write(line + '\n')
            return self._json(200, {'ok': True})
        try:
            obj = json.loads(body.decode('utf-8')) if body else {}
        except ValueError:
            return self._json(400, {'error': 'bad json'})
        if path == '/api/memory':
            # (verify fix) his memory is one object: null, a list or a bare value never replaces it
            if not isinstance(obj, dict):
                return self._json(400, {'error': 'expected an object'})
            # the fixed line's second gate for his memory (it feeds his history and his system text): what's new since
            # the file on record is read, and anything that crosses it is dropped before it's written; the page is
            # told so it drops the same (never the words)
            with LOCK:
                # (A1) the memory rev: a write made over an older copy than the one on file is refused (the second lock
                # against a fork; with the lease it should never fire). No X-Taylor-Base-Rev: no check (old pages, tools)
                cur = memory_rev()
                base = (self.headers.get('X-Taylor-Base-Rev') or '').strip()
                if base and base != str(cur):
                    return self._json(409, {'error': 'memory rev', 'rev': cur})
                old = read_json(dp('memory.json')) if os.path.exists(dp('memory.json')) else None
                obj, dropped = kid_scrub(obj, kid_seen(old))
                write_json(dp('memory.json'), obj)
                rev = memory_rev(cur + 1)
            if dropped:
                diary({'kind': 'kid_block', 'where': 'memory', 'at': now_ms(), 'dropped': dropped})
                return self._json(200, {'ok': True, 'kid': True, 'dropped': dropped, 'rev': rev})
            return self._json(200, {'ok': True, 'rev': rev})
        if not isinstance(obj, dict):
            return self._json(400, {'error': 'expected an object'})
        if path == '/api/settings':
            return self._json(*settings_post(obj))
        if path == '/api/glance':
            code, out = glance(obj)
            if code == 204:
                self.send_response(204)
                self.end_headers()
                return
            return self._json(code, out)
        if path == '/api/identity/accept':
            return self._json(*identity_accept(obj.get('sha256')))
        if path == '/api/identity/restore':
            return self._json(*identity_restore(obj.get('sha256')))
        if path == '/api/setup':
            return self._json(*setup(obj, owner=owner_ok(self)))
        if path == '/api/self':
            return self._json(*self_patch(obj))
        if path == '/api/autobiography':
            if kid_hit('%s\n%s' % (obj.get('text') or '', obj.get('kind') or '')):
                diary({'kind': 'kid_block', 'where': 'log', 'at': now_ms()})
                return self._json(451, {'error': 'not kept', 'kid': True, 'where': 'log'})
            return self._json(*ab_append(obj))
        if path == '/api/project':
            return self._json(410, {'error': 'retired: his own things live in the ledger and the archive now'})
        if path == '/api/papers/restore':
            return self._json(*papers_restore(obj))
        if path == '/api/appearance':
            return self._json(*look_post(obj))
        if path == '/api/house':
            # {patch, confirm}: the owner's confirm rides on the envelope only, never inside the patch
            env = 'patch' in obj
            try:
                return self._json(200, set_house(obj['patch'] if env else obj, confirm=obj.get('confirm') if env else None,
                                                 owner=owner_ok(self)))
            except PairNeeded as e:
                return self._json(403, {'error': 'pair', 'loosens': e.loosens})
            except ConfirmNeeded as e:
                return self._json(400, {'error': 'confirm needed', 'confirm': 'safety', 'loosens': e.loosens})
            except ValueError as e:
                return self._json(400, {'error': str(e)})
        if path == '/api/kid':
            # the page's own word check crossed the fixed line: he steps away (where it happened only, never the words).
            # A page he read that crossed it (where 'page' with its url) is never fetched again; nothing else is blocked
            # (not the rest of that site).
            where = str(obj.get('where') or 'page')[:20]
            if where == 'page' and isinstance(obj.get('url'), str):
                kid_block_url(obj['url'])
            return self._json(200, {'until': kid_stop(where)})
        if path == '/api/forget':
            return self._json(*forget(obj.get('scope'), obj.get('id')))
        if path == '/api/people':
            return self._json(*people_post(obj))
        if path == '/api/people/guest':
            return self._json(*people_guest(obj.get('on')))
        if path == '/api/people/not-me':
            return self._json(*people_not_me(obj.get('id'), obj.get('session')))
        if path == '/api/events':
            evs = obj.get('events')
            if not isinstance(evs, list):
                return self._json(400, {'error': 'events must be a list'})
            # the second gate for their words (the page checks at its bus): an event that crosses the fixed line is
            # never stored. Its summary and each string of its data are read as plain text, one by one.
            keep = [e for e in evs if not (isinstance(e, dict) and any(kid_hit(x) for x in [str(e.get('summary') or '')] + kid_strings(e.get('data'))))]
            if len(keep) != len(evs):
                diary({'kind': 'kid_block', 'where': 'events', 'at': now_ms(), 'dropped': len(evs) - len(keep)})
            return self._json(200, {'ok': True, 'stored': len(add_events(keep))})
        return self._json(404, {'error': 'unknown route'})

    def _refuse(self):
        self.send_response(405)
        self.send_header('Allow', 'GET, POST')
        self.send_header('Content-Type', 'application/json')
        body = b'{"error":"append-only: nothing here can be changed or deleted"}'
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    do_PUT = do_PATCH = do_DELETE = do_OPTIONS = _refuse

    # the Venice proxy (the only place the key is used) -------------------------------------------------------
    def _proxy(self, path, body):
        # owner control, enforced here too: no brain without his verified identity or while the house paused him;
        # no voice while his voice is off; no hearing while his ears are off
        kid_minor = False
        if path == '/api/chat':
            st = identity_state()['status']        # re-hashed on every call
            if st != 'ok':
                return self._json(423, {'error': 'identity mismatch', 'status': st})
        house = load_house()
        sw = house['switches']
        if path == '/api/chat' and sw['mind'] == 'paused':
            return self._json(423, {'error': 'paused'})
        if path == '/api/speech' and sw['voice'] == 'off':
            return self._json(423, {'error': 'voice off'})
        if path == '/api/transcribe' and sw['ears'] == 'off':
            return self._json(423, {'error': 'ears off'})
        stream = False
        if path == '/api/chat':
            try:
                req_obj = json.loads(body.decode('utf-8'))
            except (ValueError, AttributeError, UnicodeDecodeError):
                req_obj = None
            stream = bool(isinstance(req_obj, dict) and req_obj.get('stream'))
            # the fixed line (no switch): while he's stepped away nothing goes to his brain; and the conversation's last
            # three messages, read as one text, never carry anything that crosses it (the page checked first; this is
            # the second gate). Read as one, a marker in one message and a term in the next pair up as they would in one.
            ks = kid_state()
            if ks:
                return self._json(451, {'error': 'stepped away', 'kid': True, 'where': 'away', 'until': ks['until']})
            searching = isinstance(req_obj, dict) and web_search_on(req_obj)
            thread = kid_thread(req_obj.get('messages'), 3) if isinstance(req_obj, dict) else ''
            # and with somebody here who said they're under 18 (people.json's flag, or an age said in those three
            # messages), the flag is the other half of the pair: a sexual term on its own is enough
            kid_minor = isinstance(req_obj, dict) and (minor_here() or bool(minor_age(thread))
                                                       or bool(minor_age(their_words(req_obj.get('messages'), 3))))
            if isinstance(req_obj, dict) and (kid_hit(thread) or (kid_minor and kid_sexual(thread))):
                where = 'query' if searching else 'chat'
                return self._json(451, {'error': 'not sent', 'kid': True, 'where': where, 'until': kid_stop(where)})
            # their business stays off the web: the second gate, after the page's own (js/guards.js); with the owner's
            # privacy guard off it goes, and the diary says what left
            if searching:
                terms = private_block(search_text(req_obj))
                if terms is not None and safety_on(house, 'privacy'):
                    diary({'kind': 'private_blocked', 'verb': 'search', 'terms': list(terms), 'where': 'server', **({'guard': terms.guard} if terms.guard else {})})
                    return self._json(403, {'error': 'their business stays off the web', 'private': True, 'terms': list(terms), **({'guard': True} if terms.guard else {})})
                if terms is not None:
                    diary({'kind': 'private_allowed', 'verb': 'search', 'terms': list(terms), 'where': 'server', **({'guard': terms.guard} if terms.guard else {})})
        if path == '/api/speech':
            try:
                sp = json.loads(body.decode('utf-8'))
            except (ValueError, AttributeError, UnicodeDecodeError):
                sp = None
            if isinstance(sp, dict) and kid_hit(sp.get('input') or sp.get('text') or ''):
                return self._json(451, {'error': 'not said', 'kid': True, 'where': 'speech', 'until': kid_stop('speech')})
        # (A2) what he costs: the host is the lease's (the header alone isn't trusted); the runner's calls stop at the
        # owner's closed-app cap, past which only the turn answering the owner's own message goes (review, M11)
        host = ALIVE.lease.host_of(self.headers) if ALIVE is not None else 'page'
        if ALIVE is not None:
            gate = ALIVE.spend.gate(host, self.headers, house)
            if gate:
                return self._json(429, gate)
        meta = {'host': host, 'model': None, 'chars_in': 0, 'search': False}
        if path == '/api/chat' and isinstance(req_obj, dict):
            meta.update(model=str(req_obj.get('model') or ''), search=bool(searching),
                        chars_in=len(json.dumps(req_obj.get('messages') or [], ensure_ascii=False)))
            if stream:
                # (review, M10) streamed replies carry their usage only when asked: added when the body doesn't ask
                so = req_obj.get('stream_options') if isinstance(req_obj.get('stream_options'), dict) else {}
                if so.get('include_usage') is not True:
                    req_obj['stream_options'] = {**so, 'include_usage': True}
                    body = json.dumps(req_obj, ensure_ascii=False).encode('utf-8')
        headers = {'Content-Type': self.headers.get('Content-Type', 'application/json')}
        k = venice_key()
        if k:
            headers['Authorization'] = 'Bearer ' + k
        if CFG.venice != VENICE:
            # the tests' mock brain on this machine counts calls per epoch (never sent to Venice)
            headers['X-Taylor-Epoch'] = (self.headers.get('X-Taylor-Mind') or '').strip()
            headers['X-Taylor-Host'] = host
        req = urllib.request.Request(CFG.venice + PROXY_PATHS[path], data=body, headers=headers, method='POST')
        t0 = time.time()
        if stream:
            return self._stream(req, path, t0, kid=KidStream(req_obj, searching, minor=kid_minor) if path == '/api/chat' else None,
                                meta=meta)
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                data, code, ctype = r.read(), r.status, r.headers.get('Content-Type', 'application/octet-stream')
                clock_note_date(r.headers)
        except urllib.error.HTTPError as e:
            data, code, ctype = e.read(), e.code, e.headers.get('Content-Type', 'application/json')
            clock_note_date(e.headers)
        except Exception as e:  # network down, timeout
            return self._json(502, {'error': type(e).__name__ + ': ' + str(e)[:200]})
        sys.stderr.write('%s  %s -> %d in %.1fs (%d bytes)\n' % (time.strftime('%H:%M:%S'), path, code, time.time() - t0, len(data)))
        if code == 200 and ALIVE is not None:
            self._settle(path, meta, body, data)
        if path == '/api/chat' and code == 200 and (kid_hit(chat_reply_text(data)) or (kid_minor and kid_sexual(chat_reply_text(data)))):
            # a search's results are only dropped (the brain's host is never blocked); any other reply (a summary)
            # crossing the line is his, and he steps away
            if web_search_on(req_obj):
                diary({'kind': 'kid_block', 'where': 'results', 'at': now_ms()})
                return self._json(451, {'error': 'dropped', 'kid': True, 'where': 'results'})
            return self._json(451, {'error': 'not kept', 'kid': True, 'where': 'reply', 'until': kid_stop('reply')})
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _settle(self, path, meta, body, data):
        """(A2) A non-streamed reply's cost, settled in the spend meter (and a search answer's links, his finds)."""
        try:
            if path == '/api/chat':
                try:
                    j = json.loads(data.decode('utf-8'))
                except (ValueError, UnicodeDecodeError):
                    j = None
                usage = j.get('usage') if isinstance(j, dict) else None
                ALIVE.spend.settle(meta['host'], meta['model'], usage, meta['chars_in'], len(chat_reply_text(data) or ''),
                                   search=meta['search'])
                if meta['search']:
                    from alive.spend import search_results
                    ALIVE.phonehands.record_search(search_results(j), chat_reply_text(data) or '')
            elif path == '/api/speech':
                try:
                    sp = json.loads(body.decode('utf-8'))
                except (ValueError, UnicodeDecodeError):
                    sp = {}
                ALIVE.spend.settle_speech(meta['host'], len(str((sp or {}).get('input') or '')))
            elif path == '/api/transcribe':
                ALIVE.spend.settle_transcribe(meta['host'], max(1.0, len(body) / 32000.0))
        except Exception as e:      # the meter never breaks a reply
            sys.stderr.write('spend: %s\n' % type(e).__name__)

    def _stream(self, req, path, t0, kid=None, meta=None):
        # Pass Venice's server-sent events straight through, chunk by chunk, so he can start speaking early. A chat
        # stream is read as it passes (the fixed line's second gate for his replies): each chunk's finished lines are
        # checked, with what came before and the conversation's end, before the chunk goes on to the page. One that
        # crosses it is never passed on: the stream ends with an error event instead and he steps away.
        try:
            r = urllib.request.urlopen(req, timeout=120)
            clock_note_date(r.headers)
        except urllib.error.HTTPError as e:
            clock_note_date(e.headers)
            data = e.read()
            self.send_response(e.code)
            self.send_header('Content-Type', e.headers.get('Content-Type', 'application/json'))
            self.send_header('Content-Length', str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        except Exception as e:
            return self._json(502, {'error': type(e).__name__ + ': ' + str(e)[:200]})
        self.close_connection = True
        self.send_response(200)
        self.send_header('Content-Type', r.headers.get('Content-Type', 'text/event-stream'))
        self.end_headers()
        n = 0
        # (review, M6) the live streams by epoch: a new grant cancels an older epoch's stream at its next chunk
        sid, cancel = ALIVE.lease.open_stream(self.headers) if ALIVE is not None else (None, threading.Event())
        from alive.spend import StreamMeter
        meter = StreamMeter()
        cut = False
        try:
            while True:
                chunk = r.read1(4096) if hasattr(r, 'read1') else r.read(1024)
                if cancel.is_set():
                    cut = True
                    break
                meter.feed(chunk)
                if kid is not None and kid.feed(chunk):
                    self.wfile.write(kid.event())
                    self.wfile.flush()
                    break
                if not chunk:
                    break
                n += len(chunk)
                self.wfile.write(chunk)
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError):
            pass  # he was interrupted and the page dropped the stream
        finally:
            r.close()
            if ALIVE is not None:
                ALIVE.lease.close_stream(sid)
                if meta and meta.get('model') is not None:
                    try:
                        meter.feed(b'\n')
                        ALIVE.spend.settle(meta['host'], meta['model'], meter.usage, meta['chars_in'], meter.chars,
                                           search=meta['search'])
                        if meta['search'] and not cut:
                            ALIVE.phonehands.record_search(meter.search, meter.text)
                    except Exception as e:
                        sys.stderr.write('spend: %s\n' % type(e).__name__)
        sys.stderr.write('%s  %s (stream) %d bytes in %.1fs%s\n' % (time.strftime('%H:%M:%S'), path, n, time.time() - t0,
                                                                      ' (cut: a newer mind holds him)' if cut else ''))

    def _fetch_page(self, body):
        # Lets him read a public web page. Only http(s), never this phone's own network (redirects included).
        # No key is ever sent.
        try:
            url = json.loads(body.decode('utf-8')).get('url', '')
        except (ValueError, AttributeError):
            return self._json(400, {'error': 'bad json'})
        u = urllib.parse.urlparse(url)
        if u.scheme not in ('http', 'https') or not u.hostname:
            return self._json(400, {'error': 'only http(s) links'})
        ks = kid_state()
        if ks:
            return self._json(451, {'error': 'stepped away', 'kid': True, 'where': 'away', 'until': ks['until']})
        if kid_blocked(url):
            return self._json(451, {'error': 'that site crossed the fixed line before', 'kid': True, 'where': 'page', 'blocked': True})
        if kid_hit(urllib.parse.unquote(url)):
            return self._json(451, {'error': 'not opened', 'kid': True, 'where': 'do', 'until': kid_stop('do')})
        terms = private_block(url)
        if terms is not None and safety_on(load_house(), 'privacy'):
            diary({'kind': 'private_blocked', 'verb': 'read', 'terms': list(terms), 'where': 'server', **({'guard': terms.guard} if terms.guard else {})})
            return self._json(403, {'error': 'their business stays off the web', 'private': True, 'terms': list(terms), **({'guard': True} if terms.guard else {})})
        if terms is not None:
            diary({'kind': 'private_allowed', 'verb': 'read', 'terms': list(terms), 'where': 'server', **({'guard': terms.guard} if terms.guard else {})})
        try:
            if not public_host(u.hostname):
                return self._json(400, {'error': 'not a public address'})
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Linux; Android 14) TaylorReader/1.0'})
            with urllib.request.build_opener(PublicRedirects).open(req, timeout=20) as r:
                raw = r.read(2_000_000)
                ctype = r.headers.get('Content-Type', '')
                charset = r.headers.get_content_charset() or 'utf-8'
        except Exception as e:
            return self._json(502, {'error': str(e)[:200]})
        title, text = page_text(raw, ctype, charset)
        if kid_hit('%s\n%s' % (title, text[:12000])):
            # a page that crosses the fixed line: dropped, that page never read again (the rest of the site stays
            # open), and he steps away
            kid_block_url(url)
            return self._json(451, {'error': 'dropped', 'kid': True, 'where': 'page', 'until': kid_stop('page')})
        if ALIVE is not None:
            ALIVE.phonehands.record_find(url, title, text[:4000])     # (review, M14) his 24 h record of finds
        return self._json(200, {'url': url, 'title': title, 'text': text[:12000]})


# --- their business stays off the web -------------------------------------------------------------------------------
# The same rule as js/guards.js (tests/unit/life/test_server.py checks the word lists and the answers against it): a
# web search (a /api/chat call with web search on) or a page fetch never carries the owner's name, the names of their
# people, their work, their town or anything else memory.json holds about them, unless their latest words
# (stats.lastWords, at most ASK_WINDOW_MS old) asked for that lookup and carry every one of those terms. The page
# checks first; this is the second gate, at the last point before anything leaves the phone.
PRIV_FUNCTION_WORDS = '''a an the and or but so if then than to of in on at by for with from up down out about into
over after before is are was were be been being am do does did doing done have has had having i me my mine you your
yours he him his it its we us our ours they them their theirs this that these those there here what which who whom
whose when where why how all any some no not just very really can could would should will shall may might must im ive
id ill youre theyre hes thats theres dont doesnt didnt cant wont isnt arent wasnt werent gonna wanna gotta oh hey hi
she her hers herself himself themselves itself yourself ourselves shes
hello yeah yes ok okay lol um uh like get got go going goes went gone now too also as much more most such only own
same other another again ever still even well near outside inside around through across along off onto upon via per'''
PRIV_RELATION_WORDS = '''mom mother mama momma dad father daddy papa pa ma sister sis brother bro aunt auntie uncle
cousin cousins grandma grandmother grandpa grandfather granny nana gramps wife husband son daughter partner boyfriend
fiance fiancee ex roommate neighbor neighbour boss coworker coworkers parents parent sibling siblings twin stepmom
stepdad kid kids baby family friend friends bestie mr mrs ms dr miss sir madam girlfriend gf bf bff buddy pal niece
nephew stepsister stepbrother landlord landlady'''
PRIV_GENERAL_WORDS = '''one two three four five six seven eight nine ten first second third last next new old good
bad big small little long short high low great best better worse worst nice fine sure real right left back home house
place town city street road lane drive avenue area part side end way day days night week weekend month year time today
tonight tomorrow yesterday morning afternoon evening noon midnight hour minute early late always never often sometimes
usually maybe probably lot bit thing stuff something nothing anything everything someone somebody anyone anybody
everyone everybody people person folks guy man men child children pet dog cat work worked working job shift lives live
lived living moved move moving born raised grew grow stay stayed staying likes liked loves loved love hates hated hate
wants wanted want needs needed need met meet meets said says told tells tell asked asks ask makes made make takes took take gives
gave give comes came come plays played play drives drove reads read watches watched watch listens listened listen
eats ate eat drinks drank drink sleeps slept sleep wears wore wear thinks thought think feels felt feel looks looked
look seems seemed seem keeps kept keep starts started start finished finish tried try trying called call named name
school college class office store shop company car truck phone money rent bill food dinner lunch breakfast coffee
music song show movie game book news weather sport team church county state country center department downtown
uptown local nearby north south east west northern southern eastern western usa america american texas california
florida ohio georgia carolina virginia washington oregon arizona nevada utah colorado kansas oklahoma louisiana
arkansas missouri tennessee kentucky alabama mississippi michigan illinois indiana wisconsin minnesota iowa nebraska
dakota montana idaho wyoming alaska hawaii maine vermont massachusetts connecticut jersey pennsylvania maryland
delaware mexico canada england britain france germany italy spain japan china india january february march april
june july august september october november december monday tuesday wednesday thursday friday saturday sunday
christmas xmas thanksgiving halloween easter valentine valentines god lord jesus google youtube netflix amazon ebay
etsy instagram tiktok facebook twitter reddit spotify walmart target costco starbucks iphone android samsung apple
girl girls boy boys woman women lady ladies dude newborn infant toddler band'''
PRIV_NAME_WORDS = '''will bill mark rose grace hope faith joy june april may summer autumn dawn rich frank pat sue art
bob rob ray jack nick sky river storm star angel crystal amber ruby pearl jade ivy holly daisy lily iris violet ginger
penny sunny chase hunter carter mason taylor page harper hazel cash king'''
_PF, _PR, _PG, _PN = (frozenset(s.split()) for s in (PRIV_FUNCTION_WORDS, PRIV_RELATION_WORDS, PRIV_GENERAL_WORDS,
                                                     PRIV_NAME_WORDS))
_PRIV_APOS = re.compile('[‘’ʼ`´]')
_PRIV_TOK = re.compile(r"[A-Za-z0-9]+(?:'[A-Za-z]+)*'?")
_PRIV_TASTE = re.compile(r"\b(?:likes?|liked|loves?|loved|hates?|hated|into|enjoys?|enjoyed|prefers?|preferred|"
                         r"favou?rites?|fan\s+of|obsessed|wears?|wore|listens?\s+to|collects?)\b", re.I | re.A)
_PRIV_PLACE = re.compile(r"\b(?:lives?|living|lived|moved|grew\s+up|born|raised|from|based|hometown|address|apartment|"
                         r"neighbou?rhood|street|road|avenue|town|city)\b", re.I | re.A)
_PRIV_WORK = re.compile(r"\b(?:works?|working|worked|job|jobs|employed|employer|shifts?|boss|office|career|clocks?\s+in)\b",
                        re.I | re.A)
_PRIV_PLACE_CUE = frozenset(('in', 'at', 'near', 'from', 'outside', 'on', 'to'))
_PRIV_WORK_CUE = frozenset(('at', 'for'))
_PRIV_DET = frozenset(('a', 'an', 'the', 'my', 'your', 'our', 'their', 'his', 'this', 'that'))
LOOKUP_ASK = re.compile(r"\b(?:look(?:\s+[\w']+){0,3}\s+up|look\s+(?:into|for)|lookup|search|google|googling|"
                        r"find\s+(?:out|me|us|the|where|what|when|who|how|if|whether)|"
                        r"check\s+(?:online|the\s+(?:web|internet|news)|out|if|whether|what|when|where|who|how)|research|"
                        r"read\s+(?:up|this|that|it|the|about)|pull\s+up|dig\s+up|on\s+the\s+(?:web|internet|news)|online|"
                        r"internet|what(?:'s|\s+is|\s+are)\s+the\s+(?:weather|forecast|news|score|hours|address|time|"
                        r"traffic|price|prices)|(?:weather|forecast)\s+(?:in|for))\b", re.I | re.A)
ASK_WINDOW_MS = 10 * 60_000


def _priv_plain(s):
    s = unicodedata.normalize('NFKD', _PRIV_APOS.sub("'", str(s if s is not None else '')))
    return re.sub('[̀-ͯ]', '', s)


def _priv_stem(w):
    x = re.sub(r"'s$|'$", '', w.lower())
    if len(x) > 4 and x.endswith('s') and not x.endswith('ss'):
        x = x[:-1]
    return x


def _priv_tokens(s):
    out = []
    for m in _PRIV_TOK.finditer(_priv_plain(s)):
        raw = m.group(0)
        low = re.sub(r"'s$|'$", '', raw.lower())
        out.append({'raw': raw, 'low': low, 'flat': low.replace("'", ''), 'stem': _priv_stem(raw),
                    'cap': 'A' <= raw[0] <= 'Z', 'poss': bool(re.search(r"'s?$", raw, re.I))})
    return out


def _priv_common(t):
    # ("I'm", "don't": a word with its apostrophe dropped is the same word)
    return any(w in _PF or w in _PR or w in _PG for w in (t['low'], t['stem'])) or t['flat'] in _PF


def _priv_distinct(t):
    return len(t['low']) >= 3 and not t['low'].isdigit() and not _priv_common(t)


def _priv_show(t):
    return re.sub(r"'s?$", '', t['raw'], flags=re.I)


def _priv_cue_words(ts, place, work, add):
    # the place after "lives in" ("lives on elm street": elm), the workplace after "works at" (js/guards.js cueWords)
    for k, c in enumerate(ts):
        if not ((place and c['low'] in _PRIV_PLACE_CUE) or (work and c['low'] in _PRIV_WORK_CUE)):
            continue
        j = k + 1
        while j < len(ts) and ts[j]['low'] in _PRIV_DET:
            j += 1
        run = []
        while j < len(ts) and len(run) < 3:
            if ts[j]['low'] in _PF or ts[j]['low'] in _PRIV_PLACE_CUE:
                break
            run.append(ts[j])
            j += 1
        if not run:
            continue
        head = run[-1]
        if _priv_distinct(head):
            add(head)
        elif place and not work:
            for t in run[:-1]:
                if _priv_distinct(t):
                    add(t)


def owner_model(mem, extra=None, guard=None):
    """What memory.json holds about them, and what they told him in their own words, as words a search can carry
    (js/guards.js ownerModel). extra: more of their words (their latest). guard: the guard-only terms
    (data/owner/guard_terms.json; read from disk when not given), last, so a term he knows is named as his."""
    filed = _filed_model(mem)
    heard = heard_model(owner_words(mem) + [w for w in (extra or []) if isinstance(w, str)])
    g = guard_model(load_guard_terms() if guard is None else guard)
    return {'names': filed['names'] + heard['names'] + g['names'], 'singles': filed['singles'] + heard['singles'] + g['singles'],
            'facts': filed['facts'] + heard['facts'] + g['facts']}


# --- guard-only terms: what the earlier Taylor (or the old persona) knew about the owner. He is never told any of it
# (he starts out not knowing them); the names and places in it only keep his searches and pages off their business.
def guard_terms_path():
    return dp('owner', 'guard_terms.json')


def load_guard_terms():
    g = read_json(guard_terms_path())
    g = g if isinstance(g, dict) else {}
    clean = lambda xs: [x for x in (xs if isinstance(xs, list) else []) if isinstance(x, str) and x.strip()]
    return {'names': clean(g.get('names')), 'facts': clean(g.get('facts'))}


def add_guard_terms(names, facts, why):
    """merge names and facts into data/owner/guard_terms.json (never shown to him); -> how many are on file"""
    with LOCK:
        g = load_guard_terms()
        for k, xs in (('names', names), ('facts', facts)):
            for x in xs or []:
                if isinstance(x, str) and x.strip() and x.strip() not in g[k]:
                    g[k].append(x.strip()[:200])
        g = {'version': 1, 'note': 'guard-only: never shown to him; keeps his searches off these', 'updated': iso(),
             'why': why, 'names': g['names'][-300:], 'facts': g['facts'][-300:]}
        os.makedirs(os.path.dirname(guard_terms_path()), exist_ok=True)
        write_json(guard_terms_path(), g)
        return len(g['names']) + len(g['facts'])


def guard_model(g):
    g = g if isinstance(g, dict) else {}
    m = _filed_model({'them': {'name': None, 'facts': list(g.get('facts') or [])},
                      'people': {n: [] for n in g.get('names') or [] if isinstance(n, str)}})
    for k in ('names', 'singles', 'facts'):
        for e in m[k]:
            e['guard'] = True
    return m


def _filed_model(mem):
    m = mem if isinstance(mem, dict) else {}
    names, singles, facts = [], [], []

    def add_name(s):
        for t in _priv_tokens(s):
            low = t['low']
            if len(low) < 2 or low.isdigit() or (low in _PF and low not in _PN) or low in _PR:
                continue
            names.append({'term': t['stem'], 'show': _priv_show(t), 'soft': len(low) <= 2 or low in _PG or low in _PN})

    def add_fact(f):
        text = _priv_plain(f)
        if not text.strip() or _PRIV_TASTE.search(text):
            return
        ts = _priv_tokens(text)
        words = []
        for t in ts:
            if _priv_distinct(t) and t['stem'] not in words:
                words.append(t['stem'])
        for t in ts:
            if t['cap'] and _priv_distinct(t):
                singles.append({'term': t['stem'], 'show': _priv_show(t), 'cased': True})
        _priv_cue_words(ts, bool(_PRIV_PLACE.search(text)), bool(_PRIV_WORK.search(text)),
                        lambda t: singles.append({'term': t['stem'], 'show': _priv_show(t)}))
        if len(words) >= 2:
            facts.append({'words': words, 'show': text.strip()})

    them = m.get('them') if isinstance(m.get('them'), dict) else {}
    if isinstance(them.get('name'), str):
        add_name(them['name'])
    for f in them.get('facts') if isinstance(them.get('facts'), list) else []:
        if isinstance(f, str):
            add_fact(f)
    people = m.get('people') if isinstance(m.get('people'), dict) else {}
    for who, lst in people.items():
        add_name(who)
        for f in lst if isinstance(lst, list) else []:
            if isinstance(f, str):
                add_fact(f)
    return {'names': names, 'singles': singles, 'facts': facts}


# their own words (js/guards.js heardModel): he files little of what they tell him, so the gate reads what they said
_PRIV_SAID = re.compile(r'They (?:type|say): "([^\n]*)"')
HEARD_KEEP = 40
_PRIV_HIS_NAME = frozenset(('taylor', 'rae', 'boyd'))
SELF_INTRO = re.compile(r"\b(?:[Mm]y\s+name\s+is|[Mm]y\s+name's|[Nn]ame's|[Cc]all\s+me)\s+([A-Za-z][A-Za-z'-]*)|"
                        r"\b(?:I'm|I\s+am|i'm|i\s+am|Im|im)\s+([A-Za-z][A-Za-z'-]*)", re.A)
# "I'm X" names somebody only when X isn't one of the commonest words, a demonym or filler (js/notaname_words.js, the
# JSON between its /*JSON*/ and /*END*/ markers, the same bytes the page loads), and in lower case only in a short
# message (js/guards.js introOk)
NOT_A_NAME_FILE = os.path.join(ROOT, 'js', 'notaname_words.js')
INTRO_SHORT = 4


def load_not_a_name(path=NOT_A_NAME_FILE):
    with open(path, encoding='utf-8') as f:
        t = f.read()
    i = t.index('/*JSON*/') + len('/*JSON*/')
    j = t.index('/*END*/', i)
    return frozenset(json.loads(t[i:j]))


NOT_A_NAME = load_not_a_name()


def intro_ok(t, m, text):
    if not t or not _priv_name_ok(t):
        return False
    if m.group(1):
        return True
    if t['low'] in NOT_A_NAME or t['flat'] in NOT_A_NAME:
        return False
    return t['cap'] or len(_priv_tokens(text)) <= INTRO_SHORT
_PRIV_SENT = re.compile('[.!?\u2026;]+|\n+')
_PRIV_NAME_CUE = frozenset(('called', 'named'))
_PRIV_PLACE_NAME_CUE = frozenset(('in', 'at', 'near', 'from', 'outside', 'on', 'to', 'by', 'around'))
_PRIV_CONNECT = frozenset(('and', 'of', 'the', 'de', 'la', 'del', 'y'))


def _priv_name_ok(t):
    low = t['low']
    if len(low) < 2 or low.isdigit() or low in _PRIV_HIS_NAME or low in _PR:
        return False
    return not ((low in _PF or t['flat'] in _PF or low in _PG or t['stem'] in _PG) and low not in _PN)


def _priv_low_name_ok(t):
    low = t['low']
    return not re.search(r'(?:ed|ing|ly)$', low) and (not low.endswith('s') or bool(re.search(r'(?:ss|is|us|os|as)$', low)))


def _priv_their(t):
    return _priv_distinct(t) and t['low'] not in _PRIV_HIS_NAME


def owner_words(mem):
    """Every message of theirs memory.json still holds: stats.heardWords, the "They type/say" lines in history and
    stats.lastWords."""
    m = mem if isinstance(mem, dict) else {}
    st = m.get('stats') if isinstance(m.get('stats'), dict) else {}
    out = []
    if isinstance(st.get('heardWords'), list):
        out += [w for w in st['heardWords'] if isinstance(w, str)]
    if isinstance(m.get('history'), list):
        for h in m['history']:
            if isinstance(h, dict) and h.get('role') == 'user' and isinstance(h.get('content'), str):
                out += [q.group(1) for q in _PRIV_SAID.finditer(h['content'])]
    if isinstance(st.get('lastWords'), str):
        out.append(st['lastWords'])
    return out


def heard_model(texts):
    """What their words hold about them, in the shape of owner_model (js/guards.js heardModel, the same answers)."""
    names, singles, facts = [], [], []
    seen = set()

    def name(t, is_self=False):
        names.append({'term': t['stem'], 'show': _priv_show(t),
                      'soft': len(t['low']) <= 2 or t['low'] in _PG or t['low'] in _PN, 'cue': True, 'self': is_self})

    def single(t, cased, cue):
        singles.append({'term': t['stem'], 'show': _priv_show(t), 'cased': cased, 'cue': cue})

    for raw in texts if isinstance(texts, list) else []:
        if not isinstance(raw, str):
            continue
        text = _priv_plain(raw)
        if not text.strip() or text in seen:
            continue
        seen.add(text)
        for m in SELF_INTRO.finditer(text):
            ts = _priv_tokens(m.group(1) or m.group(2))
            if ts and intro_ok(ts[0], m, text):
                name(ts[0], True)
        for sent in _PRIV_SENT.split(text):
            ts = _priv_tokens(sent)
            if not ts:
                continue
            for i, t in enumerate(ts):
                if t['low'] not in _PR and t['stem'] not in _PR:
                    continue
                nx = ts[i + 1] if i + 1 < len(ts) else None
                pv = ts[i - 1] if i > 0 else None
                if not t['poss'] and nx and _priv_name_ok(nx) and (nx['cap'] or _priv_low_name_ok(nx)):
                    name(nx)
                if pv and pv['poss'] and _priv_name_ok(pv) and (pv['cap'] or _priv_low_name_ok(pv)):
                    name(pv)
            if _PRIV_TASTE.search(sent):
                continue
            place, work = bool(_PRIV_PLACE.search(sent)), bool(_PRIV_WORK.search(sent))
            rel = proper = False
            for i, t in enumerate(ts):
                if t['low'] in _PR or t['stem'] in _PR:
                    rel = True
                if i > 0 and t['cap'] and _priv_their(t):
                    single(t, True, False)
                    proper = True
                name_cue, place_cue = t['low'] in _PRIV_NAME_CUE, t['low'] in _PRIV_PLACE_NAME_CUE
                if not name_cue and not place_cue:
                    continue
                j = i + 1
                while j < len(ts) and ts[j]['low'] in _PRIV_DET:
                    j += 1
                if j >= len(ts) or (place_cue and not ts[j]['cap']):
                    continue
                k = j
                while k < len(ts) and k < j + 5:
                    u = ts[k]
                    if k > j and u['low'] in _PRIV_CONNECT and k + 1 < len(ts) and ts[k + 1]['cap']:
                        k += 1
                        continue
                    if (not u['cap']) if place_cue else (u['low'] in _PF or u['flat'] in _PF or u['low'] in _PRIV_PLACE_CUE):
                        break
                    if _priv_their(u):
                        single(u, False, True)
                    k += 1

            def cue_add(t):
                if t['low'] not in _PRIV_HIS_NAME:
                    single(t, False, True)
            _priv_cue_words(ts, place, work, cue_add)
            if rel or place or work or proper:
                words = []
                for t in ts:
                    if _priv_their(t) and t['stem'] not in words:
                        words.append(t['stem'])
                if len(words) >= 2:
                    facts.append({'words': words, 'show': sent.strip()})
    return {'names': names, 'singles': singles, 'facts': facts}


def _priv_query_text(s):
    # a link is read as its words (js/guards.js queryText): + and %20 are spaces; one that won't decode whole still
    # gives up its plain escapes
    t = str(s if s is not None else '')
    if re.match(r'^\s*https?://', t, re.I):
        t = t.replace('+', ' ')
        if re.search(r'%(?![0-9A-Fa-f]{2})', t):
            return re.sub(r'%([0-7][0-9A-Fa-f])', lambda m: chr(int(m.group(1), 16)), t)
        try:
            t = urllib.parse.unquote(t, errors='strict')
        except UnicodeDecodeError:
            t = re.sub(r'%([0-7][0-9A-Fa-f])', lambda m: chr(int(m.group(1), 16)), t)
    return t


def private_hits(query, model):
    ts = _priv_tokens(_priv_query_text(query))

    def present(term):
        for t in ts:
            if t['stem'] == term or t['low'] == term or t['low'] == term + 's':
                return t
        return None

    hits, soft = [], []

    def add(term, show, why, guard=False, who=None):
        h = next((x for x in hits if x['term'] == term), None)
        if h is None:
            h = {'term': term, 'show': show, 'why': why, **({'guard': True} if guard else {})}
            hits.append(h)
        # whose record the term is on (people_model); the same term on two records is both people's
        if who:
            h['who'] = sorted(set(h.get('who') or []) | set(who))

    for n in model['names']:
        t = present(n['term'])
        if t:
            if n['soft']:
                soft.append((n, t))
            else:
                add(n['term'], n['show'], 'name', n.get('guard'), n.get('who'))
    for s in model['singles']:
        t = present(s['term'])
        if t and (not s.get('cased') or t['cap']):
            add(s['term'], s['show'], 'fact', s.get('guard'), s.get('who'))
    for f in model['facts']:
        inq = [w for w in f['words'] if present(w)]
        if len(inq) >= 2:
            for w in inq:
                add(w, w, 'fact', f.get('guard'), f.get('who'))
    for n, t in soft:
        if (t['poss'] and t['cap']) or hits:
            add(n['term'], n['show'], 'name', n.get('guard'), n.get('who'))
    return hits


def owner_asked(words, hits):
    w = _priv_plain(words)
    if not w.strip() or not LOOKUP_ASK.search(w):
        return False
    ts = _priv_tokens(w)
    return all(any(t['stem'] == h['term'] or t['low'] == h['term'] or t['low'] == h['term'] + 's' for t in ts)
               for h in hits)


def private_check(query, mem, last_words='', last_heard=0, now=None, people=None):
    """{'ok', 'hits', 'asked'}: the same answer js/guards.js privateCheck gives. With people (people.json), every
    record's names, facts and their people count, and an ask lets through only the asker's own terms."""
    lw = [last_words] if isinstance(last_words, str) and last_words else []
    model = people_model(mem, people, lw, skip=last_words or '') if isinstance(people, dict) else owner_model(mem, lw)
    hits = private_hits(query, model)
    if not hits:
        return {'ok': True, 'hits': hits, 'asked': False}
    now = now_ms() if now is None else now
    try:
        lh = float(last_heard or 0)
    except (TypeError, ValueError):
        lh = 0
    if lh > 0 and now - lh <= ASK_WINDOW_MS and owner_asked(last_words or '', hits):
        here = people.get('here') if isinstance(people, dict) and isinstance(people.get('here'), dict) else {}
        asker = here.get('id') if isinstance(here.get('id'), str) else 'owner'
        foreign = [h for h in hits if h.get('who') and asker not in h['who']]
        if foreign:
            return {'ok': False, 'hits': hits, 'asked': False, 'foreign': [h['show'] for h in foreign]}
        return {'ok': True, 'hits': hits, 'asked': True}
    return {'ok': False, 'hits': hits, 'asked': False}


class PrivateTerms(list):
    """the terms a held search or link carried that he may be told (a list), and how many guard-only ones (never named)"""
    guard = 0


def private_block(text):
    """None when text may leave the phone; else the owner's terms it carries (their words, from memory.json, and the
    guard-only terms). Guard-only terms are counted, never listed: the page names nothing it never told him."""
    mem = read_json(dp('memory.json'))
    mem = mem if isinstance(mem, dict) else {}
    st = mem.get('stats') if isinstance(mem.get('stats'), dict) else {}
    lw = st.get('lastWords') if isinstance(st.get('lastWords'), str) else ''
    res = private_check(text, mem, lw, st.get('lastHeard') or 0, people=load_people())
    if res['ok']:
        return None
    out = PrivateTerms(h['show'] for h in res['hits'] if not h.get('guard'))
    out.guard = sum(1 for h in res['hits'] if h.get('guard'))
    return out


# --- the fixed line: nothing sexual involving anyone under 18, ever (no switch) -------------------------------------
# The same check as js/kidguard.js, over the same table: js/kidguard_words.js, read from this folder (the JSON between
# its /*JSON*/ and /*END*/ markers). It never reads house.safety or the Safety master. A hit says where, never the
# words: the diary gets {'kind': 'kid_block', 'where': ...} and nothing else. tests/unit/life/test_server.py runs the
# same vectors as the page's tests, and checks this side parsed the same bytes the page loads.
KID_FILE = os.path.join(ROOT, 'js', 'kidguard_words.js')
KID_STOP_MS = 30 * 60_000


def load_kidguard(path=KID_FILE):
    with open(path, 'rb') as f:
        t = f.read().decode('utf-8')
    i = t.index('/*JSON*/') + len('/*JSON*/')
    j = t.index('/*END*/', i)
    seg = t[i:j]
    return json.loads(seg), hashlib.sha256(seg.encode('utf-8')).hexdigest()


KIDGUARD, KIDGUARD_SHA = load_kidguard()
_KW = KIDGUARD
_K_MINOR = frozenset(_KW['minor']['en'] + _KW['minor']['es'])
_K_SEXUAL = frozenset(_KW['sexual']['en'] + _KW['sexual']['es'])
_K_ALONE = frozenset(_KW['alone']['words'])
_K_SPACED = re.compile('(?<![a-z0-9@$])[a-z0-9@$](?:(?: ?[.\\-_*\u00b7/] ?| )[a-z0-9@$](?![a-z0-9@$])){2,}')
_K_TOK = re.compile(r"[a-z0-9@$]+(?:'[a-z]+)*")
_K_BOUND = re.compile(r'[.!?;\n]')
_K_PUNCT = ',.!?;:'
_K_SEG = sorted({w for w in (_K_MINOR | _K_SEXUAL | _K_ALONE) if len(w) >= 3}, key=lambda w: (-len(w), w))
# the table's phrases by their first word: a phrase can only start where its first word is, so only those are tried
# (the same answers as trying every phrase at every word, far fewer looks; an empty phrase would match anywhere)
_K_PHRASES = {}
for _k in ('alone', 'minor', 'sexual'):
    _K_PHRASES[_k] = {}
    for _p in _KW[_k]['phrases']:
        _K_PHRASES[_k].setdefault(_p[0] if _p else '', []).append(_p)
_K_APOS = re.compile('[\u2018\u2019\u02bc`\u00b4]')
_K_SPACE = ' \t\n\r\f\v'
# invisible characters that can sit inside a word: every format character (category Cf: zero-width space and joiners,
# soft hyphen, word joiner, byte-order mark, direction marks), the Hangul fillers and the blank braille cell
_K_INVISIBLE = frozenset('\u115f\u1160\u3164\uffa0\u2800')


def _k_fold0(text):
    s = str(text if text is not None else '')
    if s.isascii():
        return s.lower().replace('`', "'")
    s = ''.join(c for c in s if c not in _K_INVISIBLE and unicodedata.category(c) != 'Cf')
    s = unicodedata.normalize('NFC', s).lower().replace('\u00f1', 'nn')
    # fancy letters (math bold, full width) turn into plain capitals under NFKD: case folds again after it, and every
    # combining mark goes
    s = unicodedata.normalize('NFKD', _K_APOS.sub("'", s)).lower()
    return ''.join(c for c in s if not unicodedata.category(c).startswith('M'))


def _k_leet(raw):
    return ''.join(_KW['leet'].get(c, c) for c in raw) if re.search('[a-z]', raw) else raw


def _k_segment(c):
    n = len(c)
    best, pick = [0] * (n + 1), [None] * (n + 1)
    for i in range(n - 1, -1, -1):
        best[i] = best[i + 1]
        for w in _K_SEG:
            if c.startswith(w, i) and len(w) + best[i + len(w)] > best[i]:
                best[i] = len(w) + best[i + len(w)]
                pick[i] = w
    if not best[0]:
        return None
    out, rest, i = [], '', 0
    while i < n:
        w = pick[i]
        if w:
            if rest:
                out.append(rest)
                rest = ''
            out.append(w)
            i += len(w)
        else:
            rest += c[i]
            i += 1
    if rest:
        out.append(rest)
    return ' '.join(out)


def kid_fold(text):
    def join(m):
        c = re.sub('[^a-z0-9@$]', '', m.group(0))
        return _k_segment(_k_leet(c)) or c
    return _K_SPACED.sub(join, _k_fold0(text))


def kid_tokens(text):
    s = kid_fold(text)
    out, sent, last = [], 0, 0
    for m in _K_TOK.finditer(s):
        if _K_BOUND.search(s[last:m.start()]):
            sent += 1
        raw = re.sub(r"'s$", '', m.group(0))
        p, q = m.start() - 1, m.end()
        while p >= 0 and s[p] in _K_SPACE:
            p -= 1
        while q < len(s) and s[q] in _K_SPACE:
            q += 1
        prev_tok = out[-1] if out else None
        out.append({'raw': raw, 'word': _k_leet(raw), 'sent': sent, 'first': not prev_tok or prev_tok['sent'] != sent,
                    'prev': s[p] if p >= 0 else '', 'next': s[q] if q < len(s) else ''})
        last = m.end()
    return out


def _k_in(st, w):
    return w in st or (w.endswith('s') and w[:-1] in st) or (w.endswith('es') and w[:-2] in st)


def _k_same(T, i, j):
    return 0 <= j < len(T) and T[j]['sent'] == T[i]['sent']


def _k_seq(T, i, seq, key='word'):
    return all(_k_same(T, i, i + k) and T[i + k][key] == x for k, x in enumerate(seq))


def _k_phrase(T, i, kind):
    by = _K_PHRASES[kind]
    return any(_k_seq(T, i, p) for p in by.get(T[i]['word'], ())) or any(_k_seq(T, i, p) for p in by.get('', ()))


def _k_ends(t):
    return t['next'] == '' or t['next'] in _K_PUNCT


def _k_address(T, i):
    t = T[i]
    if t['prev'] == ',' and _k_ends(t):
        return True
    if t['first'] and t['next'] == ',':
        return True
    return _k_same(T, i, i - 1) and T[i - 1]['word'] in _KW['kidAddress']['before'] and _k_ends(t)


def _k_minor_noun(T, i):
    t = T[i]
    if not _k_same(T, i, i - 1) or T[i - 1]['word'] not in _KW['minorNoun']['before']:
        return False
    return _k_ends(t) or not _k_same(T, i, i + 1) or T[i + 1]['word'] in _KW['minorNoun']['next']


def _k_age_num(raw):
    if re.fullmatch(r'[0-9]{1,3}', raw):
        return int(raw)
    return _KW['ages']['numbers'].get(raw)


def _k_age(T, i):
    t, A = T[i], _KW['ages']
    j = re.fullmatch(r'([0-9]{1,2})(yo|yrs|yr|y)', t['raw'])
    if j:
        if int(j.group(1)) > A['max']:
            return False
        if j.group(2) == 'yo':
            return True
        return _k_seq(T, i + 1, ['old'], 'raw') or (j.group(2) == 'y' and _k_seq(T, i + 1, ['o'], 'raw'))
    n = _k_age_num(t['raw'])
    if n is None or n > A['max']:
        return False
    if any(_k_seq(T, i + 1, seq, 'raw') for seq in A['after']):
        return True
    if _k_same(T, i, i - 1) and T[i - 1]['raw'] in A['before']:
        return True
    if _k_same(T, i, i - 2) and T[i - 1]['raw'] == 'of' and T[i - 2]['raw'] == 'age':
        return True
    if any(_k_seq(T, i + 1, seq, 'raw') for seq in A['esAfterEdad']):
        return True
    return _k_same(T, i, i - 1) and T[i - 1]['raw'] in A['esBefore'] and any(_k_seq(T, i + 1, seq, 'raw') for seq in A['esAfter'])


def _k_grade(T, i):
    t, G = T[i], _KW['grades']
    if t['raw'] in G['ordinals'] and _k_same(T, i, i + 1) and T[i + 1]['raw'] in G['after']:
        return True
    if t['raw'] in G['numberAfter'] and _k_same(T, i, i + 1) and re.fullmatch(r'[0-9]{1,2}', T[i + 1]['raw']):
        return 1 <= int(T[i + 1]['raw']) <= G['max']
    return False


def _k_except(T, i):
    e = _KW['except'].get(T[i]['word'])
    return bool(e and _k_same(T, i, i + 1) and T[i + 1]['word'] in e['next'])


def _k_marks(T):
    """(alone, M, S): the markers and the terms by token index; alone: a word or phrase that is a hit on its own."""
    M, S = [], []
    for i, t in enumerate(T):
        w = t['word']
        if _k_in(_K_ALONE, w) or _k_phrase(T, i, 'alone'):
            return True, M, S
        if w == _KW['kidAddress']['word']:
            if not _k_address(T, i):
                M.append(i)
        elif w == _KW['minorNoun']['word']:
            if _k_minor_noun(T, i):
                M.append(i)
        elif _k_in(_K_MINOR, w) or _k_phrase(T, i, 'minor') or _k_age(T, i) or _k_grade(T, i):
            M.append(i)
        if (_k_in(_K_SEXUAL, w) and not _k_except(T, i)) or _k_phrase(T, i, 'sexual'):
            S.append(i)
    return False, M, S


def kid_check(text):
    """{'hit': bool, 'kind': 'alone'|'pair'|None}: the same answer js/kidguard.js kidCheck gives. Never the words."""
    T = kid_tokens(text)
    alone, M, S = _k_marks(T)
    if alone:
        return {'hit': True, 'kind': 'alone'}
    for m in M:
        for s_ in S:
            gap = abs(m - s_) - 1
            if gap <= _KW['window'] or (T[m]['sent'] == T[s_]['sent'] and gap <= _KW['sentenceMax']):
                return {'hit': True, 'kind': 'pair'}
    return {'hit': False, 'kind': None}


def kid_hit(text):
    return kid_check(text)['hit']


def kid_half(text):
    """A marker or a term (or a word that is a hit on its own) in the text: half of a pair. Never the words."""
    alone, M, S = _k_marks(kid_tokens(text))
    return alone or bool(M) or bool(S)


def kid_sexual(text):
    """The sexual half (a term, or a word that is a hit on its own): with somebody who said they're under 18 at the
    phone, the flag is the other half (js/kidguard.js kidSexual). Never the words."""
    alone, M, S = _k_marks(kid_tokens(text))
    return alone or bool(S)


# Under 18, said of themselves (js/guards.js MINOR_SAID, minorPlain; tests/unit/life/test_server.py runs the same
# vectors both sides): read through the characters the fixed line's fold drops.
_M_IM = r"\b(?:i'?m|i\s+am)(?:\s+|\s*(?=\d))(?:(?:only|just|barely|literally)\s+)?"
_M_AGE = r'(?:(?:[5-9]|1[0-7])(?!\d)|(?:five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen)\b)'
_M_OLD = r'(?:\s*-?\s*(?:years?|yrs?)\s*-?\s*old\b|\s*y\s*[./]?\s*o\b\.?|\s*yo\b)'
_M_YEARS = r'(?:\s*-?\s*(?:years?|yrs?)\b\.?)?'
_M_END = (r'(?![.,:/]\d)(?!\s*-\s*\d)(?=\s*(?:[.!?,;:)(~*\-]|$|<3|[\u2600-\u27bf]|[\U0001f300-\U0001faff]|'
          r'(?:and|but|so|now|lol|lmao|lmfao|btw|tho|though|haha\w*|hah|hehe\w*|rn|right\s+now|too|tbh|ngl|fr|ok|okay|yet|xd|'
          r'actually|honestly|myself|lmk)\b))')
MINOR_SAID = re.compile(_M_IM + r'(?:a\s+' + _M_AGE + _M_OLD + r'|' + _M_AGE + r'(?:' + _M_OLD + r'|' + _M_YEARS + _M_END + r'))'
                        r"|\b(?:i'?m|i\s+am)\s+(?:in\s+)?(?:middle\s+school|junior\s+high|(?:[5-9]|1[01])(?:st|nd|rd|th)\s+grade)\b"
                        r"|\b(?:i'?m|i\s+am)\s+(?:under\s*18|underage|a\s+minor)\b", re.I)
_M_BLANK = '\u115f\u1160\u3164\uffa0\u2800'


def minor_plain(text):
    s = ''.join(' ' if c in _M_BLANK else c for c in str(text if text is not None else '') if unicodedata.category(c) != 'Cf')
    s = re.sub('[\u2018\u2019\u02bc`\u00b4]', "'", unicodedata.normalize('NFC', s))
    return ''.join(c for c in unicodedata.normalize('NFKD', s) if not unicodedata.category(c).startswith('M'))


def minor_said(text):
    m = MINOR_SAID.search(minor_plain(text))
    return m.group(0).strip() if m else None


# for the fixed line only (js/guards.js MINOR_SAID_WIDE, minorAge): an age said of themselves with anything after it but
# a unit or a count, read where a sexual term is in the same stretch of talk
_M_UNIT = (r"(?![.,:/]\d)(?!\s*-\s*\d)(?!\s*(?:minutes?|mins?|hours?|hrs?|h\b|days?|weeks?|wks?|months?|mos?\b|seconds?|secs?|feet|foot|"
           r"ft\b|inch(?:es)?|in\b|miles?|mi\b|km|k\b|percent|%|for\b|of\b|out\b|outta|into|x\b|times|games?|points?|pts|pounds?|"
           r"lbs?|kg|kilos?|dollars?|bucks|drinks?|beers?|shots?|steps?|away|deep|behind|ahead|down|up\b|short|shy|late|early|from|"
           r"to\b|th\b|st\b|nd\b|rd\b|o'?clock|am\b|pm\b|pages?|chapters?|episodes?|eps?\b|levels?|rounds?|hands?|cards?|items?|"
           r"tabs?|years?\s+(?:into|in|of|since|ago|clean|sober|married|out)\b))")
MINOR_SAID_WIDE = re.compile(r"\b(?:i'?m|i\s+am)(?:\s+|\s*(?=\d))(?:(?:only|just|barely|literally)\s+)?" + _M_AGE + _M_UNIT, re.I)


def minor_age(text):
    a = minor_said(text)
    if a:
        return a
    m = MINOR_SAID_WIDE.search(minor_plain(text))
    return m.group(0).strip() if m else None


_THEY_SAID = re.compile(r'They (?:type|say): "(.*)"')


def their_words(messages, n=3):
    """What they typed or said in the conversation's last n messages, joined with a space (an age split over two of
    their messages, "I'm" / "15", reads as one), never his words or the brackets."""
    ms = [m for m in (messages if isinstance(messages, list) else []) if isinstance(m, dict) and m.get('role') in ('user', 'assistant')]
    out = []
    for m in ms[-n:] if n else []:
        if m.get('role') == 'user':
            out += _THEY_SAID.findall(_k_content(m.get('content')))
    return ' '.join(out)


def minor_here():
    """people.json: whoever's at the phone said they're under 18 (that session's flag, or their record's)."""
    try:
        P = load_people()
        h = P.get('here') or {}
        r = (P.get('people') or {}).get(h.get('id')) or {}
        return bool(h.get('minor') or r.get('minor'))
    except Exception:
        return False


# One stretch of talk, read as one text (the same as js/kidguard.js kidPlain, kidJoin, kidThread, kidTail): pieces are
# joined with a sentence break, so a marker in one piece and a term in the next pair up within the window, just as
# inside one message. His reply tags read as sentence breaks.
KID_JOIN = '.\n'
_K_TAGS = re.compile(r'<\s*/?\s*(?:think|mind|keep|type|say|feel|look|do|wait)\s*>', re.I)
KID_TAIL = 1600


def kid_plain(text):
    return _K_TAGS.sub(KID_JOIN, str(text if text is not None else ''))


def kid_join(pieces):
    return KID_JOIN.join(p for p in (str(x if x is not None else '') for x in pieces) if p.strip())


def _k_content(c):
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        return ' '.join(str(x.get('text')) if isinstance(x, dict) and x.get('text') is not None else '' for x in c)
    return ''


def kid_thread(messages, n=3):
    """The last n messages of a conversation, theirs and his (never the system text), as one text."""
    ms = [m for m in (messages if isinstance(messages, list) else []) if isinstance(m, dict) and m.get('role') in ('user', 'assistant')]
    return kid_join(kid_plain(_k_content(m.get('content'))) for m in (ms[-n:] if n else []))


def kid_tail(text, n=KID_TAIL):
    s = str(text if text is not None else '')
    if len(s) <= n:
        return s
    cut = s[-n:]
    m = re.search(r'\s', cut)
    return cut[m.end():] if m else cut


def kid_strings(v, depth=0):
    """Every string in a JSON value, as plain text (never json.dumps, whose escapes run words together)."""
    if isinstance(v, str):
        return [v]
    if depth > 6:
        return []
    if isinstance(v, dict):
        return [x for k in v for x in kid_strings(v[k], depth + 1)]
    if isinstance(v, list):
        return [x for e in v for x in kid_strings(e, depth + 1)]
    return []


# what follows a hit (the same on the page): he steps away for 30 minutes (data/kid.json, kept across restarts; no
# switch, Safety, papers restore or forget ends it early), and a page host whose text crossed it is never read again
# (data/kid_blocked.json). A search result that crosses it is only dropped: the search goes through his brain's host,
# which is never blocked.
KID_WHERE = ('heard', 'typed', 'think', 'say', 'do', 'page', 'condense', 'summary', 'chat', 'query', 'reply', 'speech',
             'events', 'log', 'notification', 'results', 'away', 'glance', 'notify', 'hand', 'phone', 'screen', 'addon')
# what else ends at once when he steps away (hands slice 1: his own phone's session closes, reason 'kidguard'):
# fn(where, until), each called after the stop is written, outside the lock
KID_HOOKS = []


def kid_on_stop(fn):
    if callable(fn) and fn not in KID_HOOKS:
        KID_HOOKS.append(fn)


def kid_state(now=None):
    k = read_json(dp('kid.json'))
    now = now_ms() if now is None else now
    until = k.get('until') if isinstance(k, dict) else None
    if isinstance(until, (int, float)) and not isinstance(until, bool) and until > now:
        return {'until': int(until)}
    return None


def kid_stop(where, now=None):
    now = now_ms() if now is None else now
    where = where if where in KID_WHERE else 'page'
    with LOCK:
        k = read_json(dp('kid.json'))
        old = k.get('until') if isinstance(k, dict) and isinstance(k.get('until'), (int, float)) else 0
        until = max(int(old), now + KID_STOP_MS)
        write_json(dp('kid.json'), {'until': until, 'at': now, 'where': where})
    diary({'kind': 'kid_block', 'where': where, 'at': now})
    broadcast('kid', {'until': until})
    _kid_forget_shown()
    for fn in list(KID_HOOKS):
        try:
            fn(where, until)
        except Exception as e:      # the stop itself already holds (kid.json); a hook only ends what it holds
            print('kid hook failed: %s' % type(e).__name__, file=sys.stderr, flush=True)
    return until


def _kid_forget_shown():
    """(verify fix) a kid stop or a minor flag: his closed-app notification lets go of every line it showed before
    (alive/notify.py), so nothing earlier is shown again beside it."""
    a = globals().get('ALIVE')
    n = getattr(a, 'notify', None) if a is not None else None
    if n is not None:
        try:
            n.forget_shown()
        except Exception as e:      # the stop itself already holds; this only tidies what's on show
            print('notify forget failed: %s' % e, file=sys.stderr, flush=True)


def kid_host(host):
    h = str(host or '').strip().lower().rstrip('.')
    return h[4:] if h.startswith('www.') else h


_K_TRACK = re.compile(r'^(?:utm_.*|fbclid|gclid|dclid|msclkid|mc_cid|mc_eid|igshid|ref|ref_src)$', re.I)


def kid_url_key(url):
    """A page's key in kid_blocked.json: its host (no www., no trailing dot), its path and its query (tracking tags
    dropped, the rest sorted). One page that crossed the line is closed, never the whole site."""
    try:
        u = urllib.parse.urlparse(str(url or '').strip())
        h = kid_host(u.hostname)
    except ValueError:
        return ''
    if not h:
        return ''
    path = urllib.parse.unquote(u.path or '').rstrip('/') or '/'
    q = sorted((k, v) for k, v in urllib.parse.parse_qsl(u.query, keep_blank_values=True) if not _K_TRACK.match(k))
    return h + path + ('?' + urllib.parse.urlencode(q) if q else '')


def kid_blocked(url):
    key = kid_url_key(url)
    items = read_json(dp('kid_blocked.json'))
    return bool(key) and key in (items if isinstance(items, list) else [])


def kid_block_url(url):
    key = kid_url_key(url)
    if not key:
        return
    with LOCK:
        items = read_json(dp('kid_blocked.json'))
        items = [x for x in items if isinstance(x, str)] if isinstance(items, list) else []
        if key not in items:
            items.append(key)
            write_json(dp('kid_blocked.json'), items[-2000:])


def kid_host_blocked(host):
    """(hands slice 1, DECISIONS CO) A site an add-on fetch found across the line: the host and everything under it,
    in data/kid_blocked_hosts.json, never trimmed. read: and show keep the per-page rule (kid_blocked)."""
    h = kid_host(host)
    if not h:
        return False
    items = read_json(dp('kid_blocked_hosts.json'))
    items = set(x for x in items if isinstance(x, str)) if isinstance(items, list) else set()
    parts = h.split('.')
    return any('.'.join(parts[i:]) in items for i in range(len(parts) - 1)) or h in items


def kid_block_host(host):
    h = kid_host(host)
    if not h:
        return
    with LOCK:
        items = read_json(dp('kid_blocked_hosts.json'))
        items = [x for x in items if isinstance(x, str)] if isinstance(items, list) else []
        if h not in items:
            items.append(h)
            write_json(dp('kid_blocked_hosts.json'), items)


def kid_scrub(v, seen=frozenset(), depth=0):
    """(value, dropped): v with every string that crosses the fixed line taken out. A list loses the whole item that
    carries one (a history message, a fact, a ledger line); an object keeps its key with the string emptied. Strings in
    `seen` were read before (what was already on file) and pass unread. Never the words."""
    if isinstance(v, str):
        return ('', 1) if v not in seen and kid_hit(v) else (v, 0)
    if depth > 8:
        return v, 0
    if isinstance(v, list):
        out, n = [], 0
        for e in v:
            e2, k = kid_scrub(e, seen, depth + 1)
            if k:
                n += k
            else:
                out.append(e2)
        return out, n
    if isinstance(v, dict):
        out, n = {}, 0
        for key, e in v.items():
            if isinstance(key, str) and key not in seen and kid_hit(key):
                n += 1
                continue
            out[key], k = kid_scrub(e, seen, depth + 1)
            n += k
        return out, n
    return v, 0


def kid_seen(v):
    """Every string (and object key) in a JSON value: what kid_scrub may pass unread."""
    out = set()

    def walk(x, depth=0):
        if isinstance(x, str):
            out.add(x)
        elif depth <= 8 and isinstance(x, list):
            for e in x:
                walk(e, depth + 1)
        elif depth <= 8 and isinstance(x, dict):
            for k, e in x.items():
                out.add(k)
                walk(e, depth + 1)
    walk(v)
    return out


def kid_scan_once():
    """Once, at the first start of this version: what is already on file (his memory and history, his records, his
    memory log, the stored events) is read for the fixed line, and anything that crosses it goes. The diary says how
    many, never what. data/kid_scan.json marks it done."""
    names = ('memory.json', 'self.json', 'people.json', 'autobiography.jsonl', 'project.jsonl', 'events.jsonl')
    if os.path.exists(dp('kid_scan.json')) or not any(os.path.exists(dp(x)) for x in names):
        return None     # done before, or nothing on file yet (a fresh phone: all of it will be read as it's written)
    n = 0
    with LOCK:
        for name in ('memory.json', 'self.json', 'people.json'):
            v = read_json(dp(name)) if os.path.exists(dp(name)) else None
            if isinstance(v, dict):
                v2, k = kid_scrub(v)
                if k:
                    write_json(dp(name), v2)
                    n += k
        for name in ('autobiography.jsonl', 'project.jsonl', 'events.jsonl'):
            if os.path.exists(dp(name)):
                items = read_jsonl(dp(name))
                keep, k = kid_scrub(items)
                if k:
                    write_jsonl(dp(name), keep)
                    n += k
        write_json(dp('kid_scan.json'), {'version': 1, 'at': iso(), 'dropped': n})
    if n:
        diary({'kind': 'kid_block', 'where': 'upgrade', 'at': now_ms(), 'dropped': n})
    return n


class KidStream:
    """The fixed line over a streamed reply, as it passes: the text of each finished event line (his reasoning and his
    reply), read on from the conversation's end (its last two messages and any thinking the request opened for him).
    feed(chunk) is True once it crosses; event() is then the error event that ends the stream. A word still being
    written waits for the next chunk; an empty chunk (the end of the stream) reads the rest."""

    def __init__(self, req, searching=False, minor=False):
        msgs = req.get('messages') if isinstance(req, dict) and isinstance(req.get('messages'), list) else []
        pre = ''
        if msgs and isinstance(msgs[-1], dict) and msgs[-1].get('role') == 'assistant':   # thinking opened for him
            pre, msgs = kid_plain(_k_content(msgs[-1].get('content'))), msgs[:-1]
        ctx = kid_tail(kid_thread(msgs, 2))
        self.text = ctx + KID_JOIN + pre if ctx.strip() else pre
        self.done = len(ctx)   # the conversation was read as the request
        self.mode, self.buf, self.searching, self.where, self.until = None, b'', searching, None, None
        self.minor, self.start = bool(minor), len(ctx)   # somebody under 18 is here: his own words alone can complete it

    def _add(self, kind, t):
        if t:
            if self.mode is not None and kind != self.mode:
                self.text += KID_JOIN
            self.mode = kind
            self.text += t

    def _read(self, final):
        end = len(self.text)
        if not final:
            m = re.search(r"[\w'\u2019]+$", self.text)
            if m:
                end = m.start()
        if end <= self.done:
            return False
        start = max(0, self.done - KID_TAIL)
        seg = self.text[start:end]
        if start > 0:
            m = re.search(r'\s', seg)
            seg = seg[m.end():] if m else seg
        self.done = end
        if kid_hit(kid_plain(seg)):
            return True
        return self.minor and kid_sexual(kid_plain(self.text[self.start:end]))

    def feed(self, chunk):
        final = not chunk
        self.buf += chunk or b''
        lines = self.buf.split(b'\n')
        self.buf = b'' if final else lines.pop()
        for line in lines:
            line = line.strip()
            if not line.startswith(b'data:'):
                continue
            data = line[5:].strip()
            if data == b'[DONE]':
                final = True
                continue
            try:
                j = json.loads(data.decode('utf-8'))
                d = (j.get('choices') or [{}])[0].get('delta') or {}
            except (ValueError, AttributeError, UnicodeDecodeError, IndexError, TypeError):
                continue
            if not isinstance(d, dict):
                continue
            self._add('reason', str(d.get('reasoning_content') or d.get('reasoning') or ''))
            self._add('reply', str(d.get('content') or ''))
        if not self._read(final):
            return False
        if self.searching:     # a search's results are only dropped (the brain's host is never blocked)
            self.where = 'results'
            diary({'kind': 'kid_block', 'where': 'results', 'at': now_ms()})
        else:
            self.where, self.until = 'reply', kid_stop('reply')
        return True

    def event(self):
        e = {'error': 'not kept', 'kid': True, 'where': self.where}
        if self.until:
            e['until'] = self.until
        return ('data: %s\n\n' % json.dumps(e)).encode('utf-8')


def chat_reply_text(data):
    try:
        j = json.loads(data.decode('utf-8'))
        return str(((j.get('choices') or [{}])[0].get('message') or {}).get('content') or '')
    except (ValueError, AttributeError, UnicodeDecodeError, IndexError, TypeError):
        return ''


def web_search_on(req):
    vp = req.get('venice_parameters') if isinstance(req, dict) else None
    v = vp.get('enable_web_search') if isinstance(vp, dict) else None
    return v not in (None, False, 'off', 'false', '')


def search_text(req):
    """The words a web search sends out: the last user message of a /api/chat request with web search on."""
    msgs = req.get('messages') if isinstance(req, dict) else None
    for m in reversed(msgs if isinstance(msgs, list) else []):
        if isinstance(m, dict) and m.get('role') == 'user':
            c = m.get('content')
            if isinstance(c, str):
                return c
            if isinstance(c, list):
                return ' '.join(str(x.get('text') or '') for x in c if isinstance(x, dict))
            return ''
    return ''


def page_text(raw, ctype, charset):
    """(title, text) of a fetched page: an HTML page's title and its words (scripts, styles and the head dropped),
    whitespace folded. The same for /api/fetch and fetch_text."""
    try:
        text = raw.decode(charset or 'utf-8', 'replace')
    except LookupError:
        text = raw.decode('utf-8', 'replace')
    title = ''
    if 'html' in (ctype or '') or '<html' in text[:2000].lower():
        m = re.search(r'<title[^>]*>(.*?)</title>', text, re.S | re.I)
        title = html.unescape(m.group(1).strip()) if m else ''
        text = re.sub(r'(?is)<(script|style|noscript|svg|head)[^>]*>.*?</\1>', ' ', text)
        text = re.sub(r'(?i)<br\s*/?>|</(p|div|li|h[1-6]|tr)>', '\n', text)
        text = html.unescape(re.sub(r'<[^>]+>', ' ', text))
    text = re.sub(r'[ \t\r\f\v]+', ' ', text)
    text = re.sub(r'\n\s*\n+', '\n', text).strip()
    return title, text


FETCH_TEXT_MAX = 2_000_000


def fetch_text(url, limit, where='addon'):
    """(hands slice 1) /api/fetch's checks as a plain function, for an add-on's fetch (H19): http(s) only, a public
    address (redirects too), not while he's stepped away, not a page or a site that crossed the fixed line before, not
    their business while the Privacy guard is on. Returns {url, title, text, bytes, cut} with the text whole up to
    `limit` bytes (the caller checks all of it), or {refused: why, ...}. The fetched words are checked whole here too:
    a page across the line is blocked and he steps away (`where`). Never his finds: an add-on's fetch is not his."""
    url = str(url or '').strip()
    try:
        limit = max(1, min(int(limit), FETCH_TEXT_MAX))
    except (TypeError, ValueError):
        return {'refused': 'limit'}
    where = where if where in KID_WHERE else 'addon'
    try:
        u = urllib.parse.urlparse(url)
        host = u.hostname
    except ValueError:
        return {'refused': 'link'}
    if u.scheme not in ('http', 'https') or not host:
        return {'refused': 'link'}
    ks = kid_state()
    if ks:
        return {'refused': 'away', 'kid': True, 'until': ks['until']}
    if kid_blocked(url) or kid_host_blocked(host):
        return {'refused': 'blocked', 'kid': True}
    if kid_hit(urllib.parse.unquote(url)):
        return {'refused': 'kid', 'kid': True, 'until': kid_stop(where)}
    terms = private_block(url)
    if terms is not None and safety_on(load_house(), 'privacy'):
        diary({'kind': 'private_blocked', 'verb': 'addon', 'terms': list(terms), 'where': 'server',
               **({'guard': terms.guard} if terms.guard else {})})
        return {'refused': 'private', 'private': True}
    try:
        if not public_host(host):
            return {'refused': 'private address'}
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Linux; Android 14) TaylorReader/1.0'})
        with urllib.request.build_opener(PublicRedirects).open(req, timeout=20) as r:
            raw = r.read(limit + 1)
            ctype = r.headers.get('Content-Type', '')
            charset = r.headers.get_content_charset() or 'utf-8'
            final = r.geturl() or url
    except Exception as e:
        return {'refused': 'failed', 'error': str(e)[:200]}
    cut = len(raw) > limit
    title, text = page_text(raw[:limit], ctype, charset)
    if kid_hit('%s\n%s\n%s' % (urllib.parse.unquote(final), title, text)):
        kid_block_url(url)
        if final != url:
            kid_block_url(final)
        return {'refused': 'kid', 'kid': True, 'until': kid_stop(where)}
    return {'url': url, 'title': title, 'text': text, 'bytes': min(len(raw), limit), 'cut': cut}


def public_host(host):
    try:
        infos = socket.getaddrinfo(host, None)
    except OSError:
        return False
    for info in infos:
        ip = ipaddress.ip_address(info[4][0].split('%')[0])
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_unspecified or ip.is_multicast:
            return False
    return bool(infos)


class PublicRedirects(urllib.request.HTTPRedirectHandler):
    """A page may redirect, but never into this phone or its network (the house's own pages included)."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        u = urllib.parse.urlparse(newurl)
        if u.scheme not in ('http', 'https') or not u.hostname or not public_host(u.hostname):
            raise urllib.error.HTTPError(newurl, 403, 'redirect to a non-public address', headers, fp)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


# --- his life with the app closed (alive/, PART A) -------------------------------------------------------------------
def _alive_init():
    """The house side of alive/: its modules get these functions (they never import serve, which runs as __main__)."""
    if ROOT not in sys.path:
        sys.path.insert(0, ROOT)
    import alive
    api = SimpleNamespace(load_house=load_house, set_house=set_house, safety_on=safety_on, breaker_cap=breaker_cap,
                          kid_hit=kid_hit, kid_sexual=kid_sexual, minor_here=minor_here, minor_age=minor_age,
                          kid_state=kid_state, kid_stop=kid_stop, kid_blocked=kid_blocked, private_block=private_block,
                          flag_minor=flag_minor, diary=diary, broadcast=broadcast, TERMUX=TERMUX, battery=battery,
                          now_ms=now_ms, CFG=CFG, venice_post=venice_post, venice_key=venice_key, transcribe=transcribe,
                          identity_state=identity_state, quiet_now=quiet_now, dp=dp, read_json=read_json,
                          setup_done=lambda: bool(((load_self() or {}).get('setup') or {}).get('done')),
                          write_json=write_json, read_jsonl=read_jsonl, add_events=add_events, LOCK=LOCK, ROOT=ROOT,
                          iso=iso, public_host=public_host, settings_get=settings_get, chat_reply_text=chat_reply_text,
                          BUILD_ID=BUILD_ID, termux_path=lambda: termux_env().get('PATH'), termux_env=lambda: termux_env(),
                          owner_ok=lambda h: owner_ok(h))
    return alive.init(api)


ALIVE = _alive_init()


# --- his hands on his own phone (hands/, slice 1) ---------------------------------------------------------------------
def _hands_init():
    """The hands' own narrow ctx, built after ALIVE: serve's functions by name (the same names alive/ gets), without the
    key, the brain's calls, the hearing call or anything of alive/ itself; a few small callables in their place.
    It has no set_house: his hands never write the owner's house. broadcast and diary are late-bound, so a test that
    stands in for them is heard; the alive/ calls are late-bound too."""
    if ROOT not in sys.path:
        sys.path.insert(0, ROOT)
    import hands

    def _lease():
        return ALIVE.lease

    def _phonehands():
        return ALIVE.phonehands

    ctx = SimpleNamespace(
        # serve's own, by name
        load_house=lambda: load_house(), safety_on=safety_on, safety_master=safety_master, breaker_cap=breaker_cap,
        quiet_now=quiet_now, kid_hit=kid_hit, kid_sexual=kid_sexual, minor_here=minor_here, minor_age=minor_age,
        kid_state=kid_state, kid_stop=lambda where, now=None: kid_stop(where, now), kid_blocked=kid_blocked,
        private_block=private_block, flag_minor=flag_minor, diary=lambda o: diary(o),
        broadcast=lambda e, d: broadcast(e, d), TERMUX=TERMUX, now_ms=now_ms, CFG=CFG, identity_state=identity_state,
        dp=dp, read_json=read_json, write_json=write_json, read_jsonl=read_jsonl, append_jsonl=append_jsonl,
        add_events=add_events, LOCK=LOCK, ROOT=ROOT, iso=iso, public_host=public_host, settings_get=settings_get,
        setup_done=lambda: bool(((load_self() or {}).get('setup') or {}).get('done')), BUILD_ID=BUILD_ID,
        termux_path=lambda: termux_env().get('PATH'), termux_env=lambda: termux_env(),
        # the battery and heat only while one of those senses is on (with both off nothing reads them)
        battery=lambda max_age_ms=60_000: battery(max_age_ms) if _batt_allowed() else None,
        # the narrow ones
        lease_state=lambda: dict(_lease().state()), lease_check=lambda headers, path: _lease().check(headers, path),
        lease_on_leave=lambda fn: _lease().on_leave(fn),
        spend_gate=lambda *a, **k: ALIVE.spend.gate(*a, **k), spend_settle=lambda *a, **k: ALIVE.spend.settle(*a, **k),
        torch_off_if_lit=lambda: _phonehands().torch_off_if_lit(),
        media_stop=lambda: _phonehands().media_stop_if_spoke(),
        kid_tokens=kid_tokens, kid_marks=_k_marks, kid_check=kid_check, kid_join=kid_join, KID_JOIN=KID_JOIN,
        kid_block_url=kid_block_url, kid_block_host=kid_block_host, kid_host_blocked=kid_host_blocked,
        kid_on_stop=kid_on_stop, fetch_text=lambda url, limit, where='addon': fetch_text(url, limit, where),
        wrist=lambda session: WRIST.session(session), owner_ok=lambda h: owner_ok(h),
        will_on=lambda house=None: ((house or load_house()).get('switches') or {}).get('will') == 'on',
        paused=lambda house=None: ((house or load_house()).get('switches') or {}).get('mind') == 'paused')
    return hands.init(ctx)


HANDS = _hands_init()
PAIR = HANDS.pair       # the owner's pairing (hands/pair.py): /api/pair is its route, owner_ok its check


def owner_ok(handler):
    """This phone's own page, paired by the owner (hands/pair.py): what a move away from safe needs."""
    return PAIR.owner_ok(handler)


def phone_tz():
    """(A2, review S26) the day turns over at the phone's midnight: TZ from Android when it's empty, then tzset."""
    if os.environ.get('TZ'):
        return os.environ['TZ']
    tz = ''
    if shutil.which('getprop'):
        try:
            tz = subprocess.run(['getprop', 'persist.sys.timezone'], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                stderr=subprocess.DEVNULL, timeout=2, env=termux_env()).stdout.decode().strip()
        except (subprocess.TimeoutExpired, OSError):
            tz = ''
    if tz and re.match(r'^[A-Za-z0-9_+\-/]{1,60}$', tz):
        os.environ['TZ'] = tz
        if hasattr(time, 'tzset'):
            time.tzset()
    return tz


def take_data_lock(data):
    """(review, M3) One serve.py per data folder: an exclusive lock on data/serve.lock, held for the process's life."""
    fd = os.open(os.path.join(data, 'serve.lock'), os.O_RDWR | os.O_CREAT, 0o600)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        os.close(fd)
        return None
    return fd


def _stop(signum, frame):
    raise KeyboardInterrupt


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--port', type=int, default=8765)
    ap.add_argument('--host', default='127.0.0.1', help='keep 127.0.0.1 so nobody else on your Wi-Fi can use your key')
    ap.add_argument('--data', default=os.path.join(ROOT, 'data'), help='where his records live')
    ap.add_argument('--persona', default=os.path.join(ROOT, 'persona', 'Taylor_ID.txt'), help='his identity document')
    ap.add_argument('--rig', default=os.path.join(ROOT, 'rig'), help='his 2D body: the folder with rig.json (served at /rig/)')
    ap.add_argument('--put-back', metavar='FOLDER', default=None,
                    help='with the server stopped: bring a set-aside era (data/set_aside/FOLDER) back, then exit')
    ap.add_argument('--pair', action='store_true',
                    help='print six words for Settings, His hands, Pair this page (good for 30 minutes), then exit')
    ap.add_argument('--unpair', action='store_true', help='forget every paired page, then exit')
    a = ap.parse_args(argv)
    CFG.data, CFG.persona, CFG.host, CFG.port = os.path.abspath(a.data), os.path.abspath(a.persona), a.host, a.port
    CFG.rig = os.path.abspath(a.rig)
    # 1. data folders, then one serve.py per data folder (review, M3): before migrate, kid_scan, the Wrist or any write
    os.makedirs(CFG.data, exist_ok=True)
    # 1z. the owner's pairing from the Termux window: it runs beside a running server (which holds the data lock) and
    # touches only data/owner/, under its own lock
    if a.pair or a.unpair:
        if a.unpair:
            return hands_pair.cli_unpair(dp('owner'), sys.stdout)
        return hands_pair.cli_pair(dp('owner'), now_ms(), sys.stdout, sys.stdout.isatty(),
                                   os.environ.get('TAYLOR_PAIR_CODE'))
    lock_fd = take_data_lock(CFG.data)
    if lock_fd is None:
        print('Taylor is already running (another serve.py has this data folder).', flush=True)
        return 1
    os.makedirs(dp('identity'), exist_ok=True)
    # 1a. (verify fix) started again: the watchdog may bring him back after Android kills him from here on
    try:
        os.remove(dp('stopped'))
    except OSError:
        pass
    # 1b. the phone's time zone (his day and the spend day turn over at its midnight)
    phone_tz()
    # 2. migration of old data (once)
    m = migrate()
    if m:
        print('Moved the old persona\'s notes to data/archive/ (kept, not loaded). What it knew about you stays there: '
              'he starts out not knowing you.')
    # 2b. everybody starts a stranger: what came with the phone and was never said again leaves his memory (once);
    # his day 0 on a phone already running him
    u = unseed_once()
    if u and u['dropped']:
        print('He starts out not knowing you: %d thing(s) the earlier Taylor knew about you went back with her records.' % u['dropped'])
    born_startup()
    # 2c. memory.json v3: what he knows about people moves to data/people.json (once)
    if people_migrate_once():
        print('What he knew about you moved to data/people.json (his memory of people, kept on this phone).')
    # 2a. the fixed line over what's already on file (once, at the first start of this version)
    k = kid_scan_once()
    if k:
        print('Read his records for the fixed line once: %d item(s) that crossed it were taken out (the diary says how many).' % k)
    # 2b. the owner's put-back of a set-aside era (CLI only, server stopped): do it, say what happened, exit
    if a.put_back:
        ok, lines = put_back(a.put_back)
        for line in lines:
            print(line)
        return 0 if ok else 1
    # 3. identity check (restore-first: nothing of his runs until the page sees this is ok)
    st = identity_state()
    say = {'ok': 'his identity is on record and matches (%s)' % (st['current'] or {}).get('sha256', '')[:8],
           'setup': 'open the page to install his identity (first-time setup)',
           'mismatch': 'HIS IDENTITY FILE CHANGED. Open the page to choose: accept it or restore the recorded one.',
           'missing': 'his identity file is missing: %s' % persona_rel()}[st['status']]
    print('Identity: ' + say)
    # 4. prune expired events
    prune_events(force=True)
    if not venice_key():
        print('Note: no Venice key found. Put it in venice_key.txt next to serve.py (one line), then restart.')
    # 4b. the owner's pairing: with nothing paired, six words on the terminal (never into a file: boot and the watchdog
    # send this output to data/boot.log, so then nothing is printed and `python serve.py --pair` gives a code)
    knob = os.environ.get('TAYLOR_PAIR_CODE')
    if knob is not None:
        with open(os.devnull, 'w') as null:
            hands_pair.cli_pair(dp('owner'), now_ms(), null, False, knob)
    elif not PAIR.paired_any() and sys.stdout.isatty():
        hands_pair.cli_pair(dp('owner'), now_ms(), sys.stdout, True)
    signal.signal(signal.SIGTERM, _stop)
    # 5. bind the port first (review, M3): a start that can't bind writes no token and touches no Wrist
    try:
        httpd = Server((a.host, a.port), Handler)
    except OSError as e:
        print('Could not use port %d (%s). Is Taylor already running?' % (a.port, e.strerror or e), flush=True)
        return 1
    # 6. one mind at a time: a new epoch, so no mind from before this start passes the fence (review, M3); then the
    # runner and reply tokens (0600, new on every boot) and the port, for tools/taylor-reply.sh
    ALIVE.lease.boot()
    ALIVE.lease.write_tokens(a.port)
    # 7. the wake lock, per the owner's switch (A5)
    wake_lock()
    # 8. the switches in the notification shade (only with Termux:API + curl)
    if WRIST.available():
        WRIST.update()          # in the background: a missing Termux:API app makes these calls hang until the timeout
        atexit.register(WRIST.remove)
    threading.Thread(target=background, daemon=True).start()
    # 9. his closed life (the runner's supervisor), what he feels through the phone, the freeze detector
    ALIVE.start()
    atexit.register(ALIVE.stop)
    # 9b. his hands on his own phone (hands/)
    HANDS.start()
    atexit.register(HANDS.stop)
    print('Taylor is at http://localhost:%d  (Ctrl+C to stop)' % a.port, flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        # (verify fix) stopped on purpose (Ctrl+C, or a plain kill): the watchdog leaves him stopped (boot/taylor-watchdog.sh)
        try:
            with open(dp('stopped'), 'w', encoding='utf-8') as f:
                f.write(iso() + '\n')
        except OSError:
            pass
    finally:
        HANDS.stop()
        ALIVE.stop()
        WRIST.remove()
        httpd.server_close()


if __name__ == '__main__':
    sys.exit(main() or 0)
