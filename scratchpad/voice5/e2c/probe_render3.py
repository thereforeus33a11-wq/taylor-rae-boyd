"""DRAWL probe: does the length mark on a short stressed vowel make it longer without changing its quality?
(ɪː is not an English Kokoro token pair: check it does not turn into iː, "tin" -> "teen".)"""
import json, sys, os
import soundfile as sf
from kokoro_render import render, SR
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
items = [('KIT', 'ɪ', ['tˈ_n.', 'kˈ_d.', 'ɐɡˈ_n.', 'wˈ_nzdeɪ.']), ('KIT', 'ɪː', ['tˈ_n.', 'kˈ_d.', 'ɐɡˈ_n.', 'wˈ_nzdeɪ.']),
         ('KIT', 'iː', ['tˈ_n.', 'kˈ_d.', 'ɐɡˈ_n.', 'wˈ_nzdeɪ.']),
         ('DRESS', 'ɛ', ['wˈ_l.', 'ðˈ_ɹ.', 'hˈ_dwɪnd.']), ('DRESS', 'ɛː', ['wˈ_l.', 'ðˈ_ɹ.', 'hˈ_dwɪnd.']),
         ('TRAP', 'æ', ['bˈ_ɡ.', 'flˈ_t.', 'hˈ_nd.']), ('TRAP', 'æː', ['bˈ_ɡ.', 'flˈ_t.', 'hˈ_nd.']),
         ('STRUT', 'ʌ', ['dˈ_n.', 'wˈ_n.']), ('STRUT', 'ʌː', ['dˈ_n.', 'wˈ_n.']),
         ('MOUTH', 'æʊ', ['nˈ_.']), ('MOUTH', 'æːʊ', ['nˈ_.']), ('FACE', 'ɛɪ', ['ɡɹˈ_vi.', 'lˈ_t.']), ('FACE', 'ɛːɪ', ['ɡɹˈ_vi.', 'lˈ_t.'])]
meta = []
for li, (lex, sym, frames) in enumerate(items):
    for k, fr in enumerate(frames):
        ph = fr.replace('_', sym)
        wav, n, dropped = render(ph, 'af_taylor', 1.0)
        f = f'{out}/{lex}_{li}_{k}.wav'; sf.write(f, wav, SR)
        meta.append({'lex': lex, 'sym': sym, 'frame': fr, 'ph': ph, 'wav': f, 'dropped': dropped, 'dur': round(len(wav) / SR, 3)})
json.dump(meta, open(f'{out}/meta.json', 'w'), ensure_ascii=False, indent=1)
