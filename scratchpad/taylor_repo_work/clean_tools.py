#!/usr/bin/env python3
"""Apply the manifest's copy_cleaned edits to the staged tools/ in the repo (run after stage_tools.py).

Usage: python3 clean_tools.py <repo>
Every (old, new[, count]) edit must match exactly `count` times (default 1), or the script stops and lists them.
Whole-file rewrites (FULL) are used for short shell scripts and pod helpers.
"""
import os, sys, json

SCR = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
REPO = os.path.abspath(sys.argv[1])
T = os.path.join(REPO, 'tools')

WORK_EXIT = "sys.exit('set TAYLOR_WORK to the folder that holds the voice round folders (voice11/, voice12/ ...)')"
LAYERS_A = (f"A = '{SCR}/layers/A_layers2d'",
            "import os, sys\nA = os.environ.get('TAYLOR_LAYERS_WORK') or sys.exit('set TAYLOR_LAYERS_WORK to the layers work "
            "folder (src/clothed_front_v2.png, work/, layers/)')")
RIG_ROOT_EXIT = "sys.exit('set TAYLOR_RIG_WORK to the rig work folder (face/, body/, rig/)')"
REFS_EXIT = "sys.exit('set TAYLOR_REFS to the folder with his reference views (him/, turnaround/)')"
TURN_EXIT = "sys.exit('set TAYLOR_TURN_OUT to the folder for the aligned views')"
S_LINE = (f"S = '{SCR}'", f"import os, sys\nS = os.environ.get('TAYLOR_WORK') or {WORK_EXIT}")

