#!/usr/bin/env python3
"""09 tag lines carry no genital wording; the outfit text ("Your usual: ...") in the phone doc, 04, 04_short and 07 is
the same as before the amendments (the user's wording). python3 -I doc_check.py <tree> <old_tree>"""
import os, re, sys
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
T = sys.argv[1] if len(sys.argv) > 1 else '/home/user/kyoko-agent/taylor/live'
OLD = sys.argv[2] if len(sys.argv) > 2 else '/dev/shm/vc/bA/live'
FINAL = S + '/venice_help/out_mind/venice_paste/final'
BEFORE = S + '/alive2/build/backups/venice_final_before_phaseA'
GENITAL = re.compile(r'\b(penis|cock|dick|balls|scrotum|testicles?|pubic|tuft|genitals?|crotch|bulge|groin|flaccid|nude|naked|nipple|fly)\b', re.I)
rc = 0
for f in ('09_appearance_tag_line.txt', '09_appearance_tag_line_long.txt'):
    t = open(os.path.join(FINAL, f), encoding='utf-8').read()
    hits = sorted(set(m.group(0).lower() for m in GENITAL.finditer(t)))
    print(('ok  ' if not hits else 'FAIL'), f, 'genital/undress words:', hits or 'none')
    rc |= bool(hits)


def usual(path):
    t = open(path, encoding='utf-8').read()
    m = re.search(r'^.*Your usual:.*$', t, re.M)
    return m.group(0) if m else None


pairs = [(os.path.join(OLD, 'persona', 'Taylor_ID.txt'), os.path.join(T, 'persona', 'Taylor_ID.txt'), 'phone doc')]
for f in ('04_prompt.txt', '04_prompt_short.txt', '07_appearance_block.txt'):
    pairs.append((os.path.join(BEFORE, f), os.path.join(FINAL, f), 'Venice ' + f))
for a, b, name in pairs:
    ua, ub = usual(a), usual(b)
    if ua is None or ub is None:
        print('FAIL', name, 'no "Your usual:" line'); rc = 1; continue
    if ua == ub:
        print('ok  ', name, 'outfit text unchanged')
    else:
        rc = 1
        import difflib
        wa, wb = ua.split(' '), ub.split(' ')
        d = [x for x in difflib.ndiff(wa, wb) if x[:1] in '+-']
        print('FAIL', name, 'outfit text changed:', ' '.join(d))
sys.exit(rc)
