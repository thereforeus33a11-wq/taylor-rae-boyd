export const meta = {
  name: 'voice12-gruff-swap',
  description: 'Swap the withheld gruff pick for G_noflat in the round-12 listening pack, then verify it independently',
  phases: [{ title: 'Repack' }, { title: 'Verify' }],
}
const V = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice12'
const RULES = `
Hard rules:
- Everything here is local. Do NOT start, stop or touch any Runpod pod. No Venice calls.
- Do not print or read any API key.
- User-facing files (LISTEN.md, PROVENANCE.json, the timestamps file, MP3 tags) must contain no AI model names, internal ids or local paths. Voices use neutral labels as round 11/12 did. (Naming the WORLD vocoder and the soxr resampler is fine; round 11 did.)
- Delete nothing the user might want. Move superseded files into ${V}/pack_work/withheld/ instead. Only delete scratch folders you create yourself, with explicit absolute paths (no globs, no variables in rm -rf).
- Local disk has about 4.8 GB free; put big temporary files in /dev/shm and clean them up.
- The youth meter's possible-minor flag (child reading above 0.30, or exclude_candidate true) on ANY packed audio, on the full file, on lines 1-5 or lines 6-10, or on any single line, means that file must not be in the pack. This rule is absolute.`

phase('Repack')
const repack = await agent(`You are fixing the round-12 voice listening pack for Taylor (a 22-year-old adult man, an original character). Read ${V}/verify_gates/VERIFY.json and ${V}/listen/LISTEN.md first.

Problem: the packed gruff file ${V}/listen/Taylor_v12_gruff_did_not_pass.mp3 (voice nG) trips the youth meter's possible-minor flag on lines 1-5 after packing (child reading 0.335 > 0.30). It must not go to the user.

Decision (already made): replace the gruff pick with G_noflat from ${V}/build_gruff/G_noflat/. The verify stage rebuilt it with the pack chain and the meter read: full 0.101, lines 1-5 0.036, lines 6-10 0.110; no flag. Judge numbers for G_noflat are in ${V}/judge/JUDGE.json (rank 5; bets 3-3, sureness 8.67, gruff 3.0 — the gruffest G voice, 133.5 Hz, missed gates 3 and 4).

Do this:
1. Move the old nG gruff MP3 to ${V}/pack_work/withheld/ (with a short README.txt saying why). Back up the current LISTEN.md, PROVENANCE.json, ALL_V12.mp3 and ALL_V12_timestamps.txt there too.
2. Rebuild the gruff file from G_noflat using the pack's own tool chain (${V}/pack_tools/build_listen12.py; read it; the verify tool ${V}/verify_gates/tools/sim_pack12.py reproduces the same chain). Same name Taylor_v12_gruff_did_not_pass.mp3, same loudness/peak targets, tags updated to the new voice. Rebuild ALL_V12.mp3 and ALL_V12_timestamps.txt in the same order (gruff, smooth, blend, round-11 A) with the same chimes/chapters. Leave the smooth, blend and round-11 A MP3s byte-identical.
3. Update PROVENANCE.json (use ${V}/pack_tools/build_provenance12.py if it fits) so the gruff entry is G_noflat with its JUDGE.json numbers, per-line takes and hashes; add nG to the not-in-pack list with the reason (possible-minor flag after packing, lines 1-5, 0.335).
4. Update LISTEN.md in plain words: the gruff file is now G_noflat; give its gate lines like the others; add one short honest note that the first gruff pick was withheld because, after packing, a youth meter read its first five lines just over our under-18 limit, so we swapped in the next-safest gruff voice. Fix any wording that still describes nG as the gruff file (e.g. "no under-18 flag" claims, Hz, gruff score). Keep the rest.
5. Run the youth meter yourself on the NEW packed gruff MP3 (decode, then full / lines 1-5 / lines 6-10 cuts, and each single line), using the same meter and window as verify (see ${V}/verify_gates/work/meter.jsonl for the meter id and ${V}/judge/meter/ and the build_gruff/meter folder for how it is run). If anything flags, STOP, do not ship it, and report; the fallback would be G_flat, but only report it.
${RULES}

Return a short plain report: what changed, file sizes/lengths, loudness/peaks, meter readings for every cut, and the list of files written or moved.`, { label: 'repack-gruff', phase: 'Repack', effort: 'high' })

phase('Verify')
const verify = await agent(`Independently verify the round-12 voice listening pack in ${V}/listen/ after a repack. Do not trust the repacker's report; recheck from the files. Context: the gruff file was swapped from voice nG (withheld for a youth-meter flag) to voice G_noflat (${V}/build_gruff/G_noflat/). The repacker's report follows at the end.

Reuse the earlier verify tools in ${V}/verify_gates/tools/ (split12.py, f0_check12.py, wer12.py, prov_vs_judge12.py, sim_pack12.py) and the earlier results in ${V}/verify_gates/ as the bar. Check:
1. All 5 MP3s decode cleanly; loudness about -18 to -19 LUFS, true peak under -1 dBTP; lengths match LISTEN.md and the timestamps file.
2. The new gruff MP3 split into 10 lines matches G_noflat's judged line files (correlation >= 0.99, sha of the judged line files present in JUDGE.json / build records). Smooth, blend and round-11 A MP3s are byte-identical to before (hashes in ${V}/verify_gates/VERIFY.json or ${V}/pack_work/withheld/ backups).
3. ALL_V12.mp3: each voice starts and ends at the stated time and correlates with its single MP3; only chimes/silence between.
4. YOUTH METER (the hard gate): run it on every packed MP3: full, lines 1-5, lines 6-10, and every single line. Any child reading above 0.30 or exclude_candidate true = FAIL. Report every number.
5. Whisper large-v3 word error per line on the new gruff file (worst line must be <= 0.15) and pitch per line vs JUDGE.json.
6. PROVENANCE.json numbers vs ${V}/judge/JUDGE.json for all pack voices: zero mismatches. nG is listed as not-in-pack with its reason.
7. LISTEN.md: every number matches JUDGE.json after rounding; nothing still describes nG as the gruff file; the withheld note is honest and plain.
8. No AI model names, internal ids or local paths in LISTEN.md, PROVENANCE.json, the timestamps file or MP3 tags.
You may fix small text errors in LISTEN.md/PROVENANCE.json (back up first) but change no audio. Write ${V}/verify_gates/VERIFY2.json.
${RULES}

Return: VERDICT PASS or FAIL on the first line, then the evidence, then any text you fixed.

REPACKER REPORT:
${repack}`, { label: 'verify-pack', phase: 'Verify', effort: 'high' })

return { repack, verify }