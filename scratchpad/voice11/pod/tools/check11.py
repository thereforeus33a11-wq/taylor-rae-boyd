"""voice11 PREP integrity check (help venv, -I): her dataset (voice9/data), round-10 partner clips (p345), stranger set and
embeddings, round-10 A artefacts and scripts; if a_check/ exists, speaker similarity of the re-rendered A takes to the
round-10 takes. Writes /workspace/taylor/voice11/prep/check11.json."""
import glob, hashlib, json, os, sys
import numpy as np, soundfile as sf
V9, V10, V11 = '/workspace/taylor/voice9', '/workspace/taylor/voice10', '/workspace/taylor/voice11'
os.makedirs(f'{V11}/prep', exist_ok=True)
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
R = {}
# 1. her dataset
man = [json.loads(l) for l in open(f'{V9}/data/manifest.jsonl') if l.strip()]
wavs = sorted(glob.glob(f'{V9}/data/wavs/*.wav'))
bad = [r['id'] for r in man if not os.path.exists(f"{V9}/data/{r['file']}") or sha(f"{V9}/data/{r['file']}") != r.get('sha256')]
srs = sorted({sf.info(w).samplerate for w in wavs})
R['her_dataset'] = {'manifest_rows': len(man), 'wav_files': len(wavs), 'sha256_mismatch_or_missing': bad, 'sample_rates': srs,
                    'minutes': round(sum(sf.info(w).duration for w in wavs) / 60, 2), 'ok': len(man) == 69 and len(wavs) == 69 and not bad}
try:
    rm = json.load(open(f'{V9}/data/refs_manifest.json'))
    rbad = [r['id'] for r in rm if not os.path.exists(f"{V9}/data/refs/{r['id']}.wav") or ('sha256' in r and sha(f"{V9}/data/refs/{r['id']}.wav") != r['sha256'])]
    R['her_refs'] = {'n': len(rm), 'files': len(glob.glob(f'{V9}/data/refs/*.wav')), 'sha256_mismatch_or_missing': rbad, 'ok': len(rm) == 20 and not rbad}
except Exception as e:
    R['her_refs'] = {'error': repr(e)[:300]}
# 2. partner p345
pm = json.load(open(f'{V10}/partner/manifest.json'))
def chk(rows):
    miss = [r['id'] for r in rows if not os.path.exists(r['file'])]
    mism = [r['id'] for r in rows if os.path.exists(r['file']) and 'sha256' in r and sha(r['file']) != r['sha256']]
    return {'n': len(rows), 'missing': miss, 'sha256_mismatch': mism, 'with_sha256': sum('sha256' in r for r in rows)}
R['partner_p345'] = {'clips': chk(pm['clips']), 'sents': chk(pm['sents'])}
R['partner_p345']['ok'] = not any(R['partner_p345'][k]['missing'] or R['partner_p345'][k]['sha256_mismatch'] for k in ('clips', 'sents'))
# 3. strangers
st = {}
for f in ('STRANGERS.json', 'people_v10.json', 'partner_people.json', 'emb_cache.npz'):
    p = f'{V10}/strangers/{f}'
    st[f] = {'exists': os.path.exists(p), 'bytes': os.path.getsize(p) if os.path.exists(p) else 0}
try:
    z = np.load(f'{V10}/strangers/emb_cache.npz', allow_pickle=False)
    ks = list(z.keys()); st['emb_cache.npz'].update(n_arrays=len(ks), first_keys=ks[:6], shapes={k: list(z[k].shape) for k in ks[:6]})
except Exception as e:
    st['emb_cache.npz']['error'] = repr(e)[:300]
try:
    S = json.load(open(f'{V10}/strangers/STRANGERS.json')); st['STRANGERS.json']['composition'] = S.get('composition')
except Exception as e:
    st['STRANGERS.json']['error'] = repr(e)[:200]
try:
    pp = json.load(open(f'{V10}/strangers/people_v10.json'))
    st['people_v10.json']['top_keys'] = list(pp)[:12] if isinstance(pp, dict) else len(pp)
except Exception as e:
    st['people_v10.json']['error'] = repr(e)[:200]
st['globe_men_dir_files'] = len(glob.glob(f'{V10}/strangers/globe_men/**/*', recursive=True))
R['strangers'] = st
# 4. round-10 A artefacts
B = f'{V10}/build_blend'
R['A_artefacts'] = {
    'refs_m50': len(glob.glob(f'{B}/refs_blend/m50/v9r_*.wav')), 'refs_m50f5': len(glob.glob(f'{B}/refs_blend/m50f5/v9r_*.wav')),
    'm50f5_meta': os.path.exists(f'{B}/refs_blend/m50f5/meta.json'), 'm50f5_blend_pt': os.path.exists(f'{B}/refs_blend/m50f5/blend.pt'),
    'vectors_pt': os.path.exists(f'{B}/refs_blend/vectors.pt'), 'prompt_p_hi_w20': os.path.exists(f'{B}/refs_blend/prompts/p_hi_w20.wav'),
    'takes_Vum50f5': len(glob.glob(f'{B}/takes/Vum50f5/vox/l*_t*.wav')), 'takes_meta': os.path.exists(f'{B}/takes/Vum50f5/vox/meta.json'),
    'pack_Vum50f5lo': sorted(os.path.basename(p) for p in glob.glob(f'{B}/pack/Vum50f5lo/*')),
    'scripts': {s: os.path.exists(f'{B}/scripts/{s}') for s in ('c10.py', 'mkblend10.py', 'mkblend10m.py', 'mkprompt10.py', 'mkworld10.py',
                                                                 'render_vox10.py', 'screen10.py', 'sv10.py', 'drives_cbx.json')}}
try:
    mm = json.load(open(f'{B}/refs_blend/m50f5/meta.json'))
    R['A_artefacts']['m50f5_meta_summary'] = {k: mm.get(k) for k in ('cfg', 'w_her', 'w_partner', 'prompt', 'world')}
except Exception as e:
    R['A_artefacts']['m50f5_meta_error'] = repr(e)[:200]
# 5. re-render similarity
if os.path.exists(f'{V11}/a_check/rerender.json'):
    sys.path.insert(0, f'{V11}/tools')
    from svemb import embed, cos, f0_median
    rr = json.load(open(f'{V11}/a_check/rerender.json'))
    for key, t in rr['takes'].items():
        en, eo = embed(t['out']), embed(f'{B}/takes/Vum50f5/vox/{key}.wav')
        t.update(ecapa_new_vs_round10=round(cos(en['ecapa'], eo['ecapa']), 3), wavlm_new_vs_round10=round(cos(en['wavlm'], eo['wavlm']), 3),
                 f0_new=round(f0_median(t['out']), 1), f0_round10=round(f0_median(f'{B}/takes/Vum50f5/vox/{key}.wav'), 1))
    R['A_rerender'] = rr
json.dump(R, open(f'{V11}/prep/check11.json', 'w'), indent=1)
print(json.dumps(R)[:6000]); print('CHECK11-DONE', flush=True)
