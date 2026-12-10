"""Build the listening pack in voice7/listen/.

For each picked voice: an all-moods montage (10 lines, 0.6 s gaps; the exact takes the judges heard, at the
teacher's full rate) as wav and mp3 192k, plus its 3 best single lines. One gain per voice brings the
montage to about -18 LUFS (a light peak limiter keeps the true peak under -1 dBFS where needed); the singles get the same gain, so mood-to-mood loudness
is untouched. The two old flat clips get the same treatment for a fair comparison.
"""
import json, os, re, subprocess, sys, shutil

S = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad"
BEST = json.load(open(f"{S}/voice7/judge/work/best.json"))
OUT = f"{S}/voice7/listen"
TMP = f"{S}/voice7/decide/tmp"
os.makedirs(OUT, exist_ok=True)
os.makedirs(TMP, exist_ok=True)
TARGET = -18.0
TP_MAX = -1.0

MOOD = ["warm-hello", "teasing", "blunt-sweet", "bad-bike-flare", "gossip-laugh",
        "lazy-porch", "confident-wrong", "funny-story-laugh", "annoyed-customer", "soft-caring"]

PICKS = [
    # letter, voice key, file label, best 3 lines (0-based, from the blind judge answers)
    ("A", "gmod2/vox", "gmod2-mod_voxcpm2", [1, 3, 4]),
    ("B", "mixmod/cbx", "mixmod-blend-mod_chatterbox", [9, 1, 3]),
    ("C", "mixmod/ming", "mixmod-blend-mod_ming", [9, 3, 4]),
]
OLD = [
    ("OLD_kokoro_vowel_rewrite_3lines",
     f"{S}/drive_pkg/upload/04/clips to listen to/1_E2a_kokoro_vowel_rewrite_rwA_accent5.0.wav"),
    ("OLD_b22_hybrid_7lines",
     f"{S}/drive_pkg/upload/04/clips to listen to/3_E2b_her_b22_timbre_hybrid_H_l1_7lines_accent2.0.wav"),
]


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"FAILED: {' '.join(cmd)}\n{r.stderr[-1500:]}")
    return r


def measure(wav):
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", wav, "-af",
             "loudnorm=I=-18:TP=-1:LRA=20:print_format=json", "-f", "null", "-"])
    j = json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S).group(0))
    return float(j["input_i"]), float(j["input_tp"])


def gain_for(wav):
    """One gain to the target. If the true peak would pass -1 dBFS, a light peak limiter catches the few
    transients (Ming takes are peaky: under 0.07 % of samples above -6 dBFS), so a quiet-looking take is not
    heard as less lively only because it is quieter."""
    i, tp = measure(wav)
    g = TARGET - i
    return round(g, 2), i, tp, (tp + g > TP_MAX)


def apply(src, dst_wav, g, rate, lim):
    af = f"volume={g}dB"
    if lim:
        af += f",aresample={rate * 4},alimiter=limit={10 ** (TP_MAX / 20) * 0.97:.4f}:attack=1:release=60:level=disabled,aresample={rate}"
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", src, "-af", af,
         "-ac", "1", "-ar", str(rate), "-c:a", "pcm_s16le", dst_wav])


def mp3(src_wav, dst_mp3):
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", src_wav, "-c:a", "libmp3lame",
         "-b:a", "192k", dst_mp3])


def dur(f):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f])
    return float(r.stdout.strip())


manifest = {"target_lufs": TARGET, "true_peak_max_dbfs": TP_MAX, "gap_s": 0.6, "voices": [], "old": []}

for letter, key, label, top3 in PICKS:
    takes = []
    for line in range(10):
        p = BEST[key][str(line)]
        full = os.path.join(os.path.dirname(p), "full", os.path.basename(p))
        takes.append(full)
    rate = int(run(["ffprobe", "-v", "error", "-show_entries", "stream=sample_rate", "-of", "csv=p=0",
                    takes[0]]).stdout.strip())
    gap = f"{TMP}/gap_{rate}.wav"
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i",
         f"anullsrc=r={rate}:cl=mono", "-t", "0.6", "-c:a", "pcm_s16le", gap])
    lst = f"{TMP}/{letter}.txt"
    with open(lst, "w") as fh:
        for n, t in enumerate(takes):
            fh.write(f"file '{t}'\n")
            if n < len(takes) - 1:
                fh.write(f"file '{gap}'\n")
    raw = f"{TMP}/{letter}_raw.wav"
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
         "-ac", "1", "-ar", str(rate), "-c:a", "pcm_s16le", raw])
    g, i0, tp0, lim = gain_for(raw)
    base = f"{OUT}/{letter}_{label}_all_moods"
    apply(raw, base + ".wav", g, rate, lim)
    mp3(base + ".wav", base + ".mp3")
    singles = []
    for rank, line in enumerate(top3, 1):
        sb = f"{OUT}/{letter}_{label}_best{rank}_line{line + 1}_{MOOD[line]}"
        apply(takes[line], sb + ".wav", g, rate, lim)
        mp3(sb + ".wav", sb + ".mp3")
        singles.append({"rank": rank, "line_1based": line + 1, "mood": MOOD[line], "take": takes[line],
                        "wav": sb + ".wav", "mp3": sb + ".mp3"})
    manifest["voices"].append({"letter": letter, "voice": key, "rate": rate, "gain_db": g,
                               "raw_lufs": i0, "raw_true_peak": tp0, "peak_limiter": lim, "montage_s": round(dur(base + ".wav"), 2),
                               "takes_in_order": takes, "montage_wav": base + ".wav",
                               "montage_mp3": base + ".mp3", "singles": singles})
    print(letter, key, "gain", g, "limiter", lim, "dur", round(dur(base + ".wav"), 1))

for name, src in OLD:
    g, i0, tp0, lim = gain_for(src)
    base = f"{OUT}/{name}"
    apply(src, base + ".wav", g, 16000, lim)
    mp3(base + ".wav", base + ".mp3")
    manifest["old"].append({"name": name, "source": src, "gain_db": g, "raw_lufs": i0, "raw_true_peak": tp0, "peak_limiter": lim,
                            "wav": base + ".wav", "mp3": base + ".mp3", "dur_s": round(dur(base + ".wav"), 2)})
    print(name, "gain", g)

json.dump(manifest, open(f"{S}/voice7/decide/listen_manifest.json", "w"), indent=1)
print("done")
