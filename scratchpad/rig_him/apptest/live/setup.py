#!/usr/bin/env python3
"""
One-time setup on the phone: fetches the big engine files Taylor runs on (about 200 MB, once),
straight from their official sources, and checks every byte against a fingerprint before using it.

    python setup.py          download whatever is missing or damaged
    python setup.py --check  only check, download nothing

After this she needs the internet only for her brain (Venice). Her voice, ears, eyes and face all run on the phone.
Only Python's standard library is used, so it works in Termux with just `pkg install python`.
"""
import hashlib, io, os, sys, tarfile, urllib.request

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
    print('\nAll set. Next: put your Venice key in venice_key.txt, then run `python serve.py`.')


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
