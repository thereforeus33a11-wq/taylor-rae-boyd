"""Assemble voice8/screen/screen.json: every measurement, the drop rules applied in order, the reason for every drop,
the rank of every eligible voice and the lineup. Inputs are the files in screen/work, screen/judge, screen/recut and
the five finder reports. Usage: python3 build_screen.py"""
import json, os, statistics as st, hashlib

V8 = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice8'
S = V8 + '/screen'
W = S + '/work'
files = json.load(open(W + '/files.json'))
byw = {r['wav']: r['id'] for r in files}
meter = {}
for l in open(W + '/meter_samples.jsonl'):
    r = json.loads(l); meter[byw[r['file']]] = r
recut = json.loads(open(W + '/meter_recut2.jsonl').readline())
local = json.load(open(W + '/local_checks.json'))['per_file']
spk = json.load(open(W + '/spk_check.json'))
bw = json.load(open(W + '/bandwidth.json'))
judge = {}
for k in range(4):
    judge.update(json.load(open(f'{S}/judge/lp{k}.json')))
spend = [json.loads(l) for k in range(4) for l in open(f'{S}/judge/lp{k}.json.spend.log') if l.strip()]
judge_usd = round(sum(x['usd'] for x in spend), 4)
calib = [json.loads(l) for l in open(V8 + '/meter/work/dnn.jsonl') if l.strip()]

src = {}
for f in ['find_vctk/SOURCES_vctk.json', 'find_commonvoice/SOURCES_commonvoice.json', 'find_librivox/SOURCES_librivox.json',
          'find_other/SOURCES_other.json', 'find_ccweb/SOURCES_ccweb.json']:
    for c in json.load(open(f'{V8}/{f}'))['candidates']:
        src[c['id']] = (f, c)
VCTK = json.load(open(V8 + '/find_vctk/SOURCES_vctk.json'))
CV = json.load(open(V8 + '/find_commonvoice/SOURCES_commonvoice.json'))
LV = json.load(open(V8 + '/find_librivox/SOURCES_librivox.json'))

# ---------- per-candidate facts from the finder reports ----------
LIC = {
    'vctk': ('CC BY 4.0', 'https://creativecommons.org/licenses/by/4.0/legalcode', VCTK['licence_quote'] + ' (' + VCTK['licence_quote_source'].split(',')[0] + ')'),
    'globe': ('CC0 1.0', 'https://creativecommons.org/publicdomain/zero/1.0/', 'GLOBE_V2 README YAML: "license: cc0-1.0"; Common Voice: "Licensing Information: Public Domain, CC-0"'),
    'lv8': ('Public domain (LibriVox dedication; archive.org licenseurl = PD mark / CC0)', 'https://librivox.org/pages/public-domain/', 'LibriVox: "LibriVox recordings are in the public domain, which means people can do anything they like with them."'),
    'ami': ('CC BY 4.0', 'https://creativecommons.org/licenses/by/4.0/', 'AMI: "All of the signals and transcription, and some of the annotations, have been released publicly under the Creative Commons Attribution 4.0 International Licence (CC BY 4.0)." HF card: "license: cc-by-4.0"'),
    'icsi': ('CC BY 4.0', 'https://creativecommons.org/licenses/by/4.0/', 'see find_other/SOURCES_other.json licence_evidence'),
    'cremad': ('ODbL 1.0 + DbCL 1.0 (NOT CC; share-alike database licence)', 'https://opendatacommons.org/licenses/odbl/1-0/', 'see find_other/SOURCES_other.json'),
    'yt': ('CC BY 3.0 as asserted by the YODAS2 dataset card; item page NOT checked (youtube.com blocked, ids unreliable)', 'https://creativecommons.org/licenses/by/3.0/', '"The original content was released under CC BY 3.0." (espnet/yodas2 card)'),
    'ia': ('CC BY 3.0 (archive.org licenseurl; show notes say CC BY 4.0)', 'http://creativecommons.org/licenses/by/3.0/', 'archive.org metadata: "licenseurl": "http://creativecommons.org/licenses/by/3.0/"; show notes: "Everyday Superhumans is protected under the Creative Commons Attribution 4.0 . Feel free to use our podcast as you please as long as you give us a name drop!"'),
}
def fam(i):
    return i.split('_')[0] if not i.startswith('lv8') else 'lv8'

