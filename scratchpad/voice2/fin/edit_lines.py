"""Line-set fixes from the critic review (points 4, 5, 9). Reads the backed-up original, writes the project file.
  - the 650 textbook coverage lines -> their own speaker 'plain' (never used at runtime); 57 of them dropped
    (regret, sadness, worry, poetry, insults: moods she does not have) and 12 typos fixed;
  - 51 firm lines -> sunny (confident explanations, food pivots, warm asides) or tease (proud, sly);
  - bright lines starting "Ha!": 82 of 450 -> ~36; one duplicate "Oh come on!" varied."""
import re, sys, collections
FIN = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice2/fin'
SRC = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice2/lines/taylor_lines_v2_src.tsv'
OUT = '/home/user/kyoko-agent/taylor/voice_pod/taylor_lines_v2.tsv'
rows = [l.rstrip('\n').split('\t') for l in open(f'{FIN}/orig/taylor_lines_v2.tsv', encoding='utf-8') if l.strip()]
src = {l.split('\t')[0]: l.split('\t')[3] for l in open(SRC, encoding='utf-8')}
P = lambda xs: {f'tl2_{x}' for x in xs.split()}
DROP = P('''00030 00170 00203 00250 00327 00380 00514 00554 00744 00880 00991 01025 01040 01082 01181 01214 01287 01322
            01530 01560 01574 01644 01677 01770 01786 02036 02055 02145 02418 02433 02622 02842 02926 02957 02986 03126
            03142 03170 03172 03192 03198 03200 03202 03220 03260 03307 03359 03373 03433 03460 03465 03487 03548 03562
            03567''')
TYPO = {'tl2_00021': ("Whatre", "What're"), 'tl2_00198': ("Heres", "Here's"), 'tl2_01195': ("want,what", "want, what"),
        'tl2_01988': ("this years rice crop will be up on last years", "this year's rice crop will be up on last year's"),
        'tl2_02218': ("the days nice", "the day's nice"), 'tl2_02288': ("travelers checks", "traveler's checks"),
        'tl2_02504': ("hearts content", "heart's content"), 'tl2_02611': ("Were not", "We're not"),
        'tl2_02849': ("Todays", "Today's"), 'tl2_03232': ("Wholl take care of the dog while were gone", "Who'll take care of the dog while we're gone"),
        'tl2_03257': ("Theyll", "They'll"), 'tl2_03440': ("it's unusual", "its unusual")}
TO_SUNNY = P('''00019 00060 00062 00196 00372 00416 00445 00453 00849 00893 00922 00965 01121 01208 01213 01301 01507 01553
                01599 02034 02453 02458 02548 02979 03107 03119 03165 03199 03555 00559
                01712 03242 03435 02040
                00169 00375 00855 01336 01390 02180 02463 02850 01928 03447 02848''')
TO_TEASE = P('01326 00234 00917 02754 03006 03697')
out, n = [], collections.Counter()
ha = sorted(i for i, m, t in rows if m == 'bright' and re.match(r'^Ha( ha)*! ', t) and src.get(i) != 'canon')
pick = [i for k, i in enumerate(ha) if k % 12 in (1, 3, 4, 6, 7, 9, 10)]
for i, m, t in rows:
    if i in DROP:
        assert src.get(i) == 'plain', i; n['dropped'] += 1; continue
    if src.get(i) == 'plain':
        assert m == 'sunny', i; m = 'plain'; n['plain'] += 1
    if i in TYPO:
        a, b = TYPO[i]; assert a in t, (i, t); t = t.replace(a, b); n['typo'] += 1
    if i in TO_SUNNY or i in TO_TEASE:
        assert m == 'firm', (i, m, t); m = 'sunny' if i in TO_SUNNY else 'tease'; n['firm->' + m] += 1
    if i in pick:
        k = pick.index(i); t = re.sub(r'^Ha( ha)*! ', '', t)
        t = ('Oh! ' + t) if k % 5 == 2 else ('Lord! ' + t) if k % 9 == 4 and 'Lord' not in t else t
        n['ha varied'] += 1
    if i == 'tl2_02685' and t == 'Oh come on!':
        t = 'Aw, come on! Not today!'; n['dup varied'] += 1
    out.append((i, m, t))
assert len(DROP) == n['dropped'] and len(TYPO) == n['typo'] and n['firm->sunny'] == len(TO_SUNNY) and n['firm->tease'] == len(TO_TEASE)
with open(OUT, 'w', encoding='utf-8') as f:
    for r in out: f.write('\t'.join(r) + '\n')
c = collections.Counter(m for _, m, _ in out)
print(dict(n)); print('per mood', dict(c), 'total', len(out))
b = [t for _, m, t in out if m == 'bright']
print('bright starting Ha:', sum(bool(re.match(r'^Ha( ha)*!', t)) for t in b), 'of', len(b))
