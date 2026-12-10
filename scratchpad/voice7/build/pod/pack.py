"""Pack the picked takes for download (help venv): pack/<variant>/<teacher>/l<i>_t<k>.flac (lossless copy of the take at its
own rate) + pack/manifest.json (variant recipes from refs7 meta, per-take teacher settings and seeds, screen metrics)."""
import json, os, shutil, subprocess, sys
import soundfile as sf
sys.path.insert(0, '/workspace/taylor/voice7/build/pod')
from b7 import W, TK, R7, RES, chosen
DELIV = sys.argv[1].split(',')
sc = json.load(open(f'{RES}/screen.json')); import glob as _g
M = {}
for _f in [f'{RES}/take_metrics.json'] + _g.glob(f'{RES}/tm_*.json'):
    try: M.update(json.load(open(_f)))
    except Exception: pass
P = f'{W}/pack'; shutil.rmtree(P, ignore_errors=True); os.makedirs(P)
man = {'variants': {}, 'screen_rules': sc.get('rules'), 'jump_bar': sc['jump_bar'], 'distinctness': {}, 'source_half_split': sc['source_half_split'],
       'cross_source': sc['cross_source']}
for v, tp in sc['picks'].items():
    if v not in DELIV: continue
    c = chosen()[v]; rm = json.load(open(f"{R7}/{c['dir']}/meta.json"))
    man['variants'][v] = {'refs_dir_on_pod': f"{R7}/{c['dir']}", 'chosen': c, 'ref_meta': rm, 'teachers': {}}
    man['distinctness'][v] = {t: {k: sc['variants'][v][t].get(k) for k in ('ecapa_to_sources', 'wavlm_to_sources')} for t in sc['variants'][v]}
    for t, picks in tp.items():
        tm = json.load(open(f'{TK}/{v}/{t}/meta.json')); d = f'{P}/{v}/{t}'; os.makedirs(d, exist_ok=True)
        rec = {'screen': {k: sc['variants'][v][t][k] for k in ('n_takes', 'n_pass', 'short_lines', 'mean_wer_picked', 'mean_live_picked', 'fail_reasons')}, 'takes': {}}
        for i, ks in picks.items():
            for key in ks:
                name = os.path.basename(key)[:-4]
                w, sr = sf.read(f'{TK}/{key}'); sf.write(f'{d}/{name}.flac', w, sr, subtype='PCM_16')
                mt = {k: x for k, x in M[key].items() if k not in ('ecapa', 'wavlm', 'mtime')}
                rec['takes'][name] = {'settings': tm[name], 'metrics': mt, 'score': sc['variants'][v][t]['score'][key]}
        man['variants'][v]['teachers'][t] = rec
json.dump(man, open(f'{P}/manifest.json', 'w'), indent=1, ensure_ascii=False)
subprocess.run(f'cp {RES}/screen.json {RES}/sv_sources.json {RES}/refcheck.json {P}/ && cd {W} && tar cf pack.tar pack && sha256sum pack.tar > pack.tar.sha256 && ls -la pack.tar', shell=True)
print('PACK-DONE', flush=True)
