"""voice12 PREP: are the MX6, MX8 and round-10 C recipes reproducible from the volume? (help venv, CPU, read only)
For each base: every input file present (her refs, converted/shifted refs, mix vectors, partner prompt, scripts), sha256 of
the refs and packed lines, WORLD parameters from the refs' meta.json, and for EVERY stored take the seed, reference and
words in meta.json checked against the c12.py formulas (so a later stage can re-render any take exactly).
Writes smoke/res/recipes.json. Usage: run12.sh help -I tools/recipes12.py"""
import glob, hashlib, json, os, sys
sys.path.insert(0, '/workspace/taylor/voice12/tools')
from c12 import *


def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def ex(p): return os.path.exists(p)


out = {}
common = {'her_refs_dir': REFS, 'her_refs_sha256': {os.path.basename(p)[:-4]: sha(p) for p in sorted(glob.glob(f'{REFS}/*.wav'))},
          'her_clips_69': len(HER_WAVS), 'refs_manifest': ex(f'{DATA}/refs_manifest.json'),
          'p345_sents_present': sum(ex(p) for p in PSENTS), 'p301_sents_present': sum(ex(p) for p in P2SENTS),
          'stranger_emb_cache': ex(f'{V10}/strangers/emb_cache.npz'), 'people_v10': ex(f'{V10}/strangers/people_v10.json')}
out['common'] = common
for v in ('MX6', 'MX8'):
    cfg = MX_CFG[v]; rd = f'{MX_RB}/{cfg}'; td = f'{MX_TK}/{v}/vox'
    mrefs = json.load(open(f'{rd}/meta.json')); msrc = json.load(open(f'{MX_RB}/t50/meta.json'))
    tm = json.load(open(f'{td}/meta.json'))
    bad = []
    for i in range(10):
        for k in range(3):
            key = f'l{i}_t{k}'; m = tm.get(key)
            if m is None or not ex(f'{td}/{key}.wav'): bad.append((key, 'missing')); continue
            r, rt, rid = mx_ref(v, i)
            if m['seed'] != seed_mx(v, i, k): bad.append((key, 'seed', m['seed'], seed_mx(v, i, k)))
            if m['reference'] != r: bad.append((key, 'ref', m['reference'], r))
            if m['reference_text'] != rt: bad.append((key, 'ref_text'))
            if m['text'] != LINES[i]: bad.append((key, 'text'))
            if (m['cfg_value'], m['inference_timesteps']) != (2.0, 10): bad.append((key, 'cfg/steps'))
    pk = json.load(open(f'{V11}/build_mix/res/pick_{v}.json'))
    out[v] = {'refs_dir': rd, 'refs_n': len(glob.glob(f'{rd}/v9r_*.wav')), 'refs_sha256': {os.path.basename(p)[:-4]: sha(p) for p in sorted(glob.glob(f'{rd}/v9r_*.wav'))},
              'refs_world': mrefs.get('world'), 'refs_f0_summary': mrefs.get('summary'), 'refs_src_cfg': mrefs.get('src_cfg'),
              'mix_weights': {k: msrc.get(k) for k in ('w_her', 'w_p345', 'w_p301')}, 'mix_prompt': msrc.get('prompt'), 'mix_prompt_present': ex(msrc.get('prompt', '')),
              'mix_method': msrc.get('method'), 'vectors_her_p345': ex(f'{V10}/build_blend/refs_blend/vectors.pt'), 'vectors_p301': ex(f'{MX_RB}/vectors_p301.pt'),
              'blend_pt': ex(f'{rd}/blend.pt'), 't50_refs_n': len(glob.glob(f'{MX_RB}/t50/v9r_*.wav')),
              'perf_map': 'g', 'line_refs': [mx_ref(v, i)[2] for i in range(10)],
              'takes_n': len(glob.glob(f'{td}/l*_t*.wav')), 'takes_meta_mismatches': bad,
              'engine_mode': tm['l0_t0'].get('mode'), 'engine': 'speech engine 2 (ultimate clone)', 'cfg_steps': [2.0, 10],
              'picked': {i: pk['pick'][str(i)]['take'] for i in range(10)},
              'pack_sha256': {os.path.basename(p): sha(p) for p in sorted(glob.glob(f'{V11}/build_mix/pack/{v}/*.wav'))},
              'scripts': {s: ex(f'{V11}/build_mix/scripts/{s}') for s in ('c11m.py', 'mkmix11.py', 'mkprompt11m.py', 'world11m.py', 'render11m.py', 'screen11m.py', 'sv11m.py')},
              'stage_scripts': {s: ex(f'{V11}/build_mix/inst/{s}') for s in ('s1.sh', 's2.sh', 's3.sh')}}
    print(v, 'refs', out[v]['refs_n'], 'takes', out[v]['takes_n'], 'mismatches', len(bad), 'world', out[v]['refs_world'], flush=True)
