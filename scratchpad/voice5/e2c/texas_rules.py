"""texas_rules.py: the Python twin of texas_rules.mjs (subtle rural East Texas vowel rules for Taylor's voice), for
dataset work. It must give byte-for-byte the same output as the JS module: test_rules.py runs both on the same test
set and compares. See texas_rules.mjs for the rule list and the reasons; the code below mirrors it line for line.

    from texas_rules import texas, texas_log, PRESETS
    texas('aɪ tˈoʊld hˌɪm', 'R2')  ->  'aː tˈoʊld hˌɪm'
"""

GOOSE_SYM = 'ɨː'   # nearest supported stand-in for [ʉː]; chosen by the formant/ASR probe (probe/)
GOAT_SYM = 'əʊ'

PRESETS = {
    'std': [],
    'rwA': ['PRICE', 'PINPEN'],
    'R1': ['PRICE', 'PINPEN', 'MOUTH', 'GOAT', 'GOOSE'],
    'R2': ['PRICE', 'PINPEN', 'MOUTH', 'GOAT', 'GOOSE', 'FACE'],
    'R3': ['PRICE', 'PINPEN', 'MOUTH', 'GOAT', 'GOOSE', 'FACE', 'PRICE_VL'],
    'R4': ['PRICE', 'PINPEN', 'MOUTH', 'GOAT', 'GOOSE', 'FACE', 'DRAWL'],
}

SEP = set(' \t\n;:,.!?—…"()“”«»¡¿|')
PHRASE_END = set(';:,.!?—…|')
STRESS = {'ˈ', 'ˌ'}
VOICELESS = set('ptkfθsʃhçxʧ')
VOWEL = set('aeiouæɐɑɒɔəɚɛɜɪʊʌᵻᵊyøœɨɯɤAIOQWY')
PRICE_VL_WORDS = {'laɪk', 'laɪks', 'ɹaɪt', 'ɔːlɹaɪt', 'naɪt', 'naɪts', 'tənaɪt'}
NO_DRAWL = {'aɪ', 'maɪ', 'miː', 'mi', 'juː', 'jʊ', 'jɐ', 'jə', 'jɚ', 'hiː', 'hɪm', 'ɪm', 'hɜː', 'ʃiː', 'ɪt',
            'ɪts', 'wiː', 'ʌs', 'ðeɪ', 'ðɛm', 'ðəm', 'ɛm', 'əm', 'ðə', 'ɐ', 'ə', 'eɪ', 'ɐn', 'æn', 'ən', 'tʊ', 'tə', 'tuː', 'ɔn',
            'ɑːn', 'ɪn', 'æt', 'ɐt', 'ɔf', 'ʌv', 'ɐv', 'ɪz', 'æz', 'wʌz', 'bɪn', 'hæz', 'hæd', 'dʌz', 'ɑːɹ', 'ɚ'}


def _strip(w):
    return ''.join(c for c in w if c not in STRESS)


def _at(w, i):
    return w[i] if 0 <= i < len(w) else None


def _word(w, rules, phrase_final):
    key = _strip(w)
    fired = []
    on = rules.__contains__
    out = []
    i = 0
    while i < len(w):                                   # PRICE (+ PRICE_VL)
        if on('PRICE') and w[i] == 'a' and _at(w, i + 1) == 'ɪ':
            j = i + 2
            while j < len(w) and w[j] in STRESS:
                j += 1
            nxt = w[j] if j < len(w) else None
            vl = nxt is not None and nxt in VOICELESS
            if not vl or (on('PRICE_VL') and key in PRICE_VL_WORDS):
                out += ['a', 'ː']; fired.append('PRICE_VL' if vl else 'PRICE'); i += 2; continue
        out.append(w[i]); i += 1
    w, out = out, []
    i = 0
    while i < len(w):                                   # PINPEN, MOUTH, GOAT, GOOSE, FACE
        c, n1, n2 = w[i], _at(w, i + 1), _at(w, i + 2)
        stressed = i > 0 and w[i - 1] in STRESS
        if on('PINPEN') and c == 'ɛ' and n1 in ('n', 'm'):
            out.append('ɪ'); fired.append('PINPEN'); i += 1; continue
        if on('MOUTH') and c == 'a' and n1 == 'ʊ':
            out += ['æ', 'ʊ']; fired.append('MOUTH'); i += 2; continue
        if on('GOAT') and stressed and c == 'o' and n1 == 'ʊ' and n2 != 'l':
            out += list(GOAT_SYM); fired.append('GOAT'); i += 2; continue
        if on('GOOSE') and stressed and c == 'u' and n1 == 'ː' and n2 != 'l':
            out += list(GOOSE_SYM); fired.append('GOOSE'); i += 2; continue
        if on('FACE') and stressed and c == 'e' and n1 == 'ɪ' and n2 != 'l':
            out += ['ɛ', 'ɪ']; fired.append('FACE'); i += 2; continue
        out.append(c); i += 1
    w = out
    if on('DRAWL') and phrase_final and key not in NO_DRAWL:      # DRAWL
        p = len(w) - 1 - w[::-1].index('ˈ') if 'ˈ' in w else -1
        if p >= 0 and p + 1 < len(w) and w[p + 1] in VOWEL:
            e = p + 1
            while e < len(w) and (w[e] in VOWEL or w[e] == 'ː'):
                e += 1
            if 'ː' not in w[p + 1:e]:
                w = w[:p + 2] + ['ː'] + w[p + 2:]; fired.append('DRAWL')
    return w, fired


def texas_log(ph, rules='R2'):
    """phonemes (str) -> (out str, log [{i, before, after, rules}]). rules: a preset name or a list of rule names."""
    rs = rules if isinstance(rules, (list, tuple)) else PRESETS.get(rules)
    if rs is None:
        raise ValueError('unknown preset ' + str(rules))
    toks = []                                           # [is_sep, [chars]] runs
    for c in str(ph):
        is_sep = c in SEP
        if toks and toks[-1][0] == is_sep:
            toks[-1][1].append(c)
        else:
            toks.append([is_sep, [c]])
    log, wi = [], 0
    for t in range(len(toks)):
        if toks[t][0]:
            continue
        after = toks[t + 1] if t + 1 < len(toks) else None
        phrase_final = after is None or any(c in PHRASE_END for c in after[1]) or t + 2 >= len(toks)
        nw, fired = _word(toks[t][1], rs, phrase_final)
        if fired:
            log.append({'i': wi, 'before': ''.join(toks[t][1]), 'after': ''.join(nw), 'rules': fired})
        toks[t][1] = nw
        wi += 1
    return ''.join(''.join(cs) for _, cs in toks), log


def texas(ph, rules='R2'):
    return texas_log(ph, rules)[0]