AGE = {  # one-line age evidence (full quotes are in the finder reports)
}
MIN = {}  # usable minutes of that speaker alone
for i, (f, c) in src.items():
    m = c.get('minutes_available')
    if isinstance(m, dict):
        m = m.get('non_overlapped_1.2_15s_segments', m.get('non_overlapped_1.2_15s_segments_in_mix', m.get('total')))
    MIN[i] = m

def finder_meter_clips(i):
    """Other meter/age-model readings of the same speaker made by the finders or the meter calibration."""
    f, c = src[i]; out = []
    if i.startswith('vctk_'):
        spk_ = i.split('_')[1]
        for r in calib:
            if f'vctk_{spk_}_' in r['file']:
                out.append({'clip': os.path.basename(r['file']), 'model_age': r['dnn_age_years'], 'p_child_max': r['dnn_p_child_max'],
                            'minor_flag': r['dnn_p_child_max'] > 0.3 or r['dnn_age_years'] < 18, 'by': 'meter calibration (age model only)'})
        cvcal = CV['age_meter']['calibration']['vctk_real_age_20_24_dnn_age']
        for k, v in cvcal.items():
            if k.split()[0] == spk_:
                out.append({'clip': 'find_commonvoice calibration clip', 'model_age': v, 'minor_flag': v < 18, 'by': 'find_commonvoice'})
    elif i.startswith('globe_'):
        s60 = c.get('screen_measures_60_clips', {}); sm = c.get('sample_measures', {})
        out.append({'clip': '60-clip screen', 'model_age': s60.get('dnn_age'), 'p_child': s60.get('dnn_p_child'), 'by': 'find_commonvoice'})
        out.append({'clip': 'finder sample', 'model_age': sm.get('dnn_age'), 'p_child': sm.get('dnn_p_child'), 'by': 'find_commonvoice'})
    elif i.startswith('lv8_'):
        for r in c['youth_meter'].get('other_clips', []):
            out.append({'clip': r['file'] + '@' + str(r.get('start_s')), 'recorded': r.get('recorded'), 'youth_score': r['youth_score'],
                        'verdict': r['verdict'], 'model_age': r['model_age'], 'p_child_max': r['p_child_max'], 'minor_flag': r.get('minor_flag'), 'by': 'find_librivox'})
    elif i.startswith(('ami_', 'icsi_', 'cremad_')):
        m = c.get('meter', {})
        out.append({'clip': c.get('meter_input'), 'youth_score': m.get('youth_score'), 'verdict': m.get('verdict'), 'model_age': m.get('dnn_age_years'),
                    'p_child': m.get('dnn_p_child'), 'flags': m.get('flags'), 'by': 'find_other'})
    elif i.startswith(('yt_', 'ia_')):
        for r in c['youth_meter']['clips']:
            out.append({'clip': r.get('meter_file'), 'youth_score': r['youth_score'], 'verdict': r['verdict'], 'model_age': r['model_age_years'],
                        'p_child_max': r['p_child_max'], 'snr_db': r.get('snr_db'), 'by': 'find_ccweb'})
    return out

def finder_judges(i):
    f, c = src[i]; out = {}
    for k in ('judge_flash', 'judge_flash_screen', 'judge_flash_minor_check', 'judges', 'judge'):
        if c.get(k):
            v = c[k]
            if isinstance(v, dict):
                v = {kk: vv for kk, vv in v.items() if kk not in ('usage', 'model', 'voice')}
            out[k] = v
    return out

def any_llm_minor_yes(i):
    fj = finder_judges(i)
    s = json.dumps(fj).lower()
    return '"could_be_under_18": "yes"' in s

