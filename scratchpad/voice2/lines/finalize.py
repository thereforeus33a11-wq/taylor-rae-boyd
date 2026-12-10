"""Apply the editing passes to the picked lines and refill to the mood targets.
Passes: review.jsonl (Venice editor, first 910 lines before the account ran out of credit) and my_review_*.tsv
(my own pass over the rest: id-suffix, fix|drop|mood, value). Then near-duplicate removal, then refill each mood's
shortfall from unused pool lines (not plain), skipping near-duplicates and over-used motifs, greedy for diphones.
Usage: python finalize.py dups   (report near-duplicate pairs only)
       python finalize.py write  (writes final_lines.tsv + final_src.tsv here)"""
import json, re, sys, collections
sys.path.insert(0, '.')
import assemble as A

src = [l.rstrip('\n').split('\t') for l in open('taylor_lines_v2_src.tsv', encoding='utf-8')]
rows = {r[0]: {'id': r[0], 'mood': r[1], 'text': r[2], 'src': r[3], 'oldid': r[4], 'pid': r[5]} for r in src}
log = collections.Counter()


def apply(i, kind, val):
    r = rows.get(i)
    if r is None: log['missing'] += 1; return
    if kind == 'drop': del rows[i]; log['drop'] += 1; return
    if kind == 'mood':
        if val in A.MOODS: r['mood'] = val; log['mood'] += 1
        return
    t = A.clean(val)
    m = r['mood']
    why = A.why_not(t, m)
    if why: log['fix_rejected_' + why] += 1; print('REJECT', why, i, t); return
    r['text'] = t; r['edited'] = 1; log['fix'] += 1


for l in open('review.jsonl'):
    it = json.loads(l)
    if it.get('ok'): continue
    if it.get('drop'): apply(it['id'], 'drop', None); continue
    if it.get('mood') and it['mood'] in A.MOODS and it['id'] in rows: rows[it['id']]['mood'] = it['mood']
    if it.get('fix'): apply(it['id'], 'fix', it['fix'])
for f in ('my_review_keep.tsv', 'my_review_rw.tsv', 'my_review_new.tsv', 'my_review_dups.tsv'):
    for l in open(f, encoding='utf-8'):
        if not l.strip(): continue
        x = l.rstrip('\n').split('\t')
        apply('tl2_' + x[0], x[1], x[2] if len(x) > 2 else None)
# a possessive/contraction on a dropped-g word came out as in''s: say it as "in' is"
for r in rows.values():
    if "''" in r['text']: r['text'] = r['text'].replace("in''s", "in' is"); log['in_is'] += 1

STOP = set('a an the and or but to of in on at for is it its it\'s i me my ya you yer your y\'all he she we they '
           'that this them with be was were are am do don\'t got gonna so just ain\'t im i\'m'.split())


def words(t):
    return [w for w in re.findall(r"[a-z']+", t.lower().replace("in'", 'ing')) if w not in STOP]


def sim(a, b):
    A_, B_ = set(words(a)), set(words(b))
    if not A_ or not B_: return 0
    return len(A_ & B_) / min(len(A_), len(B_)) if min(len(A_), len(B_)) >= 3 else (1.0 if A_ == B_ else 0)


def dups(items):
    out = []
    idx = collections.defaultdict(set)
    L = list(items)
    for n, r in enumerate(L):
        for w in set(words(r['text'])): idx[w].add(n)
    for n, r in enumerate(L):
        cand = collections.Counter()
        for w in set(words(r['text'])):
            if len(idx[w]) < 60: cand.update(idx[w])
        for m, c in cand.items():
            if m > n and c >= 2:
                s = sim(r['text'], L[m]['text'])
                if s >= 0.75: out.append((s, r, L[m]))
    return out


