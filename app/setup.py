#!/usr/bin/env python3
"""
One-time setup on the phone: fetches the big engine files Taylor runs on (about 200 MB, once),
straight from their official sources, and checks every byte against a fingerprint before using it.

    python setup.py          download whatever is missing or damaged; in Termux, also Node.js, Termux:API and curl
    python setup.py --check  only check, download and install nothing
    python setup.py --boot   also start him when the phone starts (Termux:Boot), with a watchdog every 15 min

After this he needs the internet only for his brain (Venice). His voice, ears, eyes and face all run on the phone.
Only Python's standard library is used, so it works in Termux with just `pkg install python`. It never reads, prints
or moves your Venice key.
"""
import hashlib, io, os, shutil, subprocess, sys, tarfile, urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))

NPM_TRANSFORMERS = 'https://registry.npmjs.org/@huggingface/transformers/-/transformers-3.5.1.tgz'
NPM_MEDIAPIPE = 'https://registry.npmjs.org/@mediapipe/tasks-vision/-/tasks-vision-0.10.35.tgz'

# where each file goes, where it comes from, and its fingerprint
FILES = [
    ('vendor/kokoro/models/kokoro/onnx/model_quantized.onnx', 'Kokoro voice model (Apache-2.0)',
     'https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/resolve/main/onnx/model_quantized.onnx', None,
     None),
    ('vendor/kokoro/ort/ort-wasm-simd-threaded.jsep.wasm', 'ONNX runtime for the browser (MIT)',
     NPM_TRANSFORMERS, 'package/dist/ort-wasm-simd-threaded.jsep.wasm', None),
    ('vendor/mediapipe/wasm/vision_wasm_internal.wasm', 'MediaPipe face tracking runtime (Apache-2.0)',
     NPM_MEDIAPIPE, 'package/wasm/vision_wasm_internal.wasm', None),
    ('vendor/mediapipe/wasm/vision_wasm_nosimd_internal.wasm', 'MediaPipe runtime, older-phone build',
     NPM_MEDIAPIPE, 'package/wasm/vision_wasm_nosimd_internal.wasm', None),
    ('vendor/mediapipe/face_landmarker.task', 'MediaPipe face landmark model (Apache-2.0)',
     'https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task', None,
     None),    ('vendor/asr/models/onnx-community/moonshine-base-ONNX/onnx/encoder_model_quantized.onnx', 'Moonshine speech recognition, encoder (MIT)',
     'https://huggingface.co/onnx-community/moonshine-base-ONNX/resolve/main/onnx/encoder_model_quantized.onnx', None, None),
    ('vendor/asr/models/onnx-community/moonshine-base-ONNX/onnx/decoder_model_merged_quantized.onnx', 'Moonshine speech recognition, decoder (MIT)',
     'https://huggingface.co/onnx-community/moonshine-base-ONNX/resolve/main/onnx/decoder_model_merged_quantized.onnx', None, None),
]
SHA256 = {}   # filled in below
SIZES = {}


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def fetch(url):
    print(f'    downloading {url.split("/")[-1]} …', flush=True)
    req = urllib.request.Request(url, headers={'User-Agent': 'taylor-setup'})
    with urllib.request.urlopen(req, timeout=600) as r:
        total = int(r.headers.get('Content-Length') or 0)
        buf, got, last = io.BytesIO(), 0, -1
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            buf.write(chunk)
            got += len(chunk)
            if total:
                pct = got * 100 // total
                if pct // 10 != last:
                    last = pct // 10
                    print(f'      {pct:3d}%  ({got >> 20} of {total >> 20} MB)', flush=True)
        return buf.getvalue()


