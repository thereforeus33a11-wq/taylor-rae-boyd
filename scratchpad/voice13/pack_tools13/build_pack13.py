"""Round-13 owner pack builder (voice13/pack). Usage: python3 -I build_pack13.py SETS.json
SETS.json: {"<folder name>": "<build set, e.g. C7_P_f103>", ...}
Per set: montage = the 10 picked lines joined with 0.6 s silence (checked against the set's montage timing file),
halves = the set's own half_1to5 / half_6to10 wavs, lines = l0..l9. One gain per set (montage to -18 LUFS, lowered if
any file's peak would pass -1 dBFS); no other processing. 192 kb/s mono MP3, no tags and no encoder info frame. Timing files are copied with
file names mapped to the pack names and the phone-voice rules label made generic. Writes pack/<folder>/... and
pack_work/manifest.json (set -> source wav sha256 -> mp3 sha256)."""
import json, os, sys, wave, hashlib, subprocess, re
import numpy as np

V = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice13'
B, T, P, W = V + '/podres/build', V + '/podres/timing', V + '/pack', V + '/pack_work'
GAP, TARGET, PEAK = 0.6, -18.0, -1.0
DELAY = ' (decoded; MP3 adds a short encoder delay, about 0.05 s)'


def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def rd(p):
    with wave.open(p) as w:
        assert w.getnchannels() == 1 and w.getsampwidth() == 2, p
        return w.getframerate(), np.frombuffer(w.readframes(w.getnframes()), dtype='<i2')


def wr(p, sr, x):
    with wave.open(p, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(x.astype('<i2').tobytes())


def lufs(p):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True)
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r.stderr)[-1])


def enc(src, dst, gain_db):
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', src, '-af', f'volume={gain_db:.2f}dB',
                    '-ar', '24000', '-ac', '1', '-c:a', 'libmp3lame', '-b:a', '192k', '-map_metadata', '-1',
                    '-id3v2_version', '0', '-write_id3v1', '0', '-write_xing', '0', '-fflags', '+bitexact', '-flags:a', '+bitexact', dst], check=True)


def remap(o, names):
    if isinstance(o, dict): return {k: remap(v, names) for k, v in o.items() if k != 'path'}
    if isinstance(o, list): return [remap(v, names) for v in o]
    if isinstance(o, str): return names.get(o, o)
    return o


def main():
    sets = json.load(open(sys.argv[1])); os.makedirs(W, exist_ok=True)
    man = json.load(open(W + '/manifest.json')) if os.path.exists(W + '/manifest.json') else {}
    for name, s in sets.items():
        d = f'{P}/{name}'; os.makedirs(d + '/lines', exist_ok=True); os.makedirs(d + '/timing', exist_ok=True)
        srcs, lines = {}, []
        for k in range(10):
            sr, x = rd(f'{B}/{s}/l{k}.wav'); lines.append(x); srcs[f'l{k}.wav'] = sha(f'{B}/{s}/l{k}.wav')
        gap = np.zeros(int(round(GAP * sr)), dtype='<i2')
        mont = np.concatenate([v for x in lines for v in (x, gap)][:-1])
        # check montage against its timing file
        mt = json.load(open(f'{T}/{s}/montage_all10.phon.json'))
        off = 0.0
        for k, x in enumerate(lines):
            L = mt['lines'][k]
            assert abs(L['offset_s'] - off) < 0.02 and abs(L['duration_s'] - len(x) / sr) < 0.02, (s, k, L, off, len(x) / sr)
            off += len(x) / sr + GAP
        mw = f'{W}/{name}_montage.wav'; wr(mw, sr, mont)
        files = {f'{name}.mp3': mw, f'{name}_lines1to5.mp3': f'{B}/{s}/half_1to5.wav', f'{name}_lines6to10.mp3': f'{B}/{s}/half_6to10.wav'}
        for k in range(10): files[f'lines/line{k + 1:02d}.mp3'] = f'{B}/{s}/l{k}.wav'
        for h in ('half_1to5.wav', 'half_6to10.wav'): srcs[h] = sha(f'{B}/{s}/{h}')
        g = TARGET - lufs(mw)
        pk = max(20 * np.log10(max(1, np.abs(rd(p)[1].astype(np.int32)).max()) / 32768) for p in files.values())
        g = min(g, PEAK - pk)
        out = {}
        for rel, src in files.items():
            enc(src, f'{d}/{rel}', g); out[rel] = sha(f'{d}/{rel}')
        os.remove(mw)
        names = {f'l{k}.wav': f'line{k + 1:02d}.mp3' for k in range(10)}
        names.update({'montage_all10.wav': f'{name}.mp3' + DELAY, 'half_1to5.wav': f'{name}_lines1to5.mp3' + DELAY,
                      'half_6to10.wav': f'{name}_lines6to10.mp3' + DELAY, 'piper-1.x': 'phone-voice 1.x'})
        tmap = {'montage_all10': f'{name}_all10', 'half_1to5': f'{name}_lines1to5', 'half_6to10': f'{name}_lines6to10'}
        tmap.update({f'l{k}': f'line{k + 1:02d}' for k in range(10)})
        for a, b in tmap.items():
            j = remap(json.load(open(f'{T}/{s}/{a}.phon.json')), names)
            if b.startswith('line'): j['audio']['file'] = j['audio']['file'] + DELAY
            j.pop('note', None)
            json.dump(j, open(f'{d}/timing/{b}.phon.json', 'w'), indent=1, ensure_ascii=False)
        man[name] = {'set': s, 'gain_db': round(g, 2), 'source_wav_sha256': srcs, 'mp3_sha256': out}
        print(name, s, 'gain', round(g, 2), 'files', len(out), flush=True)
    json.dump(man, open(W + '/manifest.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
