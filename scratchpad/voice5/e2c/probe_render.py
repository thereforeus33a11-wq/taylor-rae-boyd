"""Symbol probe: render isolated words with candidate vowel symbols in af_taylor, to pick the nearest SUPPORTED symbol
by acoustics (probe_measure.py) instead of by assumption. Usage: python probe_render.py <out dir>"""
import json, sys, os
import soundfile as sf
from kokoro_render import render, SR
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
SETS = {
  'GOOSE': (['tˈ_.', 'dˈ_.', 'jˈ_.', 'sˈ_n.', 'fˈ_d.', 'mˈ_v.', 'θɹˈ_.', 'ʃˈ_z.', 'nˈ_.'],
            ['uː', 'yː', 'ɨː', 'ɨu', 'ɪu', 'yu', 'ɨʊ', 'ʉː']),
  'GOAT': (['ɡˈ_.', 'nˈ_.', 'slˈ_.', 'dˈ_nt.', 'ɹˈ_d.', 'hˈ_m.', 'ˈ_.'],
           ['oʊ', 'əʊ', 'ɜʊ', 'ɐʊ', 'Q', 'O']),
  'NURSE': (['θˈ_d.', 'hˈ_d.', 'sˈ_.', 'wˈ_d.'], ['ɜː', 'ɜːɹ', 'ɚ']),
  'MOUTH': (['nˈ_.', 'dˈ_n.', 'ˈ_t.', 'hˈ_s.'], ['aʊ', 'æʊ']),
  'FACE': (['lˈ_t.', 'ɹˈ_n.', 'ɡɹˈ_vi.', 'dˈ_.'], ['eɪ', 'ɛɪ']),
}
meta = []
for lex, (frames, syms) in SETS.items():
    for sym in syms:
        for k, fr in enumerate(frames):
            ph = fr.replace('_', sym)
            wav, n, dropped = render(ph, 'af_taylor', 1.0)
            f = f'{out}/{lex}_{syms.index(sym)}_{k}.wav'
            sf.write(f, wav, SR)
            meta.append({'lex': lex, 'sym': sym, 'frame': fr, 'ph': ph, 'wav': f, 'dropped': dropped, 'dur': round(len(wav) / SR, 3)})
json.dump(meta, open(f'{out}/meta.json', 'w'), ensure_ascii=False, indent=1)
print(len(meta), 'probe words')