def main():
    check_only = '--check' in sys.argv
    tarballs = {}
    bad = 0
    for rel, what, url, member, _unused in FILES:
        path = os.path.join(ROOT, rel)
        want = SHA256[rel]
        if os.path.exists(path) and os.path.getsize(path) == SIZES[rel] and sha256_of(path) == want:
            print(f'  ok   {rel}')
            continue
        if check_only:
            print(f'  MISSING or damaged: {rel}')
            bad += 1
            continue
        print(f'  get  {rel}  ({what})')
        if member:
            if url not in tarballs:
                tarballs[url] = fetch(url)
            with tarfile.open(fileobj=io.BytesIO(tarballs[url])) as tf:
                data = tf.extractfile(member).read()
        else:
            data = fetch(url)
        if hashlib.sha256(data).hexdigest() != want:
            print(f'  !!   {rel}: the download does not match its fingerprint. Not using it. Try again later.')
            bad += 1
            continue
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = path + '.part'
        with open(tmp, 'wb') as f:
            f.write(data)
        os.replace(tmp, path)
        print(f'  ok   {rel}')
    if bad:
        print(f'\n{bad} file(s) still missing. Run `python setup.py` again.')
        sys.exit(1)
    if in_termux():
        phone(check_only)
    if '--boot' in sys.argv and not check_only:
        install_boot()
    checklist()
    print('\nAll set. Next: put your Venice key in venice_key.txt, then run `python serve.py`.')


# --- the phone (A5): what his life with the app closed, his senses and his hands need ----------------------------------
def in_termux():
    return 'com.termux' in (os.environ.get('PREFIX') or '')


def run(args, timeout=60):
    try:
        r = subprocess.run(args, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=timeout)
        return r.returncode, r.stdout.decode('utf-8', 'replace')
    except (OSError, subprocess.TimeoutExpired):
        return None, ''


def node_major():
    code, out = run(['node', '--version'], 10) if shutil.which('node') else (None, '')
    try:
        return int(out.strip().lstrip('v').split('.')[0]) if code == 0 else 0
    except ValueError:
        return 0


def pkg(args, check_only):
    print('    ' + ' '.join(['pkg'] + args) + (' (skipped: --check)' if check_only else ''), flush=True)
    if not check_only:
        subprocess.run(['pkg'] + args)


def ask(q):
    """input() that reads end-of-input (no keyboard, a closed pipe) as a no."""
    try:
        return input(q).strip().lower()
    except (EOFError, KeyboardInterrupt):
        print()
        return 'n'


def phone(check_only):
    print('\nOn this phone:')
    n = node_major()
    if n >= 20:
        print(f'  ok   Node.js {n}')
    else:
        print('  Node.js 20 or later runs his life when the app is closed.' + (f' This phone has {n}.' if n else ''))
        # (review, S28) nodejs-lts conflicts with an installed nodejs: upgrade that one instead. The question names
        # the exact command (verify fix), and no answer (no keyboard, a pipe) is a no
        args = ['upgrade', '-y', 'nodejs'] if shutil.which('node') else ['install', '-y', 'nodejs-lts']
        ans = 'n' if check_only else ask('  Run "pkg %s" for his life when the app is closed? [Y/n] ' % ' '.join(args))
        if ans in ('', 'y', 'yes'):
            pkg(args, check_only)
    if shutil.which('termux-battery-status'):
        print('  ok   Termux:API commands')
    else:
        pkg(['install', '-y', 'termux-api'], check_only)
    if shutil.which('termux-battery-status'):
        code, out = run(['termux-battery-status'], 8)
        if code == 0 and out.strip().startswith('{'):
            print('  ok   Termux:API app answers')
        else:
            print('  Install the Termux:API app from F-Droid, the same place you got Termux, then run setup again.')
    if shutil.which('curl'):
        print('  ok   curl')
    else:
        pkg(['install', '-y', 'curl'], check_only)


WATCHDOG_JOB_ID = 8765


