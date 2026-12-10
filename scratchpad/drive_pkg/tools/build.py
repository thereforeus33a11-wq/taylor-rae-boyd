"""Build the Drive upload set (every file <= 9.9 MB) and manifest.json. Run: python3 build.py"""
import os, glob, json, shutil, subprocess, zipfile, math
from PIL import Image, ImageDraw, ImageFont
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
T = '/home/user/kyoko-agent/taylor'
A = f'{S}/taylor'
U = f'{S}/drive_pkg/upload'
CAP = 9.9e6
man = []
if os.path.isdir(U): shutil.rmtree(U)
os.makedirs(U)
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 16)
fontb = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 26)

def mime(p):
    e = p.lower().rsplit('.', 1)[-1]
    return {'png': 'image/png', 'jpg': 'image/jpeg', 'jpeg': 'image/jpeg', 'wav': 'audio/wav', 'mp3': 'audio/mpeg', 'zip': 'application/zip',
            'md': 'text/markdown', 'txt': 'text/plain', 'tsv': 'text/tab-separated-values', 'json': 'application/json'}.get(e, 'application/octet-stream')

def add(folder, src, title=None, convert=False):
    """Copy src into U/folder (as JPG if an image is over the cap) and record it."""
    if 'cb07da2d' in src: return
    title = title or os.path.basename(src)
    d = os.path.join(U, folder); os.makedirs(d, exist_ok=True)
    dst = os.path.join(d, title)
    if os.path.getsize(src) > CAP and src.lower().endswith('.png'):
        dst = dst[:-4] + '.jpg'; title = title[:-4] + '.jpg'
        Image.open(src).convert('RGB').save(dst, quality=93)
    else:
        shutil.copy2(src, dst)
    assert os.path.getsize(dst) <= CAP, dst
    man.append({'folder': folder, 'path': dst, 'title': title, 'mime': mime(dst), 'convert': convert})

