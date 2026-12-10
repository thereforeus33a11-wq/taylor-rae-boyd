"""Merge find_globe/SOURCES_globe.json into voice7/SOURCES.json and add a GLOBE line to voice7/CREDITS.md (under a file lock)."""
import json, os, fcntl, sys
V7 = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
mine = json.load(open(os.path.join(V7, 'find_globe/SOURCES_globe.json')))
with open(os.path.join(V7, '.sources.lock'), 'w') as lk:
    fcntl.flock(lk, fcntl.LOCK_EX)
    p = os.path.join(V7, 'SOURCES.json')
    cur = json.load(open(p)) if os.path.exists(p) else {'sources': []}
    lst = cur if isinstance(cur, list) else cur.setdefault('sources', [])
    ids = {e['id'] for e in mine}
    lst[:] = [e for e in lst if e.get('id') not in ids] + mine
    json.dump(cur, open(p + '.tmp', 'w'), indent=1); os.replace(p + '.tmp', p)
    c = os.path.join(V7, 'CREDITS.md')
    txt = open(c).read() if os.path.exists(c) else '# Credits for real-speech sources (voice7)\n\nCC-BY sources need the attribution lines below. CC0 and public-domain sources need none; they are listed as a courtesy.\n'
    if 'GLOBE_V2' not in txt:
        txt += ('\n## GLOBE_V2 (CC0-1.0, no attribution required)\n'
                '- Speech from the GLOBE_V2 corpus (Wenbin Wang, Yang Song, Sanjay Jha, https://huggingface.co/datasets/MushanW/GLOBE_V2), '
                'a cleaned subset of Mozilla Common Voice 14 English, dedicated to the public domain under CC0-1.0. '
                'Speaker ids used: ' + ', '.join(e['id'].split(':')[1] for e in mine) + '.\n')
        open(c + '.tmp', 'w').write(txt); os.replace(c + '.tmp', c)
print('merged', len(mine))
