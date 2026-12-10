"""Round-13 job lists (help venv, CPU; -I). Writes jobs/<name>.json for vc13.py, render13.py and cbx13.py.
  convA        her picked segments -> T0, T1, T2 (raw conversions)
  D            the male donor performer (D): 12 bank sentences and 10 test lines x 3 deliveries x 3 takes, speech engine 2
               controllable clone, voice reference = bank13/prompts/D_ref.wav (p227 sentences), note per delivery
  Dpick        pick D's take per bank sentence / test line and delivery: guard = F0 median inside p227's own p10-p90
               range +-3 st and WER <= 0.05, then the round-12 rank; writes bank13/D/picks.json (+ rescue list)
  convD        D bank picks -> T1 and T2 (raw); every guard-passing D test take -> T1 (raw, for C3)
  cands        S0 (P_flat recipe on the neutral lines, dataset clips), C1, C2, C4, C5, C7 (engine 2), C6 (engine 1)
  rescue V..   3 rescue takes (t3-t5) for the lines of variant folder V whose pick failed (res/pick_V.json)"""
import json, os, sys, glob, re
sys.path.insert(0, '/workspace/taylor/voice13/tools')
from c13 import *
J = f'{V13}/jobs'; os.makedirs(J, exist_ok=True)
MM = {int(k): v for k, v in json.load(open(f'{V13}/build/moodmap13.json'))['test_line_to_bank'].items()}
NM = {int(k): v for k, v in json.load(open(f'{V13}/build/moodmap13.json'))['neutral_line_to_bank'].items()}
try:
    HER = json.load(open(f'{BANK}/her/segments.json')); SEG = {s['id']: s for s in HER['segments']}; HP = HER['picks']
except FileNotFoundError:
    HER = SEG = HP = None
DEL = ('G', 'P', 'B')


def dump(name, jobs):
    json.dump(jobs, open(f'{J}/{name}.json', 'w'), indent=1, ensure_ascii=False); print(name, len(jobs), flush=True)


def her_ids():
    s = set()
    for dv in HP.values(): s |= set(dv['top3']) | {dv['G'], dv['P'], dv['B']}
    return sorted(s)


def ctrl(out, say, note, ref, seed, info):
    return {'out': out, 'say': say, 'text': f'({note}){say}', 'mode': 'controllable', 'ref': ref, 'seed': seed, 'info': info}


op = sys.argv[1]
if op == 'convA':
    dump('convA', [{'timbre': T, 'src': SEG[i]['file'], 'out': f'{BANK}/her/conv/{T}/raw/{i}.wav'} for T in ('T0', 'T1', 'T2') for i in her_ids()])
elif op == 'D':
    jobs = []
    for d in DEL:
        for b, (mood, txt) in BANK13.items():
            for k in range(3):
                jobs.append(ctrl(f'{BANK}/D/{d}/bank/b{b:02d}_t{k}.wav', txt, NOTES[d], f'{BANK}/prompts/D_ref.wav', seed_of(f'D{d}b', b, k),
                                 {'who': 'D', 'delivery': d, 'bank': b, 'mood': mood, 'take': k}))
        for i in range(10):
            for k in range(3):
                jobs.append(ctrl(f'{BANK}/D/{d}/test/l{i}_t{k}.wav', LINES[i], NOTES[d], f'{BANK}/prompts/D_ref.wav', seed_of(f'D{d}t', i, k),
                                 {'who': 'D', 'delivery': d, 'line': i, 'take': k}))
    dump('D', jobs)
elif op in ('Dpick', 'Drescue'):
    M = {}
    for p in glob.glob(f'{V13}/res/metrics_*.json'): M.update(json.load(open(p)))
    prov = json.load(open(f'{SRC}/PROVENANCE13_pod.json'))['D_ref']
    lo, hi = prov['p227_f0_p10_p90']; lo, hi = lo * 2 ** (-3 / 12), hi * 2 ** (3 / 12)
    picks, rescue = {}, []
    for d in DEL:
        for kind, n in (('bank', list(BANK13)), ('test', list(range(10)))):
            for u in n:
                stem = f'b{u:02d}' if kind == 'bank' else f'l{u}'
                ks = sorted(k for k in M if k.startswith(f'bank13/D/{d}/{kind}/{stem}_t'))
                ok = [k for k in ks if lo <= M[k]['f0'] <= hi and M[k]['wer'] <= 0.05 and M[k]['clip_runs'] == 0 and M[k]['max_pause'] <= 1.2]
                ok.sort(key=lambda k: (M[k]['wer'], -M[k]['live']))
                picks[f'{d}/{kind}/{stem}'] = {'pick': ok[0] if ok else None, 'guard_pass': ok, 'n_takes': len(ks),
                                              'f0': {k: M[k]['f0'] for k in ks}, 'wer': {k: M[k]['wer'] for k in ks}}
                if not ok and len(ks) < 6: rescue.append((d, kind, u))
    json.dump({'guard_hz': [round(lo, 1), round(hi, 1)], 'picks': picks, 'rescue': rescue}, open(f'{BANK}/D/picks.json', 'w'), indent=1)
    print('D picks', sum(1 for v in picks.values() if v['pick']), '/', len(picks), 'rescue', rescue, flush=True)
    if op == 'Drescue':
        jobs = []
        for d, kind, u in rescue:
            txt = BANK13[u][1] if kind == 'bank' else LINES[u]; stem = f'b{u:02d}' if kind == 'bank' else f'l{u}'
            for k in range(3, 6):
                jobs.append(ctrl(f'{BANK}/D/{d}/{kind}/{stem}_t{k}.wav', txt, NOTES[d], f'{BANK}/prompts/D_ref.wav',
                                 seed_of(f'D{d}{kind[0]}', u, k), {'who': 'D', 'delivery': d, kind: u, 'take': k, 'rescue': True}))
        dump('Drescue', jobs)
