"""Compile SOURCES_other.json from the work files; verify sample sha256; add local liveliness measures per sample."""
import hashlib, json, os, re
import numpy as np, soundfile as sf, parselmouth

O = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice8/find_other'
V7 = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/find_datasets'
DATE = '2026-12-08'
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
jl = lambda f: [json.loads(l) for l in open(f'{O}/work/{f}.jsonl') if l.strip()]
judge = json.load(open(f'{O}/judge/judge_flash.json'))
idx = {json.loads(l)['file']: json.loads(l) for l in open(f'{O}/work/ami_index.jsonl')}

CC_BY = 'https://creativecommons.org/licenses/by/4.0/'
AMI_LIC = [
    {'url': 'https://huggingface.co/datasets/edinburghcstr/ami', 'quote': 'card YAML: "license:\\n- cc-by-4.0"; API tags: "license:cc-by-4.0", gated: false',
     'saved': 'lic/ami_hf_README.md, lic/ami_hf_api.json'},
    {'url': 'https://groups.inf.ed.ac.uk/ami/download/',
     'quote': 'All of the signals and transcription, and some of the annotations, have been released publicly under the '
              'Creative Commons Attribution 4.0 International Licence (CC BY 4.0).',
     'note': 'quoted from the web-search index of the official page; groups.inf.ed.ac.uk is not reachable from this container'}]
AMI_ATTR = ('AMI Meeting Corpus (AMI Consortium), CC BY 4.0. Cite: J. Carletta et al., "The AMI Meeting Corpus: '
            'A Pre-Announcement", MLMI 2005.')
ICSI_LIC = [
    {'url': 'https://huggingface.co/datasets/aaronyee/icsi-meeting-corpus/blob/main/ICSI/LICENCE.txt',
     'quote': 'The ICSI corpus and its annotations are released under the Creative Commons Attribution 4.0 license '
              'agreement (also called CC BY 4.0).', 'saved': 'lic/icsi_LICENCE.txt', 'sha256': sha(f'{O}/lic/icsi_LICENCE.txt')},
    {'url': 'https://huggingface.co/datasets/aaronyee/icsi-meeting-corpus',
     'quote': 'card: "license: cc-by-4.0"; "This repository is an unmodified copy of the ICSI Meeting Corpus public '
              'release 1.0 ... as produced by the distributor\'s official download builder." Distributor: University of '
              'Edinburgh (AMI Consortium), https://groups.inf.ed.ac.uk/ami/icsi/', 'saved': 'lic/icsi_hf_README.md'}]
ICSI_ATTR = ('ICSI Meeting Corpus, CC BY 4.0. Cite: A. Janin, D. Baron, J. Edwards, D. Ellis, D. Gelbart, N. Morgan, '
             'B. Peskin, T. Pfau, E. Shriberg, A. Stolcke and C. Wooters, "The ICSI Meeting Corpus", ICASSP 2003.')
CREMA_LIC = [
    {'url': 'https://github.com/CheyneyComputerScience/CREMA-D/blob/master/README.md',
     'quote': 'This Crowd-sourced Emotional Mutimodal Actors Dataset (CREMA-D) is made available under the Open Database '
              'License: http://opendatacommons.org/licenses/odbl/1.0/. Any rights in individual contents of the database '
              'are licensed under the Database Contents License: http://opendatacommons.org/licenses/dbcl/1.0/',
     'saved': V7 + '/lic/cremad_github_README.md'},
    {'url': 'https://opendatacommons.org/licenses/dbcl/1-0/',
     'quote': 'These rights explicitly include commercial use, and do not exclude any field of endeavour. ... You must comply with the ODbL.',
     'note': 'as recorded by the voice7 finder (voice7/find_datasets/SOURCES_datasets.json, cremad_1007)'},
    {'url': 'https://opendatacommons.org/licenses/odbl/1-0/',
     'quote': '4.6 Access to Derivative Databases. If You Publicly Use a Derivative Database or a Produced Work from a '
              'Derivative Database, You must also offer to recipients ... a copy in a machine readable form of ... the '
              'entire Derivative Database; or ... the alterations made to the Database or the method of making the alterations'}]


