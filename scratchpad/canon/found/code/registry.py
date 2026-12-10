#!/usr/bin/env python3
"""Registry stub (CANON_PLAN §8.3 registry/pieces.json): the anchor values no view may register against until B1
re-measures them, plus the outfit targets the tattoos fix. Built from found/anchors_v2.json and found/tattoos/tattoos.json.
If pieces.json already exists (another track owns the piece list), only the 'anchors' block is replaced."""
import sys, os, json
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

A = json.load(open(os.path.join(FOUND, 'anchors_v2.json')))
T = json.load(open(os.path.join(FOUND, 'tattoos', 'tattoos.json')))
p = os.path.join(CANON, 'registry', 'pieces.json')
reg = json.load(open(p)) if os.path.exists(p) else dict(pieces=[], note='piece list: filled by the tracks as pieces land')
reg['anchors'] = dict(
    file='found/anchors_v2.json', base_md5=A['meta']['base_md5'],
    register_rule=A['meta']['register_rule'],
    must_remeasure_on_B1=A['meta']['must_remeasure_on_B1'],
    key_rows_usable_now=sorted(k for k, v in A['rows'].items() if v.get('conf') in ('M', 'M0', 'M-geom', 'M-code') and v.get('key_row', True)),
    outfit_targets_from_tattoos=dict(
        L_almond_slit=T.get('tally_slit_fit'),
        note='OUTFIT §3.5: the slit shows 2-3 strokes of the first 正; the spec rows 1480-1560 would also show the second 正\'s top '
             'stroke, so E3 fits the rip to this almond instead (the tattoo wins over the number, OUTFIT §0)'),
    swooshes=dict(front_rule=T.get('swoosh_front_rule'), default=T.get('swoosh_default'), status='DRAFT until O1'))
save_json(reg, CANON, 'registry', 'pieces.json')
print('must_remeasure_on_B1:', [d['group'] + '.' + d['id'] for d in reg['anchors']['must_remeasure_on_B1']])
print('key rows usable now:', reg['anchors']['key_rows_usable_now'])
