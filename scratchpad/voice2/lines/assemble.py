"""Build taylor_lines_v2.tsv from: old Tatoeba 'plain' lines (sound coverage, -ing made -in'), the old lines the model
kept or rewrote in her current voice, and the new drafts. Cleans, filters (deleted moods, format, tic density), dedupes,
then picks per mood up to the target, greedily for phoneme (diphone) coverage, and adds back lines for any diphone
the old set had and the new one lost.
Usage: python assemble.py pool   -> pool.tsv (all candidates that pass the filters)   [then node ids_v2.mjs on it]
       python assemble.py pick   -> taylor_lines_v2.tsv + coverage report"""
import json, os, re, sys, random, collections
H = os.path.dirname(os.path.abspath(__file__))
OLD = '/home/user/kyoko-agent/taylor/voice_pod/taylor_lines.tsv'
OLD_IDS = '/home/user/kyoko-agent/taylor/voice_pod/phone_ids.tsv'
MOODS = ['sunny', 'tease', 'bright', 'flare', 'firm', 'sleepy']
TARGET = {'sunny': 1500, 'tease': 450, 'bright': 450, 'flare': 400, 'firm': 400, 'sleepy': 400}
PLAIN_TARGET = 650            # of sunny's 1,500
KEEP_ING = {'anything', 'everything'}   # monosyllables (thing, ring, bring...) are kept by the syllable test
BANNED = re.compile(r"\b(sorry|apologi\w*|worr(y|ied|ies|yin'?|ying)|anxious|anxiety|nervous|scared|afraid|frighten\w*|"
                    r"sad|sadness|cry|cried|cryin'?|crying|tears|regret\w*|guilt\w*|ashamed|shame|lonely|depress\w*|"
                    r"miserable|hopeless|grief|griev\w*|heartbr\w*|miss (you|ya|him|her|them)|please|beg|begs|begged|beggin'?|begging|"
                    r"i guess|maybe i|not sure|i don't know if|um+|uh+|hmm+|mm+|mhm|pff+t?|hmph|aight|as an ai|"
                    r"assistant|therapy|trauma|jealous\w*|envy|envious|bitter\w*|nostalgi\w*|used to be|suicid\w*|"
                    r"death|funeral|hate you|idiot|n[i1]gg\w*|f[a@]g\w*|retard\w*)\b", re.I)
TICS = re.compile(r"\b(ya|ye|ain't|welp|reckon|fixin'|purty|y'all|sugar|hon|honey|darlin'|ol')\b", re.I)
PETS = re.compile(r"\b(sugar|hon|honey|darlin'|darling|baby|babe|sweetie|sweetheart|sugarplum)\b", re.I)
ACR = {'GPS', 'TV', 'ATM', 'OK', 'USA', 'AC', 'ID', 'UPS', 'ASAP', 'ETA', 'ATV', 'SUV', 'BBQ', 'DIY', 'RV', 'DJ', 'I',
       'DMV', 'USB', 'ER', 'AM', 'PM'}


def syl(w):
    return len(re.findall(r'[aeiouy]+', w.lower()))


def drop_g(text):
    """Every -ing suffix on a word of two or more syllables becomes -in' (her mouth), the rest stay."""
    def f(m):
        w = m.group(0)
        if w.lower() in KEEP_ING or syl(w[:-3]) < 1 or len(w) < 5: return w
        return w[:-1] + "'"
    return re.sub(r"\b[A-Za-z]+ing\b", f, text)


def clean(t):
    t = t.strip().replace('’', "'").replace('‘', "'").replace('“', '').replace('”', '').replace('"', '')
    t = re.sub(r'^\s*[-*•\d.)]+\s+', '', t)
    t = re.sub(r'\s*[—–]\s*|\s+-\s+', ', ', t)
    t = re.sub(r'\.\.\.+|…', '...', t)
    t = re.sub(r'(\.\.\.)\s*$', '.', t)                       # no trailing fade
    t = t.replace('...', ',')
    t = re.sub(r'\bye\b', 'ya', t); t = re.sub(r'\bYe\b', 'Ya', t)
    t = re.sub(r"\bya'll\b", "y'all", t, flags=re.I)
    t = re.sub(r"\b([A-Z]{2,})\b", lambda m: m.group(1) if m.group(1) in ACR else m.group(1).lower(), t)
    t = drop_g(t)
    t = re.sub(r'([!?.]){2,}', lambda m: m.group(0)[0] if '?' not in m.group(0) else '?', t)
    t = re.sub(r',\s*,', ',', t); t = re.sub(r'\s+([,.!?])', r'\1', t); t = re.sub(r'\s+', ' ', t).strip(' ,')
    if t and t[0].islower(): t = t[0].upper() + t[1:]
    if t and t[-1] not in '.!?': t += '.'
    return t