# ---------- screen ----------
cands = [r for r in files if r['finder'] != 'control']
out = {}
for r in cands:
    i = r['id']; f, c = src[i]
    m = meter[i]; d = m['dnn']; lc = local[i]; j = judge.get(i, {})
    rec = {
        'id': i, 'finder': r['finder'], 'speaker': c.get('speaker'), 'source': c.get('source') or c.get('dataset'),
        'licence': LIC[fam(i)][0], 'licence_url': LIC[fam(i)][1], 'licence_quote': LIC[fam(i)][2],
        'age_evidence': c.get('age_evidence') if isinstance(c.get('age_evidence'), str) else (c.get('age_evidence') or {}).get('summary') or (c.get('age_evidence') or {}).get('label') or json.dumps(c.get('age_evidence'))[:400],
        'accent_reported': c.get('accent') or c.get('accent_self_report'), 'delivery': c.get('delivery'),
        'minutes_usable': MIN[i], 'sample_wav': r['wav'], 'sample_sha256': lc['sha256'],
        'finder_sample_sha256': c.get('sample_sha256') or (c.get('sample') or {}).get('sha256'),
        'meter_sample': {'youth_score': m['youth_score'], 'verdict': m['verdict'], 'model_age': d.get('dnn_age_years'),
                         'p_child_max': d.get('dnn_p_child_max'), 'p_female': d.get('dnn_p_female'), 'flags': m['flags'],
                         'exclude_candidate': m['exclude_candidate'], 'hnr_db_central': m['key_measures'].get('hnr_db_central'),
                         'h1h2_db_central': m['key_measures'].get('h1h2_db_central'), 'snr_db': m['quality'].get('snr_db')},
        'meter_other_clips': finder_meter_clips(i),
        'local': {k: lc.get(k) for k in ('dur_s', 'lufs_i', 'true_peak_dbfs', 'snr_est_db', 'f0_med_hz', 'f0_p10_hz', 'f0_p90_hz',
                                          'f0_range_st_p5_p95', 'centroid_hz_med', 'hf_ratio_db_2_5k_vs_0_1k', 'pause_tonal_peak_db', 'low_f0_frac_lt140')},
        'audio_format': bw[i],
        'listen_proxy': {k: v for k, v in j.items() if not k.startswith('_')} if j else None,
        'listen_proxy_usd': j.get('_usd') if j else None,
        'finder_judges': finder_judges(i),
        'drops': [], 'holds': [], 'notes': [],
    }
    out[i] = rec

def drop(i, rule, why): out[i]['drops'].append({'rule': rule, 'why': why})
def hold(i, rule, why): out[i]['holds'].append({'rule': rule, 'why': why})

for i, rec in out.items():
    # R1 licence
    if i.startswith('cremad'):
        drop(i, 'R1 licence', 'ODbL/DbCL database licence: not public domain, CC0 or CC BY')
    if i.startswith('yt_'):
        hold(i, 'R1 licence', 'YODAS2 asserts CC BY 3.0, but the item page could not be read (youtube.com blocked; YODAS2 ids are not reliable YouTube ids). '
             'The project uses only items whose own page carries the licence (USER_VERDICTS.md), so this stays out until someone verifies the page.')
    # R2 possible minor: meter (sample or any other clip) or any LLM check
    if rec['meter_sample']['exclude_candidate']:
        drop(i, 'R2 possible minor', f"youth meter POSSIBLE MINOR on the sample (model age {rec['meter_sample']['model_age']}, p_child_max {rec['meter_sample']['p_child_max']})")
    flagged = [x for x in rec['meter_other_clips'] if x.get('minor_flag') or (x.get('p_child_max') or 0) > 0.3 or (x.get('model_age') or 99) < 18]
    if flagged:
        drop(i, 'R2 possible minor', 'age model flags a possible minor on another clip of the same speaker: ' +
             '; '.join(f"{x['clip']} model age {x.get('model_age')}" + (f", p_child_max {x.get('p_child_max')}" if x.get('p_child_max') is not None else '') for x in flagged))
    if rec['listen_proxy'] and str(rec['listen_proxy'].get('could_be_under_18', '')).lower().startswith('y'):
        drop(i, 'R2 possible minor', f"listen-proxy judge (this screen): could_be_under_18 = yes (bracket {rec['listen_proxy']['age_bracket']})")
    if any_llm_minor_yes(i):
        drop(i, 'R2 possible minor', 'a finder LLM check answered could_be_under_18 = yes')
    # R3 youth meter old / borderline on the sample
    if rec['meter_sample']['verdict'] in ('old', 'borderline'):
        drop(i, 'R3 not young', f"youth meter {rec['meter_sample']['verdict']} on the sample ({rec['meter_sample']['youth_score']}, model age {rec['meter_sample']['model_age']})")
    # R4 minutes
    if (rec['minutes_usable'] or 0) < 5:
        drop(i, 'R4 minutes', f"only {rec['minutes_usable']} min of her own usable speech (need >= 5)")
    # R5 clip problems
    lp = rec['listen_proxy'] or {}
    others = [o for o in lp.get('other_sounds', []) if o in ('music', 'other voice')]
    if (lp.get('speakers') or 1) > 1 or others:
        if i == 'ia_es_ashleyf':
            rec['notes'].append('Finder sample has a brief male host interjection (judge: 2 speakers; F0 trace ~95-133 Hz near 1210.6 s). '
                                'Replaced by a guest-only re-cut (screen/recut/ia_es_ashleyf_recut.wav) that the judge heard as 1 speaker.')
        else:
            drop(i, 'R5 clip', f"second voice or music in the clip (judge: speakers {lp.get('speakers')}, other sounds {lp.get('other_sounds')})")
    if any('noisy' in fl for fl in rec['meter_sample']['flags']) and (rec['meter_sample']['snr_db'] or 99) < 25:
        drop(i, 'R5 clip', f"bad audio: room/outdoor noise under the voice (SNR {rec['meter_sample']['snr_db']} dB, meter noisy flag)")
    elif any('noisy' in fl for fl in rec['meter_sample']['flags']):
        rec['notes'].append(f"meter noisy flag (SNR {rec['meter_sample']['snr_db']} dB): score may lean old")