EDITS = {
    # ---------------------------------------------------------------- venice
    'venice/vimg.py': [
        ('"""Venice image helper with a hard spend guard. Auth is injected by the network proxy: never add a key.',
         '"""Venice image helper with a spend guard. In cloud sessions the network proxy adds the Venice key.'),
        ('Every call appends to spend.jsonl (model, est cost, balance after, blurred flag).',
         'Every call appends to the spend ledger (TAYLOR_SPEND_LEDGER, default tools/spend.jsonl, gitignored): model, est cost,\n'
         'balance after, blurred flag.'),
        ("LEDGER = os.path.join(ROOT, 'spend.jsonl')",
         "LEDGER = os.environ.get('TAYLOR_SPEND_LEDGER') or os.path.join(ROOT, 'spend.jsonl')"),
    ],
    'venice/balance.py': [
        ('"""Print only the USD balance from Venice rate_limits (the key is injected by the proxy; nothing here reads it)."""',
         '"""Print only the USD balance from Venice rate_limits. In cloud sessions the network proxy adds the Venice key."""'),
    ],
    # ---------------------------------------------------------------- rig
    'rig/build_rig_him.py': [
        ('Adapted from scratchpad/taylor/face/build_rig.py (the old rig, for an older character design).',
         'Adapted from the earlier rig builder (taylor/face/build_rig.py, made for an older character design).'),
    ],
    'rig/gen_face.py': [
        ('through vimg.py (the only allowed Venice route), in parallel.', 'through tools/venice/vimg.py, in parallel.'),
        ('ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))\n',
         f"ROOT = os.environ.get('TAYLOR_RIG_WORK') or {RIG_ROOT_EXIT}\n"),
        (f"VIMG = '{SCR}/venice_help/turnaround/tools/vimg.py'",
         "VIMG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'venice', 'vimg.py')"),
    ],
    'rig/finalize.py': [
        ("HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); FACE = os.path.join(ROOT, 'face')",
         f"HERE = os.path.dirname(os.path.abspath(__file__))\nROOT = os.environ.get('TAYLOR_RIG_WORK') or {RIG_ROOT_EXIT}\n"
         "FACE = os.path.join(ROOT, 'face')"),
    ],
    'rig/pin.py': [
        ("ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FACE = os.path.join(ROOT, 'face')",
         f"ROOT = os.environ.get('TAYLOR_RIG_WORK') or {RIG_ROOT_EXIT}; FACE = os.path.join(ROOT, 'face')"),
    ],
    'rig/register.py': [
        ("ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FACE = os.path.join(ROOT, 'face')",
         f"ROOT = os.environ.get('TAYLOR_RIG_WORK') or {RIG_ROOT_EXIT}; FACE = os.path.join(ROOT, 'face')"),
    ],
    'rig/prompts.py': [
        ('"""Write one short prompt file per face slot into rig_him/face/prompts/<slot>.txt (v2).',
         '"""Write one short prompt file per face slot into <TAYLOR_RIG_WORK>/face/prompts/<slot>.txt (v2).'),
        ('import os\n', 'import os, sys\n'),
        ("FACE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'face')",
         f"FACE = os.path.join(os.environ.get('TAYLOR_RIG_WORK') or {RIG_ROOT_EXIT}, 'face')"),
    ],
    'rig/flatten_bg_him.py': [
        ('reads  body/body.png (canon front, fly closed)', 'reads  body/body.png (his front, display version with the fly closed)'),
    ],
    'rig/post_rig_him.py': [
        ('(adapted from scratchpad/taylor/face/post_rig.py)', '(adapted from the earlier taylor/face/post_rig.py)'),
        ('(body/body.png, canon front, fly closed,', '(body/body.png, his front, display version with the fly closed,'),
    ],
    'rig/body_regions.py': [
        ('(1664x2496, his canon front with the fly closed)', '(1664x2496, his front, display version with the fly closed)'),
    ],
    # ---------------------------------------------------------------- image/turnaround
    'image/turnaround/align.py': [
        (f"VH = '{SCR}/venice_help'\nOUT = VH + '/turnaround/final'",
         "# TAYLOR_REFS: his reference views (him/him_front_Apose.png, turnaround/clothed_<view>/FINAL.png)\n"
         "# TAYLOR_TURN_OUT: where the aligned views and align_report.json go\n"
         f"VH = os.environ.get('TAYLOR_REFS') or {REFS_EXIT}\n"
         f"OUT = os.environ.get('TAYLOR_TURN_OUT') or {TURN_EXIT}"),
        ("    'nude': [('front', VH + '/turnaround/nude_front/FINAL.png'),\n"
         "             ('hisleft', VH + '/turnaround/nude_hisleft/FINAL.png'),\n"
         "             ('back', VH + '/turnaround/nude_back/FINAL.png'),\n"
         "             ('hisright', VH + '/turnaround/nude_hisright/FINAL.png')],\n", ''),
        ("json.dump(report, open(VH + '/turnaround/_sheet_work/align_report.json', 'w'), indent=1)",
         "json.dump(report, open(os.path.join(OUT, 'align_report.json'), 'w'), indent=1)"),
    ],
    'image/turnaround/bands.py': [
        ('import sys\n', 'import os, sys\n'),
        (f"VH = '{SCR}/venice_help'\nF = VH + '/turnaround/final/clothed_'",
         f"F = (os.environ.get('TAYLOR_TURN_OUT') or {TURN_EXIT}) + '/clothed_'   # the aligned views"),
    ],
    'image/turnaround/sheet.py': [
        ('"""Build a turnaround sheet from the aligned single views in turnaround/final/.',
         '"""Build a turnaround sheet from the aligned single views in TAYLOR_TURN_OUT.'),
        (f"VH = '{SCR}/venice_help'\nFIN = VH + '/turnaround/final'",
         f"FIN = os.environ.get('TAYLOR_TURN_OUT') or {TURN_EXIT}"),
    ],
    # ---------------------------------------------------------------- image/layers (route A)
    'image/layers/seg.py': [
        ('"""Hard label map for the v2 clothed front (NOT CANON prototype, route A: 2D layers).',
         '"""Hard label map for the v2 clothed front (route A: 2D layers).'),
        LAYERS_A,
    ],
    'image/layers/build_layers.py': [
        ('recomposite matches the source. NOT CANON prototype (route A).', 'recomposite matches the source (route A).'),
        LAYERS_A,
    ],
    'image/layers/proof.py': [
        ("dB.  NOT CANON prototype.\",", "dB.\","),
        LAYERS_A,
    ],
    'image/layers/kit.py': [
        ('(vampire bites placed on a COPY of the v2 his-right profile from landmarks). NOT CANON prototype."""',
         '(vampire bites placed on a COPY of the v2 his-right profile from landmarks)."""'),
        ("'/demo/hisright_v2_vampire_stamped_NOT_CANON.png'", "'/demo/hisright_v2_vampire_stamped.png'"),
        ('f"NOT CANON. Rule: near stud', 'f"Rule: near stud'),
        LAYERS_A,
    ],
    'image/layers/impression.py': [
        ('slight bend of the ERASE print. Three strengths. NOT CANON prototype.', 'slight bend of the ERASE print. Three strengths.'),
        ("f'{O}/front_v2_impression_{name}_NOT_CANON.png'", "f'{O}/front_v2_impression_{name}.png'"),
        LAYERS_A,
    ],
    'image/layers/layer_sheet.py': [
        ('(bottom to top). NOT CANON prototype. Scale shown per cell.', '(bottom to top). Scale shown per cell.'),
        LAYERS_A,
    ],
    # ---------------------------------------------------------------- model/proxy (route B)
    'model/proxy/common.py': [
        ('"""Shared helpers for the 3D-proxy study (route B). Read-only on every source image."""',
         '"""Shared helpers for the 3D-proxy study (route B). Reads the source views; writes only to its work dir."""'),
        ('import os, json\n', 'import os, sys, json\n'),
        (f"SP = '{SCR}/'\nT = SP + 'venice_help/turnaround/'\nOUT = SP + 'layers/B_proxy3d/'\nWORK = OUT + 'work/'\n",
         "# TAYLOR_REFS: his reference views (turnaround/final/, turnaround/v2/final/); TAYLOR_PROXY_WORK: where the outputs go\n"
         f"T = os.path.join(os.environ.get('TAYLOR_REFS') or {REFS_EXIT}, 'turnaround') + '/'\n"
         "OUT = (os.environ.get('TAYLOR_PROXY_WORK') or sys.exit('set TAYLOR_PROXY_WORK to the proxy output folder')).rstrip('/') + '/'\n"
         "WORK = OUT + 'work/'\n"
         "os.makedirs(WORK, exist_ok=True); os.makedirs(OUT + 'overlays/', exist_ok=True)\n"),
        ('#   PROXY_VIEWS=/path/views.json python3 run_all.sh', '#   PROXY_VIEWS=/path/views.json bash run_all.sh'),
        ('# Outputs then go to B_proxy3d/rerun_<hash>/ so the study deliverables are not overwritten.',
         '# Outputs then go to <TAYLOR_PROXY_WORK>/rerun_<hash>/, beside the default run\'s outputs.'),
    ],
    'model/proxy/anchors.py': [
        ('Writes ../anchors.json and ../error_table.{md,csv}."""', 'Writes <TAYLOR_PROXY_WORK>/anchors.json and error_table.{md,csv}."""'),
        ("status='NOT CANON - study prototype (route B, 3D proxy). Nipple positions are estimates.'",
         "status='study prototype (route B, 3D proxy). Nipple positions are estimates.'"),
    ],
    'model/proxy/final_anchors.py': [
        ('writes ../anchors.json, ../error_table.csv, ../error_table.md.  NOT CANON."""',
         'writes <TAYLOR_PROXY_WORK>/anchors.json, error_table.csv, error_table.md."""'),
        ("status='NOT CANON - study prototype (route B, 3D proxy).", "status='study prototype (route B, 3D proxy)."),
        ("'# Error table (route B, 3D proxy) - NOT CANON study numbers'", "'# Error table (route B, 3D proxy) - study numbers'"),
    ],
    'model/proxy/overlays.py': [
        ('"""Overlays on COPIES of the views (sources are only read). NOT CANON."""',
         '"""Overlays on copies of the views (the sources are only read)."""'),
        ("BANNER = 'NOT CANON - study overlay (route B, 3D proxy)'", "BANNER = 'study overlay (route B, 3D proxy)'"),
    ],
    'model/proxy/mesh_and_measures.py': [
        ('proportion check in real units. NOT CANON."""', 'proportion check in real units."""'),
        ("comment NOT CANON - Taylor 3D proxy (route B study).", "comment Taylor 3D proxy (route B study)."),
    ],
    'model/proxy/guides34.py': [
        ('Guide only, NOT CANON."""', 'Guide only."""'),
        ("'NOT CANON - guide only: where each anchor", "'guide only: where each anchor"),
    ],
    'model/proxy/nipple_test.py': [
        ('mound hides the far nipple. NOT CANON; nipple positions are estimates picked on the clothed front."""',
         'mound hides the far nipple. Nipple positions are estimates picked on the clothed front."""'),
        ("status='NOT CANON - study numbers'", "status='study numbers'"),
        ("'NOT CANON - shirt-impression spots", "'shirt-impression spots"),
    ],
    # ---------------------------------------------------------------- image/piercing
    'image/piercing/pd_common.py': [
        ('# pd_common.py: shared paths, piece table and safety guard for the locked piercing recipe (Taylor Rae Boyd).',
         '# pd_common.py: shared paths, piece table and output guard for his piercing recipe (Taylor Rae Boyd).'),
        ('import os, hashlib\n', 'import os, sys, hashlib\n'),
        (f"VH = '{SCR}/venice_help'\nSCR = os.path.dirname(VH)\nPD = VH + '/piercing_detail'\nTOOLS = PD + '/tools'\n",
         "# TAYLOR_REFS: his reference views (him/him_front_Apose.png, turnaround/); TAYLOR_PIERCING_WORK: where the recipe\n"
         "# writes (default <TAYLOR_REFS>/piercing_detail); TAYLOR_RIG_WORK: the rig work folder (body/, rig/).\n"
         f"VH = os.environ.get('TAYLOR_REFS') or {REFS_EXIT}\n"
         "PD = os.environ.get('TAYLOR_PIERCING_WORK') or os.path.join(VH, 'piercing_detail')\n"
         "TOOLS = os.path.dirname(os.path.abspath(__file__))\n"),
        ("RIG = SCR + '/rig_him/rig'\n\n# never write into these (other jobs own them)\n"
         "PROTECTED = [CANON, VH + '/turnaround/final', VH + '/turnaround/v2', '/home/user/kyoko-agent/taylor/live', SCR + '/rig_him']\n",
         "RIG_WORK = os.environ.get('TAYLOR_RIG_WORK', '')\nRIG = RIG_WORK + '/rig'\n\n"
         "# inputs the recipe reads (his OG and reference pictures); outputs go elsewhere\n"
         "PROTECTED = [CANON, VH + '/turnaround/final', VH + '/turnaround/v2']\n\n"
         "def ref_path(p): return p if os.path.isabs(p) else os.path.join(VH, p)      # view config 'input'\n"
         "def work_path(p): return p if os.path.isabs(p) else os.path.join(PD, p)     # view config 'output'\n"),
    ],
    'image/piercing/make_view.py': [
        ('# make_view.py: THE locked piercing recipe, driven by', '# make_view.py: his piercing recipe, driven by'),
        ("inp = inp or cfg['input']; out = safe_out(out or cfg['output'])",
         "inp = inp or ref_path(cfg['input']); out = safe_out(out or work_path(cfg['output']))"),
    ],
    'image/piercing/check.py': [
        ('# check.py: the runnable checklist for the locked piercing recipe.', '# check.py: the runnable checklist for his piercing recipe.'),
        ("I = load(cfg['input']); O = load(outp)", "I = load(ref_path(cfg['input'])); O = load(outp)"),
    ],
    'image/piercing/find_changes.py': [
        ("I = load(cfg['input']); c = I[y0:y1, x0:x1]", "I = load(ref_path(cfg['input'])); c = I[y0:y1, x0:x1]"),
    ],
    'image/piercing/rig_apply.py': [
        ('# rig_apply.py: put the locked piercing look on', '# rig_apply.py: put his piercing look on'),
    ],
    'image/piercing/sheets.py': [
        ("after (locked recipe), x6", "after (his piercing recipe), x6"),
    ],
    'image/piercing/rig_body.py': [
        ('# body/body.png is the canon front (fly closed):', '# body/body.png is the display version of his front (fly closed):'),
        ('are re-run on a COPY. Never writes into rig_him.', 'are re-run on a COPY; writes to a copy of the rig (TAYLOR_RIG_WORK is read).'),
        ("RH = SCR + '/rig_him'; T = safe_out(a.tmp + '/x') and a.tmp", "RH = RIG_WORK; T = safe_out(a.tmp + '/x') and a.tmp"),
        ("[sys.executable, '-I', RH + '/tools/flatten_bg_him.py', T]",
         "[sys.executable, '-I', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'rig', 'flatten_bg_him.py'), T]"),
    ],
    'image/piercing/transplant.py': [
        ('# With --base/--front you can chain it: e.g. a nude front whose head is pixel-identical',
         '# With --base/--front you can chain it: e.g. another front whose head is pixel-identical'),
    ],
    # ---------------------------------------------------------------- doc
    'doc/check_doc.mjs': [
        ('// COPY of archive912/tools/check_doc.mjs; only change: the checklist counts come from CL_TOTAL / CL_18 (defaults 25 / 17)\n'
         '// DESIGN A.5: checks his identity doc against the app\'s own parsers and the Venice source.\n'
         '// archive912 copy: the app\'s parsers come from a snapshot of live js (archive912/snap/js, nothing under live is read or\n'
         '// written), and the Venice line map comes from linemap.json, written by build_patch.py.\n',
         '// Checks his identity doc (persona/Taylor_ID.txt) against the app\'s own parsers (app/js, or the js dir given) and the\n'
         '// Venice 04_prompt.txt: parsers rebuild the doc, the Venice lines are all there (three swapped once), nothing from the\n'
         '// Venice-only block, no she/her, no old-canon strings, the em-dash count, encoding, and the config.js pin.\n'
         '// The Venice line map is linemap.json; the checklist counts come from CL_TOTAL / CL_18 (defaults 25 / 17).\n'
         '// The line numbers, the 11 em dashes and the old-canon list are written for the current doc: update them with it.\n'),
        ("const JS = process.argv[5] || path.join(HERE, '..', 'snap', 'js');",
         "const JS = process.argv[5] || path.join(HERE, '..', '..', 'app', 'js');"),
        ("the checklist counts come from CL_TOTAL / CL_18 (defaults 25 / 17).",
         "the checklist counts come from CL_TOTAL / CL_18 (defaults 28 / 20, the 9 Dec doc)."),
        ("Number(process.env.CL_TOTAL || 25)", "Number(process.env.CL_TOTAL || 28)"),
        ("Number(process.env.CL_18 || 17)", "Number(process.env.CL_18 || 20)"),
    ],
    # ---------------------------------------------------------------- build
    'build/build_zips.py': [
        ('shape as before: one top folder taylor-live/, an empty data/ entry, no key, no data files, no canon pack, no old\n'
         'persona archive, no test clips. Writes into OUT; the caller verifies and copies them into place."""',
         'shape as before: one top folder taylor-live/, an empty data/ entry, no key, no data files, no canon pack, no old\n'
         'persona archive, no test clips. Reads the repo\'s app/ (or TAYLOR_APP); run python3 app/setup.py first so the full\n'
         'zip has the engine files. Writes into OUT; the caller verifies and copies them into place.\n'
         'usage: python3 build_zips.py OUT_DIR"""'),
        ("LIVE = '/home/user/kyoko-agent/taylor/live'",
         "LIVE = os.environ.get('TAYLOR_APP') or os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'app')"),
    ],
    # ---------------------------------------------------------------- voice/pod
    'voice/pod/podio.py': [
        ('The key is read from /tmp/claude-0/secret/rp_key and never printed.',
         'The Runpod key is read from the file named by RUNPOD_KEY_FILE (default /tmp/claude-0/secret/rp_key in the cloud\n'
         'build container); it is not printed.'),
        ('KEY = open("/tmp/claude-0/secret/rp_key").read().strip()',
         'KEY = open(os.environ.get("RUNPOD_KEY_FILE", "/tmp/claude-0/secret/rp_key")).read().strip()'),
    ],
    # ---------------------------------------------------------------- voice/round12 pod installers
    'voice/round12/pod/inst/inst_base.sh': [('. /workspace/taylor/voice9/inst/env9.sh', '. /workspace/taylor/voice12/inst/env12.sh')],
    'voice/round12/pod/inst/inst_cbx.sh': [('. /workspace/taylor/voice9/inst/env9.sh', '. /workspace/taylor/voice12/inst/env12.sh')],
    'voice/round12/pod/inst/inst_vox.sh': [('. /workspace/taylor/voice9/inst/env9.sh', '. /workspace/taylor/voice12/inst/env12.sh')],
    'voice/round12/pod/inst/inst_help.sh': [('. /workspace/taylor/voice9/inst/env9.sh', '. /workspace/taylor/voice12/inst/env12.sh')],
    'voice/round12/pod/inst/inst_dl.sh': [('. /workspace/taylor/voice10/inst/env10.sh', '. /workspace/taylor/voice12/inst/env12.sh')],
    # ---------------------------------------------------------------- voice/round12 local tools
    'voice/round12/build_nat/local/vscreen12.py': [
        (f"sys.path.insert(0, '{SCR}/voice7/tools')",
         "sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'lib'))"),
    ],
    'voice/round12/build_nat/local/compose.py': [
        (f"B = '{SCR}/voice12/build_nat'; L = B + '/local';",
         f"import os, sys\nB = os.path.join(os.environ.get('TAYLOR_WORK') or {WORK_EXIT}, 'voice12', 'build_nat'); L = B + '/local';"),
    ],
    'voice/round12/build_gruff/mk_variant.py': [
        (f"B = '{SCR}/voice12/build_gruff'",
         f"B = os.path.join(os.environ.get('TAYLOR_WORK') or {WORK_EXIT}, 'voice12', 'build_gruff')"),
    ],
    'voice/round12/build_gruff/selfscreen/mkplan.py': [
        (f"B = '{SCR}/voice12/build_gruff'",
         f"import os, sys\nB = os.path.join(os.environ.get('TAYLOR_WORK') or {WORK_EXIT}, 'voice12', 'build_gruff')"),
    ],
    'voice/round12/judge/cands12.py': [S_LINE],
    'voice/round12/judge/final_json12.py': [S_LINE],
    'voice/round12/judge/picks12.py': [S_LINE],
    'voice/round12/judge/table12.py': [S_LINE],
    'voice/round12/judge/summarize12.py': [
        S_LINE,
        ("sys.path.insert(0, f'{J}/tools')", "sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))"),
    ],
    'voice/round12/judge/make_plan12.py': [
        (f"J = '{SCR}/voice12/judge'",
         f"import os, sys\nJ = os.path.join(os.environ.get('TAYLOR_WORK') or {WORK_EXIT}, 'voice12', 'judge')"),
    ],
    'voice/round12/judge/judge12_venice.py': [
        (f"sys.path.insert(0, '{SCR}/voice7/tools')",
         "sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))"),
    ],
    'voice/round12/verify/notinpack_vs_judge12b.py': [S_LINE],
    'voice/round12/verify/prov_vs_judge12b.py': [S_LINE],
    'voice/round12/verify/split12b.py': [S_LINE],
    'voice/round12/verify/write_verify2.py': [
        (f"S = '{SCR}/voice12'",
         f"import os, sys\nS = os.path.join(os.environ.get('TAYLOR_WORK') or {WORK_EXIT}, 'voice12')"),
    ],
    # ---------------------------------------------------------------- voice/meter
    'voice/meter/youth_meter.py': [
        ('"""Youth meter: does this woman\'s voice SOUND like a young adult (about 19-25), as the user hears it?\n\n'
         'Calibrated on the user\'s verdict (round-7 voices A, B, C = "old lady voices") and on age-labelled adult women\n'
         '(VCTK speakers aged 20-24, GLOBE/Common Voice "twenties" vs "forties"-"sixties"). See METER.md.',
         '"""Youth meter: how old does a voice SOUND, and could it read as a minor? Used on his voice.\n\n'
         'The 0-10 youth score was calibrated in the earlier rounds on the user\'s verdict (round-7 voices A, B, C = "old lady\n'
         'voices") and on age-labelled adult women (VCTK speakers aged 20-24, GLOBE/Common Voice "twenties" vs\n'
         '"forties"-"sixties"). The age model\'s age in years and the possible-minor flag work for any voice.'),
        ('Age model: audeering wav2vec2-large-robust-6-ft-age-gender, licence CC BY-NC-SA 4.0. Used ONLY as a measuring tool\n'
         '(never to make, train or condition a voice; never shipped). Weights stream into RAM; nothing is written to disk.',
         'Age model: audeering wav2vec2-large-robust-6-ft-age-gender, licence CC BY-NC-SA 4.0, used for measurement only.\n'
         'Weights stream into RAM; nothing is written to disk.'),
        ('harmonics-to-noise ratio in her home pitch register (dB)', "harmonics-to-noise ratio in the speaker's home pitch register (dB)"),
        ('H1-H2 in her home register (dB)', "H1-H2 in the speaker's home register (dB)"),
        ('# low end of her pitch range', "# low end of the speaker's pitch range"),
        ('(where her F0 / H1 lives)', "(where the speaker's F0 / H1 lives)"),
    ],
    'voice/meter/agemodel.py': [
        ('MEASURING TOOL ONLY. The model weights are licensed CC BY-NC-SA 4.0 (audeering GmbH). We use the model only to measure how\n'
         'old a recording sounds. It is never used to make, train, adapt or condition a voice, it is not shipped in any app, and\n'
         'its outputs are not used as training targets. The weights are streamed',
         'Measurement only: the model weights are licensed CC BY-NC-SA 4.0 (audeering GmbH), and the model measures how old a\n'
         'recording sounds. The weights are streamed'),
    ],
    'voice/meter/vfeat.py': [
        ('within 3 semitones of her median F0', "within 3 semitones of the speaker's median F0"),
    ],
    # ---------------------------------------------------------------- voice/piper
    'voice/piper/export.sh': [
        ('# Step 4 (v2): export her mood voice to ONNX for the phone,', '# Step 4 (v2): export his mood voice to ONNX for the phone,'),
        ('#  3. mood_check.py: Whisper + the meter pick,',
         '#  3. mood_check.py (not in this repo: the earlier one needed the her-era moodvoice.py; write one for his moods):\n'
         '#     Whisper + the meter pick,'),
        ('(taylor.onnx + taylor.onnx.json for live/vendor/voice/,', '(taylor.onnx + taylor.onnx.json for app/vendor/voice/,'),
    ],
    'voice/piper/train.sh': [
        ('# Step 3 (v2): train her phone voice', '# Step 3 (v2): train his phone voice'),
        ('Each of her six moods is a Piper "speaker"', 'Each of his six moods is a Piper "speaker"'),
        ("from the phone's own phonemizer + her spelling normalizer", "from the phone's own phonemizer + his spelling normalizer"),
    ],
    'voice/piper/ids_v2.mjs': [
        ("// Phoneme ids for every training line, made by the phone's own phonemizer (live/js/piper.js + Kokoro's espeak-ng),",
         "// Phoneme ids for every training line, made by the phone's own phonemizer (app/js/piper.js + Kokoro's espeak-ng),"),
        ('plus her spelling normalizer (phone_norm.mjs)', 'plus his spelling normalizer (phone_norm.mjs)'),
        ("import { espeak } from '/home/user/kyoko-agent/taylor/live/vendor/kokoro/kokoro.web.js';",
         "import { espeak } from '../../../app/vendor/kokoro/kokoro.web.js';"),
        ("import { PiperVoice } from '/home/user/kyoko-agent/taylor/live/js/piper.js';",
         "import { PiperVoice } from '../../../app/js/piper.js';"),
    ],
    'voice/piper/phone_norm.mjs': [
        ("// Her spelling -> what the phone's espeak-ng should hear, and her dropped g on the phonemes.",
         "// His spelling -> what the phone's espeak-ng should hear, and his dropped g on the phonemes."),
        ('//   2. the phone (live/js/piper.js)', '//   2. the phone (app/js/piper.js)'),
        ("reads her spellings wrong", "reads his spellings wrong"),
        ("Her text keeps her spelling;", "His text keeps his spelling;"),
        ("is -in' in her mouth", "is -in' in his mouth"),
    ],
    'voice/piper/sherpa_meta.py': [
        ('"""Make her Piper ONNX voice loadable', '"""Make his Piper ONNX voice loadable'),
    ],
    'voice/piper/setup.sh': [
        ('# Taylor\'s voice, pod setup (one GPU). Qwen3-TTS (Apache-2.0) designs and speaks her voice; faster-whisper checks\n'
         '# every clip; Piper 1.8 trains the small voice that runs on the phone.',
         '# Taylor\'s voice, pod setup (one GPU). Piper 1.8 trains the small voice that runs on the phone and faster-whisper checks\n'
         '# every clip (train.sh and export.sh need these). Qwen3-TTS (Apache-2.0) is the earlier voice-design engine (optional).'),
        ('# Qwen3-TTS: VoiceDesign (a voice from a description) and Base (keeps that exact voice for every line)',
         '# Optional: Qwen3-TTS VoiceDesign (a voice from a description) and Base (keeps that exact voice for every line).\n'
         '# This env also holds faster-whisper, which mood_check.py and the clip checks use.'),
        ('# warm start: an English female Piper voice, hifi_tts_92 medium (CC BY 4.0); her own timbre comes from her data',
         '# warm start: an English Piper voice, hifi_tts_92 medium (CC BY 4.0); his own timbre comes from his data'),
    ],
    # ---------------------------------------------------------------- views (relative paths)
}

