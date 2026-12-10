"""Local prep: cut each source's clean clips for the speaker-verification pre-check (16 kHz mono FLAC) and pack the refs.
Halves: LibriVox speakers split by book/file (session-level), GLOBE speakers by odd/even clip index."""
import json, os, subprocess, glob
V7 = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7'
SH = f'{V7}/shortlist'; OUT = f'{V7}/build/stage/svclips'
FL = f'{V7}/find_librivox/dl'; WD = f'{SH}/work/dl'
plan = {
 'lv_hester': [('hester_doggie01', f'{FL}/hester/doggieandi_01_ballantyne.mp3', 'A', 9),
               ('hester_angel02', f'{FL}/hester/angelofterror_02_wallace.mp3', 'A', 9),
               ('hester_goodwill1', f'{WD}/hester/goodwilltodogs_1_abbott.mp3', 'A', 6),
               ('hester_comic01', f'{WD}/hester/comichistoryofus_01_nye.mp3', 'B', 12),
               ('hester_rick09', f'{WD}/hester/rickandruddy_09_garis.mp3', 'B', 12)],
 'lv_castille': [('castille_08', f'{FL}/castille/girlsofstwodes_08_meade_128kb.mp3', 'AB', 36),
                 ('castille_dialect14', f'{FL}/castille/dialect_v2_14.mp3', 'AB', 4)],
 'lv_hendren': [('hendren_05', f'{FL}/hendren/blackeyedsusan_05_phillips_128kb.mp3', 'A', 20),
                ('hendren_06', f'{FL}/hendren/blackeyedsusan_06_phillips_128kb.mp3', 'B', 20)],
}
man = {}
def segs_of(key):
    p = f'{SH}/work/seg/{key}.json'
    if os.path.exists(p):
        return [(s['start'], s['end']) for s in json.load(open(p))['segs']]
    a = json.load(open(f'{SH}/work/asr/{key}.json'))
    return [(s['start'], s['end']) for s in a['segments']]
for spk, files in plan.items():
    os.makedirs(f'{OUT}/{spk}', exist_ok=True); n = 0
    for key, mp3, half, k in files:
        ss = [(a, b) for a, b in segs_of(key) if b - a >= 3.0 and a > 20]
        if not ss: continue
        step = max(1, len(ss) // k); pick = ss[::step][:k]
        for j, (a, b) in enumerate(pick):
            h = half if half != 'AB' else ('A' if n % 2 == 0 else 'B')
            o = f'{OUT}/{spk}/{h}_{key}_{j:02d}.flac'
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a:.2f}', '-t', f'{min(b - a, 7.0):.2f}', '-i', mp3,
                            '-ac', '1', '-ar', '16000', '-sample_fmt', 's16', o], check=True)
            man[f'{spk}/{os.path.basename(o)}'] = {'file': mp3.replace(V7, 'voice7'), 'start': a, 'dur': round(min(b - a, 7.0), 2), 'half': h}
            n += 1
    print(spk, n)
for spk, d in [('globe_S_002191', f'{SH}/work/v3_2191/trim'), ('globe_S_007685', f'{SH}/work/v3_7685/trim')]:
    os.makedirs(f'{OUT}/{spk}', exist_ok=True)
    fs = sorted(glob.glob(f'{d}/*.wav'))
    if len(fs) > 64: fs = fs[::max(1, len(fs) // 64)][:64]
    for j, f in enumerate(fs):
        h = 'A' if j % 2 == 0 else 'B'
        o = f'{OUT}/{spk}/{h}_{j:03d}_{os.path.basename(f)[:-4]}.flac'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-ac', '1', '-ar', '16000', '-sample_fmt', 's16', o], check=True)
        man[f'{spk}/{os.path.basename(o)}'] = {'file': f.replace(V7, 'voice7'), 'half': h}
    print(spk, len(fs))
json.dump(man, open(f'{OUT}/manifest.json', 'w'), indent=0)
