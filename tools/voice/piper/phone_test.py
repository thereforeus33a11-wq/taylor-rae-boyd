"""Speak held-out lines the way the phone will (sherpa-onnx + espeak-ng), and time it.
Usage: python phone_test.py <sherpa dir> <lines file> <out dir>"""
import os, sys, time, sherpa_onnx, soundfile as sf
d, lines_path, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True)
for name in ['model.onnx', 'model.int8.onnx']:
    tts = sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(
        vits=sherpa_onnx.OfflineTtsVitsModelConfig(model=f"{d}/{name}", tokens=f"{d}/tokens.txt", data_dir=f"{d}/espeak-ng-data"), num_threads=2)))
    for n, text in enumerate(l.strip() for l in open(lines_path) if l.strip()):
        t0 = time.time(); a = tts.generate(text, sid=0, speed=1.0); took = time.time() - t0
        sf.write(f"{out}/{name.split('.')[1]}_{n:03d}.wav", a.samples, a.sample_rate)
        print(f"{name}\t{n}\t{len(a.samples)/a.sample_rate:.2f}s\tRTF {took/max(.01, len(a.samples)/a.sample_rate):.3f}\t{text}", flush=True)