def liveliness(path):
    x, sr = sf.read(path, dtype='float64')
    p = parselmouth.Sound(x, sr).to_pitch_ac(time_step=0.01, pitch_floor=100, pitch_ceiling=600)
    f0 = p.selected_array['frequency']; f0 = f0[f0 > 0]
    st = 12 * np.log2(f0 / np.median(f0))
    # rough syllable rate: intensity peaks per voiced second
    it = parselmouth.Sound(x, sr).to_intensity(minimum_pitch=100).values[0]
    pk = np.sum((it[1:-1] > it[:-2]) & (it[1:-1] > it[2:]) & (it[1:-1] > np.max(it) - 25))
    return {'f0_median_hz': round(float(np.median(f0)), 1), 'f0_p10_hz': round(float(np.percentile(f0, 10)), 1),
            'f0_range_st_p10_p90': round(float(np.percentile(st, 90) - np.percentile(st, 10)), 2),
            'f0_sd_st': round(float(np.std(st)), 2), 'voiced_s': round(len(f0) * 0.01, 1),
            'intensity_peaks_per_s': round(float(pk / (len(x) / sr)), 2), 'duration_s': round(len(x) / sr, 2), 'sr': sr}


def judge_of(cid):
    j = judge.get(cid) or {}
    return {k: j.get(k) for k in ('speakers', 'gender', 'age', 'accent_heard', 'southern_us', 'liveliness', 'natural_talking',
                                  'expressiveness', 'recording_quality', 'voice_description', 'girlish', 'breathy',
                                  'famous_person')} | {'model': j.get('_model'), 'usage': j.get('_usage')}


cands, excluded = [], []
part_sha = sha(f'{O}/meta/ami_participants.xml')
for r in jl('ami_FEE029_firstpass') + jl('ami_1') + jl('ami_2'):
    spk = r['speaker']
    age_ev = {'label': f"age_at_collection={r['age_at_collection']} (AMI participants.xml, NXT annotations)",
              'xml': r.get('participants_xml'), 'source_url': 'https://github.com/ColingPaper2018/DialogueAct-Tagger/blob/'
              '4307e9899ed9058e80d0861530de124d4f134317/data/AMI/corpus/corpusResources/participants.xml',
              'official_origin': 'AMI manual annotations v1.6.x, corpusResources/participants.xml',
              'saved': 'meta/ami_participants.xml', 'saved_sha256': part_sha}
    base = {'id': f'ami_{spk}', 'source': 'AMI Meeting Corpus (scenario meetings, individual headset mic) via Hugging Face edinburghcstr/ami, config ihm',
            'speaker': spk, 'age_at_collection': r['age_at_collection'], 'region': r['region'], 'meetings': r['meetings'],
            'meter': r.get('meter'), 'meter_input': r.get('meter_input')}
    s = r.get('sample')
    if r.get('excluded') or r['id'] == 'ami_FEE029':
        why = r.get('excluded') or ('youth meter POSSIBLE MINOR flag on her clean speech (first pass, '
                                    f"p_child_max {r.get('dnn_p_child_max')}): excluded under the brief; sample deleted")
        excluded.append(base | {'reason': why, 'age_evidence': age_ev['label'],
                                'meter_on_sample': (s or {}).get('meter_on_sample')})
        continue
    files = sorted({(g['file'], g['row_group']) for g in s['segments']})
    assert sha(s['path']) == s['sha256']
    cands.append(base | {
        'dataset': 'AMI Meeting Corpus', 'dataset_url': 'https://huggingface.co/datasets/edinburghcstr/ami',
        'licence': 'CC BY 4.0', 'licence_url': CC_BY, 'licence_evidence': AMI_LIC, 'attribution': AMI_ATTR,
        'age_evidence': age_ev, 'accent': f"native English; region {', '.join(r['region'])} (participants.xml)",
        'delivery': 'spontaneous: design-team meeting role-play (4 people), conversational; headset mic, 16 kHz',
        'minutes_available': {'transcribed_total': r['minutes_total_transcribed'],
                              'non_overlapped_1.2_15s_segments': r['minutes_clean_nonoverlap'],
                              'note': 'her own headset channel; overlapped stretches carry other voices at low level'},
        'source_files': [{'url': f'https://huggingface.co/datasets/edinburghcstr/ami/resolve/main/{f}', 'row_group': g,
                          'lfs_sha256': idx[f].get('sha256_lfs'), 'size': idx[f].get('size')} for f, g in files],
        'retrieved': DATE,
        'sample_wav': s['path'], 'sample_sha256': s['sha256'], 'sample_duration_s': s['duration_s'],
        'sample_cut': f"{len(s['segments'])} of her non-overlapped segments (no other speaker's transcribed segment within 0.3 s), "
                      'joined with 0.35 s gaps and 10 ms fades; intro round and name mentions skipped; '
                      f"loudness {s['loudness']['output_lufs']} LUFS (ffmpeg ebur128), peak {s['loudness']['peak_dbfs']} dBFS, "
                      '16 kHz mono PCM16 (source rate)',
        'sample_segments': s['segments'], 'sample_loudness': s['loudness'], 'meter_on_sample': s['meter_on_sample'],
        'local_liveliness': liveliness(s['path']), 'judge': judge_of(f'ami_{spk}')})

