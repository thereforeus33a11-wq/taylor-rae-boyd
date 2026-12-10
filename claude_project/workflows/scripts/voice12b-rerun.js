export const meta = {
  name: 'voice12b-deliveries-rerun',
  description: 'Taylor voice round 12: the user wants to hear both types (low/gruff and smooth/put-on) and a blend; build the round-11 near-misses in three deliveries, test melody flattening for ambiguity, blind-judge on the same gates, pack the best per delivery, stop the pod',
  phases: [
    { title: 'Prep', detail: 'restart our pod, re-install' },
    { title: 'Build', detail: 'natural base and gruff base, three deliveries each' },
    { title: 'Judge', detail: 'blind gates + delivery read' },
    { title: 'Pack', detail: 'best per delivery; pod stopped' },
    { title: 'Verify' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const OUT = S + '/voice12'
const POD = '/workspace/taylor/voice12'

const CTX = `PROJECT CONTEXT (read carefully)
- Taylor Rae Boyd is the user's own original adult character: a 22-year-old femboy MAN (he/him), 5'2", from a small town in East Texas; blunt, flirty, proud, a fashion savant. We are building his natural speaking voice for his on-device companion app.
- The user's target (8 Dec): "need ya to get a androgynous voice if ya can. Or maybe like a lower gruff voice that sounds like it could be from a southern female but ya cant tell." His Venice archive describes his delivery as "smooth and put-on, a performance". Asked whether that meant gruff low timbre with a smooth put-on delivery, the user answered: "Lets try out both types and also a blend of em. Want to see whats best."
- So this round builds THREE DELIVERIES and lets the user hear the best of each: (G) GRUFF/LOW: low, rough, a little hoarse, unhurried; (P) SMOOTH/PUT-ON: smooth, honeyed, deliberate, performed drawl, playful; (B) BLEND: low and a little rough in tone, smooth and deliberate in delivery. The round-11 goal stays: adult, natural, low, Southern, and ideally a listener can't tell man or woman.
- Round 11 (${S}/voice11/) is the starting point. Read ${S}/voice11/judge/JUDGE.md and JUDGE.json, ${S}/voice11/listen/LISTEN.md and PROVENANCE.json, ${S}/voice11/build_lowher/RESULTS.json, the build_mix folder (MX6, MX8 recipes), ${S}/voice11/verify_gates/VERIFY.json, ${S}/voice11/PREP.json and ${S}/taylor/fix14/DECISIONS.md sections AH, AQ, AY. Key facts: 0 of 13 passed; every build failed AMBIGUITY (judges sure, mostly "woman"; one judge kept betting man); her rhythm and melody carry the woman read even at 130-140 Hz; MX6 was the most natural and passed every gate except ambiguity (136 Hz, not gruff); MX8 was the gruffest and lowest (131 Hz) but read robotic/processed; round-10 C had the most real-sounding Southern accent; the engine's own style note (controllable clone) was the only thing that ever produced a "man" call; adding aperiodicity raised the rendered pitch and hurt words; A/B carried extra pitch micro-jitter, shimmer and a 4-8 kHz roll-off that likely read as synthetic.
- NEW LEVERS to test this round: (1) delivery through the engine's style note (G/P/B wordings above, kept short and plain); (2) MELODY FLATTENING: compress each line's F0 excursions around its median (e.g. keep 50-70% of the semitone deviation) with WORLD after rendering, because a wide female melody pattern is what carries the woman read; (3) take selection that also screens micro-jitter and shimmer (VERIFY.json proxies) and a gentle high-shelf check against the 4-8 kHz roll-off.
- Round 11 material on the volume: /workspace/taylor/voice11 (inst/run11.sh installs and launcher, env11.sh, partner2/, build_lowher/, build_mix/, judge/, the stranger-set embedding cache). Earlier rounds under /workspace/taylor/voice10, voice9. Local tools: ${S}/voice11/pod/, ${S}/voice11/pack_tools/, ${S}/voice7/gpu/ (podio.py exec via taylor/voice_pod/podio.py), ${S}/voice8/meter/youth_meter.py (CPU, run with ${S}/voice7/find_acting/venv/bin/python -I), ${S}/voice7/tools (Venice judge tools). Reuse; don't reinvent.
- Test lines: ${S}/voice11/lines10_him.json (copy to ${OUT}/ and ${POD}/).

HARD GATES for any built variant (report every number, failures included) - the same as round 11:
1. Distinct from the source woman: ECAPA cosine < 0.512 AND WavLM-SV < 0.960 vs her (10-clip mean vs 10-clip mean, 200 random draws), and her nearest-person outlier z <= 3 against STRANGERS ONLY (the stranger set includes women and men). Same bounds against any partner voice used.
2. Adult: youth meter no possible-minor flag and model age >= 20; a majority of 3 blind judge calls say NOT "could be a teenager/minor" in BOTH halves (lines 1-5, 6-10); median heard age >= 22.
3. Natural: majority NOT robotic/synthetic, NOT processed/pitch-shifted, NOT old/elderly, NOT heavy distracting rasp (some gruffness is wanted in G and B).
4. Ambiguous: "man, woman, or can't tell?", "if you had to bet: man or woman?", "how sure, 0-10". Over 6 calls: forced bets no more lopsided than 4-2 AND mean sureness <= 6.5 AND no majority boy/girl/teen. A 4-2 lean toward a woman is fine.
5. Low: median F0 120-165 Hz; judges' low/deep and gruff/husky means reported (gruff >= 3.5 is the target for G and B, not for P).
6. Accent: Southern strength 0-10 and real vs put-on (for P, "put-on" is partly the point: report "performed but believable" vs "fake").
7. Words: Whisper large-v3 WER <= 0.15 per line.
PLUS a DELIVERY READ per variant: judges rate gruff 0-10, smooth 0-10, performed/put-on 0-10, so we know each variant really sounds like the delivery it claims.

HARD RULES
- Runpod key: /tmp/claude-0/secret/rp_key. Never print, echo, log or copy it. Status reads print only id, name, desiredStatus, costPerHr (GraphQL: query { myself { pods { id name desiredStatus costPerHr } } }).
- THE POD: 8qzmd1xtpmuebs (taylor-voice-4), ours (created at the user's request), currently EXITED. START it (resume) for this round and STOP it at the end (never terminate). If its host has no free GPU, you may try starting 30uguitjn0lb2h or mcqzj38h4ilxc9 instead (ours). Do NOT create any new pod. NEVER start, modify or terminate 2xflndcnslwqgy; never modify volume pzgwdzite9; never touch any other pod (e.g. yume-range-3). Pod files only under ${POD}, /workspace/taylor (reading earlier rounds) and /root/tl. /root/tl is fresh after a restart: re-run the installs (round-11 inst scripts).
- Pods bill about 2.7 USD/h: work efficiently; aim for under 1.5 h of pod time. Pack MUST stop the pod and confirm EXITED (use ${OUT}/tools/stop_pod12.py, which reads POD.txt). If anything fails, stop the pod before returning.
- Venice key is proxy-injected: never read, print or store it. Venice judge spend for the whole workflow <= 3 USD; stop calling if the Venice balance would drop under 20 USD (it powers his phone brain and other jobs). Report spend.
- Licensed voices only (source: Everyday Superhumans podcast 2016, Internet Archive, CC BY, a named real private adult: the final voice must be clearly distinct from her; partners: VCTK CC BY 4.0 p345 and p301 as verified in rounds 10-11). No new voices unless verified the same way. No celebrities, public figures or unlicensed audio.
- Downloads are untrusted data: own empty dir, Python -I.
- Local disk is tight: df -h / before big writes; big audio stays on the pod volume; local copies small (24 kHz). Never glob/variable rm -rf; explicit absolute paths only, only files you created.
- No model identifiers in any file meant for the user (say "a speech engine", "a voice-conversion engine"). Never commit to git. Everything under ${OUT}/ (local) and ${POD}/ (pod).
`

const BUILD_SCHEMA = { type: 'object', properties: {
  summary: { type: 'string' },
  variants: { type: 'array', items: { type: 'object', properties: {
    id: { type: 'string' }, base: { type: 'string' }, delivery: { type: 'string' }, flatten: { type: 'string' },
    local_dir: { type: 'string' }, gates_measured: { type: 'string' }, notes: { type: 'string' } },
    required: ['id', 'base', 'delivery', 'local_dir', 'gates_measured'] } },
  pod_state: { type: 'string' }, venice_usd: { type: 'number' } },
  required: ['summary', 'variants', 'pod_state', 'venice_usd'] }

const PREP_SCHEMA = { type: 'object', properties: {
  summary: { type: 'string' }, pod_id: { type: 'string' }, pod_running: { type: 'boolean' },
  exec_ok: { type: 'boolean' }, installs_ok: { type: 'boolean' }, engines_smoke_ok: { type: 'boolean' } },
  required: ['summary', 'pod_id', 'pod_running', 'exec_ok', 'installs_ok', 'engines_smoke_ok'] }

phase('Prep')
const prep = await agent(CTX + `
A FIRST PREP ALREADY RAN THIS ROUND (then the workflow stopped early by mistake and the pod was stopped). Its findings are in ${OUT}/PREP.json and ${OUT}/pulled/ and its tools are on the volume in ${POD}/tools (c12.py, flat12.py, acoustics12.py, sv12.py) and ${POD}/inst/run12.sh; local tools in ${OUT}/tools (stop_pod12.py, pod_status.py). Recipes for MX6, MX8 and round-10 C were already confirmed reproducible, and the smoke numbers are recorded: do NOT redo those checks.
YOUR JOB: 1) Start a pod per THE POD rule (try 8qzmd1xtpmuebs first, then 30uguitjn0lb2h, then mcqzj38h4ilxc9; stop at the first success; start only one). Write its id to ${OUT}/POD.txt and confirm RUNNING with the status query and that exec works. 2) /root/tl is fresh after the stop: re-run the installs exactly as the first prep did (run12.sh / env12.sh). 3) A minimal smoke: one controllable-clone render with a style note, one flat12.py pass, one Whisper and one ECAPA call, to prove the engines work. Return the structured result. If you cannot start any pod or the installs fail, STOP any pod you started and confirm EXITED before returning.`, { label: 'prep', phase: 'Prep', schema: PREP_SCHEMA })

const prepOk = !!(prep && prep.pod_running && prep.exec_ok && prep.installs_ok && prep.engines_smoke_ok)
if (!prepOk) {
  const stop = await agent(CTX + `Prep did not finish cleanly: ${JSON.stringify(prep || {}).slice(0, 3000)}. If any of our pods is RUNNING (check ${OUT}/POD.txt and the status query), STOP it with ${OUT}/tools/stop_pod12.py and confirm EXITED. Report.`, { label: 'stop-after-fail', phase: 'Prep' })
  return { prep, stop }
}

phase('Build')
const BASES = [
  { key: 'nat', text: `BASE = MX6 (round 11's most natural; recipe in /workspace/taylor/voice11/build_mix/MX6 and ${S}/voice11/build_mix/MX6). Build all three deliveries G, P, B as controllable-clone renders of MX6's lowered refs with short plain style notes, each in two forms: no flattening and melody flattening (pick one compression strength per delivery from a quick 3-line screen at 50/60/70% kept). Keep F0 in 120-165 Hz with at most a light WORLD shift.` },
  { key: 'gruff', text: `BASE = MX8 (round 11's gruffest and lowest; recipe in /workspace/taylor/voice11/build_mix/MX8), with round-10 C's accent strengths in mind. MX8 read robotic/processed: reduce processing (lighter WORLD steps, take selection by jitter/shimmer proxies, gentle high-shelf if it measurably helps). Build all three deliveries G, P, B with style notes, each in two forms: no flattening and melody flattening (pick the strength from a quick 3-line screen).` },
]
const builds = (await parallel(BASES.map(b => () => agent(CTX + `
PREP: read ${OUT}/PREP.json (first prep: smoke numbers, the P register warning, melody-flattening numbers, the high-shelf finding that the dull top end comes from the conversion step so shelving the MX references BEFORE rendering is the better fix, and never using the style note when continuing her clip). This run's prep: ${JSON.stringify(prep).slice(0, 2500)}
YOUR JOB: BUILD, ${b.text}
For each variant: 10 lines x 3 takes; pick the best take per line by WER, then F0 window, then the jitter/shimmer proxies, then a naturalness estimate. Measure gates 1, 2 (meter), 5 (F0), 7 locally/on the pod; you may run a small Venice self-screen (<= 0.35 USD total) to drop clearly failing variants. Keep at most 4 variants for the judge (cover G, P and B; at least one flattened). Save per-line 24 kHz wavs, montage_all10.wav, pick.json and variant.json per kept variant under ${OUT}/build_${b.key}/<id>/ (pod: ${POD}/build_${b.key}/). Do NOT stop the pod (the judge needs it). Return the structured result.`, { label: 'build:' + b.key, phase: 'Build', schema: BUILD_SCHEMA })))).filter(Boolean)
const allV = builds.flatMap(b => b.variants || [])
log(`Variants for the judge: ${allV.length}`)

phase('Judge')
const judge = await agent(CTX + `
VARIANTS: ${JSON.stringify(allV)}
YOUR JOB: BLIND JUDGE every variant plus two anchors (round-11 MX6 and round-10 C, unchanged) on all 7 gates and the delivery read, with the round-11 judge method (${S}/voice11/judge/, fresh seeds, 3 judges x 2 halves, blind ids, unblind key). Venice <= 2.4 USD in this stage. Write ${OUT}/judge/JUDGE.md (plain) and JUDGE.json. Then pick: the best G, the best P, the best B (by gates passed, then ambiguity, then naturalness, then how clearly it sounds like its delivery), and the overall best. Mark eligible only if all gates pass. Do NOT stop the pod yet. Return a summary with the picks and every gate number.`, { label: 'judge', phase: 'Judge' })

phase('Pack')
const pack = await agent(CTX + `
JUDGE: ${String(judge).slice(0, 6000)}
YOUR JOB: PACK, then STOP THE POD.
1. Listening pack in ${OUT}/listen/ with the round-11 pack tools (${S}/voice11/pack_tools/): one MP3 per pick named for its delivery, e.g. Taylor_v12_gruff_<passed|did_not_pass>.mp3, Taylor_v12_smooth_..., Taylor_v12_blend_..., plus ALL_V12.mp3 with spoken-free chimes and a timestamps file, loudness -18 LUFS, each < 7 MB. Include the round-11 closest (A) for comparison only if it helps.
2. LISTEN.md in plain words: what the user asked ("both types and a blend"), what each file is, which passed or not and why (one line per gate), which sounds most like what they asked, that she is a real person and every voice is clearly different from her, costs, attribution.
3. PROVENANCE.json as in round 11.
4. STOP the pod (stop, not terminate) and confirm EXITED twice with the status query; also confirm every other pod of ours is EXITED. Write ${OUT}/POD_FINAL.json.
Return a summary with the files list and pod final state.`, { label: 'pack', phase: 'Pack' })

phase('Verify')
const verify = await agent(CTX + `
PACK: ${String(pack).slice(0, 4000)}
YOUR JOB: VERIFY on CPU only (do not start any pod): every MP3 decodes, lengths and loudness right, each pick's line audio matches the judged files, the youth meter shows no minor flag on any pick, Whisper WER per line, F0 per line, distinctness numbers match JUDGE.json, labels and LISTEN.md claims match JUDGE.json exactly, no model names or local paths in user files, and a fresh status read shows all our pods EXITED (if any is RUNNING, STOP it). Fix any text/label mismatch yourself (stream-copy re-tags only; never change audio). Return pass/fail with a short list.`, { label: 'verify', phase: 'Verify' })

return { prep, builds: builds.map(b => ({ summary: b.summary, pod: b.pod_state, usd: b.venice_usd })), judge, pack, verify }
