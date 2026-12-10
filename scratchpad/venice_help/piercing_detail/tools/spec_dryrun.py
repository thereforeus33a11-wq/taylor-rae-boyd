# spec_dryrun.py: apply every find/replace in piercing_detail/SPEC_LINES.md to IN-MEMORY copies of HIM_DETAILS.md,
# HIM_PROMPT_LONG.txt and HIM_PROMPT_SHORT.txt and report: each find string must occur exactly once, each anchor
# exactly once, and the prompts must stay within their caps (1400 / 500). Never writes the spec files.
# usage: python3 spec_dryrun.py [--write-preview DIR]   (DIR gets the three patched copies, for a diff by eye)
import os, sys, re, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pd_common import *

ap = argparse.ArgumentParser(); ap.add_argument('--write-preview'); a = ap.parse_args()
H = VH + '/him/'
files = {'D': H + 'HIM_DETAILS.md', 'L': H + 'HIM_PROMPT_LONG.txt', 'S': H + 'HIM_PROMPT_SHORT.txt'}
cap = {'L': 1400, 'S': 500}
text = {k: open(p).read() for k, p in files.items()}
orig = dict(text)
spans = lambda s: [x.replace('\\|', '|') for x in re.findall(r'`((?:[^`\\]|\\.)+)`', s)]
cur = None; ok = True; pend_find = None
for line in open(PD + '/SPEC_LINES.md'):
    if line.startswith('## 1.') or line.startswith('## 3.') or line.startswith('## 4.'): cur = 'D'
    elif line.startswith('### HIM_PROMPT_LONG'): cur = 'L'
    elif line.startswith('### HIM_PROMPT_SHORT'): cur = 'S'
    elif line.startswith('### ') or line.startswith('## 5.'): cur = None if not line.startswith('### HIM') else cur
    if cur is None: continue
    sp = spans(line)
    if line.startswith('|') and len(sp) >= 2 and not line.startswith('| Row') and not line.startswith('| Find'):
        f, r = sp[0], sp[1]
    elif line.startswith('Find:') and sp: pend_find = sp[0]; continue
    elif line.startswith('Replace:') and sp and pend_find: f, r = pend_find, sp[0]; pend_find = None
    elif line.lstrip().startswith('- **#') and 'after `' in line and sp:
        n = orig['D'].count(sp[0]); good = n == 1; ok &= good
        print('%s  anchor once in HIM_DETAILS.md: %s' % ('OK  ' if good else 'FAIL', sp[0][:70])); continue
    else: continue
    n = text[cur].count(f); good = n == 1; ok &= good
    print('%s  %s find x%d: %s' % ('OK  ' if good else 'FAIL', os.path.basename(files[cur]), n, f[:70]))
    if good: text[cur] = text[cur].replace(f, r)
for k in ('L', 'S'):
    n0, n1 = len(orig[k].rstrip('\n')), len(text[k].rstrip('\n')); good = n1 <= cap[k]; ok &= good
    print('%s  %s: %d -> %d characters (cap %d)' % ('OK  ' if good else 'FAIL', os.path.basename(files[k]), n0, n1, cap[k]))
if a.write_preview:
    for k, p in files.items(): open(safe_out(os.path.join(a.write_preview, os.path.basename(p))), 'w').write(text[k])
print('\nDRY RUN OK' if ok else '\nDRY RUN HAS FAILS (someone changed the files: re-derive the find strings)')
sys.exit(0 if ok else 1)