VIEW_PATHS = {
    'image/piercing/views/front.json': ('him/him_front_Apose.png', 'final_proto/front_detailed.png'),
    'image/piercing/views/clothed_back_test.json': ('turnaround/final/clothed_back.png', 'final_proto/views/clothed_back_test.png'),
    'image/piercing/views/clothed_hisleft_test.json': ('turnaround/final/clothed_hisleft.png', 'final_proto/views/clothed_hisleft_test.png'),
    'image/piercing/views/clothed_hisright_test.json': ('turnaround/final/clothed_hisright.png', 'final_proto/views/clothed_hisright_test.png'),
}

PODIO_PATH = "sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))"
FULL = {
    'voice/pod/pod_status.py': '''"""Print only id, name, desiredStatus, costPerHr for the account's pods (short status; the key is not printed).
The Runpod key file comes from RUNPOD_KEY_FILE (default /tmp/claude-0/secret/rp_key in the cloud build container)."""
import json, os, sys, time, urllib.request
KEY = open(os.environ.get('RUNPOD_KEY_FILE', '/tmp/claude-0/secret/rp_key')).read().strip()
q = {'query': 'query { myself { pods { id name desiredStatus costPerHr } } }'}
req = urllib.request.Request('https://api.runpod.io/graphql', data=json.dumps(q).encode(), method='POST',
                             headers={'Authorization': f'Bearer {KEY}', 'Content-Type': 'application/json'})
with urllib.request.urlopen(req, timeout=60) as r:
    j = json.loads(r.read())
pods = [{k: p.get(k) for k in ('id', 'name', 'desiredStatus', 'costPerHr')} for p in j['data']['myself']['pods']]
print(json.dumps({'checked_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'pods': pods}))
''',
    'voice/pod/start_any.py': f'''"""Try to start (resume) his pods in order 8qzmd1xtpmuebs (taylor-voice-4, his main pod), then 30uguitjn0lb2h, then
mcqzj38h4ilxc9, every ~60 s until one starts or the deadline (argv[1] s) passes. Stops at the first success, so at most
one pod is started. It starts existing pods only; a new pod costs money and needs the user's OK. Pods outside his list
belong to another project. Writes the started pod id to TAYLOR_POD_FILE. Prints short status."""
import os, sys, time
{PODIO_PATH}
import podio
PODS = ('8qzmd1xtpmuebs', '30uguitjn0lb2h', 'mcqzj38h4ilxc9')
OUT = os.environ.get('TAYLOR_POD_FILE') or sys.exit('set TAYLOR_POD_FILE to the file that holds the current pod id')
end = time.time() + float(sys.argv[1])
while True:
    for P in PODS:
        try:
            r = podio.call('POST', f'/pods/{{P}}/action', {{'action': 'start'}}, tries=2)
            print(time.strftime('%H:%M:%S'), P, 'STARTED', str({{k: r.get(k) for k in ('id', 'name', 'desiredStatus')}} if isinstance(r, dict) else '')[:200], flush=True)
            open(OUT, 'w').write(P + '\\n')
            sys.exit(0)
        except Exception as e:
            print(time.strftime('%H:%M:%S'), P, 'fail', str(e)[-110:], flush=True)
        time.sleep(8)
    if time.time() + 60 > end:
        print('GAVE-UP', flush=True); sys.exit(1)
    time.sleep(45)
''',
    'voice/pod/start4.py': f'''"""Start (resume) pod 8qzmd1xtpmuebs (taylor-voice-4). Starts an existing pod only; a new pod needs the user's OK.
Prints short status."""
import os, sys, time, json
{PODIO_PATH}
import podio
P = '8qzmd1xtpmuebs'
t = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
try:
    r = podio.call('POST', f'/pods/{{P}}/action', {{'action': 'start'}}, tries=3)
    print('START_SENT_UTC', t)
    print(json.dumps({{k: r.get(k) for k in ('id', 'name', 'desiredStatus')}} if isinstance(r, dict) else str(r)[:100]))
except Exception as e:
    print('START_FAIL_UTC', t, str(e)[:300])
    sys.exit(1)
''',
    'voice/pod/stop_pod12.py': f'''"""Stop the pod named in TAYLOR_POD_FILE, one of his pods (8qzmd1xtpmuebs, 30uguitjn0lb2h, mcqzj38h4ilxc9). Stop, not
terminate: the pod and its volume stay. Pods outside his list (2xflndcnslwqgy and others) belong to another project.
Prints short status."""
import os, sys, time, json
{PODIO_PATH}
import podio
P = open(os.environ.get('TAYLOR_POD_FILE') or sys.exit('set TAYLOR_POD_FILE')).read().strip()
assert P in ('8qzmd1xtpmuebs', '30uguitjn0lb2h', 'mcqzj38h4ilxc9'), 'not one of his pods (other pods belong to another project)'
t = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
r = podio.call('POST', f'/pods/{{P}}/action', {{'action': 'stop'}}, tries=4)
print('STOP_SENT_UTC', t, P)
print(json.dumps({{k: r.get(k) for k in ('id', 'name', 'desiredStatus')}} if isinstance(r, dict) else str(r)[:100]))
''',
    'voice/round12/build_nat/local/pull.sh': '''#!/bin/sh
# pull.sh : tar build_nat res/*.json + prep jsons + pack jsons on the pod, download, extract to local/pulled
# Env: TAYLOR_POD_FILE (current pod id), TAYLOR_WORK (local folder with voice12/build_nat/local)
P=$(cat "${TAYLOR_POD_FILE:?set TAYLOR_POD_FILE}")
L="${TAYLOR_WORK:?set TAYLOR_WORK}/voice12/build_nat/local"
cd "$(dirname "$0")/../../../pod"
python3 -I podio.py exec $P 'cd /workspace/taylor/voice12/build_nat && tar czf /workspace/taylor/voice12/build_nat/pull.tgz res $(ls p24/*/*/prep_*.json pack/*/pick.json 2>/dev/null) && ls -la pull.tgz' && \\
python3 -I podio.py down $P /workspace/taylor/voice12/build_nat/pull.tgz $L/pull.tgz && mkdir -p $L/pulled && tar xzf $L/pull.tgz -C $L/pulled && ls $L/pulled/res
''',
    'voice/round12/build_nat/local/waitpod.sh': '''#!/bin/sh
# waitpod.sh '<pod shell cmd>' '<grep -E pattern>' [max_s]: poll the pod every 15 s until the cmd output matches; print it.
# Env: TAYLOR_POD_FILE (current pod id)
P=$(cat "${TAYLOR_POD_FILE:?set TAYLOR_POD_FILE}")
PODIO_DIR="$(cd "$(dirname "$0")/../../../pod" && pwd)"
MAX=${3:-900}; t=0
until out=$(cd "$PODIO_DIR" && python3 -I podio.py exec $P "$1" 2>&1) && echo "$out" | grep -Eq "$2"; do
  t=$((t+15)); [ $t -gt $MAX ] && { echo "WAIT-TIMEOUT"; echo "$out" | tail -20; exit 1; }; sleep 15
done
echo "$out"
''',
    'voice/round12/build_gruff/fetch_packs.sh': '''#!/bin/sh
# pull one packed variant (24 kHz line files, montage, halves, pick.json) from the pod into build_gruff/<id>/
# Env: TAYLOR_POD_FILE (current pod id), TAYLOR_WORK (local folder with voice12/build_gruff)
B="${TAYLOR_WORK:?set TAYLOR_WORK}/voice12/build_gruff"
POD=$(cat "${TAYLOR_POD_FILE:?set TAYLOR_POD_FILE}")
PODIO="$(cd "$(dirname "$0")/../../pod" && pwd)/podio.py"
cd /tmp
for v in "$@"; do
  mkdir -p $B/$v
  for f in l0 l1 l2 l3 l4 l5 l6 l7 l8 l9 montage_all10 half_1to5 half_6to10; do
    python3 -I "$PODIO" down $POD /workspace/taylor/voice12/build_gruff/$v/$f.wav $B/$v/$f.wav | grep -v "chunks," | grep -c OK | sed "s/^/$v $f ok=/"
  done
  python3 -I "$PODIO" down $POD /workspace/taylor/voice12/build_gruff/$v/pick.json $B/$v/pick.json | grep -c OK | sed "s/^/$v pick.json ok=/"
done
''',
    'voice/round12/build_gruff/pexec.sh': '''#!/bin/sh
# run a shell command on the pod (podio exec, 25 s cap). Env: TAYLOR_POD_FILE (current pod id)
PODIO="$(cd "$(dirname "$0")/../../pod" && pwd)/podio.py"
cd /tmp && python3 -I "$PODIO" exec "$(cat "${TAYLOR_POD_FILE:?set TAYLOR_POD_FILE}")" "$1"
''',
    'voice/round12/build_gruff/pwait.sh': '''#!/bin/sh
# wait until a pod-side shell test succeeds (polls every 20 s, max $2 seconds)
HERE="$(cd "$(dirname "$0")" && pwd)"
max=${2:-900}; t=0
until sh "$HERE/pexec.sh" "$1" >/dev/null 2>&1; do t=$((t+20)); [ $t -gt $max ] && { echo TIMEOUT; exit 1; }; sleep 20; done; echo OK $(date -u +%T)
''',
    'image/piercing/model_call.sh': '''#!/bin/bash
# model_call.sh: the one image-edit call the recipe uses (2K output; about 0.05 USD per call, logged in the vimg.py spend
# ledger). In cloud sessions the network proxy adds the Venice key.
# usage: bash model_call.sh PROMPT.txt IN.png OUT.png "note"
# OUT must be under the piercing work folder (TAYLOR_PIERCING_WORK, default <TAYLOR_REFS>/piercing_detail).
set -euo pipefail
TOOLS="$(cd "$(dirname "$0")" && pwd)"
VIMG="$(cd "$TOOLS/../../venice" && pwd)/vimg.py"
[ $# -eq 4 ] || { echo "usage: bash model_call.sh PROMPT.txt IN.png OUT.png note"; exit 2; }
P="$(realpath -m "$1")"; IN="$(realpath -m "$2")"; OUT="$(realpath -m "$3")"
PDW="$(realpath -m "$(python3 -c "import sys; sys.path.insert(0, sys.argv[1]); from pd_common import PD; print(PD)" "$TOOLS")")"
case "$OUT" in "$PDW/"*) ;; *) echo "REFUSED: $OUT is not under $PDW/"; exit 1;; esac
python3 -c "import sys; sys.path.insert(0, sys.argv[1]); from pd_common import safe_out; safe_out(sys.argv[2])" "$TOOLS" "$OUT"
python3 "$VIMG" edit --model seedream-v5-5-edit --prompt-file "$P" --image "$IN" --out "$OUT" \\
  --extra '{"resolution":"2K"}' --note "$4"
''',
    'model/proxy/run_all.sh': '''#!/bin/bash
# Rebuild the proxy, anchors, tables and overlays (about 2 minutes, CPU only).
# Env: TAYLOR_REFS (his reference views, turnaround/), TAYLOR_PROXY_WORK (outputs), optional PROXY_VIEWS (see common.py).
set -e
: "${TAYLOR_PROXY_WORK:?set TAYLOR_PROXY_WORK to the proxy output folder}"
W="$TAYLOR_PROXY_WORK/work"; mkdir -p "$W"
rm -f "$W"/depth_*.npy  # (cache of the default run; reruns with PROXY_VIEWS keep their own cache under rerun_<hash>/work)
cd "$(dirname "$0")"
python3 register.py > /dev/null
python3 hull.py
python3 render.py
python3 turntable.py > /dev/null
python3 anchors.py > "$W/anchors_run.log"
python3 final_anchors.py > "$W/final_run.log"
python3 overlays.py > /dev/null
python3 nipple_test.py > "$W/nipple_run.log"
python3 mesh_and_measures.py > "$W/mesh_run.log"
echo done
''',
}