def install_boot():
    home = os.path.expanduser('~')
    boot_dir = os.path.join(home, '.termux', 'boot')
    os.makedirs(boot_dir, exist_ok=True)
    for src, dst in (('boot/taylor-boot.sh', os.path.join(boot_dir, 'taylor')),
                     ('boot/taylor-watchdog.sh', os.path.join(home, '.termux', 'taylor-watchdog.sh'))):
        with open(os.path.join(ROOT, src), encoding='utf-8') as f:
            body = f.read().replace('@APPDIR@', ROOT)
        with open(dst + '.part', 'w', encoding='utf-8') as f:
            f.write(body)
        os.replace(dst + '.part', dst)
        os.chmod(dst, 0o700)
        print(f'  ok   {dst}')
    # (review, S11) the watchdog: every 15 min, kept across restarts
    if shutil.which('termux-job-scheduler'):
        # a fixed job id (verify fix): running --boot again replaces the job, never adds a second one
        code, _ = run(['termux-job-scheduler', '--job-id', str(WATCHDOG_JOB_ID), '--script',
                       os.path.join(home, '.termux', 'taylor-watchdog.sh'), '--period-ms', '900000', '--persisted', 'true'], 20)
        print('  ok   watchdog every 15 min' if code == 0 else '  The watchdog did not schedule. Is the Termux:API app installed?')
    print('  Install Termux:Boot from F-Droid and open it once, so Android lets it start him after a restart.')


def checklist():
    """The same rows the Permissions page shows (alive/perms.py), as plain text."""
    try:
        sys.path.insert(0, ROOT)
        from alive.perms import ITEMS
    except Exception:
        return
    print('\nHis permissions (the Permissions page in Settings checks these live):')
    group = None
    for pid, grp, name, gives, fix, kind, confirm in ITEMS:
        if grp != group:
            group = grp
            print(f'  {grp}')
        print(f'    - {name}: {gives}.\n      fix: {fix}')


SHA256.update({
    'vendor/asr/models/onnx-community/moonshine-base-ONNX/onnx/decoder_model_merged_quantized.onnx': 'cc9f3cd6698a369c6008b41aa60aa3fb3322e7f03c9bdf19d8e6b7200afca4f3',
    'vendor/asr/models/onnx-community/moonshine-base-ONNX/onnx/encoder_model_quantized.onnx': '1dd9ab0a7f987113d30affcba5a068d11c8f90fa0223caa3e491ade431ad9751',
    'vendor/kokoro/models/kokoro/onnx/model_quantized.onnx': 'fbae9257e1e05ffc727e951ef9b9c98418e6d79f1c9b6b13bd59f5c9028a1478',
    'vendor/kokoro/ort/ort-wasm-simd-threaded.jsep.wasm': 'c46655e8a94afc45338d4cb2b840475f88e5012d524509916e505079c00bfa39',
    'vendor/mediapipe/wasm/vision_wasm_internal.wasm': '6a5c64584c2ab61c763b6e204afbdbc7ce1caf7f5216187322bca8df94f646bc',
    'vendor/mediapipe/wasm/vision_wasm_nosimd_internal.wasm': '8a3092d34c79d3f57e6ba8592105e8a90f6b07c27891ffecd14cca428bfd3e31',
    'vendor/mediapipe/face_landmarker.task': '64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff',
})
SIZES.update({
    'vendor/asr/models/onnx-community/moonshine-base-ONNX/onnx/decoder_model_merged_quantized.onnx': 42498870,
    'vendor/asr/models/onnx-community/moonshine-base-ONNX/onnx/encoder_model_quantized.onnx': 20513063,
    'vendor/kokoro/models/kokoro/onnx/model_quantized.onnx': 92361116,
    'vendor/kokoro/ort/ort-wasm-simd-threaded.jsep.wasm': 21596019,
    'vendor/mediapipe/wasm/vision_wasm_internal.wasm': 11153617,
    'vendor/mediapipe/wasm/vision_wasm_nosimd_internal.wasm': 10481398,
    'vendor/mediapipe/face_landmarker.task': 3758596,
})

if __name__ == '__main__':
    main()