spx_sha = sha(f'{O}/meta/icsi_speakers.xml')
lfs = {'Btr001': '560451445da33a916be8f13aced3a92f647dc410a0bf0575f9cb03d746791c3e',
       'Btr002': 'c69a4ac62cb3cc9f0aae6a3fd29732759995ec8e00779ec5f3fd4e33c6935e7f'}
for r in jl('icsi_1'):
    s = r['sample']
    assert sha(s['path']) == s['sha256']
    spk = r['speaker']
    cands.append({
        'id': f'icsi_{spk}', 'source': 'ICSI Meeting Corpus (Btr transcriber meetings, Berkeley 2001-02), mixed "interaction" stream',
        'speaker': spk, 'age_at_collection': r['age_at_collection'], 'region': r['region'], 'meetings': r['meetings'],
        'dataset': 'ICSI Meeting Corpus', 'dataset_url': 'https://huggingface.co/datasets/aaronyee/icsi-meeting-corpus',
        'licence': 'CC BY 4.0', 'licence_url': CC_BY, 'licence_evidence': ICSI_LIC, 'attribution': ICSI_ATTR,
        'age_evidence': {'label': f"<age>{r['age_at_collection']}</age> in ICSI/speakers.xml (speaker form)", 'xml': r['speakers_xml'],
                         'source_url': 'https://huggingface.co/datasets/aaronyee/icsi-meeting-corpus/blob/main/ICSI/speakers.xml',
                         'saved': 'meta/icsi_speakers.xml', 'saved_sha256': spx_sha},
        'accent': f"American English; {r['region']} (speakers.xml); education {r['education']}",
        'delivery': 'spontaneous: informal meeting of student transcribers, lots of laughter and overlap; 16 kHz mixed stream',
        'minutes_available': {'transcribed_total': r['minutes_total_transcribed'],
                              'non_overlapped_1.2_15s_segments_in_mix': r['minutes_clean_nonoverlap'],
                              'note': 'the HF copy has only the mixed stream; her own headset channel (more usable minutes) '
                                      'is in the official ICSI signal download, which is not reachable from this container'},
        'source_files': [{'url': f'https://huggingface.co/datasets/aaronyee/icsi-meeting-corpus/resolve/main/Signals/{m}/{m}.interaction.wav',
                          'lfs_sha256': lfs[m]} for m in r['meetings']] +
                        [{'url': f'https://huggingface.co/datasets/aaronyee/icsi-meeting-corpus/resolve/main/ICSI_original_transcripts/transcripts/{m}.mrt',
                          'saved': f'meta/icsi_{m}.mrt', 'sha256': sha(f'{O}/meta/icsi_{m}.mrt')} for m in r['meetings']],
        'retrieved': DATE, 'meter': r['meter'], 'meter_input': r['meter_input'],
        'sample_wav': s['path'], 'sample_sha256': s['sha256'], 'sample_duration_s': s['duration_s'],
        'sample_cut': f"{len(s['segments'])} of her segments with no other speaker's transcribed segment within 0.15 s, read by exact "
                      'byte range from the PCM WAV; digit-reading task lines skipped; 0.35 s gaps; '
                      f"{s['loudness']['output_lufs']} LUFS, 16 kHz mono PCM16 (source rate)",
        'sample_segments': s['segments'], 'sample_loudness': s['loudness'], 'meter_on_sample': s['meter_on_sample'],
        'local_liveliness': liveliness(s['path']), 'judge': judge_of(f'icsi_{spk}')})

