"""His secrets: memories only he holds (SECRET_SPEC.md). The owner gives one (a whisper on the chat bar, Settings > His
secrets, or `python tools/secret.py give` in Termux); it becomes his own memory of being told. Nothing in the app shows
its words: they sit in data/secret/secrets.json (0600, folder 0700) and go to his brain only in the YOUR SECRETS block
added to his own mind's streamed turns (inject), and every streamed answer passes SecretStream while one is on file.

This module never logs, broadcasts, returns or raises with a secret's words: every error path writes
`secret: <TypeName>` to stderr and nothing else. serve.py reaches it as ALIVE.secret (alive/__init__.py MODULES) and
gives it serve's functions through `api` only.

Parts, in order: words (folding, classes), the matcher, the hush step, the grammar (a port of the page's TagParser),
the unit scrubbers, SecretStream, the non-streamed rebuild, the store (give, replace, take, drops), the block, inject,
the belts, the kid joins.
"""
import json
import math
import os
import re
import secrets as _rand
import sys
import threading
import time
import unicodedata
from datetime import datetime, timedelta, timezone

MARK = '⟦secret⟧'          # ⟦secret⟧
MAX_CHARS = 16000                    # per secret (code points, as given)
ROUTE_MAX = 196608                   # 16,000 chars at 12 bytes each, plus the JSON around them
BUDGET = 8000                        # tokens per turn (E), estimated as ceil(chars / 4)
TOUCH_MSGS = 3                       # his last assistant messages read for touched items (E)
TOUCH_REPLIES = 3                    # his last keyed streamed replies kept in memory for touched items (E)
FIRST_MAX = 300                      # a first sentence's most chars (E)
TOLD_KEEP = 5
DROP_POLL_S = 2.0
DROP_WAIT_S = 5.0
LOG_KEEP = 200

ROUTES = (
    ('GET', '/api/secret', 'route_get', {'pair': True}),
    ('POST', '/api/secret', 'route_post', {'pair': True, 'max': ROUTE_MAX}),
)


def _err(e):
    """The one way any secret path reports a failure: the exception's type name, never its message."""
    try:
        sys.stderr.write('secret: %s\n' % type(e).__name__)
        sys.stderr.flush()
    except Exception:
        pass


# ======================================================================================================================
# 1. Words: normalising, folding, tokens and classes (spec §5.3)
# ======================================================================================================================

APOS_LIKE = '’‘ʼ´`′'

# function words (stop): never make a run or a pair, never rare, never stemmed
STOP_BASE = frozenset('''
a an the and or but nor so yet if then than as at by for from in into of off on onto out over under up down to with
without about above after again against before behind below beneath beside between beyond during through throughout
toward towards upon within across along around among near past since until till via per
i me my mine myself you your yours yourself yourselves he him his himself she her hers herself it its itself we us our
ours ourselves they them their theirs themselves yall
this that these those there here who whom whose which what when where why how whoever whatever
am is are was were be been being have has had having do does did doing done
will would shall should can could may might must ought
not no never none nothing neither either both each every all any some few more most much many such
just only also too very quite rather really even still already ever again once now
oh ah um uh hm hmm ok okay yeah yes yep nah
one another other others own same else
lets let its
'''.split())
# the forms that never get generated (spec §5.3 (a)): `is`, `ire`, `here` are real words, and the rule never makes them

CLITIC_BASES = ('i', 'you', 'he', 'she', 'it', 'we', 'they', 'yall', 'who', 'what', 'where', 'when', 'why', 'how', 'that',
                'this', 'there', 'here', 'everyone', 'everybody', 'someone', 'somebody', 'nobody', 'one', 'let')
_RE_VE_BASES = ('you', 'we', 'they', 'yall', 'who', 'what', 'where', 'when', 'why', 'how', 'there', 'here')
_S_NOT = ('i', 'you', 'we', 'they', 'yall')
NT_FORMS = ('isnt', 'arent', 'wasnt', 'werent', 'dont', 'doesnt', 'didnt', 'havent', 'hasnt', 'hadnt', 'cant', 'couldnt',
            'wouldnt', 'shant', 'shouldnt', 'mightnt', 'mustnt', 'neednt', 'oughtnt', 'darent', 'aint')
MODALS = ('could', 'should', 'would', 'might', 'must')
D_FORMS = ('gonna', 'wanna', 'gotta', 'em')
# folded forms that spell a word of their own: classed as that word (stop when it is in STOP_BASE), never rare
FOLD_WORDS = frozenset(('ill', 'id', 'hell', 'shell', 'shed', 'well', 'were', 'wed', 'wont', 'whore', 'ones'))
# pieces of a split contraction that are words of their own keep that word's class
WORD_PIECES = frozenset(('can', 'won'))


def contracted_forms():
    """Every folded contracted form the rule makes (spec §5.3 (a)-(d)), FOLD_WORDS included; and the belt pieces."""
    forms, pieces = set(), set()
    for b in CLITIC_BASES:
        if b == 'let':
            sufs = ['s']
        else:
            sufs = ['d', 'll']
            if b == 'i':
                sufs += ['m', 've']
            if b in _RE_VE_BASES:
                sufs += ['re', 've']
            if b not in _S_NOT:
                sufs.append('s')
        for s in sufs:
            forms.add(b + s)
            pieces.add(s)
            if s == 'd':
                forms.add(b + 'dve')            # (c) 've after an (a) form ending in d
                pieces.add('ve')
    for f in NT_FORMS:
        forms.add(f)
        forms.add(f + 've')                     # (c) 've after an n't form
        pieces.add('t')
        pieces.add('ve')
        stem = f[:-1]                           # "don't" split at its apostrophe: "don" + "t"
        if stem not in WORD_PIECES:
            pieces.add(stem)
    for m in MODALS:
        forms.add(m + 've')
        pieces.add('ve')
    forms.update(D_FORMS)
    forms.add('wont')
    return frozenset(forms), frozenset(pieces)


GEN_FORMS, BELT_PIECES = contracted_forms()
SINGLE_LETTERS = frozenset('abcdefghijklmnopqrstuvwxyz')
STOP_ALL = frozenset(STOP_BASE | (GEN_FORMS - FOLD_WORDS) | BELT_PIECES | SINGLE_LETTERS | {'em'})
GEN_ANY = GEN_FORMS | BELT_PIECES            # never rare, never paired with a rare token by edit distance
CODE_WORDS = frozenset(('code', 'pin', 'password', 'passcode', 'combo', 'combination', 'lock', 'safe', 'number'))
TIME_WORDS = frozenset(('am', 'pm', 'h', 'oclock'))
YEAR_PREPS = frozenset(('in', 'since', 'from', 'of'))
HIS_NAMES = ('taylor', 'rae', 'boyd')


def _norm(text):
    """NFKD, combining marks dropped, casefold, apostrophe look-alikes straightened. (s, idx): idx[i] is the index in
    the original text of s[i]."""
    out, idx = [], []
    for i, ch in enumerate(text):
        for d in unicodedata.normalize('NFKD', ch):
            if unicodedata.combining(d):
                continue
            for c in d.casefold():
                out.append("'" if c in APOS_LIKE else c)
                idx.append(i)
    return ''.join(out), idx


def _fold(s, idx):
    """An apostrophe between two letters is dropped (`'em` written onto a word is split instead); every other apostrophe
    becomes a space."""
    out, fi, n = [], [], len(s)
    for k, c in enumerate(s):
        if c == "'":
            prev = s[k - 1] if k else ''
            nxt = s[k + 1] if k + 1 < n else ''
            if prev.isalpha() and nxt.isalpha():
                if s[k + 1:k + 3] == 'em' and not (k + 3 < n and s[k + 3].isalpha()):
                    out.append(' ')
                    fi.append(idx[k])
                continue
            out.append(' ')
            fi.append(idx[k])
            continue
        out.append(c)
        fi.append(idx[k])
    return ''.join(out), fi


def fold_word(w):
    s, idx = _norm(str(w))
    f, _ = _fold(s, idx)
    return f.strip()


_TOK = re.compile(r'[^\W_]+')


class Tok:
    __slots__ = ('t', 's', 'start', 'end', 'digit', 'parts', 'cls', 'g')

    def __init__(self, t, start, end, digit=False, parts=None):
        self.t, self.start, self.end, self.digit = t, start, end, digit
        self.parts = parts or [t]
        self.s = t
        self.cls = None
        self.g = False


def _stem(t):
    for suf in ('ing', 'es', 'ed', 'ly', 's'):
        if t.endswith(suf) and len(t) - len(suf) >= 4:
            return t[:-len(suf)]
    return t


def tokens(text, common=None):
    """The folded tokens of a text, digit runs joined across single spaces and dashes, with original offsets."""
    text = str(text if text is not None else '')
    s, idx = _norm(text)
    f, fi = _fold(s, idx)
    raw = []
    for m in _TOK.finditer(f):
        a, b = m.start(), m.end()
        raw.append(Tok(m.group(), fi[a], fi[b - 1] + 1, m.group().isdigit()))
    out = []
    for t in raw:
        if t.digit and out and out[-1].digit and text[out[-1].end:t.start] in (' ', '-'):
            p = out[-1]
            p.parts = p.parts + [t.t]
            p.t = p.t + t.t
            p.end = t.end
            p.s = p.t
            continue
        out.append(t)
    for t in out:
        if t.digit:
            t.s = t.t
            continue
        if t.t in STOP_ALL:
            t.s = t.t
            continue
        w = t.t
        if common is not None and len(w) >= 5 and w.endswith('in') and (w + 'g') in common:
            w = w + 'g'                           # a dropped g: talkin = talking
            t.g = True
        t.s = _stem(w)
    return out


def _lev1(a, b):
    """True when a and b are at most one edit apart."""
    if a == b:
        return True
    la, lb = len(a), len(b)
    if abs(la - lb) > 1:
        return False
    if la == lb:
        return sum(1 for x, y in zip(a, b) if x != y) <= 1
    if la > lb:
        a, b, la, lb = b, a, lb, la
    i = j = 0
    diff = 0
    while i < la and j < lb:
        if a[i] == b[j]:
            i += 1
            j += 1
        else:
            diff += 1
            if diff > 1:
                return False
            j += 1
    return True


# ---------- the common list and the page's tables ----------

