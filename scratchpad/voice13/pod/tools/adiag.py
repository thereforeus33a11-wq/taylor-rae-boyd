import json, sys
from faster_whisper import WhisperModel
T = json.load(open(sys.argv[1])); asr = WhisperModel('large-v3', device='cuda', compute_type='float16')
ww = [w for s in asr.transcribe(T['audio']['path'], language='en', beam_size=5, word_timestamps=True)[0] for w in s.words]
print('ours  ', [(w['w'], w['t0'], w['t1']) for w in T['words']][:12])
print('second', [(w.word.strip(), round(w.start, 2), round(w.end, 2)) for w in ww][:12])
print('dur', T['audio']['duration_s'], 'lead', T['lead_in_s'], 'tail', T['tail_s'])
print([(p['ph'], p['kind'], p['t0'], p['t1']) for p in T['phonemes']][:30])