crema = {r['actor']: r for r in jl('cremad_screen')}
for r in jl('cremad_sample'):
    a = r['id'].split('_')[1]
    c = crema[a]; s = r['sample']
    assert sha(s['path']) == s['sha256']
    cands.append({
        'id': r['id'], 'source': 'CREMA-D (acted emotional sentences), local copy of the HF mirror made by voice7',
        'speaker': f'ActorID {a}', 'age_at_collection': c['age'], 'dataset': 'CREMA-D',
        'dataset_url': 'https://github.com/CheyneyComputerScience/CREMA-D',
        'licence': 'ODbL 1.0 (database) + DbCL 1.0 (contents) - FLAGGED: not CC; share-alike on derivative databases',
        'licence_url': 'https://opendatacommons.org/licenses/odbl/1-0/ ; https://opendatacommons.org/licenses/dbcl/1-0/',
        'licence_evidence': CREMA_LIC,
        'attribution': 'CREMA-D: H. Cao, D. G. Cooper, M. K. Keutmann, R. C. Gur, A. Nenkova, R. Verma, "CREMA-D: '
                       'Crowd-sourced Emotional Multimodal Actors Dataset", IEEE Trans. Affective Computing 2014.',
        'age_evidence': {'label': f"VideoDemographics.csv: {a},{c['age']},Female,{c['race']},{c['ethnicity']}",
                         'source_url': 'https://github.com/CheyneyComputerScience/CREMA-D/blob/master/VideoDemographics.csv',
                         'saved': V7 + '/meta/cremad_VideoDemographics.csv', 'saved_sha256': sha(V7 + '/meta/cremad_VideoDemographics.csv')},
        'accent': 'US (not recorded per actor; judge hears General American)',
        'delivery': 'acted: 12 fixed sentences x 6 emotions; sample uses happy then neutral takes',
        'minutes_available': {'total': c['minutes_total'], 'note': f"{c['n_clips']} clips; under the 5 min target"},
        'source_files': [{'url': 'https://huggingface.co/datasets/myleslinder/crema-d/resolve/main/data/crema_d.tar.gz',
                          'sha256': '87b9dcce1fdcad68f8769201e047b505ff31cb38c782a6757aa2fb59c31e5590',
                          'local_copy': V7 + '/dl/cremad/data/AudioWAV (voice7, read only)'}],
        'retrieved': '2026-12-05 (voice7 download); cut 2026-12-08', 'meter': c['meter'], 'meter_input': c['meter_input'],
        'sample_wav': s['path'], 'sample_sha256': s['sha256'], 'sample_duration_s': s['duration_s'],
        'sample_cut': f"{len(s['clips'])} distinct sentences (happy first, then neutral; unclipped), 0.4 s gaps; "
                      f"{s['loudness']['output_lufs']} LUFS, 16 kHz mono PCM16 (source rate)",
        'sample_clips': s['clips'], 'sample_loudness': s['loudness'], 'meter_on_sample': s['meter_on_sample'],
        'local_liveliness': liveliness(s['path']), 'judge': judge_of(r['id'])})

for c in crema.values():
    if c['actor'] != '1089':
        excluded.append({'id': c['id'], 'source': 'CREMA-D', 'age_at_collection': c['age'], 'meter': c['meter'],
                         'reason': f"youth meter {c['meter']['verdict']} ({c['meter']['youth_score']}); noisy (HNR ~10-12 dB); "
                                   f"only {c['minutes_total']} min"})
for h in jl('hifitts_screen'):
    excluded.append({'id': h['id'], 'source': 'HiFi-TTS (CC BY 4.0, LibriVox readers)', 'meter': h['meter'],
                     'reason': f"youth meter {h['meter']['verdict']} ({h['meter']['youth_score']}, model age "
                               f"{h['meter']['dnn_age_years']}); also no age metadata"})

out = {'finder': 'voice8 find_other: other licensed corpora (expressive or conversational)', 'retrieved': DATE,
       'meter': 'voice8/meter/youth_meter.py 1.0 (in-memory wrapper tools/memmeter.py)',
       'judge': {'model': 'gemini-3-5-flash (Venice)', 'clips': len(judge),
                 'usd_estimate': round(sum((v.get('_usage') or {}).get('prompt_tokens', 0) * 1.55e-6 +
                                           (v.get('_usage') or {}).get('completion_tokens', 0) * 9.45e-6 for v in judge.values()), 4),
                 'price_basis': 'input 1.55 USD/M, output 9.45 USD/M (voice7/find_datasets/meta/venice_models.json)'},
       'candidates': cands, 'excluded': excluded}
json.dump(out, open(f'{O}/SOURCES_other.json', 'w'), indent=1, default=float)
for c in cands:
    L = c['local_liveliness']; j = c['judge']; m = c['meter']; ms = c['meter_on_sample']
    print(c['id'], c['age_at_collection'], c.get('region'), c['minutes_available'], '| meter', m['youth_score'], m['verdict'],
          m['dnn_age_years'], '| samp', ms['youth_score'], ms['verdict'], ms['dnn_age_years'], ms['snr_db'], '| live',
          L['f0_median_hz'], L['f0_range_st_p10_p90'], L['f0_sd_st'], L['intensity_peaks_per_s'], '| judge', j['age'], j['liveliness'],
          j['natural_talking'], j['recording_quality'], j['girlish'], j['breathy'], '|', (j['voice_description'] or '')[:110])
print(len(cands), 'candidates;', len(excluded), 'excluded; judge usd', out['judge']['usd_estimate'])
