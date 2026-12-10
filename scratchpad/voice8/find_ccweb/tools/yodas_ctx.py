"""Print transcript context around age statements for given YODAS2 videos.
Usage: python yodas_ctx.py hits.jsonl id1 id2 ...   (ids = audio_id); writes ctx json to stdout-friendly text
"""
import sys, json, ssl, urllib.request, re
hits = {}
for l in open(sys.argv[1]):
    h = json.loads(l)
    if 'audio_id' in h:
        hits[h['audio_id']] = h
ctx = ssl.create_default_context()
cache = {}
for vid in sys.argv[2:]:
    h = hits[vid]
    key = (h['sub'], h['shard'])
    if key not in cache:
        url = f"https://huggingface.co/datasets/espnet/yodas2/resolve/main/data/{h['sub']}/text/{h['shard']:08d}.json"
        cache[key] = {v['audio_id']: v for v in json.loads(urllib.request.urlopen(url, context=ctx, timeout=90).read())}
    v = cache[key][vid]
    items = list(v['text'].items())
    keys = [k for k, _ in items]
    print('=' * 100)
    print(vid, h['sub'], h['shard'], 'utts', len(items), 'fem', h['fem'][:6], 'south', h['south'][:6], 'teen', h['teen'][:4])
    print('START:', ' '.join(t for _, t in items[:12])[:600])
    for a in h['age_hits'][:3]:
        i = keys.index(a['utt'])
        seg = items[max(0, i - 4): i + 4]
        st = int(a['utt'].split('-')[-2]) / 100
        print(f'  @{st:.0f}s:', ' '.join(t for _, t in seg)[:700])
    end = int(keys[-1].split('-')[-1]) / 100
    print('dur~', round(end), 's')
