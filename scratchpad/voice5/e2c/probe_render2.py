"""Second GOOSE probe: more candidate spellings for a fronted, still rounded [ʉː] (see probe/ for the first round)."""
import json, sys, os
import soundfile as sf
from kokoro_render import render, SR
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
frames = ['tˈ_.', 'dˈ_.', 'jˈ_.', 'sˈ_n.', 'fˈ_d.', 'mˈ_v.', 'θɹˈ_.', 'ʃˈ_z.', 'nˈ_.']
syms = ['uː', 'ɨu', 'ɨuː', 'yuː', 'yʊ', 'ɨːu', 'ʏu', 'ɪuː']
meta = []
for si, sym in enumerate(syms):
    for k, fr in enumerate(frames):
        ph = fr.replace('_', sym)
        wav, n, dropped = render(ph, 'af_taylor', 1.0)
        f = f'{out}/GOOSE_{si}_{k}.wav'; sf.write(f, wav, SR)
        meta.append({'lex': 'GOOSE', 'sym': sym, 'frame': fr, 'ph': ph, 'wav': f, 'dropped': dropped, 'dur': round(len(wav) / SR, 3)})
json.dump(meta, open(f'{out}/meta.json', 'w'), ensure_ascii=False, indent=1)