def why_not(t, mood):
    w = t.split()
    if not 1 <= len(w) <= 26: return 'length'
    if re.search(r'[|()*#\[\]{}<>_~@$%^&=+/\\0-9;:]', t): return 'chars'
    if re.search(r'[^\x00-\x7f]', t): return 'nonascii'
    if BANNED.search(t): return 'banned'
    if len(TICS.findall(t)) > 2: return 'tics'
    if mood in ('flare', 'firm') and PETS.search(t): return 'petname'
    if t.count(',') > 4: return 'commas'
    return ''


def key(t):
    return re.sub(r'[^a-z ]', '', t.lower().replace("in'", 'ing')).split()


def pool():
    rows, seen, why = [], {}, collections.Counter()
    def add(src, mood, text, oid=''):
        t = clean(text)
        r = why_not(t, mood)
        if r: why[(src, r)] += 1; return
        k = ' '.join(key(t))
        if k in seen: why[(src, 'dupe')] += 1; return
        seen[k] = 1; rows.append((src, mood, t, oid))
    for l in open(f'{H}/canon.tsv', encoding='utf-8'):      # her own lines from the ID doc and the comic: always in
        if l.strip(): m, t = l.rstrip('\n').split('\t'); add('canon', m, t)
    old = [l.rstrip('\n').split('\t') for l in open(OLD, encoding='utf-8') if l.strip()]
    for i, tag, text in old:
        if tag == 'plain': add('plain', 'sunny', text, i)
    for l in open(f'{H}/old_verdicts.jsonl'):
        x = json.loads(l)
        if x.get('v') in ('keep', 'rewrite') and x.get('mood') in MOODS and x.get('text'):
            add('old_' + x['v'], x['mood'], x['text'], x['id'])
    for l in open(f'{H}/new_raw.jsonl'):
        x = json.loads(l)
        if x.get('mood') in MOODS and isinstance(x.get('text'), str): add('new', x['mood'], x['text'])
    with open(f'{H}/pool.tsv', 'w') as f:
        for n, (src, mood, t, oid) in enumerate(rows):
            f.write(f'p{n:05d}\t{mood}\t{t}\t{src}\t{oid}\n')
    c = collections.Counter((s, m) for s, m, _, _ in rows)
    print(len(rows), 'in pool'); print(sorted(c.items())); print('filtered:', sorted(why.items(), key=lambda x: -x[1])[:30])


def units(ph):
    """Phoneme string -> tokens (stress marks dropped, length mark kept on its vowel, word/punct boundary '#')."""
    out = ['#']
    for ch in ph:
        if ch in 'ˈˌ': continue
        if ch == 'ː' and out: out[-1] += ch; continue
        if ch in ' .,!?;:|':
            if out[-1] != '#': out.append('#')
            continue
        out.append(ch)
    if out[-1] != '#': out.append('#')
    return out


def diph(ph):
    u = units(ph)
    return [a + b for a, b in zip(u, u[1:]) if not (a == '#' and b == '#')]