bad = []
for rel, pairs in EDITS.items():
    p = os.path.join(T, rel)
    t = open(p, encoding='utf-8', newline='').read()
    for pair in pairs:
        old, new = pair[0], pair[1]
        want = pair[2] if len(pair) > 2 else 1
        n = t.count(old)
        if n != want:
            bad.append(f'{rel}: expected {want}, found {n}: {old[:80]!r}')
            continue
        t = t.replace(old, new)
    open(p, 'w', encoding='utf-8', newline='').write(t)

for rel, (inp, outp) in VIEW_PATHS.items():
    p = os.path.join(T, rel)
    t = open(p, encoding='utf-8').read()
    j = json.loads(t)
    if not (j['input'].startswith(SCR) and j['output'].startswith(SCR)):
        bad.append(f'{rel}: input/output not where expected'); continue
    exp_in = f'{SCR}/venice_help/{inp}'; exp_out = f'{SCR}/venice_help/piercing_detail/{outp}'
    if j['input'] != exp_in or j['output'] != exp_out:
        bad.append(f'{rel}: unexpected paths'); continue
    t = t.replace(json.dumps(exp_in), json.dumps(inp)).replace(json.dumps(exp_out), json.dumps(outp))
    j2 = json.loads(t)
    assert j2['input'] == inp and j2['output'] == outp
    open(p, 'w', encoding='utf-8').write(t)

for rel, body in FULL.items():
    p = os.path.join(T, rel)
    assert os.path.exists(p), rel
    mode = os.stat(p).st_mode
    open(p, 'w', encoding='utf-8').write(body)
    os.chmod(p, mode)

left = []
for root, dirs, files in os.walk(T):
    for fn in files:
        fp = os.path.join(root, fn)
        b = open(fp, 'rb').read()
        if SCR.encode() in b or b'/home/user/kyoko-agent' in b:
            left.append(os.path.relpath(fp, T))
if left:
    bad.append('absolute scratch/project paths left in: ' + ', '.join(left))
if bad:
    print('clean_tools: FAILED\n  ' + '\n  '.join(bad)); sys.exit(1)
print('clean_tools: ok')
