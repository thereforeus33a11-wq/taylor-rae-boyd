"""Merge find_datasets/SOURCES_datasets.json into voice7/SOURCES.json and add attribution lines to voice7/CREDITS.md (under the shared file lock)."""
import json, os, fcntl
V7 = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
mine = json.load(open(os.path.join(V7, 'find_datasets/SOURCES_datasets.json')))
def fix(o):
    if isinstance(o, dict): return {k: fix(v) for k, v in o.items()}
    if isinstance(o, list): return [fix(v) for v in o]
    if isinstance(o, str) and o.startswith('./samples/'): return 'find_datasets/' + o[2:]
    return o
mine = [dict(fix(e), finder='find_datasets') for e in mine]
with open(os.path.join(V7, '.sources.lock'), 'w') as lk:
    fcntl.flock(lk, fcntl.LOCK_EX)
    p = os.path.join(V7, 'SOURCES.json')
    cur = json.load(open(p)) if os.path.exists(p) else {'sources': []}
    lst = cur if isinstance(cur, list) else cur.setdefault('sources', [])
    ids = {e['id'] for e in mine}
    lst[:] = [e for e in lst if e.get('id') not in ids] + mine
    json.dump(cur, open(p + '.tmp', 'w'), indent=1); os.replace(p + '.tmp', p)
    c = os.path.join(V7, 'CREDITS.md')
    txt = open(c).read()
    if '## LibriTTS-R' not in txt:
        txt += ('\n## LibriTTS-R (CC BY 4.0, attribution required)\n'
                '- Speech from LibriTTS-R (Yuma Koizumi et al., 2023, https://www.openslr.org/141/ ; mirror https://huggingface.co/datasets/mythicinfinity/libritts_r), '
                'licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Derived from LibriTTS (Heiga Zen et al., 2019) and LibriSpeech, '
                'which use public-domain LibriVox recordings. Changes: utterances selected, joined and resampled to 16 kHz mono. '
                'Speakers used: 1901 (LibriVox reader "Allyson Hester"), 7910 (LibriVox reader "southernemma").\n'
                '- If MLS English segments are used for these speakers: Multilingual LibriSpeech (Vineel Pratap et al., 2020, https://www.openslr.org/94/ ; '
                'mirror https://huggingface.co/datasets/parler-tts/mls_eng), CC BY 4.0.\n'
                '- If HiFiTTS-2 segmentation is used: HiFiTTS-2 (NVIDIA, 2025, https://huggingface.co/datasets/nvidia/hifitts-2), CC BY 4.0.\n')
    if '## CREMA-D' not in txt:
        txt += ('\n## CREMA-D (ODbL 1.0 + DbCL 1.0; notice required; share-alike on derivative databases)\n'
                '- Contains information from CREMA-D (Houwei Cao, David G. Cooper, Michael K. Keutmann, Ruben C. Gur, Ani Nenkova, Ragini Verma, 2014, '
                'https://github.com/CheyneyComputerScience/CREMA-D), which is made available under the ODC Open Database License (ODbL) v1.0 '
                '(https://opendatacommons.org/licenses/odbl/1-0/); individual contents under the Database Contents License (DbCL) v1.0. '
                'Actor used: 1007. Status: conditional, not yet approved for use (share-alike flavour).\n')
    open(c + '.tmp', 'w').write(txt); os.replace(c + '.tmp', c)
print('merged', len(mine))
