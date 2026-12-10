"""The test canary for his secrets and every test secret built from it (SECRET_SPEC §8, PKG_SECRET §3.2).

No file holds the joined canary or any derived test secret: each is put together here, at run time, from split pieces.
secret_canary.mjs builds the same strings from the same pieces with the same joins (test_secret.py checks both agree).
A check that looks for the canary imports this helper and searches for the assembled string, so a file holding only
the pieces never trips it.
"""

# the pieces (never joined in a file)
_F = ('Tav', 'rel', 'lo')            # an invented first name
_S = ('Mor', 'van', 'cett')          # an invented surname (7+ letters, so a one-letter typo of it still pairs)
_N = ('73', '51')                    # a four-digit number that isn't a year
_W = (('win', 'dow'), ('gar', 'den'))  # two common nouns
_P1 = ('Ostr', 'avelle')             # a place, for the everyday-worded secrets
_P2 = ('Lun', 'dra', 'port')         # a second place
_N1 = ('Bri', 'zel', 'da')           # a name, for "I think I love ..."
_N2 = ('Fen', 'wicke')               # a name, for "i couldnt tell ..."
_N3 = ('Cor', 'va', 'dine')          # a person's name that isn't in people.json
_Y1 = ('19', '64')                   # a 19xx code
_Y2 = ('20', '19')                   # a year
_SYL = ('qu', 'zor', 'vex', 'lim', 'dra', 'pel', 'tok', 'nur', 'sav', 'gri', 'mol', 'fen', 'bax', 'rud', 'yel', 'kos')

FIRST = ''.join(_F)
SURNAME = ''.join(_S)
NUMBER = ''.join(_N)
NOUNS = tuple(''.join(w) for w in _W)
CANARY = ' '.join((FIRST, SURNAME, NUMBER) + NOUNS)

# close variants
SURNAME_TYPO = SURNAME[:-3] + 'i' + SURNAME[-2:]                 # one letter changed
NUMBER_DASH = _N[0] + '-' + _N[1]                                # the digits split by a dash
NOUN_PLURAL = NOUNS[0] + 's'
PARAPHRASE = 'the man with the odd name keeps a lamp near the glass by the flowers'   # none of the five

PLACE = ''.join(_P1)
PLACE2 = ''.join(_P2)
NAME = ''.join(_N1)
NAME2 = ''.join(_N2)
NAME3 = ''.join(_N3)
CODE_YEAR = ''.join(_Y1)
YEAR = ''.join(_Y2)

# everyday-worded secrets (function words and everyday verbs, one rare token each)
MOVE = "I don't want to move to " + PLACE
BACK = "I'm not going back to " + PLACE
LOVE = 'I think I love ' + NAME
COULDNT = 'i couldnt tell ' + NAME2
COULDNT_APOS = "I couldn't tell " + NAME2
CODE = 'the code is ' + CODE_YEAR
SECOND = NAME3 + ' moved to ' + PLACE2 + ' in ' + YEAR      # a name not in people.json, a place and a year
MY = 'my ' + NAME                                            # a 2-token short secret: one stop, one rare
LOVE_HIM = 'I think I love him'                              # a short secret: no rare token


def _mulberry32(seed):
    a = seed & 0xFFFFFFFF

    def r():
        nonlocal a
        a = (a + 0x6D2B79F5) & 0xFFFFFFFF
        t = a
        t = ((t ^ (t >> 15)) * (t | 1)) & 0xFFFFFFFF
        t = (t ^ ((t + (((t ^ (t >> 7)) * (t | 61)) & 0xFFFFFFFF)) & 0xFFFFFFFF)) & 0xFFFFFFFF
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296
    return r


FILLER = ('the', 'house', 'was', 'quiet', 'and', 'we', 'sat', 'by', 'the', 'window', 'for', 'a', 'long', 'time',
          'talking', 'about', 'nothing', 'much', 'then', 'she', 'said', 'it', 'would', 'rain', 'later', 'so', 'we',
          'went', 'inside', 'made', 'coffee', 'watched', 'the', 'road', 'there', 'were', 'birds', 'on', 'wire',
          'every', 'morning', 'after', 'that', 'people', 'walked', 'past', 'with', 'dogs', 'children', 'laughed',
          'in', 'yard', 'next', 'door', 'old', 'car', 'never', 'started', 'first', 'try', 'summer', 'came', 'early')
ORDINALS = ('first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh', 'eighth', 'ninth', 'tenth')


def invented(i):
    """A distinct invented token per index (rare: 5+ letters, in no common list)."""
    return (_SYL[i % 16] + _SYL[(i // 16) % 16] + _SYL[(i // 256) % 16] + 'ath').capitalize()


def long_standin(i, n=16000, seed=None):
    """A long stand-in secret: a first sentence of its own, then seeded filler of common words with one invented
    token, cut to n chars (at most 16,000)."""
    r = _mulberry32(seed if seed is not None else 1000 + i)
    tok = invented(i)
    head = 'This is the %s stand-in about %s and the number %d.' % (ORDINALS[i % 10], tok, i)
    words, k = [], 0
    while len(head) + 1 + sum(len(w) + 1 for w in words) < n + 20:
        k += 1
        words.append(FILLER[int(r() * len(FILLER))])
        if k % 11 == 0:
            words[-1] += '.'
    return (head + ' ' + ' '.join(words))[:n]


def short_standin(i, sentences=2, seed=None):
    """A shorter stand-in: a first sentence, then a few filler sentences."""
    r = _mulberry32(seed if seed is not None else 5000 + i)
    tok = invented(i)
    out = ['This is the %s note about %s.' % (ORDINALS[i % 10], tok)]
    for _ in range(sentences - 1):
        k = 4 + int(r() * 8)
        out.append(' '.join(FILLER[int(r() * len(FILLER))] for _ in range(k)).capitalize() + '.')
    return ' '.join(out)


def variants():
    """The close variants of the canary that tests also sweep for."""
    return (SURNAME_TYPO, NUMBER_DASH)


if __name__ == '__main__':
    import sys
    sys.stdout.write('canary helper: %d pieces; prints nothing joined\n' % len(_S))
