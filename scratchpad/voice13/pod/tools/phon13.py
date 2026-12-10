"""Phone-voice phonemes for a list of texts (piper venv; -I). Copies app/js/piper.js phonemize() + ids() exactly:
clause split on /([.!?,:;]+|…)/, espeak-ng 'en-us' IPA per clause (Piper 1.x espeakbridge, the phonemizer the phone's
voice is trained with), language-switch flags removed, the terminator's last mark appended ('…' -> '.'), a space after
, : ;, NFD codepoints, a new sentence after . ! ?; no vowel clusters (the phone voice config has none). A unit whose
codepoint has no id in Piper's default phoneme_id_map is dropped, as piper.js ids() drops it.
Each unit gets: kind (ph | stress | len | space | punct), stress (1/2 on the vowel after a primary/secondary mark),
word (index into the clause-ordered word list; espeak word groups mapped to the text's words; 'word_map' says if exact).
Usage: phon13.py IN.json OUT.json   IN = {"key": "text", ...}"""
import json, re, sys, unicodedata
from piper import espeakbridge
from piper.phonemize_espeak import ESPEAK_DATA_DIR
from piper.phoneme_ids import DEFAULT_PHONEME_ID_MAP as MAP
espeakbridge.initialize(str(ESPEAK_DATA_DIR)); espeakbridge.set_voice('en-us')
CLAUSE = re.compile(r'([.!?,:;]+|…)')
VOW = set('aeiouyɑɐɒæɛɜɝɚəɘɪɨʊʉʌɔøœɤɯɵʏᵻ')


def ipa(words):
    return ' '.join(p for p, _, _ in espeakbridge.get_phonemes(words)).strip()


def phonemize(text):
    parts = CLAUSE.split(re.sub(r'\s+', ' ', str(text)).strip())
    sents, cur, words, wmap_exact = [], [], [], True
    for i in range(0, len(parts), 2):
        wtxt = parts[i].strip(); term = parts[i + 1] if i + 1 < len(parts) else ''
        t = '.' if term == '…' else term[-1:]
        if not wtxt and not term: continue
        ph = re.sub(r'\([^)]+\)', '', ipa(wtxt)) if wtxt else ''
        if not ph and not t: continue
        cw = re.findall(r"[A-Za-z0-9']+", wtxt); groups = [g for g in ph.split(' ') if g]
        base = len(words); words += cw
        if len(groups) == len(cw): gw = list(range(base, base + len(cw)))
        else:
            wmap_exact = False
            gw = [base + min(len(cw) - 1, int(k * len(cw) / max(1, len(groups)))) for k in range(len(groups))] if cw else [None] * len(groups)
        g = 0; prev_space = True
        for ch in unicodedata.normalize('NFD', ph):
            if ch == ' ':
                g += 1; u = {'ph': ' ', 'kind': 'space', 'word': None}
            else:
                u = {'ph': ch, 'kind': 'stress' if ch in 'ˈˌ' else ('len' if ch == 'ː' else 'ph'), 'word': gw[g] if g < len(gw) else None}
            cur.append(u)
        for ch in unicodedata.normalize('NFD', t + (' ' if t and t in ',:;' else '')):
            cur.append({'ph': ch, 'kind': 'space' if ch == ' ' else 'punct', 'word': None})
        if t and t in '.!?':
            sents.append(cur); cur = []
    if cur: sents.append(cur)
    out = []
    for si, s in enumerate(sents):
        s = [u for u in s if u['ph'] in MAP]
        if not any(u['ph'].strip() for u in s): continue
        pend = 0
        for u in s:
            u['stress'] = 0; u['sent'] = si
            if u['kind'] == 'stress': pend = 1 if u['ph'] == 'ˈ' else 2
            elif u['kind'] == 'ph' and u['ph'] in VOW and pend: u['stress'] = pend; pend = 0
        out += s
    return {'units': out, 'words': words, 'word_map': 'exact' if wmap_exact else 'approx',
            'ids_check': sum(len(MAP[u['ph']]) for u in out)}


if __name__ == '__main__':
    IN = json.load(open(sys.argv[1]))
    json.dump({k: phonemize(v) for k, v in IN.items()}, open(sys.argv[2], 'w'), ensure_ascii=False, indent=0)
    print('PHON13-DONE', len(IN), flush=True)