def sheet(imgs, out, title, H=320, per_row=8, rows=5):
    """Contact sheets of imgs, 40 per sheet, labelled with file names."""
    n = per_row * rows; outs = []
    for k in range(math.ceil(len(imgs) / n)):
        chunk = imgs[k * n:(k + 1) * n]
        thumbs = []
        for p in chunk:
            try:
                im = Image.open(p).convert('RGB'); im.thumbnail((int(H * 0.8), H))
                thumbs.append((p, im))
            except Exception: pass
        if not thumbs: continue
        cw = int(H * 0.8) + 10; ch = H + 28
        r = math.ceil(len(thumbs) / per_row)
        sh = Image.new('RGB', (cw * per_row + 10, ch * r + 50), (235, 235, 235)); d = ImageDraw.Draw(sh)
        d.text((10, 10), f'{title}  (sheet {k + 1} of {math.ceil(len(imgs) / n)})', fill=(20, 20, 20), font=fontb)
        for i, (p, im) in enumerate(thumbs):
            x = 10 + (i % per_row) * cw; y = 50 + (i // per_row) * ch
            sh.paste(im, (x, y)); d.text((x, y + H + 4), os.path.basename(p)[:34], fill=(40, 40, 40), font=font)
        o = f'{out}_{k + 1:02d}.jpg'; sh.save(o, quality=82); outs.append(o)
    return outs

# 01 current art (v14 in progress)
F = f'{A}/fix14'
cur = [('front', 'clothed_v14.png', 'bare_v14.png'), ('herleft', 'clothed_clean_v14.png', 'bare_clean_v14.png'),
       ('herright', 'clothed_v14a.png', 'bare_v14a.png'), ('back', 'clothed_v14.png', 'bare_v14.png')]
for v, c, b in cur:
    add('01', f'{F}/{v}/{c}', f'{v}_clothed_{c.split("_")[-1]}')
    add('01', f'{F}/{v}/{b}', f'{v}_bare_{b.split("_")[-1]}')
add('01', f'{S}/share/taylor_progress_bare_v14.jpg')

# 02 every version: finals
for p in sorted(glob.glob(f'{T}/taylor_*.png')): add('02/v01 first set', p)
for p in sorted(glob.glob(f'{T}/v2/*.png')): add('02/v02', p)
for p in sorted(glob.glob(f'{T}/v3/*.png')) + glob.glob(f'{T}/v3/*.jpg'): add('02/v03', p)
for p in sorted(glob.glob(f'{T}/front_v5*.png')): add('02/v05', p)
for p in sorted(glob.glob(f'{T}/front_v6*.png')): add('02/v06', p)
for ver in ('7', '8', '10', '11', '12'):
    for p in sorted(glob.glob(f'{T}/*_v{ver}.png')): add(f'02/v{int(ver):02d}', p)
add('02/v10', f'{T}/back_lowerback_fix.png')
for p in sorted(glob.glob(f'{T}/bare_v12/*.png')): add('02/v12', p, 'bare_' + os.path.basename(p))
for v in ('front', 'herleft', 'herright', 'back'):
    for p in sorted(glob.glob(f'{A}/fix13/{v}/*.png')):
        if os.path.dirname(p) == f'{A}/fix13/{v}': add('02/v13', p, f'{v}_' + os.path.basename(p))
    for p in sorted(glob.glob(f'{F}/{v}/*v14a*.png')): add('02/v14a', p, f'{v}_' + os.path.basename(p))
for p in sorted(glob.glob(f'{S}/taylor/sheet_*.jpg')): add('02/v12', p)

# 02 rejected and failed attempts: contact sheets of every candidate render folder
SH = f'{S}/drive_pkg/sheets'; os.makedirs(SH, exist_ok=True)
cand = ['v2', 'v3', 'v4', 'v5', 'v6gen', 'out', 'pose', 'pose/gen', 'bare', 'bare/gen', 'butt', 'butt/gen', 'face/gen', 'face/gen2',
        'fix13/front/gen', 'fix13/front/gen_head', 'fix13/back/gen', 'fix13/herleft/gen', 'fix13/herright/gen',
        'fix14/front/repose/gen', 'fix14/front/repose/genb', 'fix14/front/repose2/gen', 'judge3/backstrict']
for c in cand:
    d = f'{A}/{c}'
    if not os.path.isdir(d): continue
    imgs = sorted(p for p in glob.glob(f'{d}/*.png') + glob.glob(f'{d}/*.jpg') if os.path.getsize(p) > 50e3 and 'cb07da2d' not in p)
    for o in sheet(imgs, f'{SH}/{c.replace("/", "_")}', f'Attempts in {c} ({len(imgs)} images)'):
        add('02/zz rejected and failed attempts (contact sheets)', o)

# 03 docs, spec, decisions, research (md -> Google Docs; txt stays text)
for p in sorted(glob.glob(f'{T}/docs/*')): add('03/your docs (corrected copies)', p, convert=p.endswith('.md'))
for p in [f'{T}/QUESTIONS.md', f'{T}/taylor_spec.md', f'{T}/taylor_spec_v3_old.md', f'{A}/fix14/DECISIONS.md']:
    add('03', p, convert=True)
for p in sorted(glob.glob(f'{A}/research/*.md')): add('03/research - tan lines and freckles', p, convert=True)
for v in ('front', 'herleft', 'herright', 'back'):
    for p in sorted(glob.glob(f'{A}/fix13/{v}/*.md')) + sorted(glob.glob(f'{F}/{v}/*.md')):
        add('03/art reviews and artist notes', p, f'{v}_{p.split("/")[-2]}_' + os.path.basename(p), convert=True)
for p in [f'{F}/freckles/README.md', f'{F}/freckles/calibration.md']: add('03/art reviews and artist notes', p, 'freckle_tool_' + os.path.basename(p), convert=True)
for p in sorted(glob.glob(f'{S}/live2/brain/*.md')): add('03/brain (AI model) choice', p, convert=True)

# 04 voice: decisions, profile, clips; auditions as mp3 zips
for p in sorted(glob.glob(f'{S}/voice3/*.md')) + sorted(glob.glob(f'{S}/voice2/*.md')) + [f'{T}/voice_pod/RUN.md']:
    add('04/decisions and research', p, convert=True)
for p in sorted(glob.glob(f'{S}/voice4/*/RESULT.md')): add('04/decisions and research', p, 'round4_' + p.split('/')[-2] + '_RESULT.md', convert=True)
for p in sorted(glob.glob(f'{S}/voice4/listen/*.wav')) + [f'{T}/taylor_voice_sample.wav']: add('04/clips to listen to', p)
MP = f'{S}/drive_pkg/mp3'; os.makedirs(MP, exist_ok=True)
rounds = {'round1-4_design_auditions': [f'{S}/voicepick/wav', f'{S}/voicepick/r2', f'{S}/voicepick/r3', f'{S}/voicepick/r4'],
          'round5_qwen_design_auditions': [f'{S}/voicepick/r5/design'], 'round6_accent_bakeoff_30': [f'{S}/voice3/bake/aud'],
          'round7_higgs_dia2_e1': [f'{S}/voice4/e1/pass'], 'round7_kokoro_e2a': [f'{S}/voice4/e2a/aud_diag', f'{S}/voice4/e2a/aud'],
          'round7_hybrid_e2b': [f'{S}/voice4/e2b/aud'], 'voice2_character': [f'{S}/voice2']}
for name, dirs in rounds.items():
    wavs = []
    for d in dirs:
        if os.path.isdir(d): wavs += sorted(w for w in glob.glob(f'{d}/**/*.wav', recursive=True) if '/venv/' not in w and '-env/' not in w and '/site-packages/' not in w)
    if not wavs: continue
    part, size, k, z = [], 0, 1, None
    def flush(part, k):
        zn = f'{MP}/{name}_part{k:02d}.zip'
        with zipfile.ZipFile(zn, 'w') as z:
            for m, arc in part: z.write(m, arc, compress_type=zipfile.ZIP_STORED)
        add('04/all auditions (mp3, zipped)', zn)
    for w in wavs:
        rel = os.path.relpath(w, os.path.dirname(dirs[0].rstrip('/'))).replace('/', '__')[:-4] + '.mp3'
        m = f'{MP}/{name}/{rel}'; os.makedirs(os.path.dirname(m), exist_ok=True)
        if not os.path.exists(m):
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', w, '-b:a', '96k', m], check=True)
        sz = os.path.getsize(m)
        if part and size + sz > 9.5e6: flush(part, k); part, size, k = [], 0, k + 1
        part.append((m, rel)); size += sz
    if part: flush(part, k)
json.dump(man, open(f'{S}/drive_pkg/manifest.json', 'w'), indent=1)
from collections import Counter
print(Counter(m['folder'] for m in man)); print('files', len(man), 'MB', round(sum(os.path.getsize(m['path']) for m in man) / 1e6))
