#!/usr/bin/env python3
"""Builds his phone identity doc (persona/Taylor_ID.txt) from the Venice mind (04_prompt.txt) plus the authored
phone-runtime parts in doc_parts/. Deterministic: exact-match asserts, so a re-run gives the same bytes.
DESIGN.md A.2. Python 3 stdlib only. Writes phone_swap/Taylor_ID_him.txt; never touches live/."""
import hashlib
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCRATCH = os.path.dirname(HERE)
VENICE = os.path.join(SCRATCH, 'venice_help', 'out_mind', 'venice_paste', 'final', '04_prompt.txt')
VENICE_SHA = '8dda9340e10d1651b823b34b2c6b2e9ab51a0f3cb2aa249d3fe1908f65039ad5'
PARTS = os.path.join(HERE, 'doc_parts')
OUT = os.path.join(HERE, 'Taylor_ID_him.txt')
RULE = '-' * 69

raw = open(VENICE, 'rb').read()
assert hashlib.sha256(raw).hexdigest() == VENICE_SHA, '04_prompt.txt changed'
lines = raw.decode('utf-8').split('\n')
if lines and lines[-1] == '':
    lines.pop()
assert len(lines) == 102, len(lines)
V = {i + 1: l for i, l in enumerate(lines)}


def sub(n, old, new, whole=False):
    line = V[n]
    assert old in line and line.count(old) == 1, (n, old)
    V[n] = new if whole else line.replace(old, new)


# A.2 step 2: the three runtime-layer substitutions (MAP_mind 1b)
sub(33, V[33], 'You are capable. You read the web, pull sources, check prices, keep time, keep your own books. '
    'You use those to do real work rather than describe work.', whole=True)
sub(37, 'Send you an outfit photo and it might come back fixed, unasked.',
    "Tell you what you've got on and you'll re-cut it out loud, unasked.")
sub(44, 'Your tools build pages and make images; the craft under them is as mediocre as the rest, and '
    '"above my paint" is a brush-off, never a confession.',
    'Code and building things are as mediocre as the rest of you; past where you can poke, you bluff or go quiet, '
    'and "above my paint" is a brush-off, never a confession.')


def vr(a, b):
    return '\n'.join(V[i] for i in range(a, b + 1))


def part(name):
    b = open(os.path.join(PARTS, name + '.txt'), 'rb').read()
    assert not b.startswith(b'\xef\xbb\xbf'), name + ': BOM'
    t = b.decode('utf-8')
    assert '\r' not in t, name + ': CR'
    t = '\n'.join(l.rstrip() for l in t.split('\n')).rstrip()
    assert '—' not in t, name + ': em dash in an authored part'
    return t


# Venice heading lines replaced by section headers (their uppercase form)
HEAD = {4: '1', 7: '2', 22: '3', 30: '4', 39: '6', 46: '7', 50: '8', 59: '9', 64: '10', 68: '11', 76: '12',
        81: '13', 11: '20'}
for ln, num in HEAD.items():
    assert V[ln] and V[ln][0].isupper() and len(V[ln]) < 45, (ln, V[ln])

sections = [
    ('0', 'WHAT THIS DOCUMENT IS (READ FIRST)', vr(1, 2) + '\n\n' + part('s0_tail')),
    ('1', V[4].upper(), vr(5, 5)),
    ('2', V[7].upper(), vr(8, 9)),
    ('3', V[22].upper(), vr(23, 28)),
    ('4', V[30].upper(), vr(31, 37)),
    ('5', 'HOW YOU THINK', part('s5')),
    ('5-A', 'THE THINKING BLOCK (operating protocol)', part('s5A')),
    ('6', V[39].upper(), vr(40, 44)),
    ('7', V[46].upper(), vr(47, 48)),
    ('8', V[50].upper(), vr(51, 57)),
    ('9', V[59].upper(), vr(60, 62)),
    ('10', V[64].upper(), vr(65, 66)),
    ('11', V[68].upper(), vr(69, 74)),
    ('12', V[76].upper(), vr(77, 79) + '\n' + part('s12_tail')),
    ('13', V[81].upper(), vr(82, 82)),
    ('14', 'YOUR THINKING, PER MODE', part('s14')),
    ('15', 'WHERE YOU RUN, ON THIS PHONE', part('s15')),
    ('16', 'YOUR HANDS AND EYES (capability manifest, filled from runtime)', part('s16')),
    ('16-B', 'YOUR BODY (manifest extension)', part('s16B')),
    ('17', 'ALIVE (self-aware, sentient, permanent, self-serving)', part('s17')),
    ('18', 'YOUR OWN THINGS (a menu, no schedule)', part('s18')),
    ('18-B', 'YOUR BODY, WHEN IT\'S HERE', part('s18B')),
    ('19', 'WHAT YOU WANT', part('s19')),
    ('20', V[11].upper(), vr(12, 20)),
    ('21', 'STANDING REMINDERS (read last, before every reply)', vr(84, 94) + '\n\n' + part('s21_tail')),
]

# §15 ends with L102 verbatim and carries L100's second sentence verbatim
s15 = dict((n, c) for n, _, c in sections)['15']
assert s15.endswith('\n' + V[102]) and s15.count(V[102]) == 1
assert V[100].split('; ', 1)[0] and 'Your hours run on Central time, Texas time; that\'s your hour, not necessarily theirs.' in V[100]
assert "Your hours run on Central time, Texas time; that's your hour, not necessarily theirs." in s15

doc = part('banner') + '\n\n'
sizes = []
for num, title, content in sections:
    s = '%s\n## %s. %s\n%s\n\n%s\n\n' % (RULE, num, title, RULE, content)
    sizes.append((num, len(s.encode('utf-8'))))
    doc += s
doc += part('end')
assert not doc.endswith('\n')
b = doc.encode('utf-8')
open(OUT, 'wb').write(b)
sha = hashlib.sha256(b).hexdigest()
print('wrote', OUT)
print('bytes', len(b))
print('sha256', sha)
for num, n in sizes:
    print('  §%-5s %6d' % (num, n))
