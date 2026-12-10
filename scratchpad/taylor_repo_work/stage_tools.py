import json, os, shutil, fnmatch, sys
W = os.path.dirname(os.path.abspath(__file__))
REPO = '/home/user/taylor-rae-boyd'
m = json.load(open(os.path.join(W, 'manifest_repo.json')))
REMAP = [('tools/images/turnaround', 'tools/image/turnaround'), ('tools/layers', 'tools/image/layers'),
         ('tools/piercing', 'tools/image/piercing'), ('tools/model3d/proxy', 'tools/model/proxy'),
         ('tools/ship', 'tools/build')]
def remap(d):
    for a, b in REMAP:
        if d == a or d.startswith(a + '/'):
            return b + d[len(a):]
    return d
n = 0
for e in m['entries']:
    if e['action'] == 'exclude' or not e['dest'].startswith('tools/'):
        continue
    src, dest = e['src'], os.path.join(REPO, remap(e['dest']))
    ex = e.get('excludes_inside') or []
    if os.path.isdir(src):
        for root, dirs, files in os.walk(src):
            dirs[:] = [d for d in dirs if d != '__pycache__']
            for fn in files:
                rel = os.path.relpath(os.path.join(root, fn), src)
                if any(fnmatch.fnmatch(rel, p) or fnmatch.fnmatch(fn, p.replace('**/', '')) for p in ex):
                    continue
                if fn.endswith(('.pyc', '.wav', '.tgz', '.zip', '.mp3', '.flac', '.onnx', '.pt', '.pth', '.ckpt')):
                    print('skip binary', os.path.join(root, fn)); continue
                d = os.path.join(dest, rel)
                os.makedirs(os.path.dirname(d), exist_ok=True)
                shutil.copy2(os.path.join(root, fn), d); n += 1
    else:
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copy2(src, dest); n += 1
print('copied', n)
