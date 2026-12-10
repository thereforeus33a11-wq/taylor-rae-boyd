"""Owner-facing scan of voice13/pack: every text file (md, json, txt) and the raw bytes of every MP3 (tags) for
engine, judge, service and tool names, and for machine paths. Prints hits; exit 1 on any hit."""
import os, re, sys
P = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice13/pack'
NAMES = ['chatterbox', 'voxcpm', 'vox cpm', 'piper', 'whisper', 'wav2vec', 'ecapa', 'wavlm', 'speechbrain', 'audeering',
         'gemini', 'venice', 'runpod', 'openai', 'gpt', 'claude', 'anthropic', 'llama', 'qwen', 'mistral', 'hubert',
         'encodec', 'vits', 'hifigan', 'hifi-gan', 'xtts', 'cosyvoice', 'f5-tts', 'f5tts', 'openvoice', 'seed-vc', 'seedvc',
         'rvc', 'styletts', 'kokoro', 'fish-speech', 'indextts', 'mms', 'jiwer', 'faster', 'huggingface', 'safetensors',
         'transformers', 'torch', 'lavf', 'lavc', 'lame', 'ffmpeg', 'parselmouth', 'pyworld', 'neon', 'flash', 'pro-preview']
PATHS = [r'/tmp', r'/root', r'/home', r'/workspace', r'scratchpad', r'kyoko', r'\.claude', r'voice1[0-3]', r'podres',
         r'[A-Za-z]:\\\\']
hits = []
for root, _, fs in os.walk(P):
    for f in fs:
        p = os.path.join(root, f); rel = os.path.relpath(p, P)
        for n in NAMES:
            if n in rel.lower(): hits.append((rel, 'filename', n))
        if f.endswith('.mp3'):
            b = open(p, 'rb').read()
            if b[:3] == b'ID3' or b[-128:-125] == b'TAG': hits.append((rel, 'mp3 tag present', ''))
            head = b[:4096].lower()
            for n in ('lavf', 'lavc', 'ffmpeg'):
                if n.encode() in head: hits.append((rel, 'mp3 header text', n))
            continue
        t = open(p, encoding='utf-8').read(); tl = t.lower()
        for n in NAMES:
            for m in re.finditer(r'(?<![a-z])' + re.escape(n) + r'(?![a-z])', tl):
                hits.append((rel, 'name', n + ' :: ' + t[max(0, m.start() - 40):m.end() + 40].replace('\n', ' ')))
        for r_ in PATHS:
            for m in re.finditer(r_, t):
                hits.append((rel, 'path', t[max(0, m.start() - 40):m.end() + 40].replace('\n', ' ')))
for h in hits: print(*h, sep=' | ')
print('HITS', len(hits))
sys.exit(1 if hits else 0)
