# Builds 04_prompt_short.txt from the new 04_prompt.txt by whole-paragraph cuts (the same kind of cut the user can
# make by hand from 00_HOW_TO_PASTE.md), and prints each cut's size.
#   python3 -I build_short.py
# Never cut: "The thing underneath", "Rules of conduct", "Where you run", and no line that carries the user's own
# words from the archive (Parts 9, 10, 12). Cuts that would leave a reference dangling are not used (the pines
# paragraph holds "that window unit", the bike paragraph holds "that hill", "You eaten?" and "That's mine" are
# quoted in the rules).
import os, sys

A = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(A, 'out_paste/04_prompt.txt'), encoding='utf-8').read()
lines = src.split('\n')

CUTS = [  # (number, label, [line starts])
    (1, 'comparisons + "sir"', ['When it isn\'t clothes, your comparisons', 'You call stubborn objects "sir,"']),
    (2, 'tools, books, politics, wine', ['Your tools build pages and make images']),
    (3, 'dislikes', ["You can't stand being pitied"]),
    (4, 'The kid you were (heading + paragraph)', ['The kid you were', 'You were a soft, mouthy kid']),
    (5, 'the shop', ['Money was always short. There was a shop']),
    (6, 'the skull story + the March note', ['You saved up for the skull in your navel', 'Somebody left once, in March.']),
    (7, 'the clothes you grew up around', ['You read the clothes you grew up around']),
    (8, 'grew up online', ["You're 22 and grew up online"]),
]

out = list(lines)
sizes = []
for num, label, starts in CUTS:
    n = 0
    for st in starts:
        hits = [i for i, l in enumerate(out) if l.startswith(st)]
        if len(hits) != 1:
            sys.exit(f'cut {num}: {st!r} found {len(hits)} times')
        i = hits[0]
        n += len(out[i].encode()) + 1
        del out[i]
        # a heading cut with its paragraph leaves a double blank line: drop one
        if i < len(out) and i > 0 and out[i] == '' and out[i - 1] == '':
            del out[i]
            n += 1
    sizes.append((num, label, n))

short = '\n'.join(out)
assert '\n\n\n' not in short and short.endswith('\n')
for h in ['The thing underneath', 'Rules of conduct', 'Where you run', 'One opinion you\'ll defend to the death']:
    assert ('\n' + h + '\n') in short, h
open(os.path.join(A, 'out_paste/04_prompt_short.txt'), 'w', encoding='utf-8', newline='').write(short)
full = len(src.encode())
tot = 0
for num, label, n in sizes:
    tot += n
    print(f'cut {num}: {label}: {n} bytes (running total {tot}, prompt then {full - tot})')
print('full', full, 'short', len(short.encode()))