if __name__ == '__main__':
    print(dict(log))
    mine = [r for r in rows.values() if r['src'] != 'plain']
    D = dups(mine)
    if sys.argv[1] == 'dups':
        for s, a, b in sorted(D, key=lambda x: -x[0]):
            print(f"{s:.2f} {a['id'][4:]} {a['mood'][:3]} {a['text']}  ||  {b['id'][4:]} {b['mood'][:3]} {b['text']}")
        print(len(D), 'pairs')

MOTIF = re.compile(r"\b(jim|ol' taylor|church|snowcone|anyway|unplug|cornbread|jar|third floor|hottest day|"
                   r"head of cattle|number's|everybody knows|above my|restart|tab with)\b", re.I)


SKIP = {l.strip() for l in open('refill_skip.txt', encoding='utf-8') if l.strip()}


def write():
    P = [l.rstrip('\n').split('\t') for l in open('pool.tsv', encoding='utf-8')]
    ph = {l.split('\t')[0]: l.rstrip('\n').split('\t')[2] for l in open('pool_ids.tsv', encoding='utf-8')}
    used = {r[5] for r in src}          # every line picked before, kept or dropped, is not a refill candidate
    D = {p[0]: collections.Counter(A.diph(ph[p[0]])) for p in P}
    cov = collections.Counter()
    for r in rows.values():
        if r['pid'] in D and not r.get('edited'): cov.update(D[r['pid']])
    have = collections.Counter(r['mood'] for r in rows.values())
    plain_have = sum(1 for r in rows.values() if r['src'] == 'plain')
    print('after edits:', dict(have), 'plain', plain_have)
    mine = [r for r in rows.values() if r['src'] != 'plain']
    nxt = max(int(i[4:]) for i in rows) + 1
    added = []
    for m in A.MOODS:
        need = A.TARGET[m] - have[m]
        if need <= 0: continue
        cands = [p for p in P if p[0] not in used and p[1] == m and p[3] == 'new'
                 and not MOTIF.search(p[2]) and p[2] not in SKIP]
        got = 0
        while got < need and cands:
            best = max(cands, key=lambda p: sum((3.0 if cov[d] == 0 else 1.0 / (1 + cov[d])) for d in D[p[0]])
                       / (1 + 0.04 * len(D[p[0]])))
            cands.remove(best)
            if any(sim(best[2], r['text']) >= 0.75 for r in mine if r['mood'] == m or True): continue
            r = {'id': f'tl2_{nxt:05d}', 'mood': m, 'text': best[2], 'src': best[3] + '_refill', 'oldid': best[4],
                 'pid': best[0]}
            nxt += 1; rows[r['id']] = r; mine.append(r); added.append(r); cov.update(D[best[0]]); used.add(best[0])
            got += 1
    # two lines written for diphones the old set had and the edits lost (uːɡ, əh)
    for l in open('addback_final.tsv', encoding='utf-8'):
        m, t = l.rstrip('\n').split('\t'); t = A.clean(t); assert not A.why_not(t, m), t
        rows[f'tl2_{nxt:05d}'] = {'id': f'tl2_{nxt:05d}', 'mood': m, 'text': t, 'src': 'addback', 'oldid': '', 'pid': ''}; nxt += 1
    with open('final_lines.tsv', 'w', encoding='utf-8') as f, open('final_src.tsv', 'w', encoding='utf-8') as g:
        for r in sorted(rows.values(), key=lambda r: r['id']):
            f.write(f"{r['id']}\t{r['mood']}\t{r['text']}\n")
            g.write(f"{r['id']}\t{r['mood']}\t{r['text']}\t{r['src']}\t{r['oldid']}\t{r['pid']}\n")
    c = collections.Counter(r['mood'] for r in rows.values())
    s = collections.Counter(r['src'] for r in rows.values())
    print('final', len(rows), dict(c)); print(dict(s)); print(dict(log))
    for r in added: print('REFILL', r['mood'][:3], r['text'])


if __name__ == '__main__' and sys.argv[1] == 'write':
    write()
