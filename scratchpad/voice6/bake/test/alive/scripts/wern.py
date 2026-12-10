"""WER normaliser copied from voice_pod/moodvoice.py (lines 78-148), unchanged."""
import re, jiwer
ONES = ('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen '
        'seventeen eighteen nineteen').split()
TENS = ['', '', 'twenty', 'thirty', 'forty', 'fifty', 'sixty', 'seventy', 'eighty', 'ninety']
ORD = {'one': 'first', 'two': 'second', 'three': 'third', 'five': 'fifth', 'eight': 'eighth', 'nine': 'ninth',
       'twelve': 'twelfth'}


def n2w(n):
    if n < 20: return ONES[n]
    if n < 100: return TENS[n // 10] + ('' if n % 10 == 0 else ' ' + ONES[n % 10])
    if n < 1000: return ONES[n // 100] + ' hundred' + ('' if n % 100 == 0 else ' ' + n2w(n % 100))
    for div, name in ((10 ** 9, 'billion'), (10 ** 6, 'million'), (1000, 'thousand')):
        if n >= div: return n2w(n // div) + ' ' + name + ('' if n % div == 0 else ' ' + n2w(n % div))


def ordinal(n):
    w = n2w(n).split(); last = w[-1]
    w[-1] = ORD.get(last, last[:-1] + 'ieth' if last.endswith('y') else last + 'th')
    return ' '.join(w)


def _numbers(s):
    s = re.sub(r'(?<=\d),(?=\d{3})', '', s)
    s = re.sub(r'\$(\d+)\.(\d\d)\b', lambda m: f"{n2w(int(m[1]))} dollars {n2w(int(m[2]))} cents", s)
    s = re.sub(r'\$(\d+)\b', lambda m: f"{n2w(int(m[1]))} dollars", s)
    s = re.sub(r'\b(\d{1,2}):00\b', lambda m: f"{n2w(int(m[1]))} o'clock", s)
    s = re.sub(r'\b(\d{1,2}):(\d\d)\b', lambda m: f"{n2w(int(m[1]))} {'oh ' + n2w(int(m[2])) if m[2][0] == '0' else n2w(int(m[2]))}", s)
    s = re.sub(r'\b(\d+)(st|nd|rd|th)\b', lambda m: ordinal(int(m[1])), s)
    s = re.sub(r'\b(\d+)%', lambda m: f"{n2w(int(m[1]))} percent", s)
    s = re.sub(r'\b(\d+)\.(\d+)\b', lambda m: f"{n2w(int(m[1]))} point {' '.join(ONES[int(c)] for c in m[2])}", s)
    return re.sub(r'\b\d+\b', lambda m: n2w(int(m[0])), s)


WORDS = {"ya": "you", "ye": "you", "yer": "your", "y'all": "you all", "ya'll": "you all", "gonna": "going to",
         "wanna": "want to", "gotta": "got to", "'bout": "about", "bout": "about", "'cause": "because", "cause": "because",
         "cuz": "because", "'em": "them", "em": "them", "lemme": "let me", "gimme": "give me", "kinda": "kind of",
         "sorta": "sort of", "outta": "out of", "c'mon": "come on", "cmon": "come on", "til": "until", "'til": "until",
         "till": "until", "ol'": "old", "ole": "old", "purty": "pretty", "'nough": "enough", "li'l": "little",
         "lil": "little", "dunno": "don't know", "y'know": "you know", "welp": "well", "an'": "and", "'round": "around",
         "'fore": "before", "okay": "ok", "alright": "all right", "nah": "no", "yep": "yes", "yup": "yes", "yeah": "yes",
         "hon": "hun", "fixin'": "fixing", "ain't": "aint", "ma'am": "maam", "goin'": "going", "doin'": "doing",
         "mornin'": "morning", "ta": "to", "tuh": "to", "'n'": "and", "o'": "of", "whatcha": "what are you",
         "gotcha": "got you", "lotta": "lot of", "y'hear": "you hear", "'n": "and", "n'": "and", "y'": "you"}


def wer_norm(s):
    s = _numbers(s.lower().replace('’', "'"))
    s = re.sub(r"(\w)\1{2,}", r"\1", s)                      # onnnn -> on, sooo -> so
    s = re.sub(r"(?<=[a-z])'(ve|ll|re|m)\b", lambda m: ' ' + {'ve': 'have', 'll': 'will', 're': 'are', 'm': 'am'}[m[1]], s)
    s = re.sub(r"[^a-z0-9' ]", " ", s.replace('-', ' '))
    out = []
    for w in s.split():
        if w in WORDS: w = WORDS[w]
        else:                                                 # ridin' -> riding BEFORE the apostrophes go
            w = re.sub(r"(?<=[a-z]{2})in'$", "ing", w).strip("'")
            w = WORDS.get(w, w)
        if re.fullmatch(r"(ha)+h?|hah|heh", w): w = 'ha'
        if w == 'and': continue                               # "four dollars and sixty" vs "$4.60"
        if out and w == 'ha' and out[-1] == 'ha': continue
        out.extend(w.split())
    return ' '.join(out)


def wer_of(ref, hyp):
    r, h = wer_norm(ref), wer_norm(hyp)
    return jiwer.wer(r or 'x', h or 'y')


def wer_limit(text):
    n = len(text.split())
    return 0.12 if n > 8 else 0.2          # lines of 5-8 words may have one slip; 4 or fewer must be exact
