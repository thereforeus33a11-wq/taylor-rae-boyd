import os, re, sys
# Reports file names and token classes only; never prints a token.
roots = sys.argv[1:]
pat_tok = re.compile(rb'[A-Za-z0-9_\-]{32,}')
pat_kw = re.compile(rb'(?i)(bearer\s+[A-Za-z0-9_\-\.]{16,}|sk-[A-Za-z0-9_\-]{16,}|api[_-]?key["\']?\s*[:=]\s*["\'][A-Za-z0-9_\-]{16,}|VENICE_API_KEY\s*=\s*\S{16,}|venice[_-]?(inference[_-]?)?key\s*[:=]\s*["\']?[A-Za-z0-9_\-]{16,})')
skip_ext = {'.png','.jpg','.jpeg','.bin','.onnx','.wasm','.tgz','.zip','.gz','.webp','.mp3','.wav','.ogg','.npz','.data'}
hits = {}
for root in roots:
    for dp, dn, fn in os.walk(root):
        for f in fn:
            p = os.path.join(dp, f)
            ext = os.path.splitext(f)[1].lower()
            if ext in skip_ext: continue
            try:
                if os.path.getsize(p) > 30_000_000: continue
                b = open(p,'rb').read()
            except Exception: continue
            kw = pat_kw.findall(b)
            mixed = 0; hexes = 0
            for m in pat_tok.finditer(b):
                t = m.group(0)
                if re.fullmatch(rb'[0-9a-f]+', t): hexes += 1; continue
                if re.fullmatch(rb'[A-Za-z_\-]+', t): continue  # identifiers
                has_u = re.search(rb'[A-Z]', t); has_l = re.search(rb'[a-z]', t); has_d = re.search(rb'[0-9]', t)
                if has_u and has_l and has_d and len(set(t)) > 16 and not b'_' in t[:3]:
                    mixed += 1
            if kw or mixed:
                hits[p] = (len(kw), mixed, hexes)
for p,(k,m,h) in sorted(hits.items()):
    print(f'{p}\tkeyword_hits={k}\tmixed_case_tokens={m}\thex_tokens={h}')
print('scanned roots:', roots, 'files with hits:', len(hits))
