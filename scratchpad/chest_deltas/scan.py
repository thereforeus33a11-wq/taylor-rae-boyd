#!/usr/bin/env python3
"""Text-only sweep for chest wording. Reads text files only; never opens images or excluded paths.
usage: scan.py OUT.tsv ROOT [ROOT ...]"""
import hashlib, json, os, re, sys

S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
EXCL_SUB = ['cb07da2d', '/root/.claude/uploads', 'Canon_pack', 'venice_key']
EXCL_PREFIX = [S + '/new_body_refs', S + '/detail_refs', S + '/owner_expr_refs',
               S + '/venice_help/turnaround/final', S + '/taylor/nip', S + '/chest_deltas']
EXCL_DIRNAMES = {'testdata', 'adult_cues', 'adult_femme', 'fly_half', 'fire2', 'refs_excluded', 'refs_drive', 'nipref',
                 'node_modules', '.git', 'vendor', '__pycache__'}
TEXT_EXT = {'.md', '.txt', '.json', '.js', '.mjs', '.py', '.kt', '.yaml', '.yml', '.html', '.csv', '.sh',
            '.diff', '.patch', '.ts', '.jsonl', '.toml', '.xml', '.css', '.diff3', '.ours', '.new', ''}
BIN_EXT = {'.png', '.jpg', '.jpeg', '.webp', '.gif', '.wav', '.mp3', '.ogg', '.onnx', '.bin', '.pt', '.zip',
           '.tgz', '.gz', '.apk', '.so', '.npz', '.npy', '.glb', '.vrm', '.mp4', '.pdf', '.ttf', '.woff', '.woff2'}

STRONG = re.compile(r"flat[ -]?chest|flat,? male|flat (?:with|male)|flat with (?:the )?soft|chest (?:is|stays) flat|"
                    r"soft[ -]pecs?|soft(?:ness)? (?:to|of|at) (?:his |the |your )?pecs?|\bpecs?\b|pectoral|"
                    r"\bswell|no[- ]breasts?|not (?:the )?breasts?|breast|\bbust\b|busty|cleavage|underbust|under-?pec|"
                    r"\ba-?cup\b|pudding|sports bra|binder|chest mound|slight softness|flat male|"
                    r"\bflat\b[^.\n]{0,40}\bchest|\bchest\b[^.\n]{0,40}\bflat\b", re.I)
WEAK = re.compile(r"\bchest\b|nipple|bandeau|\bAA\b", re.I)
AA = re.compile(r"\bAA\b")


def excluded(p):
    if any(s in p for s in EXCL_SUB):
        return True
    if any(p == e or p.startswith(e + '/') for e in EXCL_PREFIX):
        return True
    parts = p.split('/')
    if any(x in EXCL_DIRNAMES or x.startswith('nude_') for x in parts):
        return True
    b = parts[-1]
    if re.search(r'\.pre_[^/]*\.md$', b) or b.endswith('.log') or 'journal' in b.lower():
        return True
    return False


def walk(root):
    if os.path.isfile(root):
        yield root
        return
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if not excluded(os.path.join(dp, d))]
        for f in fns:
            yield os.path.join(dp, f)


def heading_map(lines):
    h, out = '', []
    for ln in lines:
        m = re.match(r'^(#{1,6})\s+(.*)', ln)
        if m:
            h = m.group(2).strip()[:90]
        out.append(h)
    return out


def main():
    out = sys.argv[1]
    seen = {}
    rows = []
    for root in sys.argv[2:]:
        for p in walk(os.path.abspath(root)):
            if excluded(p):
                continue
            ext = os.path.splitext(p)[1].lower()
            if ext in BIN_EXT or (ext not in TEXT_EXT and not p.endswith('.txt')):
                continue
            try:
                if os.path.getsize(p) > 4_000_000:
                    continue
                raw = open(p, 'rb').read()
            except OSError:
                continue
            if b'\0' in raw[:4096]:
                continue
            md5 = hashlib.md5(raw).hexdigest()[:8]
            if md5 in seen:
                seen[md5].append(p)
                continue
            seen[md5] = [p]
            txt = raw.decode('utf-8', 'replace')
            lines = txt.split('\n')
            hm = heading_map(lines) if ext == '.md' else [''] * len(lines)
            for i, ln in enumerate(lines):
                st = STRONG.search(ln)
                wk = WEAK.search(ln)
                if not st and not wk:
                    continue
                if not st and wk and wk.group(0) == 'AA' and not AA.search(ln):
                    continue
                if not st and wk and wk.group(0).lower() == 'aa' and not AA.search(ln):
                    continue
                m = st or wk
                a = max(0, m.start() - 160)
                snip = ln[a:m.end() + 220].replace('\t', ' ')
                rows.append((p, i + 1, hm[i], 'S' if st else 'W', m.group(0), snip, md5))
    with open(out, 'w') as f:
        for r in rows:
            f.write('\t'.join(str(x) for x in r) + '\n')
    with open(out + '.dups.json', 'w') as f:
        json.dump({k: v for k, v in seen.items() if len(v) > 1}, f, indent=1)
    print(len(rows), 'rows;', len(seen), 'unique files')


main()
