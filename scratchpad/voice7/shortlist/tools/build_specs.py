"""Build cut specs + transcripts from picks. python -I build_specs.py <picks.json> <spec_out.json> <manifest_out.json>
picks: list of {"id","name","label","asr": path, "w0": first word start, "w1": last word start, "sr"}  (LibriVox-type)
   or {"id","name","label","parts":[{"src","text"}], "sr", "gap"}  (pre-cut clips, GLOBE-type)"""
import sys, json, os
picks = json.load(open(sys.argv[1])); spec, man = [], []
REFS = os.environ['REFS']
for p in picks:
    out = os.path.join(REFS, p['id'], p['name'] + '.wav')
    if 'asr' in p:
        d = json.load(open(p['asr']))
        ws = [w for s in d['segments'] for w in s['words']]
        i0 = min(range(len(ws)), key=lambda i: abs(ws[i][1] - p['w0']))
        i1 = min(range(len(ws)), key=lambda i: abs(ws[i][1] - p['w1']))
        prev_end = ws[i0 - 1][2] if i0 > 0 else 0
        nxt = ws[i1 + 1][1] if i1 + 1 < len(ws) else ws[i1][2] + 1
        st = max(prev_end + 0.05, ws[i0][1] - 0.15)
        en = min(nxt - 0.05, ws[i1][2] + 0.30)
        text = ''.join(w[0] for w in ws[i0:i1 + 1]).strip().strip('"\'')
        src = p.get('src', d['file'])
        spec.append({'out': out, 'sr': p.get('sr', 44100), 'parts': [{'src': src, 'start': round(st, 3), 'end': round(en, 3)}]})
        man.append({'id': p['id'], 'file': out, 'label': p['label'], 'source_file': src, 'start_s': round(st, 3), 'end_s': round(en, 3),
                    'transcript': text, 'transcript_source': 'ASR (faster-whisper base.en), first pass'})
    else:
        spec.append({'out': out, 'sr': p.get('sr', 44100), 'gap': p.get('gap', 0.3), 'parts': [{'src': x['src']} for x in p['parts']]})
        man.append({'id': p['id'], 'file': out, 'label': p['label'], 'parts': [{'source_file': x['src'], 'transcript': x['text']} for x in p['parts']],
                    'transcript': ' '.join(x['text'] for x in p['parts']), 'transcript_source': p.get('tsrc', 'dataset transcript')})
json.dump(spec, open(sys.argv[2], 'w'), indent=1); json.dump(man, open(sys.argv[3], 'w'), indent=1)
print(len(spec), 'items')
