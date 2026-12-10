"""KidGuard on what his hands touch (FIXED, never a switch): page() over a whole page's words (a marker anywhere and
a sexual word anywhere stops it; a marker alone flags it), kept_line() for what he types, built on serve.py's own
tokenizer and table through ctx (ctx.kid_tokens = serve.kid_tokens, ctx.kid_marks = serve._k_marks, both reading
js/kidguard_words.js), so there is one table. js/kidguard.js kidPage and keptLine are the page side; the shared
vectors in tests/unit/hands/fixtures/kid_hands_vectors.json run on both and must agree.

The year markers are code, here and in kidPage only (never in kid_check, so the talk check's parity stays as it is):
a birth year that makes someone under 18 this year ("born in" / "birth year" / "nacido en" and a year within a few
words), and "class of" this year or later (four digits, or two after an apostrophe). The trigger words are read as
words (leetspeak too), the year as written. The year is the phone's clock (local time); no clock or a bad one is
ctx.now_ms(). Somebody at the phone who said they're under 18 (ctx.minor_here()) counts as a marker.

Answers never carry the words: 'stop', 'flag' or None, and True / False."""
import math
import re
import time

ROUTES = ()

BORN = frozenset(('born', 'birth', 'birthyear', 'dob', 'naci', 'nacio', 'nacido', 'nacida', 'nacidos', 'nacidas',
                  'nacimiento'))
BORN_REACH = 5
CLASS_AHEAD = 12
_Y4 = re.compile(r'[0-9]{4}')
_Y2 = re.compile(r'[0-9]{2}')


def _same(T, i, j):
    return 0 <= j < len(T) and T[j]['sent'] == T[i]['sent']


def year_marker(T, year):
    """A birth year that makes someone under 18 in `year`, or "class of" `year` or later, in the tokens T."""
    for i, t in enumerate(T):
        w = t['word']
        if w in BORN:
            j = i + 1
            while j <= i + BORN_REACH and _same(T, i, j):
                if _Y4.fullmatch(T[j]['raw']):
                    if 0 <= year - int(T[j]['raw']) < 18:
                        return True
                    break
                j += 1
        elif w == 'class' and _same(T, i, i + 1) and T[i + 1]['word'] == 'of' and _same(T, i, i + 2):
            n = T[i + 2]
            c = None
            if _Y4.fullmatch(n['raw']):
                c = int(n['raw'])
            elif _Y2.fullmatch(n['raw']) and n['prev'] == "'":
                c = 2000 + int(n['raw'])
            if c is not None and year <= c <= year + CLASS_AHEAD:
                return True
    return False


def local_year(now_ms):
    """The local year at now_ms, or None when now_ms is not a real time (None, not a number, NaN, out of range)."""
    if isinstance(now_ms, bool) or not isinstance(now_ms, (int, float)):
        return None
    if not math.isfinite(now_ms):
        return None
    try:
        return time.localtime(now_ms / 1000.0).tm_year
    except (OverflowError, OSError, ValueError):
        return None


def page_answer(T, alone, M, S, year, minor=False):
    """The rule over tokens already read: shared by KidGuard.page and the tests that run serve.py directly."""
    if alone:
        return 'stop'
    if not (M or minor or year_marker(T, year)):
        return None
    return 'stop' if S else 'flag'


class KidGuard:
    def __init__(self, ctx):
        self.ctx = ctx

    def page(self, text, now=None):
        """'stop' | 'flag' | None over the whole text (no window, no first slice). now: ms on the phone's clock; None
        or a bad one is ctx.now_ms()."""
        c = self.ctx
        T = c.kid_tokens(text)
        alone, M, S = c.kid_marks(T)
        year = local_year(now)
        if year is None:
            year = local_year(c.now_ms())
        return page_answer(T, alone, M, S, year, minor=bool(c.minor_here()))

    def sexual(self, text):
        alone, M, S = self.ctx.kid_marks(self.ctx.kid_tokens(text))
        return bool(alone or S)

    def kept_line(self, text, flagged):
        """While the session holds a flag, a line of his that reads as sexual is dropped (never rewritten) and the
        caller ends the session with the stop outcome. True: keep it; False: drop it and stop."""
        return not (flagged and self.sexual(text))


def init(ctx):
    return KidGuard(ctx)