# Ashley: re-cut sample replaces the finder sample
a = out['ia_es_ashleyf']
rc = json.load(open(S + '/recut/ia_es_ashleyf_recut.json'))
a['sample_wav'] = S + '/recut/ia_es_ashleyf_recut.wav'
a['sample_sha256'] = hashlib.sha256(open(a['sample_wav'], 'rb').read()).hexdigest()
a['recut'] = {'segments_s': [[s_['start'], s_['end']] for s_ in rc['segments']], 'source': rc['source'], 'source_sha256': rc['source_sha256'],
              'method': 'tools/recut_guest.py: stretches with no male-range F0 run (<145 Hz for >=0.15 s) within 0.6 s, every 1.5 s CAM++ window closer to the guest than the host by >=0.15; her self-introduction (name, business) left out; 0.3 s gaps; loudnorm -18 LUFS / -1.5 dBTP; 24 kHz',
              'judge_on_v1_superset': {k: v for k, v in judge['ia_es_ashleyf_recut'].items() if not k.startswith('_')},
              'judge_note': 'judged clip v1 = these 3 stretches + her self-introduction (sha256 62ac179a53bb38d72e9fee8c9e53aded5eaf70fb0a4092fe4f2ff71169921ab3, since deleted); 1 speaker, no other sounds',
              'meter': {'youth_score': recut['youth_score'], 'verdict': recut['verdict'], 'model_age': recut['dnn']['dnn_age_years'],
                        'p_child_max': recut['dnn']['dnn_p_child_max'], 'flags': recut['flags'], 'snr_db': recut['quality']['snr_db'],
                        'p_female': recut['dnn']['dnn_p_female'], 'hnr_db_central': recut['key_measures']['hnr_db_central'],
                        'h1h2_db_central': recut['key_measures']['h1h2_db_central'], 'exclude_candidate': recut['exclude_candidate']}}
a['meter_other_clips'].append({'clip': 'finder sample (contains host interjection)', 'youth_score': a['meter_sample']['youth_score'],
                               'verdict': a['meter_sample']['verdict'], 'model_age': a['meter_sample']['model_age'], 'by': 'screen'})
a['meter_sample'] = dict(a['recut']['meter'])
a['listen_proxy_original_sample'] = a['listen_proxy']
lr = json.load(open(W + '/local_checks_recut.json'))['per_file']['ia_es_ashleyf_recut']
a['local_original_sample'] = a['local']
a['local'] = {k: lr.get(k) for k in a['local']}
a['audio_format'] = {'sample_rate_hz': 24000, 'bandwidth_hz_50db': a['audio_format']['bandwidth_hz_50db'], 'note': 'recut from the 128 kb/s podcast mp3'}
a['listen_proxy'] = a['recut']['judge_on_v1_superset']