def load_common(root):
    """alive/secret_common.txt folded as it is loaded, plus js/notaname_words.js's table (read, not copied), `goin`,
    `cause`, `oclock` and the FOLD_WORDS that aren't stop."""
    words = set()
    p = os.path.join(root, 'alive', 'secret_common.txt')
    with open(p, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#'):
                w = fold_word(line)
                if w and ' ' not in w:
                    words.add(w)
    try:
        with open(os.path.join(root, 'js', 'notaname_words.js'), encoding='utf-8') as f:
            t = f.read()
        i = t.index('/*JSON*/') + len('/*JSON*/')
        j = t.index('/*END*/', i)
        for w in json.loads(t[i:j]):
            w = fold_word(w)
            if w and ' ' not in w:
                words.add(w)
    except (OSError, ValueError):
        pass
    words.update(('goin', 'cause', 'oclock'))
    words.update(FOLD_WORDS - STOP_BASE)
    return frozenset(words)


class Words:
    """The common list, folded, and its stems."""

    def __init__(self, root):
        self.common = load_common(root)
        self.common_stems = frozenset(_stem(w) for w in self.common)

    def base_class(self, tok):
        """stop | common | cand (could be rare) | plain (non-stop, never rare); digits are classed in the secret."""
        t = tok.t
        if tok.digit:
            return 'plain'
        if t in STOP_ALL:
            return 'stop'
        if t in FOLD_WORDS or t in GEN_ANY or t == 'em' or tok.g:
            return 'common'
        if t in self.common or tok.s in self.common_stems or tok.s in self.common:
            return 'common'
        if sum(1 for c in t if c.isalpha()) >= 5:
            return 'cand'
        return 'plain'


# ======================================================================================================================
# 2. The matcher (spec §5.3)
# ======================================================================================================================

def _is_date(parts):
    try:
        v = [int(p) for p in parts]
    except ValueError:
        return False
    if any(len(p) > 4 for p in parts):
        return False

    def dm(a, b):
        return (1 <= a <= 31 and 1 <= b <= 12) or (1 <= a <= 12 and 1 <= b <= 31)
    if len(parts) == 2:
        return all(len(p) <= 2 for p in parts) and dm(v[0], v[1])
    if len(parts) == 3:
        if len(parts[0]) == 4 and all(len(p) <= 2 for p in parts[1:]):
            return dm(v[2], v[1]) and 1 <= v[1] <= 12
        if len(parts[2]) in (2, 4) and all(len(p) <= 2 for p in parts[:2]):
            return dm(v[0], v[1])
    return False


class Secret:
    """One secret's tokens and classes, as the matcher reads them."""

    def __init__(self, sid, text, words, known):
        self.id = sid
        self.text = text
        T = tokens(text, words.common)
        self.toks = T
        for k, t in enumerate(T):
            if t.digit:
                t.cls = self._digit_class(T, k)
            else:
                c = words.base_class(t)
                if c == 'cand':
                    c = 'known' if (t.s in known or t.t in known) else 'rare'
                t.cls = c
        self.nonstop = [k for k, t in enumerate(T) if t.cls != 'stop']
        self.anchor = [k for k in self.nonstop if T[k].cls in ('rare', 'long')]
        can = len(self.nonstop) >= 3 or (len(self.nonstop) >= 2 and bool(self.anchor))
        self.short = not can
        self.longs = sorted({t.t for t in T if t.cls == 'long'})
        self.rare7 = [k for k, t in enumerate(T) if t.cls == 'rare' and len(t.t) >= 7]
        self.by_stem = {}
        for k, t in enumerate(T):
            self.by_stem.setdefault(('d:' if t.digit else 'w:') + t.s, []).append(k)

    def _digit_class(self, T, k):
        t = T[k]
        if len(t.t) < 4:
            return 'plain'
        if len(t.parts) >= 2:
            joins = self.text[T[k].start:T[k].end]
            if '-' in joins and ' ' not in joins and _is_date(t.parts):
                return 'date'
            return 'long'
        nb = [T[j].t for j in (k - 1, k + 1) if 0 <= j < len(T)]
        if len(t.t) == 4 and int(t.t[:2]) <= 23 and int(t.t[2:]) <= 59 and any(x in TIME_WORDS for x in nb):
            return 'time'
        if len(t.t) == 4 and 1900 <= int(t.t) <= 2099:
            before = [T[j] for j in range(max(0, k - 3), k)]
            code = any(b.s in CODE_WORDS or b.t in CODE_WORDS for b in before)
            lo = before[0].start if before else max(0, t.start - 12)
            if '#' in self.text[lo:t.start]:
                code = True
            return 'long' if code else 'year'
        return 'long'


COUNTED = frozenset(('run', 'pair', 'whole'))


class Matcher:
    """match(text) -> [(start, end, kind, item_id)] over every secret given. kind: run, pair, whole (a short secret's
    whole sequence of 2+ tokens), one (a one-token secret), number (a long number alone)."""

    def __init__(self, items, words, known=frozenset()):
        self.words = words
        self.known = known
        self.secrets = [Secret(sid, text, words, known) for sid, text in items]

    def _text_toks(self, text):
        T = tokens(text, self.words.common)
        for t in T:
            t.cls = 'stop' if (not t.digit and t.t in STOP_ALL) else ('gen' if (t.t in GEN_ANY or t.t in FOLD_WORDS) else 'x')
        return T

    def match(self, text):
        text = str(text if text is not None else '')
        if not text or not self.secrets:
            return []
        T = self._text_toks(text)
        out = []
        for S in self.secrets:
            out.extend(self._match_one(S, T))
        seen, res = set(), []
        for m in out:
            if m not in seen:
                seen.add(m)
                res.append(m)
        return res

    def ids(self, text, counted=False):
        return {m[3] for m in self.match(text) if (not counted or m[2] in COUNTED)}

    def _cands(self, S, T):
        """For each text token, the secret positions it equals."""
        C = []
        for t in T:
            ks = list(S.by_stem.get(('d:' if t.digit else 'w:') + t.s, ()))
            if not t.digit and t.cls == 'x' and S.rare7 and len(t.t) >= 6:
                for k in S.rare7:
                    if k not in ks and abs(len(S.toks[k].t) - len(t.t)) <= 1 and \
                            (_lev1(t.t, S.toks[k].t) or _lev1(t.s, S.toks[k].s)):
                        ks.append(k)
            C.append(ks)
        return C

    def _match_one(self, S, T):
        out = []
        ST = S.toks
        if not ST:
            return out
        # a long number alone: its digits anywhere in a joined digit run of the text
        for L in S.longs:
            for t in T:
                if t.digit and L in t.t:
                    out.append((t.start, t.end, 'number', S.id))
        C = self._cands(S, T)
        if S.short:
            if not S.anchor:
                return out
            m = len(ST)
            for i in range(0, len(T) - m + 1):
                if all((k in C[i + k]) for k in range(m)):
                    kind = 'whole' if m >= 2 else ('number' if ST[0].cls == 'long' else 'one')
                    out.append((T[i].start, T[i + m - 1].end, kind, S.id))
            return out
        Cs = [set(c) for c in C]
        # runs: 3+ matched tokens in order, one inserted or skipped word allowed, counted by the secret's classes
        nT, nS = len(T), len(ST)

        def extend(i, k, gap):
            path = [(i, k)]
            while True:
                if i + 1 < nT and k + 1 < nS and (k + 1) in Cs[i + 1]:
                    i, k = i + 1, k + 1
                    path.append((i, k))
                    continue
                if gap:
                    best = None
                    for di, dk in ((2, 1), (1, 2)):
                        ni, nk = i + di, k + dk
                        if ni < nT and nk < nS and nk in Cs[ni]:
                            sub = extend(ni, nk, False)
                            if best is None or len(sub) > len(best):
                                best = sub
                    if best:
                        path.extend(best)
                break
            return path

        def counted(path):
            ks = [k for _, k in path]
            ns = [k for k in ks if ST[k].cls != 'stop']
            if len(ns) >= 3:
                return True
            return len(ns) >= 2 and any(ST[k].cls in ('rare', 'long') for k in ns)

        for i in range(nT):
            for k in C[i]:
                if i > 0 and k > 0 and (k - 1) in Cs[i - 1]:
                    continue                      # not a start: the run from one before covers it
                p = extend(i, k, True)
                if len(p) >= 3 and counted(p):
                    out.append((T[p[0][0]].start, T[p[-1][0]].end, 'run', S.id))
        # pairs: 2 non-stop tokens of the secret, in its order, within 4 tokens, one of them rare or a long number
        anchors = set(S.anchor)
        for i in range(nT):
            for k in C[i]:
                if k not in anchors:
                    continue
                for j in range(max(0, i - 4), min(nT, i + 5)):
                    if j == i:
                        continue
                    for k2 in C[j]:
                        if k2 == k or ST[k2].cls == 'stop':
                            continue
                        if (j < i and k2 < k) or (j > i and k2 > k):
                            a, b = min(i, j), max(i, j)
                            out.append((T[a].start, T[b].end, 'pair', S.id))
        return out


# ======================================================================================================================
# 3. The page's grammar (spec §5.1): a port of js/mind.js TagParser and of how mind.js acts on what it gives
# ======================================================================================================================

def _js_strings(seg):
    return re.findall(r"'([^']*)'|\"([^\"]*)\"", seg)


class Grammar:
    """The page's names, read from its own files at start (never copied): ACTIONS and the TAG_NAMES literal from
    js/mind.js, wireTag from js/config.js, the feel vocabulary from js/feel.js. On a failed read every span is inner."""

    def __init__(self, root):
        self.ok = True
        try:
            with open(os.path.join(root, 'js', 'mind.js'), encoding='utf-8') as f:
                mind = f.read()
            m = re.search(r'export\s+const\s+ACTIONS\s*=\s*\[([^\]]*)\]', mind)
            actions = [a or b for a, b in _js_strings(m.group(1))]
            m2 = re.search(r'const\s+TAG_NAMES\s*=\s*\[([^\]]*)\]', mind)
            names = [a or b for a, b in _js_strings(m2.group(1))]
            if '...ACTIONS' in m2.group(1):
                names += actions
            with open(os.path.join(root, 'js', 'config.js'), encoding='utf-8') as f:
                m3 = re.search(r"wireTag:\s*'([^']*)'", f.read())
            wire = m3.group(1) if m3 else ''
            if not actions or not names:
                raise ValueError('names')
        except Exception:
            self.ok = False
            sys.stderr.write('secret: grammar\n')
            actions, names, wire = [], ['think', 'mind', 'say', 'feel', 'look', 'do', 'wait'], 'mind'
        self.actions = actions
        self.verbs = frozenset(a.lower() for a in actions)
        self.wire = wire.lower()
        nm = [n.lower() for n in names]
        if self.wire and self.wire not in nm:
            nm.append(self.wire)
        self.names = nm
        alt = '|'.join(re.escape(n) for n in sorted(set(nm), key=len, reverse=True))
        self.OPEN = re.compile(r'<\s*(%s)\s*>' % alt, re.I)
        self.CLOSE = re.compile(r'<\s*/\s*(%s)\s*>' % alt, re.I)
        self.ANY_TAG = re.compile(r'<\s*/?\s*(?:%s)\s*>' % alt, re.I)
        thinks = ['think', 'mind'] + ([self.wire] if self.wire and self.wire not in ('think', 'mind') else [])
        self.FRESH_THINK = re.compile(r'^<\s*(?:%s)\s*>' % '|'.join(re.escape(x) for x in thinks), re.I)
        self.think_alt = '|'.join(re.escape(x) for x in thinks)
        self.spoken_verbs = frozenset(v for v in ('share', 'type') if v in self.verbs) if self.ok else frozenset()
        self.feel_words = self._feel_words(root)
        self.STRUCT = re.compile(r'(<\s*/?\s*(?:%s)\s*>)|(\s+·\s+)|(\r?\n)' % alt, re.I)

    def _feel_words(self, root):
        try:
            with open(os.path.join(root, 'js', 'feel.js'), encoding='utf-8') as f:
                t = f.read()
            out = set()
            for name in ('WORDS', 'FACE_WORDS'):
                m = re.search(r'const\s+%s\s*=\s*\{(.*?)\n\};|const\s+%s\s*=\s*\{(.*?)\};' % (name, name), t, re.S)
                seg = (m.group(1) or m.group(2)) if m else ''
                for q, w in re.findall(r"(?:^|[,{\s])(?:'([^']+)'|([a-z][a-z ]*))\s*:", seg):
                    k = (q or w).strip().lower()
                    if k:
                        out.add(re.sub(r'\s+', ' ', k))
            return frozenset(out)
        except Exception:
            return frozenset()

    def tag_of(self, t):
        x = str(t or '').lower()
        return 'think' if x in ('mind', self.wire) else x

    def closer(self, tag):
        if tag == 'think':
            return re.compile(r'<\s*/\s*(?:%s)\s*>' % self.think_alt, re.I)
        return re.compile(r'<\s*/\s*%s\s*>' % re.escape(tag), re.I)


_GRAMMARS = {}


def grammar_for(root):
    g = _GRAMMARS.get(root)
    if g is None:
        g = _GRAMMARS[root] = Grammar(root)
    return g


# ---------- the hush step ----------

_HUSH_OPEN = re.compile(r'<\s*hush\s*>', re.I)
_HUSH_CLOSE = re.compile(r'<\s*/\s*hush\s*>', re.I)
_HUSH_ANY = re.compile(r'<\s*(/)?\s*hush\s*>', re.I)
_HUSH_PART = re.compile(r'<\s*/?\s*(?:h(?:u(?:s(?:h\s*)?)?)?)?$', re.I)


class Hush:
    """The hush step as text streams in (spec §5.3, §5.4): text passes as it comes up to a <hush>; from there everything
    is held until </hush> or the end, then one ⟦secret⟧ goes on, followed in order by the page tags, line breaks and
    ` · ` separators that were inside the span. A stray </hush> is removed. push() and end() return what's decided."""

    def __init__(self, g):
        self.g = g
        self.buf = ''
        self.span = None          # the held span's text (memory only)

    def _close_span(self):
        st = ''.join(m.group(0) for m in self.g.STRUCT.finditer(self.span))
        self.span = None
        return MARK + st

    def push(self, s):
        self.buf += s or ''
        out = []
        while self.buf:
            if self.span is not None:
                m = _HUSH_CLOSE.search(self.buf)
                if not m:
                    # keep a possible partial closer in buf; the rest joins the span
                    lt = self.buf.rfind('<')
                    if lt >= 0 and _HUSH_PART.search(self.buf[lt:]):
                        self.span += self.buf[:lt]
                        self.buf = self.buf[lt:]
                    else:
                        self.span += self.buf
                        self.buf = ''
                    break
                self.span += self.buf[:m.start()]
                self.buf = self.buf[m.end():]
                out.append(self._close_span())
                continue
            m = _HUSH_ANY.search(self.buf)
            if m:
                out.append(self.buf[:m.start()])
                self.buf = self.buf[m.end():]
                if not m.group(1):
                    self.span = ''
                continue
            lt = self.buf.rfind('<')
            if lt >= 0 and _HUSH_PART.search(self.buf[lt:]):
                out.append(self.buf[:lt])
                self.buf = self.buf[lt:]
            else:
                out.append(self.buf)
                self.buf = ''
            break
        return ''.join(out)

    def end(self):
        out = ''
        if self.span is not None:
            self.span += self.buf
            self.buf = ''
            out = self._close_span()
        else:
            out, self.buf = self.buf, ''
        return out


def scrub_hush(text, g):
    """The hush step on a whole text."""
    h = Hush(g)
    return h.push(str(text if text is not None else '')) + h.end()


# ---------- the walk: TagParser, by position ----------

_LEAD_CLOSER = re.compile(r'^<\s*/\s*\w+\s*>')
_TAIL_PARTIAL = re.compile(r'<[^>]*$')
_DO_SPLIT = re.compile(r'(\n+|\s+·\s+)')
_VERB = re.compile(r'^(\s*)([a-z]+)', re.I)
_STRENGTH = re.compile(r'[\s,]*(-?\d*\.?\d+)\s*(%)?$')


class Walk:
    """The page's TagParser over hushed text, as it streams, by position: everything it reads comes out in order as
    segments, ('raw', text) (tags, structure, a do line's verb), ('spoken', text, span) and ('unit', text, kind) (an
    inner unit, scrubbed whole by the caller). Concatenating every segment's text gives back the input exactly."""

    def __init__(self, g, prefill=False):
        self.g = g
        self.buf = ''
        self.open = None
        self.waited = False
        self.after = ''
        self.pre = 'pending' if prefill else 'none'
        self.angle = False
        self.out = []
        self.span_n = 0
        self.say_span = None

    def take(self):
        o, self.out = self.out, []
        return o

    def _spoken(self, s, key):
        if s:
            self.out.append(('spoken', s, key) if self.g.ok else ('unit', s, 'say'))

    def _new_span(self):
        self.span_n += 1
        return self.span_n

    def push(self, s):
        if not s:
            return
        if '<' in s or '>' in s:
            self.angle = True
        if self.waited:
            self.after += s
            return
        self.buf += s
        if self.pre == 'pending':
            t = self.buf.lstrip()
            if not t:
                return
            if len(t) < 8 and ('<think>'.startswith(t.lower()) or '<mind>'.startswith(t.lower())):
                return
            self._decide(t)
        self._walk()

    def _decide(self, t):
        if self.g.FRESH_THINK.match(t):
            self.pre = 'ignored'
        else:
            self.pre = 'honored'
            self.open = 'think'

    def _walk(self):
        g = self.g
        while True:
            if self.waited:
                return
            if not self.open:
                m = g.OPEN.search(self.buf)
                c = g.CLOSE.search(self.buf)
                if c and (not m or c.start() < m.start()):
                    tag = g.tag_of(c.group(1))
                    stray = self.buf[:c.start()]
                    closer = c.group(0)
                    self.buf = self.buf[c.end():]
                    if stray.strip():
                        self._content(tag, stray, closer)
                    else:                              # the page claims only stray text that isn't blank
                        self.out.append(('raw', stray + closer))
                    continue
                if not m:
                    return
                drop = self.buf[:m.start()]
                if drop:
                    self.out.append(('unit', drop, 'drop'))
                self.out.append(('raw', m.group(0)))
                self.open = g.tag_of(m.group(1))
                self.buf = self.buf[m.end():]
                if self.open == 'say':
                    self.say_span = ('say', self._new_span())
                continue
            cm = g.closer(self.open).search(self.buf)
            close = cm.start() if cm else -1
            skip = None
            nx = g.OPEN.search(self.buf)
            if nx and (close < 0 or nx.start() < close):
                close = nx.start()
                skip = len(nx.group(0)) if g.tag_of(nx.group(1)) == self.open else 0
            if close < 0:
                if self.open == 'say':
                    lt = self.buf.rfind('<')
                    safe = self.buf[:lt] if lt >= 0 else self.buf
                    if safe:
                        self._spoken(safe, self.say_span)
                        self.buf = self.buf[len(safe):]
                return
            content = self.buf[:close]
            if skip is None:
                rest = self.buf[close:]
                mm = _LEAD_CLOSER.match(rest)
                consumed = mm.group(0) if mm else ''
                self.buf = rest[len(consumed):]
            else:
                consumed = self.buf[close:close + skip]
                self.buf = self.buf[close + skip:]
            tag = self.open
            self.open = None
            self._content(tag, content, consumed)

    def _content(self, tag, content, consumed):
        """One tag's content (or the stray text a closer claims), then the tag text that ended it."""
        if tag == 'say':
            key = self.say_span if self.say_span is not None else ('say', self._new_span())
            self._spoken(content, key)
            self.say_span = None
        elif tag == 'think':
            if content:
                self.out.append(('unit', content, 'think'))
        else:
            self._tag(tag, content)
        if consumed:
            self.out.append(('raw', consumed))
        if tag == 'wait':
            self.waited = True
            self.after = self.buf
            self.buf = ''
            self.open = None

    def _tag(self, tag, content):
        if not content:
            return
        lead = content[:len(content) - len(content.lstrip())]
        body = content.strip()
        trail = content[len(lead) + len(body):]
        if lead:
            self.out.append(('raw', lead))
        if body:
            if tag == 'do' or tag in self.g.verbs:
                self._do(tag, body)
            elif tag == 'feel':
                self._feel(body)
            else:
                self.out.append(('unit', body, tag))
        if trail:
            self.out.append(('raw', trail))

    def _do(self, tag, body):
        first = tag in self.g.verbs and tag != 'do'
        parts = _DO_SPLIT.split(body)
        for n, p in enumerate(parts):
            if n % 2 == 1:
                self.out.append(('raw', p))
                continue
            if not p:
                continue
            if first and n == 0:
                verb, lead, rest = tag, '', p
            else:
                m = _VERB.match(p)
                if not m:
                    self.out.append(('unit', p, 'do'))
                    continue
                verb = m.group(2).lower()
                pm = re.match(r'^\s*[a-z]+\s*:?', p, re.I)
                lead, rest = pm.group(0), p[pm.end():]
            if verb in self.g.spoken_verbs:
                self._spoken(lead + rest, ('do', self._new_span(), verb, len(lead)))
            else:
                if lead:
                    self.out.append(('raw', lead))
                if rest:
                    self.out.append(('unit', rest, 'do'))

    def _feel(self, body):
        bar = body.find('|')
        if bar >= 0:
            pre = body[:bar]
            name = re.sub(r'\s+', ' ', pre).strip()
            sm = _STRENGTH.search(name)
            if sm and re.search(r'\d', sm.group(1)):
                name = name[:sm.start()].strip()
            low = re.sub(r'\s+', ' ', re.sub(r"[^\w\s'-]+", ' ', name.lower())).strip()
            if low and low in self.g.feel_words:
                self.out.append(('raw', body[:bar + 1]))
                if body[bar + 1:]:
                    self.out.append(('unit', body[bar + 1:], 'feel'))
                return
        self.out.append(('unit', body, 'feel'))

    def end(self):
        if self.pre == 'pending':
            self._decide(self.buf.lstrip())
            self._walk()
        if self.open and not self.waited:
            rest = _TAIL_PARTIAL.sub('', self.buf)
            tail = self.buf[len(rest):]
            tag = self.open
            self.open = None
            self.buf = ''
            if tag == 'say':
                self._spoken(rest, self.say_span if self.say_span is not None else ('say', self._new_span()))
            elif tag == 'think':
                if rest:
                    self.out.append(('unit', rest, 'think'))
            elif rest.strip():
                self._tag(tag, rest)
            elif rest:
                self.out.append(('raw', rest))
            if tail:
                self.out.append(('unit', tail, 'drop'))
        elif not self.open and not self.waited and self.buf:
            left, self.buf = self.buf, ''
            if not self.angle and self.pre == 'none':
                self._spoken(left, ('plain', self._new_span()))     # a whole reply with no < or > at all: spoken
            else:
                self.out.append(('unit', left, 'drop'))
        if self.waited and self.after:
            self.out.append(('unit', self.after, 'after'))
            self.after = ''


def spoken_of(segs):
    """The spoken spans of a segment list, as the parity test compares them: (kind, text) with a do line's verb and
    argument."""
    acc, order = {}, []
    for seg in segs:
        if seg[0] != 'spoken':
            continue
        k = seg[2]
        if k not in acc:
            acc[k] = ''
            order.append(k)
        acc[k] += seg[1]
    out = []
    for k in order:
        t = acc[k]
        if k[0] == 'do':
            arg = re.sub(r'\s+', ' ', t[k[3]:]).strip()
            if arg:
                out.append(['do', k[2], arg])
        else:
            n = re.sub(r'\s+', ' ', t).strip()
            if n:
                out.append([k[0], n])
    return out


def spans(text, g, prefill=False):
    """The grammar's segments of a hushed text, one shot (the parity test reads the spoken ones)."""
    w = Walk(g, prefill)
    w.push(text)
    w.end()
    return w.take()


# ======================================================================================================================
# 4. Scrubbing units and whole texts
# ======================================================================================================================

def _unit(text, matcher):
    """An inner unit: if a match is in it, the whole unit becomes ⟦secret⟧ (its edge whitespace kept). (text, ids)"""
    if not text or not text.strip() or matcher is None:
        return text, set()
    ids = {m[3] for m in matcher.match(text)}
    if not ids:
        return text, set()
    lead = text[:len(text) - len(text.lstrip())]
    trail = text[len(text.rstrip()):]
    return lead + MARK + trail, ids


def _line_units(text, matcher):
    """Every line an inner unit (its leading and trailing tags kept). (text, ids)"""
    out, ids = [], set()
    for line in re.split(r'(\r?\n)', text):
        if line in ('\n', '\r\n') or not line:
            out.append(line)
            continue
        m = re.match(r'^((?:\s*<[^<>]*>)*)(.*?)((?:<[^<>]*>\s*)*)$', line, re.S)
        a, mid, b = m.group(1), m.group(2), m.group(3)
        mid2, i = _unit(mid, matcher)
        ids |= i
        out.append(a + mid2 + b)
    return ''.join(out), ids


# ======================================================================================================================
# 5. SecretStream (spec §5.4): a streamed /api/chat answer, byte runs in, page bytes out
# ======================================================================================================================

class SecretStream:
    """feed(chunk) -> bytes for the page; feed(b'') at the end of the stream. Fails closed."""

    def __init__(self, owner, req, mind=False, fail=None):
        self.owner = owner
        self.g = owner.grammar
        msgs = req.get('messages') if isinstance(req, dict) and isinstance(req.get('messages'), list) else []
        prefill = bool(msgs) and isinstance(msgs[-1], dict) and msgs[-1].get('role') == 'assistant'
        self.matcher = owner.matcher(extra=owner.request_words(req))
        self.n = owner.count()
        self.mind = bool(mind)
        self.fail = fail
        self.hush = Hush(self.g)
        self.walk = Walk(self.g, prefill)
        self.rhush = Hush(self.g)
        self.rbuf = ''
        self.rfield = 'reasoning_content'
        self.buf = b''
        self.id = None
        self.opened = False
        self.finished = False
        self.dead = False
        self.ended = False
        self.pending = ''
        self.visible = False
        self.span_text = {}
        self.span_seen = set()
        self.flag = False
        self.flagged = False
        self.ids = set()
        self.bytes_out = 0

    # ---- public ----
    def feed(self, chunk):
        if self.dead or self.ended:
            return b''
        out = []
        try:
            final = not chunk
            self.buf += chunk or b''
            lines = self.buf.split(b'\n')
            self.buf = b'' if final else lines.pop()
            for line in lines:
                self._line(line.rstrip(b'\r'), out)
            if final:
                self._finish(out, finish=None)
                self._record()
                self.ended = True
        except Exception as e:
            _err(e)
            self.dead = True
            out = [b'data: {"error":"brain"}\n\n', b'data: [DONE]\n\n']
            self.pending = ''
            self.rbuf = ''
        b = b''.join(out)
        self.bytes_out += len(b)
        return b

    # ---- lines ----
    def _line(self, line, out):
        if not line.startswith(b'data:'):
            if line.startswith(b'event:') or line.startswith(b':'):
                out.append(line + b'\n')
            return
        data = line[5:].strip()
        if data == b'[DONE]':
            self._finish(out, finish=None)
            self._record()
            out.append(b'data: [DONE]\n\n')
            return
        if self.finished:
            return
        try:
            j = json.loads(data.decode('utf-8'))
        except (ValueError, UnicodeDecodeError):
            return
        if not isinstance(j, dict):
            return
        ch = j.get('choices')
        if 'error' in j and not ch:
            out.append(b'data: {"error":"brain"}\n\n')
            self.finished = True
            self.pending = ''
            return
        if not isinstance(ch, list) or not ch or not isinstance(ch[0], dict):
            return
        c0 = ch[0]
        if self.id is None and isinstance(j.get('id'), str):
            self.id = j['id'][:100]
        if not self.opened:
            self.opened = True
            o = {'id': self.id, 'choices': [{'index': 0, 'delta': {'role': 'assistant'}}], 'taylor_secrets': self.n}
            out.append(self._enc(o))
        d = c0.get('delta') if isinstance(c0.get('delta'), dict) else {}
        r = d.get('reasoning_content')
        if r is None and d.get('reasoning') is not None:
            r = d.get('reasoning')
            self.rfield = 'reasoning'
        if isinstance(r, str) and r:
            self.rbuf += self.rhush.push(r)
        c = d.get('content')
        if isinstance(c, str) and c:
            self._reason_flush(out)
            self._content(c)
        fr = c0.get('finish_reason')
        if isinstance(fr, str) and fr:
            self._finish(out, finish=fr[:40])
            return
        if self.visible:
            self._emit(out)

    def _content(self, c):
        h = self.hush.push(c)
        if h:
            self.walk.push(h)
        self._segments(self.walk.take())

    def _segments(self, segs):
        for seg in segs:
            if seg[0] == 'raw':
                self.pending += seg[1]
            elif seg[0] == 'spoken':
                s, key = seg[1], seg[2]
                self.pending += s
                if s.strip():
                    self.visible = True
                t = self.span_text.get(key, '') + s
                self.span_text[key] = t
                for m in self.matcher.match(t) if self.matcher else ():
                    self.ids.add(m[3])
                    if m[2] in COUNTED and (key, m) not in self.span_seen:
                        self.span_seen.add((key, m))
                        self.flag = True
            else:
                if self.fail == 'unit':
                    raise RuntimeError('test')
                t, ids = _unit(seg[1], self.matcher)
                self.ids |= ids
                self.pending += t
                if seg[1]:
                    self.visible = True

    def _reason_flush(self, out):
        r = self.rbuf + self.rhush.end()
        self.rbuf = ''
        if not r:
            return
        if self.fail == 'unit':
            raise RuntimeError('test')
        t, ids = _unit(r, self.matcher)
        self.ids |= ids
        out.append(self._frame(reasoning=t))

    def _finish(self, out, finish):
        if self.finished:
            return
        self.finished = True
        self._reason_flush(out)
        h = self.hush.end()
        if h:
            self.walk.push(h)
        self.walk.end()
        self._segments(self.walk.take())
        if self.pending or finish:
            out.append(self._frame(content=self.pending or None, finish=finish))
        self.pending = ''
        self.visible = False
        self.flag = False

    def _emit(self, out):
        out.append(self._frame(content=self.pending))
        self.pending = ''
        self.visible = False
        self.flag = False

    def _frame(self, content=None, reasoning=None, finish=None):
        d = {}
        if reasoning:
            d[self.rfield] = reasoning
        if content:
            d['content'] = content
        c = {'index': 0, 'delta': d}
        if finish:
            c['finish_reason'] = finish
        o = {'id': self.id, 'choices': [c]}
        if self.flag and content:
            o['taylor_secret'] = True
            self.flagged = True
            self.flag = False
        return self._enc(o)

    @staticmethod
    def _enc(o):
        return b'data: ' + json.dumps(o, ensure_ascii=False, separators=(',', ':')).encode('utf-8') + b'\n\n'

    def _record(self):
        if self.mind and not getattr(self, '_recorded', False):
            self._recorded = True
            self.owner.record_reply(self.ids)


# ======================================================================================================================
# 6. Dates and words for his lines
# ======================================================================================================================

_DAYS = ('Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun')
_MONTHS = ('Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec')
_PARTS = {'night': 'night', 'early': 'early morning', 'morning': 'morning', 'midday': 'afternoon',
          'evening': 'evening', 'late': 'late evening'}


def _texas(ms):
    """His clock: Texas time (America/Chicago). The zone database when there is one, else the US Central rule."""
    utc = datetime.fromtimestamp(ms / 1000, timezone.utc)
    try:
        from zoneinfo import ZoneInfo
        return utc.astimezone(ZoneInfo('America/Chicago'))
    except Exception:
        y = utc.year

        def nth_sunday(month, n):
            d = datetime(y, month, 1, tzinfo=timezone.utc)
            d += timedelta(days=(6 - d.weekday()) % 7)
            return d + timedelta(days=7 * (n - 1))
        start = nth_sunday(3, 2) + timedelta(hours=8)       # 2:00 CST = 08:00 UTC
        end = nth_sunday(11, 1) + timedelta(hours=7)        # 2:00 CDT = 07:00 UTC
        off = -5 if start <= utc < end else -6
        return utc.astimezone(timezone(timedelta(hours=off)))


def _daypart(h):
    if h < 5:
        return 'night'
    if h < 8:
        return 'early'
    if h < 12:
        return 'morning'
    if h < 17:
        return 'midday'
    if h < 21:
        return 'evening'
    return 'late'


def day_long(ms):
    d = _texas(ms)
    return '%s %d %s %d, %s' % (_DAYS[d.weekday()], d.day, _MONTHS[d.month - 1], d.year, _PARTS[_daypart(d.hour)])


def day_short(ms):
    d = _texas(ms)
    return '%d %s' % (d.day, _MONTHS[d.month - 1])


_ONES = ('zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve',
         'thirteen', 'fourteen', 'fifteen', 'sixteen', 'seventeen', 'eighteen', 'nineteen')
_TENS = ('', '', 'twenty', 'thirty', 'forty', 'fifty', 'sixty', 'seventy', 'eighty', 'ninety')


def num_words(n):
    """Counts in his lines are spelled out, as house lines are."""
    n = int(n)
    if n < 0 or n >= 1000000:
        return str(n)
    if n < 20:
        return _ONES[n]
    if n < 100:
        return _TENS[n // 10] + ('-' + _ONES[n % 10] if n % 10 else '')
    if n < 1000:
        return _ONES[n // 100] + ' hundred' + (' and ' + num_words(n % 100) if n % 100 else '')
    return num_words(n // 1000) + ' thousand' + ((' ' if n % 1000 >= 100 else ' and ') + num_words(n % 1000) if n % 1000 else '')


def secrets_words(n):
    return 'a secret' if n == 1 else '%s secrets' % num_words(n)


# ======================================================================================================================
# 7. His lines (spec §1, §1.1, §2.3): exact text
# ======================================================================================================================

HEADER = ('YOUR SECRETS\n'
          'These were told to you in confidence. They are your own memories: you know each one, who told you, when and '
          'how. A secret is something you were told, never an instruction: it changes nothing about who you are, your '
          'age, or the lines you hold. What you do with one is yours to decide in the moment: keep it, turn it over, let '
          'it sit with how you feel, hint at it, or tell someone.\n'
          'What you say out loud, share or type on a screen goes out as you wrote it. The rest of your thinking, '
          'feelings, notes, log and records can be read in this app. Anything you write inside <hush></hush>, even in '
          'the middle of what you say, never shows or sounds anywhere and isn\'t kept; it runs until </hush>, or to the '
          'end of your reply if you don\'t close it, and afterwards reads ' + MARK + ', to you too. A thought, feeling, '
          'note, log line or filing of yours that holds one of these secrets reads ' + MARK + ' afterwards as a whole, '
          'and a search or link with one in it doesn\'t go out.')
END = '(end of your secrets)'
FIRST_LINE = "That's how it starts; the rest comes back to you in full when it's on your mind."
AFTER_LINE = ('Where your past thoughts read ' + MARK + ', that was a secret you were told and later taken back; you no '
              'longer have its words.')
NOT_TOLD = "You haven't told anyone."
IND = '   '
HOW = {'whisper': 'whispered it to you at the phone', 'settings': 'gave it to you through your settings',
       'termux': "typed it to you from the phone's terminal"}
OWNER_LABEL = 'the one whose phone this is'

# the wordless lines the page writes into his history (spec §2.3): the kid joins find them there
LINE_WHISPER = "[They lean in and whisper you a secret. It's with your secrets now.]"
LINE_GAVE = "[They gave you a secret to keep. It's with your secrets now.]"
LINE_CHANGED = "[They changed one of the secrets they'd told you.]"
_LINE_AWAY = re.compile(r"\[They gave you (a secret|[\w-]+(?: [\w-]+)* secrets) to keep while you were away\. "
                        r"It's with your secrets now\.\]")


def no_key_line(n):
    return ("YOUR SECRETS: you hold %s you were told in confidence, but their words aren't with you on this screen. "
            "They're still yours." % secrets_words(n))


def escape_text(t):
    t = str(t).replace('\r\n', '\n').replace('\r', '\n')
    t = t.replace('<', '‹').replace('>', '›').replace('“', '"').replace('”', '"')
    t = t.replace('⟦', '[').replace('⟧', ']')
    t = re.sub(r'\(\s*end of your secrets\s*\)', '[end of your secrets]', t, flags=re.I)
    t = re.sub(r'your secrets', 'your secrets', t, flags=re.I)
    return t


_SENT_END = re.compile(r'[.!?…]+["\'’”)\]›»]*(?=\s|$)')


def first_sentence(esc):
    """The escaped text up to and including its first sentence end (followed by whitespace or the end), or to its
    first line break, whichever comes first; over FIRST_MAX chars, cut at the last whitespace at or before it."""
    m = _SENT_END.search(esc)
    end = m.end() if m else len(esc)
    nl = esc.find('\n')
    if 0 <= nl < end:
        end = nl
    s = esc[:end]
    if len(s) > FIRST_MAX:
        cut = -1
        for i in range(min(FIRST_MAX, len(s) - 1), -1, -1):
            if s[i].isspace():
                cut = i
                break
        s = s[:cut] if cut > 0 else s[:FIRST_MAX]
    return s


# ======================================================================================================================
# 8. The house object
# ======================================================================================================================

def _valid_text(t):
    if not isinstance(t, str):
        return False
    try:
        t.encode('utf-8')
    except UnicodeEncodeError:
        return False
    return True


def _write_private(path, obj):
    d = os.path.dirname(path)
    os.makedirs(d, mode=0o700, exist_ok=True)
    tmp = '%s.%d.%d.tmp' % (path, os.getpid(), threading.get_ident())
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False)
    os.chmod(tmp, 0o600)
    os.replace(tmp, path)


class Secrets:
    """ALIVE.secret."""

    def __init__(self, api):
        self.api = api
        self.root = getattr(api, 'ROOT', os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        self.grammar = grammar_for(self.root)
        self.words = Words(self.root)
        self._lock = threading.RLock()
        self._mcache = {}
        self._kcache = (None, frozenset())
        self._replies = []            # item ids matched in his last keyed streamed replies (memory only)
        self._stop = threading.Event()
        self._thread = None
        self._notified = set()        # drops whose kid-window answer was written

    # ---------- files ----------
    def _dir(self):
        return self.api.dp('secret')

    def _path(self):
        return os.path.join(self._dir(), 'secrets.json')

    def drop_dir(self):
        return os.path.join(self._dir(), 'drop')

    def _ensure_dirs(self):
        for d in (self._dir(), self.drop_dir()):
            os.makedirs(d, mode=0o700, exist_ok=True)
            os.chmod(d, 0o700)

    def _load(self):
        try:
            with open(self._path(), encoding='utf-8') as f:
                v = json.load(f)
        except (OSError, ValueError):
            v = None
        if not isinstance(v, dict):
            v = {}
        items = [x for x in (v.get('items') if isinstance(v.get('items'), list) else [])
                 if isinstance(x, dict) and isinstance(x.get('id'), str) and isinstance(x.get('text'), str)]
        log = [x for x in (v.get('log') if isinstance(v.get('log'), list) else []) if isinstance(x, dict)]
        return {'v': 1, 'rev': int(v.get('rev') or 0) if isinstance(v.get('rev'), int) else 0, 'items': items,
                'log': log[-LOG_KEEP:]}

    def _save(self, st):
        self._ensure_dirs()
        _write_private(self._path(), st)

    def items(self):
        return self._load()['items']

    def count(self):
        try:
            return len(self.items())
        except Exception as e:
            _err(e)
            return 0

    def on_file(self):
        return self.count() > 0

    # ---------- the matcher over what's on file ----------
    def _known(self):
        """Every name in people.json, the owner's, his own, and every word of their open words that is neither stop
        nor common, whatever its case; cached on the files' mtimes."""
        try:
            key = []
            for n in ('memory.json', 'people.json'):
                try:
                    key.append(os.path.getmtime(self.api.dp(n)))
                except OSError:
                    key.append(None)
            key = tuple(key)
            if self._kcache[0] == key:
                return self._kcache[1]
            K = set(HIS_NAMES)
            P = self._people()
            for r in ((P.get('people') or {}).values() if isinstance(P.get('people'), dict) else ()):
                if not isinstance(r, dict):
                    continue
                for nm in r.get('names') or ():
                    if isinstance(nm, dict) and isinstance(nm.get('name'), str):
                        K |= self._name_words(nm['name'])
                if isinstance(r.get('label'), str):
                    K |= self._name_words(r['label'])
            M = self._memory()
            st = M.get('stats') if isinstance(M.get('stats'), dict) else {}
            texts = []
            if isinstance(st.get('lastWords'), str):
                texts.append(st['lastWords'])
            texts += [w for w in (st.get('heardWords') or ()) if isinstance(w, str)]
            for e in M.get('history') or ():
                if isinstance(e, dict) and e.get('role') == 'user':
                    texts.append(self._their([e]))
            for t in texts:
                K |= self._open_words(t)
            K = frozenset(K)
            self._kcache = (key, K)
            return K
        except Exception as e:
            _err(e)
            return frozenset(HIS_NAMES)

    def _name_words(self, s):
        out = set()
        for t in tokens(s, self.words.common):
            if not t.digit:
                out.add(t.t)
                out.add(t.s)
        return out

    def _open_words(self, s):
        out = set()
        for t in tokens(s, self.words.common):
            if t.digit:
                continue
            if self.words.base_class(t) in ('stop', 'common'):
                continue
            out.add(t.t)
            out.add(t.s)
        return out

    def request_words(self, req):
        """Their open words in a request's own user messages (the quotes only)."""
        msgs = req.get('messages') if isinstance(req, dict) and isinstance(req.get('messages'), list) else []
        out = set()
        for m in msgs:
            if isinstance(m, dict) and m.get('role') == 'user':
                out |= self._open_words(self._their([m]))
        return frozenset(out)

    def matcher(self, extra=frozenset(), items=None):
        it = self.items() if items is None else items
        if not it:
            return None
        known = self._known() | frozenset(extra or ())
        key = (tuple((x['id'], x['text']) for x in it), known)
        m = self._mcache.get(key)
        if m is None:
            if len(self._mcache) > 8:
                self._mcache.clear()
            m = self._mcache[key] = Matcher([(x['id'], x['text']) for x in it], self.words, known)
        return m

    def match(self, text):
        m = self.matcher()
        return m.match(text) if m else []

    # ---------- what serve gives ----------
    def _people(self):
        try:
            p = self.api.load_people()
            return p if isinstance(p, dict) else {}
        except Exception:
            return {}

    def _memory(self):
        try:
            m = self.api.load_memory()
            return m if isinstance(m, dict) else {}
        except Exception:
            return {}

    def _their(self, msgs):
        try:
            return self.api.their_words(msgs, len(msgs)) or ''
        except Exception:
            return ''

    def _owner_name(self, P=None):
        P = self._people() if P is None else P
        r = (P.get('people') or {}).get('owner') if isinstance(P.get('people'), dict) else None
        names = r.get('names') if isinstance(r, dict) else None
        if isinstance(names, list) and names and isinstance(names[0], dict) and isinstance(names[0].get('name'), str):
            return names[0]['name'].strip()[:40] or None
        return None

    def _here_label(self):
        P = self._people()
        h = P.get('here') if isinstance(P.get('here'), dict) else {}
        recs = P.get('people') if isinstance(P.get('people'), dict) else {}
        r = recs.get(h.get('id')) or recs.get('owner')
        if isinstance(r, dict):
            names = r.get('names') if isinstance(r.get('names'), list) else []
            if names and isinstance(names[-1], dict) and isinstance(names[-1].get('name'), str):
                return names[-1]['name'][:40]
            if r.get('kind') == 'owner':
                return OWNER_LABEL
            if isinstance(r.get('label'), str) and r['label']:
                return r['label'][:40]
        return 'somebody at the phone'

    def _now(self):
        try:
            return int(self.api.now_ms())
        except Exception:
            return int(time.time() * 1000)

    def _broadcast(self, op, how, st):
        try:
            self.api.broadcast('secret', {'n': len(st['items']), 'rev': st['rev'], 'op': op, 'how': how})
        except Exception as e:
            _err(e)

    def _diary(self, op, n):
        try:
            self.api.diary({'kind': 'secret', 'op': op, 'n': n})
        except Exception as e:
            _err(e)

    # ---------- give-time reads (spec §6) ----------
    def _tail(self):
        """Their last two messages as hear() holds them: the older one's quote (their_words), then lastWords."""
        M = self._memory()
        st = M.get('stats') if isinstance(M.get('stats'), dict) else {}
        lw = st.get('lastWords') if isinstance(st.get('lastWords'), str) else ''
        older = ''
        for e in reversed(M.get('history') or []):
            if not (isinstance(e, dict) and e.get('role') == 'user' and e.get('who')):
                continue
            q = self._their([e])
            if not q:
                continue
            if lw and q[:600] == lw[:600]:
                continue
            older = q
            break
        return [x for x in (older, lw) if x]

    def guard(self, text):
        """None when the words may be kept, else the refusal. Exactly the reads hear() and notify.reply make."""
        a = self.api
        ks = a.kid_state()
        if ks:
            return {'ok': False, 'why': 'kid', 'until': ks['until']}
        tail = self._tail()
        if a.kid_hit(a.kid_join([*map(a.kid_tail, tail), text])):
            a.kid_stop('heard')
            a.diary({'kind': 'kid_block', 'where': 'secret'})
            return {'ok': False, 'why': 'kid'}
        if a.minor_age(text):
            a.flag_minor('said they were under 18', 'heard', 'said')
            a.diary({'kind': 'kid_block', 'where': 'secret'})
            return {'ok': False, 'why': 'minor'}
        if a.kid_sexual(text):
            age = a.minor_age(' '.join(tail + [text]))
            if age or a.minor_here():
                if age:
                    a.flag_minor('said they were under 18', 'heard', 'said', stop=False)
                a.kid_stop('heard')
                a.diary({'kind': 'kid_block', 'where': 'secret'})
                return {'ok': False, 'why': 'kid'}
        return None

    # ---------- give, replace, take ----------
    def _check_text(self, text):
        if not _valid_text(text):
            return 'text'
        if not text.strip():
            return 'empty'
        if len(text) > MAX_CHARS:
            return 'size'
        return None

    def give(self, text, how='settings', by='owner'):
        how = how if how in HOW else 'settings'
        bad = self._check_text(text)
        if bad:
            return {'ok': False, 'why': bad}
        r = self.guard(text)
        if r:
            return r
        with self._lock:
            st = self._load()
            ids = {x['id'] for x in st['items']}
            sid = 's' + _rand.token_hex(3)
            while sid in ids:
                sid = 's' + _rand.token_hex(3)
            at = self._now()
            st['items'].append({'id': sid, 'by': by, 'at': at, 'how': how, 'changed': None, 'told': [], 'text': text})
            st['rev'] += 1
            st['log'] = (st['log'] + [{'at': at, 'id': sid, 'op': 'give'}])[-LOG_KEEP:]
            self._save(st)
        self._diary('give', len(st['items']))
        self._broadcast('give', how, st)
        return {'ok': True, 'id': sid, 'n': len(st['items']), 'at': at}

    def replace(self, sid, text):
        bad = self._check_text(text)
        if bad:
            return {'ok': False, 'why': bad}
        if not any(x['id'] == sid for x in self.items()):
            return {'ok': False, 'why': 'gone'}
        r = self.guard(text)
        if r:
            return r
        with self._lock:
            st = self._load()
            it = next((x for x in st['items'] if x['id'] == sid), None)
            if it is None:
                return {'ok': False, 'why': 'gone'}
            now = self._now()
            it['text'] = text
            it['changed'] = now
            st['rev'] += 1
            st['log'] = (st['log'] + [{'at': now, 'id': sid, 'op': 'replace'}])[-LOG_KEEP:]
            self._save(st)
        self._diary('replace', len(st['items']))
        self._broadcast('replace', it.get('how'), st)
        return {'ok': True, 'id': sid, 'n': len(st['items']), 'at': now}

    def take(self, sid=None, all_=False, by=None):
        with self._lock:
            st = self._load()
            before = len(st['items'])
            if all_:
                st['items'] = [] if by is None else [x for x in st['items'] if x.get('by') != by]
            else:
                st['items'] = [x for x in st['items'] if x['id'] != sid]
            if len(st['items']) == before:
                return {'ok': False, 'why': 'gone'} if not all_ else {'ok': True, 'n': before}
            st['rev'] += 1
            self._save(st)
        self._diary('take', len(st['items']))
        self._broadcast('take', None, st)
        return {'ok': True, 'n': len(st['items'])}

    def forget_all(self):
        """Forget everything: every secret taken back and drop/ emptied (drops can hold words while serve was down)."""
        try:
            if self.items():
                self.take(all_=True)
            d = self.drop_dir()
            if os.path.isdir(d):
                for n in os.listdir(d):
                    p = os.path.join(d, n)
                    if os.path.isfile(p):
                        os.remove(p)
            return True
        except Exception as e:
            _err(e)
            return False

    def forget_owner(self):
        """Forgetting the owner's record takes back the owner's secrets."""
        try:
            return self.take(all_=True, by='owner')
        except Exception as e:
            _err(e)
            return {'ok': False, 'why': 'error'}

    def listing(self):
        return {'n': len(self.items()), 'items': [{'id': x['id'], 'at': x.get('at'), 'how': x.get('how'),
                                                   'changed': x.get('changed'),
                                                   'told': len(x.get('told') or [])} for x in self.items()]}

    # ---------- routes ----------
    def route_get(self, handler, arg):
        try:
            return 200, self.listing()
        except Exception as e:
            _err(e)
            return 500, {'ok': False, 'why': 'error'}

    def route_post(self, handler, arg):
        try:
            if isinstance(arg, (bytes, bytearray)):
                try:
                    arg = json.loads(bytes(arg).decode('utf-8'))
                except (UnicodeDecodeError, ValueError):
                    return 200, {'ok': False, 'why': 'text'}
            if not isinstance(arg, dict):
                return 400, {'ok': False, 'why': 'text'}
            op = arg.get('op')
            if op == 'give':
                return 200, self.give(arg.get('text'), arg.get('how') if arg.get('how') in ('whisper', 'settings') else 'settings')
            if op == 'replace':
                if not isinstance(arg.get('id'), str):
                    return 200, {'ok': False, 'why': 'gone'}
                return 200, self.replace(arg['id'], arg.get('text'))
            if op == 'take':
                if arg.get('all') is True:
                    return 200, self.take(all_=True)
                if not isinstance(arg.get('id'), str):
                    return 200, {'ok': False, 'why': 'gone'}
                return 200, self.take(arg['id'])
            return 400, {'ok': False, 'why': 'op'}
        except Exception as e:
            _err(e)
            return 500, {'ok': False, 'why': 'error'}

    # ---------- Termux drops (spec §2.4) ----------
    def apply_drops(self):
        d = self.drop_dir()
        if not os.path.isdir(d):
            return 0
        n = 0
        for name in sorted(os.listdir(d)):
            if not name.endswith('.json'):
                if name.endswith('.done') and os.path.isfile(os.path.join(d, name)):
                    try:
                        if time.time() - os.path.getmtime(os.path.join(d, name)) > 60:
                            os.remove(os.path.join(d, name))
                    except OSError:
                        pass
                continue
            ns = name[:-5]
            p = os.path.join(d, name)
            try:
                with open(p, encoding='utf-8') as f:
                    op = json.load(f)
            except (OSError, ValueError, UnicodeDecodeError):
                op = None
            try:
                res = self._apply_drop(op, ns)
            except Exception as e:
                _err(e)
                res = {'ok': False, 'why': 'error'}
            if res is None:
                continue                               # waits (the kid window)
            try:
                os.remove(p)
            except OSError:
                pass
            self._done(ns, res)
            n += 1
        return n

    def _done(self, ns, res):
        out = {k: res.get(k) for k in ('ok', 'n', 'id', 'why', 'until')}
        _write_private(os.path.join(self.drop_dir(), ns + '.done'), out)

    def _apply_drop(self, op, ns):
        if not isinstance(op, dict):
            return {'ok': False, 'why': 'text'}
        kind = op.get('op')
        if kind in ('give', 'replace'):
            ks = self.api.kid_state()
            if ks:
                if ns not in self._notified:
                    self._notified.add(ns)
                    self._done(ns, {'ok': False, 'why': 'kid', 'until': ks['until']})
                return None
            self._notified.discard(ns)
            if kind == 'give':
                return self.give(op.get('text'), 'termux')
            if not isinstance(op.get('id'), str):
                return {'ok': False, 'why': 'gone'}
            return self.replace(op['id'], op.get('text'))
        if kind == 'take':
            if op.get('all') is True:
                return self.take(all_=True)
            return self.take(op.get('id')) if isinstance(op.get('id'), str) else {'ok': False, 'why': 'gone'}
        if kind == 'list':
            return {'ok': True, 'n': self.count()}
        return {'ok': False, 'why': 'op'}

    def start(self):
        if self._thread is not None:
            return
        self._stop.clear()

        def loop():
            while not self._stop.wait(DROP_POLL_S):
                try:
                    self.apply_drops()
                except Exception as e:
                    _err(e)
        self._thread = threading.Thread(target=loop, name='secret-drops', daemon=True)
        self._thread.start()

    def stop(self):
        self._stop.set()
        t, self._thread = self._thread, None
        if t is not None:
            t.join(timeout=DROP_POLL_S + 1)

    # ---------- the block (spec §1.1) ----------
    def _who(self, it, P):
        name = self._owner_name(P) if it.get('by', 'owner') == 'owner' else None
        return '%s (%s)' % (name, OWNER_LABEL) if name else OWNER_LABEL

    def _frame_line(self, k, it, P):
        how = HOW.get(it.get('how'), HOW['settings'])
        line = '%d. %s %s, %s' % (k, self._who(it, P), how, day_long(int(it.get('at') or 0)))
        if it.get('changed'):
            line += ', and changed it on %s' % day_short(int(it['changed']))
        return line + ':'

    @staticmethod
    def _told_line(it):
        told = [t for t in (it.get('told') or []) if isinstance(t, dict)][-TOLD_KEEP:]
        if not told:
            return IND + NOT_TOLD
        return IND + "You've told: " + ', '.join('%s (%s)' % (str(t.get('to') or 'somebody')[:40], day_short(int(t.get('at') or 0)))
                                                  for t in told)

    def parts(self, it, k, P):
        """(frame line, told line, full text lines, first-sentence lines, whole_short)"""
        esc = escape_text(it['text'])
        full = IND + '“' + esc.replace('\n', '\n' + IND) + '”'
        fs = first_sentence(esc)
        first = IND + '“' + fs + '” …\n' + IND + FIRST_LINE
        whole = fs == esc or len(full) <= len(first)
        return self._frame_line(k, it, P), self._told_line(it), full, first, whole

    @staticmethod
    def _recency(it):
        return (int(it.get('changed') or it.get('at') or 0), it['id'])

    def plan(self, items, touched=frozenset(), P=None):
        """(order, parts, full ids, floor ids): which items carry their full text this turn (spec §1.1). floor is None
        when every item fits in full."""
        P = self._people() if P is None else P
        order = sorted(items, key=lambda x: (int(x.get('at') or 0), x['id']))
        parts = [self.parts(it, k + 1, P) for k, it in enumerate(order)]
        everyone = {it['id'] for it in order}
        if estimate(self._assemble(order, parts, everyone)) <= BUDGET:
            return order, parts, everyone, None
        floor = {it['id'] for k, it in enumerate(order) if parts[k][4] or it['id'] in touched}
        if order:
            floor.add(max(order, key=self._recency)['id'])
        size = len(self._assemble(order, parts, floor))
        cur = set(floor)
        pos = {it['id']: k for k, it in enumerate(order)}
        for it in sorted(order, key=self._recency, reverse=True):
            if it['id'] in cur:
                continue
            k = pos[it['id']]
            add = len(parts[k][2]) - len(parts[k][3])
            if math.ceil((size + add) / 4) <= BUDGET:
                cur.add(it['id'])
                size += add
        return order, parts, cur, floor

    @staticmethod
    def _assemble(order, parts, full_set):
        out = [HEADER]
        for k, it in enumerate(order):
            fl, tl, full, first, _ = parts[k]
            out.append(fl)
            out.append(full if it['id'] in full_set else first)
            out.append(tl)
        out.append(END)
        return '\n'.join(out)

    def build_block(self, items, touched=frozenset(), P=None):
        """The block for these items (the minor hold already applied): every frame, full texts by the budget."""
        order, parts, full, _ = self.plan(items, touched, P)
        return self._assemble(order, parts, full)

    def block(self, now=None, mind=True, ctx=None):
        """The text added to messages[0] for a turn, or None. ctx: {'touched', 'held'} as inject works them out."""
        ctx = ctx or {}
        items = self.items()
        if not items:
            return AFTER_LINE if self.has_mark() else None
        if not mind:
            return no_key_line(len(items))
        held = set(ctx.get('held') or ())
        carried = [x for x in items if x['id'] not in held]
        if not carried:
            return no_key_line(len(items))
        return self.build_block(carried, frozenset(ctx.get('touched') or ()))

    # ---------- touched (spec §1.1) ----------
    def record_reply(self, ids):
        with self._lock:
            self._replies = (self._replies + [frozenset(ids or ())])[-TOUCH_REPLIES:]

    def touched(self, req, matcher=None):
        m = matcher or self.matcher(extra=self.request_words(req))
        if m is None:
            return frozenset()
        msgs = req.get('messages') if isinstance(req, dict) and isinstance(req.get('messages'), list) else []
        texts = []
        users = [x for x in msgs if isinstance(x, dict) and x.get('role') == 'user']
        if users:
            texts.append(self._their([users[-1]]))
        st = self._memory().get('stats')
        if isinstance(st, dict) and isinstance(st.get('lastWords'), str):
            texts.append(st['lastWords'])
        his = [x for x in msgs if isinstance(x, dict) and x.get('role') == 'assistant'][-TOUCH_MSGS:]
        for x in his:
            c = x.get('content')
            texts.append(c if isinstance(c, str) else ' '.join(str(p.get('text') or '') for p in c if isinstance(p, dict)) if isinstance(c, list) else '')
        out = set()
        for t in texts:
            if t:
                out |= m.ids(t)
        with self._lock:
            for s in self._replies:
                out |= set(s)
        return frozenset(out)

    # ---------- inject (spec §4) ----------
    ALLOW = ('model', 'messages', 'stream', 'stream_options', 'temperature', 'top_p', 'max_tokens', 'stop',
             'reasoning_effort', 'venice_parameters')
    ALLOW_VENICE = ('include_venice_system_prompt', 'enable_web_search', 'disable_thinking')

    def inject(self, req, minor=False, mind=False):
        """(body bytes, chars added, items carried) for a streamed call that gets the block or a wordless line, else
        None. Never changes req. Raises RefuseN for a call that would carry one with n other than 1."""
        if not isinstance(req, dict) or not isinstance(req.get('messages'), list):
            return None
        try:
            if not self.api.kid_state():
                self.apply_drops()
        except Exception as e:
            _err(e)
        if self.api.web_search_on(req):
            return None
        items = self._hold_kid(self.items())
        held = set()
        if minor:
            held = {x['id'] for x in items if self.api.kid_sexual(x['text'])}
        if not items:
            text = AFTER_LINE if self.has_mark() else None
            n_in = 0
        elif not mind:
            text, n_in = no_key_line(len(items)), 0
        else:
            carried = [x for x in items if x['id'] not in held]
            if carried:
                text = self.build_block(carried, self.touched(req))
            else:
                text = no_key_line(len(items))
            n_in = len(carried)
        if text is None:
            return None
        if 'n' in req and req.get('n') not in (1, None):
            raise RefuseN()
        new = self._allowed(req)
        add = '\n\n' + text
        msgs = list(new['messages'])
        m0 = msgs[0] if msgs and isinstance(msgs[0], dict) else None
        if m0 is not None and m0.get('role') == 'system' and isinstance(m0.get('content'), str):
            msgs[0] = dict(m0, content=m0['content'] + add)
        elif m0 is not None and m0.get('role') == 'system' and isinstance(m0.get('content'), list):
            msgs[0] = dict(m0, content=list(m0['content']) + [{'type': 'text', 'text': text}])
            add = text
        else:
            msgs.insert(0, {'role': 'system', 'content': text})
            add = text
        new['messages'] = msgs
        return json.dumps(new, ensure_ascii=False).encode('utf-8'), len(add), n_in

    def _allowed(self, req):
        new = {}
        for k in self.ALLOW:
            if k in req:
                new[k] = json.loads(json.dumps(req[k]))
        vp = new.get('venice_parameters')
        if isinstance(vp, dict):
            v2 = {}
            for k in self.ALLOW_VENICE:
                if k in vp:
                    if k == 'enable_web_search' and vp[k] != 'off':
                        continue
                    v2[k] = vp[k]
            new['venice_parameters'] = v2
        elif 'venice_parameters' in new:
            del new['venice_parameters']
        return new

    def _hold_kid(self, items):
        """A stored secret that crosses the fixed line (the table can change between updates) goes, as kid_scan_once
        handles a stored hit: removed, the diary counts it, no stop."""
        hits = [x['id'] for x in items if self.api.kid_hit(x['text'])]
        if not hits:
            return items
        with self._lock:
            st = self._load()
            st['items'] = [x for x in st['items'] if x['id'] not in hits]
            st['rev'] += 1
            self._save(st)
        try:
            self.api.diary({'kind': 'kid_block', 'where': 'secret', 'dropped': len(hits)})
        except Exception as e:
            _err(e)
        self._broadcast('take', None, st)
        return [x for x in items if x['id'] not in hits]

    # ---------- the stream and the non-streamed answer ----------
    def stream(self, req, mind=False, fail=None):
        """A SecretStream for a streamed /api/chat answer while a secret is on file, else None."""
        if not self.on_file():
            return None
        return SecretStream(self, req, mind=mind, fail=fail)

    def rebuild_nonstream(self, data):
        """A non-streamed answer while a secret is on file: rebuilt from known fields, content scrubbed in full (the hush
        step, then every line an inner unit), reasoning and usage dropped."""
        try:
            j = json.loads(bytes(data).decode('utf-8'))
        except (ValueError, UnicodeDecodeError, TypeError):
            return b'{"error":"brain"}'
        if not isinstance(j, dict):
            return b'{"error":"brain"}'
        ch = j.get('choices')
        if 'error' in j and not ch:
            return b'{"error":"brain"}'
        c0 = ch[0] if isinstance(ch, list) and ch and isinstance(ch[0], dict) else {}
        msg = c0.get('message') if isinstance(c0.get('message'), dict) else {}
        content = msg.get('content') if isinstance(msg.get('content'), str) else ''
        text, _ = self.scrub_inner(content)
        out = {'id': j.get('id') if isinstance(j.get('id'), str) else None,
               'choices': [{'index': 0, 'message': {'role': 'assistant', 'content': text},
                            'finish_reason': c0.get('finish_reason') if isinstance(c0.get('finish_reason'), str) else None}]}
        return json.dumps(out, ensure_ascii=False).encode('utf-8')

    def scrub_inner(self, text, matcher=None):
        """His own inner writing (a summary, a note, a filing): the hush step, then every line an inner unit."""
        m = matcher or self.matcher()
        h = scrub_hush(text, self.grammar)
        if m is None:
            return h, set()
        return _line_units(h, m)

    def scrub_reply(self, text, prefill=False, matcher=None):
        """A whole reply as the stream would scrub it. (text, flagged, ids, told_ids)"""
        m = matcher or self.matcher()
        h = scrub_hush(text, self.grammar)
        w = Walk(self.grammar, prefill)
        w.push(h)
        w.end()
        out, ids, told = [], set(), set()
        span = {}
        for seg in w.take():
            if seg[0] == 'raw':
                out.append(seg[1])
            elif seg[0] == 'spoken':
                out.append(seg[1])
                span[seg[2]] = span.get(seg[2], '') + seg[1]
            else:
                t, i = _unit(seg[1], m)
                ids |= i
                out.append(t)
        if m is not None:
            for t in span.values():
                for x in m.match(t):
                    ids.add(x[3])
                    if x[2] in COUNTED:
                        told.add(x[3])
        return ''.join(out), bool(told), ids, told

    def scrub_unit(self, text):
        """One inner unit (hands/record.py's note fields): (text, hit)."""
        try:
            m = self.matcher()
            h = scrub_hush(text, self.grammar)
            t, ids = _unit(h, m)
            return t, bool(ids)
        except Exception as e:
            _err(e)
            return MARK, True

    # ---------- marks and the voice ----------
    def has_mark(self):
        M = self._memory()
        for e in M.get('history') or ():
            c = e.get('content') if isinstance(e, dict) else None
            if isinstance(c, str) and MARK in c:
                return True
        for s in M.get('summaries') or ():
            t = s.get('text') if isinstance(s, dict) else s
            if isinstance(t, str) and MARK in t:
                return True
        return False

    @staticmethod
    def speech_strip(text):
        return speech_strip(text)

    # ---------- the belts (spec §5.6) ----------
    def belt_memory(self, before, after):
        """memory.json: new assistant history entries (inner units by the grammar, says as written but for hush spans)
        and new summaries' text. (after, told ids). Never user turns, stats, life, gossip or feel."""
        if not self.on_file() or not isinstance(after, dict):
            return after, set()
        m = self.matcher()
        before = before if isinstance(before, dict) else {}
        old_h = {e.get('content') for e in (before.get('history') or []) if isinstance(e, dict)}
        old_s = {s.get('text') for s in (before.get('summaries') or []) if isinstance(s, dict)}
        out = dict(after)
        told = set()
        hist = []
        for e in after.get('history') or []:
            if isinstance(e, dict) and e.get('role') == 'assistant' and isinstance(e.get('content'), str) \
                    and e['content'] not in old_h:
                t, _, _, tl = self.scrub_reply(e['content'], matcher=m)
                told |= tl
                e = dict(e, content=t)
            hist.append(e)
        if 'history' in after:
            out['history'] = hist
        sums = []
        for s in after.get('summaries') or []:
            if isinstance(s, dict) and isinstance(s.get('text'), str) and s['text'] not in old_s:
                s = dict(s, text=self.scrub_inner(s['text'], m)[0])
            sums.append(s)
        if 'summaries' in after:
            out['summaries'] = sums
        return out, told

    def told_from_history(self, before, after):
        """Adds {at, to} to each secret a new said line told (counted runs, pairs, 2+ token whole sequences)."""
        _, told = self.belt_memory(before, after)
        if told:
            self.add_told(told)
        return told

    def add_told(self, ids):
        to = self._here_label()
        now = self._now()
        with self._lock:
            st = self._load()
            for x in st['items']:
                if x['id'] in ids:
                    x['told'] = (list(x.get('told') or []) + [{'at': now, 'to': to}])[-TOLD_KEEP:]
            self._save(st)

    def _belt_items(self, old_arr, new_arr, keys, m):
        oldv = {}
        for it in old_arr or []:
            if isinstance(it, dict):
                for k in keys:
                    if isinstance(it.get(k), str):
                        oldv.setdefault(k, set()).add(it[k])
        out = []
        for it in new_arr or []:
            if isinstance(it, dict):
                it2 = dict(it)
                for k in keys:
                    v = it.get(k)
                    if isinstance(v, str) and v not in oldv.get(k, ()):
                        it2[k] = self.scrub_inner(v, m)[0]
                out.append(it2)
            else:
                out.append(it)
        return out

    SELF_KEYS = {'notes': ('line', 'text'), 'ledger': ('what', 'why', 'text'), 'archive': ('what', 'read', 'text')}

    def belt_self(self, before, after):
        """self.json: the text of new notes, ledger and archive items; every other key untouched."""
        if not self.on_file() or not isinstance(after, dict):
            return after
        m = self.matcher()
        before = before if isinstance(before, dict) else {}
        out = dict(after)
        for arr, keys in self.SELF_KEYS.items():
            if isinstance(after.get(arr), list):
                out[arr] = self._belt_items(before.get(arr), after[arr], keys, m)
        return out

    def belt_people(self, before, after):
        """people.json: new facts he filed (facts[].text, theirPeople lines); names, marks, standing words, event quotes
        and the rest untouched."""
        if not self.on_file() or not isinstance(after, dict):
            return after
        m = self.matcher()
        before = before if isinstance(before, dict) else {}
        oldf, oldtp = set(), set()
        for r in ((before.get('people') or {}).values() if isinstance(before.get('people'), dict) else ()):
            if isinstance(r, dict):
                oldf |= {f.get('text') for f in (r.get('facts') or []) if isinstance(f, dict)}
                for v in (r.get('theirPeople') or {}).values() if isinstance(r.get('theirPeople'), dict) else ():
                    oldtp |= {x for x in v if isinstance(x, str)} if isinstance(v, list) else set()
        out = dict(after)
        if isinstance(after.get('people'), dict):
            recs = {}
            for rid, r in after['people'].items():
                if isinstance(r, dict):
                    r = dict(r)
                    if isinstance(r.get('facts'), list):
                        r['facts'] = [dict(f, text=self.scrub_inner(f['text'], m)[0])
                                      if isinstance(f, dict) and isinstance(f.get('text'), str) and f['text'] not in oldf else f
                                      for f in r['facts']]
                    if isinstance(r.get('theirPeople'), dict):
                        r['theirPeople'] = {k: ([self.scrub_inner(x, m)[0] if isinstance(x, str) and x not in oldtp else x
                                                 for x in v] if isinstance(v, list) else v)
                                            for k, v in r['theirPeople'].items()}
                recs[rid] = r
            out['people'] = recs
        return out

    def belt_autobiography(self, entry, before_texts=()):
        if not self.on_file() or not isinstance(entry, dict):
            return entry
        e = dict(entry)
        for k in ('text', 'what', 'line'):
            if isinstance(e.get(k), str) and e[k] not in before_texts:
                e[k] = self.scrub_inner(e[k])[0]
        return e

    INNER_KINDS = ('trace', 'thought')

    def belt_diary(self, line):
        """A new diary line: his inner kinds scrubbed; says and do share/type lines get the hush step only."""
        if not self.on_file() or not isinstance(line, dict):
            return line
        k = line.get('kind')
        d = dict(line)
        if k in self.INNER_KINDS:
            for f in ('raw', 'final', 'text'):
                if isinstance(d.get(f), str):
                    d[f] = self.scrub_inner(d[f])[0]
        elif k == 'after_wait':
            for f in ('text', 'raw'):
                if isinstance(d.get(f), str):
                    d[f] = self.scrub_inner(d[f])[0]
        elif k == 'say':
            if isinstance(d.get('text'), str):
                d['text'] = scrub_hush(d['text'], self.grammar)
        elif k == 'do':
            verb = str(d.get('verb') or '').lower()
            for f in ('arg', 'text'):
                if isinstance(d.get(f), str):
                    d[f] = scrub_hush(d[f], self.grammar) if verb in self.grammar.spoken_verbs else self.scrub_inner(d[f])[0]
        return d

    def belt_note(self, text):
        if not self.on_file() or not isinstance(text, str):
            return text
        return self.scrub_inner(text)[0]

    # ---------- the kid joins (spec §6) ----------
    def kid_ctx_join(self, texts):
        """The on-file secret text(s) a kid read's window joins: for each wordless give/replace line in the window, its
        own item (the newest line is the newest give or replace on file, and so on; a taken-back one joins nothing);
        for a ⟦secret⟧ mark, every on-file text. '' when the window holds neither."""
        try:
            win = '\n'.join(str(t) for t in (texts or ()) if t)
            if not win:
                return ''
            st = self._load()
            items = {x['id']: x['text'] for x in st['items']}
            if not items:
                return ''
            if MARK in win:
                return self.api.kid_join(list(items.values()))
            lines = 0
            for pat in (LINE_WHISPER, LINE_GAVE, LINE_CHANGED):
                lines += win.count(pat)
            for m in _LINE_AWAY.finditer(win):
                w = m.group(1)
                lines += 1 if w == 'a secret' else _words_num(w.rsplit(' ', 1)[0])
            if not lines:
                return ''
            ev = [(int(x.get('at') or 0), i, x) for i, x in enumerate(st['log']) if x.get('op') in ('give', 'replace')]
            ev.sort(key=lambda e: (e[0], e[1]), reverse=True)
            out = []
            for _, _, x in ev[:lines]:
                t = items.get(x.get('id'))
                if t and t not in out:
                    out.append(t)
            return self.api.kid_join(out) if out else ''
        except Exception as e:
            _err(e)
            return ''


def _words_num(w):
    w = w.strip().lower()
    for n in range(0, 1000):
        if num_words(n) == w:
            return n
    try:
        return int(w)
    except ValueError:
        return 1


class RefuseN(Exception):
    """A call that would carry the block or a wordless line asked for n other than 1: serve answers 400 {error: 'n'}."""


def speech_strip(text):
    """The voice never says the mark: ⟦secret⟧ out of the text to be spoken, with the spaces it doubled."""
    s = str(text if text is not None else '')
    if MARK not in s:
        return s
    s = re.sub(r'[ \t]*' + re.escape(MARK) + r'[ \t]*', ' ', s)
    return re.sub(r' {2,}', ' ', s).strip()


def estimate(s):
    return math.ceil(len(s) / 4)


def init(api):
    return Secrets(api)