# round-10 C
tl = json.load(open(f'{C10_TK_LITE}/meta.json')); tp = json.load(open(f'{C10_TK_POST}/meta.json'))
bad = []
for i in range(10):
    for k in range(3):
        key = f'l{i}_t{k}'; m = tl.get(key); q = tp.get(key)
        if m is None or not ex(f'{C10_TK_LITE}/{key}.wav'): bad.append((key, 'lite missing')); continue
        if q is None or not ex(f'{C10_TK_POST}/{key}.wav'): bad.append((key, 'post missing')); continue
        r, rt, rid = c10_ref(i)
        if m['seed'] != seed_c10(i, k): bad.append((key, 'seed', m['seed'], seed_c10(i, k)))
        if m['reference'] != r: bad.append((key, 'ref', m['reference'], r))
        if m.get('reference_text') != rt: bad.append((key, 'ref_text'))
        if m['text'] != LINES[i]: bad.append((key, 'text'))
        pw_ = q.get('post_world', {})
        if (pw_.get('pitch_st'), pw_.get('formant')) != (C10_POST['pitch_st'], C10_POST['formant']): bad.append((key, 'post', pw_.get('pitch_st'), pw_.get('formant')))
mr = json.load(open(f'{C10_RL}/meta.json'))
out['C10'] = {'refs_dir': C10_RL, 'refs_n': len(glob.glob(f'{C10_RL}/v9r_*.wav')), 'refs_sha256': {os.path.basename(p)[:-4]: sha(p) for p in sorted(glob.glob(f'{C10_RL}/v9r_*.wav'))},
              'refs_meta_keys': list(mr.keys())[:12], 'refs_world': {k: mr.get(k) for k in ('level', 'lv', 'world', 'formant', 'pitch_st') if k in mr},
              'line_refs': C10_LINE_REF, 'pre_world': C10_PRE, 'post_world': C10_POST,
              'takes_lite_n': len(glob.glob(f'{C10_TK_LITE}/l*_t*.wav')), 'takes_post_n': len(glob.glob(f'{C10_TK_POST}/l*_t*.wav')),
              'takes_meta_mismatches': bad, 'engine_mode': tl['l0_t0'].get('mode'), 'cfg_steps': [tl['l0_t0'].get('cfg_value'), tl['l0_t0'].get('inference_timesteps')],
              'sr_engine': tl['l0_t0'].get('sr'),
              'picked_sha256': {os.path.basename(p): sha(p) for p in sorted(glob.glob(f'{V10}/build_shift/picked/shift_post7f86/*.wav'))},
              'pack_sha256': {os.path.basename(p): sha(p) for p in sorted(glob.glob(f'{V10}/build_shift/pack/shift_post7f86/*.wav'))},
              'scripts': {s: ex(f'{V10}/build_shift/pod/{s}') for s in ('bs.py', 'render_vox_shift.py', 'post_world.py', 'mkrefs_shift.py', 'pack_shift.py', 'eval_shift.py', 'chain_full.sh', 'refs_text.json')}}
print('C10 refs', out['C10']['refs_n'], 'lite', out['C10']['takes_lite_n'], 'post', out['C10']['takes_post_n'], 'mismatches', len(bad), flush=True)
os.makedirs(f'{V12}/smoke/res', exist_ok=True)
json.dump(out, open(f'{V12}/smoke/res/recipes.json', 'w'), indent=1)
print('RECIPES-DONE', flush=True)