# ---------- rank the eligible ----------
def scores(rec):
    ys = [rec['meter_sample']['youth_score']] + [x['youth_score'] for x in rec['meter_other_clips'] if x.get('youth_score') is not None]
    med = st.median(ys)
    lp = rec['listen_proxy'] or {}
    pen = 0.0; why = []
    if lp.get('age_bracket') == '35+': pen += 1.0; why.append('judge heard 35+ (-1.0)')
    if str(lp.get('matronly', '')).lower().startswith('y'): pen += 0.5; why.append('judge: matronly (-0.5)')
    if any(x.get('verdict') == 'borderline' for x in rec['meter_other_clips']): pen += 0.5; why.append('a borderline meter clip (-0.5)')
    youth = max(0.0, min(10.0, med) - pen)
    L = [lp.get('liveliness'), lp.get('natural_talking')]
    fj = rec['finder_judges']
    for v in fj.values():
        if isinstance(v, dict):
            sj = v.get('screen_judge', v)
            if isinstance(sj, dict):
                for k in ('liveliness', 'natural_talking'):
                    if isinstance(sj.get(k), (int, float)): L.append(sj[k])
    L = [x for x in L if isinstance(x, (int, float))]
    lively = sum(L) / len(L) if L else 5
    q = lp.get('recording_quality') or 7
    mins = rec['minutes_usable'] or 0
    qm = 0.5 * q + 0.5 * min(10, mins / 3) - (1.0 if rec['audio_format']['sample_rate_hz'] < 22050 else 0)
    south = lp.get('southern_us') or 1
    total = 0.55 * youth + 0.25 * lively + 0.12 * qm + 0.08 * south
    return {'youth_clips_median': round(med, 2), 'youth_clips': ys, 'youth_penalties': why, 'youth_rank_score': round(youth, 2),
            'lively_natural': round(lively, 2), 'quality_minutes': round(qm, 2), 'southern': south, 'rank_score': round(total, 2),
            'weights': 'rank_score = 0.55 youth + 0.25 lively/natural + 0.12 quality/minutes + 0.08 Southern'}

for i, rec in out.items():
    rec['status'] = 'dropped' if rec['drops'] else ('held' if rec['holds'] else 'eligible')
    if rec['status'] != 'dropped':
        rec['rank_inputs'] = scores(rec)
elig = sorted([i for i in out if out[i]['status'] == 'eligible'], key=lambda i: -out[i]['rank_inputs']['rank_score'])
for n, i in enumerate(elig, 1): out[i]['rank'] = n

controls = {}
for i in ('R7_A', 'R7_B', 'R7_C'):
    m = meter[i]; controls[i] = {'wav': [r['wav'] for r in files if r['id'] == i][0], 'sha256': local[i]['sha256'],
                                 'meter': {'youth_score': m['youth_score'], 'verdict': m['verdict'], 'model_age': m['dnn']['dnn_age_years']},
                                 'listen_proxy': {k: v for k, v in judge[i].items() if not k.startswith('_')}}
json.dump({'built': '2026-12-08', 'controls': controls, 'candidates': out, 'eligible_ranked': elig,
           'judge_usd_this_screen': judge_usd, 'judge_calls': len(spend),
           'speaker_embedding_check': {'baseline_known_different_speaker_pairs': spk['baseline_known_different_speaker_pairs'],
                                       'cross_top30': spk['cross_top30']}}, open(S + '/screen_draft.json', 'w'), indent=1, default=str)
print('judge_usd', judge_usd, 'calls', len(spend))
for i in out:
    r = out[i]
    print(i.ljust(16), r['status'].ljust(8), r.get('rank', ''), r.get('rank_inputs', {}).get('rank_score', ''), r.get('rank_inputs', {}).get('youth_rank_score', ''),
          r.get('rank_inputs', {}).get('lively_natural', ''), r.get('rank_inputs', {}).get('quality_minutes', ''), '|', '; '.join(d['rule'] for d in r['drops'] + r['holds']))