elif op == 'convD':
    P = json.load(open(f'{BANK}/D/picks.json'))['picks']; jobs = []
    for key, v in P.items():
        d, kind, stem = key.split('/')
        if kind == 'bank' and v['pick']:
            for T in ('T1', 'T2'):
                jobs.append({'timbre': T, 'src': f"{V13}/{v['pick']}", 'out': f'{BANK}/D_{T}/{d}/raw/{stem}.wav'})
        if kind == 'test':
            for k in v['guard_pass']:
                jobs.append({'timbre': 'T1', 'src': f'{V13}/{k}', 'out': f'{BUILD}/C3/{d}/raw/{os.path.basename(k)}'})
    dump('convD', jobs)
    for d in DEL:   # meta (spoken text) for C3 take folders
        os.makedirs(f'{BUILD}/C3/{d}/takes', exist_ok=True)
        json.dump({f'l{i}_t{k}': {'say': LINES[i], 'line': i, 'take': k} for i in range(10) for k in range(6)},
                  open(f'{BUILD}/C3/{d}/takes/meta.json', 'w'), indent=1)
elif op == 'cands':
    e2, e1 = [], []
    hr = lambda T, sid: f'{BANK}/her/conv/{T}/ref/{sid}.wav'
    # S0: P_flat recipe (T0 refs, drive top-1 pick, P note) on the neutral lines
    for i in range(10):
        for k in range(3):
            e2.append(ctrl(f'{TAK}/S0_P/l{i}_t{k}.wav', NEUTRAL[i], NOTES['P'], hr('T0', HP[DRIVE[i]]['B']), seed_of('S0_P', i, k),
                           {'variant': 'S0', 'delivery': 'P', 'line': i, 'take': k, 'ref_seg': HP[DRIVE[i]]['B']}))
    for d in DEL:
        for i in range(10):
            hs = HP[DRIVE[i]][d]; b = MM[i]; bs = f'b{b:02d}'
            for k in range(3):
                inf = lambda v, **x: dict({'variant': v, 'delivery': d, 'line': i, 'take': k}, **x)
                e2.append(ctrl(f'{TAK}/C1_{d}/l{i}_t{k}.wav', LINES[i], NOTES[d], hr('T1', hs), seed_of(f'C1_{d}', i, k), inf('C1', ref_seg=hs)))
                e2.append(ctrl(f'{TAK}/C2_{d}/l{i}_t{k}.wav', LINES[i], NOTES[d], hr('T2', hs), seed_of(f'C2_{d}', i, k), inf('C2', ref_seg=hs)))
                e2.append(ctrl(f'{TAK}/C4_{d}/l{i}_t{k}.wav', LINES[i], NOTES[d], f'{BANK}/D_T1/{d}/ref/{bs}.wav', seed_of(f'C4_{d}', i, k), inf('C4', bank=b)))
                e2.append(ctrl(f'{TAK}/C7_{d}/l{i}_t{k}.wav', LINES[i], NOTES[d], f'{BANK}/D_T1m/{d}/ref/{bs}.wav', seed_of(f'C7_{d}', i, k), inf('C7', bank=b)))
                e2.append({'out': f'{TAK}/C5_{d}/l{i}_t{k}.wav', 'say': LINES[i], 'text': LINES[i], 'mode': 'ultimate',
                           'ref': f'{BANK}/C5prompts/{d}/l{i}.wav', 'prompt_text': SEG[hs]['text'] + ' ' + BANK13[b][1],
                           'seed': seed_of(f'C5_{d}', i, k), 'info': inf('C5', ref_seg=hs, bank=b)})
                e1.append({'out': f'{TAK}/C6_{d}/l{i}_t{k}.wav', 'say': LINES[i], 'text': LINES[i], 'cond': f'{BANK}/C6cond/{d}/l{i}.wav',
                           'delivery': d, 'seed': seed_of(f'C6_{d}', i, k), 'info': inf('C6', bank=b)})
    dump('cands_e2', e2); dump('cands_e1', e1)
elif op == 'rescue':
    e2, e1 = [], []
    allj = {j['out']: j for j in json.load(open(f'{J}/cands_e2.json'))}
    allj1 = {j['out']: j for j in json.load(open(f'{J}/cands_e1.json'))}
    for v in sys.argv[2:]:
        pk = json.load(open(f'{RES}/pick_{v}.json'))
        for i, p in pk['pick'].items():
            if p['defects'] or not p['f0_in_window']:
                for k in range(3, 6):
                    base = f'{TAK}/{v}/l{i}_t0.wav'
                    src = allj.get(base) or allj1.get(base)
                    if not src: continue
                    j = dict(src); j['out'] = f'{TAK}/{v}/l{i}_t{k}.wav'; j['seed'] = src['seed'] + k
                    j['info'] = dict(src['info'], take=k, rescue=True)
                    (e1 if 'cond' in j else e2).append(j)
    dump('rescue_e2', e2); dump('rescue_e1', e1)