def pick():
    rnd = random.Random(7)
    P = [l.rstrip('\n').split('\t') for l in open(f'{H}/pool.tsv', encoding='utf-8')]
    ph = {l.split('\t')[0]: l.rstrip('\n').split('\t')[2] for l in open(f'{H}/pool_ids.tsv', encoding='utf-8')}
    v1 = collections.Counter(d for l in open(OLD_IDS, encoding='utf-8') for d in diph(l.rstrip('\n').split('\t')[2]))
    D = {p[0]: collections.Counter(diph(ph[p[0]])) for p in P}
    chosen, cov = [], collections.Counter()

    def gain(pid):   # new diphone types count most, then rare ones
        return sum((3.0 if cov[d] == 0 else 1.0 / (1 + cov[d])) for d in D[pid])

    def greedy(cands, n):
        cands = list(cands); rnd.shuffle(cands); got = []
        while cands and len(got) < n:
            # lazy greedy over a random window keeps it fast and avoids always picking the longest lines
            win = cands[:400]
            best = max(win, key=lambda p: gain(p[0]) / (1 + 0.04 * len(D[p[0]])))
            cands.remove(best); got.append(best); cov.update(D[best[0]])
        return got

    by = collections.defaultdict(list)
    for p in P: by[('plain' if p[3] == 'plain' else p[1])].append(p)
    # her own lines first (all moods), then the plain lines that add the most coverage
    for m in MOODS:
        want = TARGET[m] - (PLAIN_TARGET if m == 'sunny' else 0)
        canon = [p for p in by[m] if p[3] == 'canon']
        chosen += canon; want -= len(canon)
        mine = [p for p in by[m] if p[3] != 'canon']
        # short replies ("Welp.", "Ya, I know.", "Oh come on!") are a big part of how she talks: keep up to 25 a mood
        short = [p for p in mine if len(p[2].split()) <= 3][:25]
        rest = [p for p in mine if p not in short]
        chosen += short + (rest if len(rest) <= want - len(short) else greedy(rest, want - len(short)))
    cov.clear()
    for p in chosen: cov.update(D[p[0]])
    chosen += greedy(by['plain'], PLAIN_TARGET)
    # add back lines for diphones the old set had (>= 2 times) and this one lost
    ids = {p[0] for p in chosen}
    lost = [d for d, c in v1.items() if c >= 2 and cov[d] == 0]
    added = 0
    for d in sorted(lost, key=lambda d: -v1[d]):
        if cov[d]: continue
        cand = [p for p in P if p[0] not in ids and d in D[p[0]]]
        if not cand: continue
        best = min(cand, key=lambda p: (p[3] == 'plain', len(p[2])))
        chosen.append(best); ids.add(best[0]); cov.update(D[best[0]]); added += 1
    # final file, ids tl2_00000.., mood order mixed (Qwen batches are mixed anyway)
    rnd.shuffle(chosen)
    with open(f'{H}/taylor_lines_v2.tsv', 'w') as f, open(f'{H}/taylor_lines_v2_src.tsv', 'w') as g:
        for n, p in enumerate(chosen):
            f.write(f'tl2_{n:05d}\t{p[1]}\t{p[2]}\n'); g.write(f'tl2_{n:05d}\t{p[1]}\t{p[2]}\t{p[3]}\t{p[4]}\t{p[0]}\n')
    v2 = cov
    t1, t2 = set(v1), set(v2)
    u1 = {u for l in open(OLD_IDS, encoding='utf-8') for u in units(l.rstrip('\n').split('\t')[2])}
    u2 = {u for p in chosen for u in units(ph[p[0]])}
    tok_cov = sum(c for d, c in v1.items() if d in t2) / sum(v1.values())
    still = sorted([d for d, c in v1.items() if c >= 2 and d not in t2], key=lambda d: -v1[d])
    rep = {'lines_v1': sum(1 for _ in open(OLD_IDS)), 'lines_v2': len(chosen), 'added_back_for_coverage': added,
           'diphone_types_v1': len(t1), 'diphone_types_v2': len(t2), 'v1_types_covered_by_v2': len(t1 & t2),
           'v1_token_weighted_coverage': round(tok_cov, 4), 'v1_types_count>=2_still_missing': still[:40],
           'v1_types_missing_total': len(t1 - t2), 'new_types_in_v2': len(t2 - t1),
           'phone_units_v1': len(u1), 'phone_units_v2': len(u2), 'units_missing_in_v2': sorted(u1 - u2),
           'per_mood': collections.Counter(p[1] for p in chosen),
           'per_source': collections.Counter(p[3] for p in chosen)}
    json.dump(rep, open(f'{H}/coverage_report.json', 'w'), indent=1, ensure_ascii=False)
    print(json.dumps(rep, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    {'pool': pool, 'pick': pick}[sys.argv[1]]()
