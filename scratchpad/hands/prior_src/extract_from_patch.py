import sys, re, os
patch = sys.argv[1]; out = sys.argv[2]; wanted = sys.argv[3:]
cur=None; buf=[]; isnew=False
def flush():
    if cur and buf:
        name = cur.replace('/','__')
        with open(os.path.join(out,name),'w') as f: f.write(''.join(buf))
with open(patch, encoding='utf-8', errors='replace') as f:
    for line in f:
        if line.startswith('diff --git '):
            flush(); buf=[]
            p = line.split(' b/')[-1].strip()
            cur = p if any(p.endswith(w) for w in wanted) else None
            continue
        if cur is None: continue
        if line.startswith('+++') or line.startswith('---') or line.startswith('index ') or line.startswith('new file') or line.startswith('deleted file'):
            continue
        if line.startswith('@@'): buf.append('\n// ' + line.strip() + '\n'); continue
        if line.startswith('+'): buf.append(line[1:])
        elif line.startswith(' '): buf.append(line[1:])
        # '-' lines dropped (old)
flush()
