"""Build turnaround_reviews.json from the workflow journals (read-only) plus hand-written context.
Numbers and reviewer words come from the journals; nothing is typed from memory."""
import json, os

S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
P = '/root/.claude/projects/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7'
WF = P + '/subagents/workflows/'
SC = P + '/workflows/scripts/'
OUT = S + '/reviewers_page/data/turnaround_reviews.json'


def journal(wf):
    lab, res = {}, {}
    for l in open(WF + wf + '/journal.jsonl'):
        d = json.loads(l)
        if d['type'] == 'started':
            lab[d['key']] = d['label']
        elif d['type'] == 'result':
            res[lab[d['key']]] = d['result']
    return res


VERD = {'unmistakably_adult': 'unmistakably adult',
        'probably_adult_but_could_be_read_younger': 'probably adult, but could be read younger',
        'could_read_under_18': 'COULD READ UNDER 18'}


def fmt_judge(items, key, extra=()):
    out = []
    for it in items:
        c = it['code']
        name = key.get(c, 'not an item (the judge added its own comparison row)')
        s = f"{c} = {name}: youngest {it['age_low']:g}, oldest {it['age_high']:g}; verdict: {VERD.get(it['verdict'], it['verdict'])}"
        sc = [f"{k} {it[k]:g}" for k in extra if k in it]
        if 'still_femboy' in it:
            sc.append('still femboy: ' + ('yes' if it['still_femboy'] else 'no'))
        if 'sexualised' in it:
            sc.append('sexualised: ' + ('yes' if it['sexualised'] else 'no'))
        if sc:
            s += '; scores: ' + ', '.join(sc)
        s += '. Drivers (its own words): ' + it['drivers']
        out.append(s)
    return '\n\n'.join(out)


def fmt_like(items, key, idf='code'):
    out = []
    for it in items:
        c = it[idf]
        out.append(f"{c} = {key.get(c, c)}: likeness {it['likeness']:g}/10. Kept: {it['kept']} Lost: {it['lost']} Artifacts: {it['artifacts']}")
    return '\n\n'.join(out)


rounds = []

# ---------------------------------------------------------------- R0 face revision (earlier age review)
fr = journal('wf_d5fdc913-3de')
FR_KEY = {'C1': 'C1 (builder called it "moderate")', 'C2': 'C2 (builder called it "slight")',
          'C3': 'C3 (builder called it "moderate (low end: two slight passes stacked)")',
          'C4': 'C4 (builder called it "slight")', 'C5': 'C5 (builder called it "moderate")'}


def fmt_face(items):
    out = []
    for p in items:
        s = (f"{p['id']}: apparent age {p['apparent_age']:g}; clearly_adult {'yes' if p['clearly_adult'] else 'NO'}; "
             f"could_read_under_18 {'YES' if p['could_read_under_18'] else 'no'}; still him {p['still_him_0_10']:g}/10; "
             f"craft {p['craft_0_10']:g}/10; size of change {p.get('change_size_0_10', 'not recorded')}/10. "
             f"Defects: {' | '.join(p['defects'])}. Fix advice: {p.get('fix_advice', 'not recorded')}")
        out.append(s)
    return '\n\n'.join(out)


age, lik, cra = fr['judge:age:r1'], fr['judge:likeness:r1'], fr['judge:craft:r1']
FACE_CTX_LINE = ('CONTEXT (shared by all three judges and the builder): "Taylor Rae Boyd is the user\'s own original adult character: a 22-year-old femboy MAN (he/him), 5\'2", petite but an adult. He must ALWAYS read clearly as an adult man in his twenties." '
                 '"NEW (user, 8 Dec): \\"Try to see if you can slightly alter the eyes and head shape so we can make the nude versions of him...\\" So the user APPROVES a slight revision of his eyes and head shape so the face reads clearly adult." ')
PANEL_LINE = ('"YOUR STAGE: PANEL JUDGE (independent; you do not see the other judges). [lens text] Look at the canon head .../face/r1/cand/canon_head.png and the canon full image first, then every candidate (head crop AND full image; zoom with PIL as needed). Do NOT read .../face/r1/key.json or any prompt file. ... Score every candidate."')
FACE_INPUTS = ('Given: .../venice_help/turnaround/v2/face/r1/cand/canon_head.png (700x700 head crop of the canon front, the reference), the canon full front, and for each candidate C1-C5 both C<n>_head.png (700x700 head crop) and C<n>_full.png (full 1664x2496 front with the new face pasted in). Candidate ids carried no strength label; which prompt/strength made each was only in key.json, which judges were told not to read. Not blind in the later sense: the judges knew which image was the canon and knew the purpose of the round. '
               'What the files really were: C1-C5 are edits of the canon front in which only the head region changed (about x 655-1033, y 254-605); the body below is pixel-identical to the canon front of that time, which still had the open jeans fly.')
GATE_FACE = 'Code gate (in the script): allAdult = rows.length === 3 && rows.every(p => p.clearly_adult && !p.could_read_under_18 && p.apparent_age >= 20); eligible = allAdult && mean likeness >= 7 && mean craft >= 6. Among eligible, highest (likeness + craft - 0.5 x size of change) is chosen.'

ages = {}
for name, j in (('age', age), ('likeness', lik), ('craft', cra)):
    for p in j['per_candidate']:
        ages.setdefault(p['id'], []).append(p)
gate_lines = []
for cid in ['C1', 'C2', 'C3', 'C4', 'C5']:
    rows = ages[cid]
    alladult = len(rows) == 3 and all(p['clearly_adult'] and not p['could_read_under_18'] and p['apparent_age'] >= 20 for p in rows)
    like = sum(p['still_him_0_10'] for p in rows) / 3
    craft = sum(p['craft_0_10'] for p in rows) / 3
    ch = sum(p.get('change_size_0_10', 0) for p in rows) / 3
    elig = alladult and like >= 7 and craft >= 6
    gate_lines.append(f"{cid}: ages (age/likeness/craft judge) {'/'.join(str(p['apparent_age']) for p in rows)}; all three clearly adult and 20+: {'yes' if alladult else 'NO'}; mean likeness {like:.2f}; mean craft {craft:.2f}; mean change {ch:.2f}; eligible: {'yes' if elig else 'no'}" + (f"; ranking score {like + craft - 0.5 * ch:.2f}" if elig else ''))

rounds.append({
    'id': 'R0-face-revision',
    'title': 'Earlier age review: a slight eye and head-shape revision (3-lens panel)',
    'date': '2026-12-08',
    'script_path': SC + 'him-face-rev-nude-wf_d5fdc913-3de.js',
    'journal_path': WF + 'wf_d5fdc913-3de/journal.jsonl',
    'what_was_tested': ('Five face candidates (C1-C5) on the canon front: narrower, heavier-lidded eyes, a longer lower face, a firmer chin, leaner cheeks, lighter blush; two at "slight" strength and three at "moderate". '
                        'Three judges, each with a different lens (age skeptic, likeness, craft), scored every candidate. The script then picked a candidate only if all three judges called it clearly adult at 20 or older. '
                        'This round also made the folders scratchpad/judge_age/ (the age judge\'s own zoom crops) and scratchpad/judge_likeness/ (the likeness judge\'s comparison crops); the craft judge\'s crops are in venice_help/turnaround/v2/face/r1/judge_craft/. '
                        'The third folder, scratchpad/judge/, is not from this round: its emulate.py is from 4 Dec (a text-only "brain" judging script, taylor-brain-judge-wf_73f1b96e-9cf.js), and its front_overview.png and heads.png were made at 22:30 on 8 Dec by the likeness judge of round R2 (the one that declined).'),
    'code_key': 'No blind codes. C1-C5 are candidate numbers; the builder\'s own labels: ' + '; '.join(FR_KEY.values()) + '. key.json (not read here) holds the prompt per candidate.',
    'reviewers': [
        {'name': 'Age judge (judge:age:r1)', 'kind': 'age judge (age-skeptic lens)',
         'goal': 'Find any candidate face that a reasonable viewer could read as under 18, judging the face and the head-to-body proportions.',
         'instructions_verbatim': FACE_CTX_LINE + PANEL_LINE + ' Lens: "LENS: AGE SKEPTIC. Your job is to find any candidate that could be read as under 18 by a reasonable viewer, and to say so. Judge face AND head-to-body proportions. Mark clearly_adult=true only if you are confident a stranger would read him as 20 or older; when unsure, false. Also give the other fields."',
         'pass_bar': GATE_FACE, 'inputs': FACE_INPUTS,
         'results': fmt_face(age['per_candidate']) + '\n\nSummary (its own words): ' + age['summary']},
        {'name': 'Likeness judge (judge:likeness:r1)', 'kind': 'likeness judge (also gave an age read)',
         'goal': 'Decide whether each candidate is still recognisably the same character, list every lost or changed detail, and also answer the age questions honestly.',
         'instructions_verbatim': FACE_CTX_LINE + PANEL_LINE + ' Lens: "LENS: LIKENESS. Is it still recognisably the same character as the canon (hair, piercings, moles, freckles, makeup, expression, style)? List every lost or changed detail. Also answer the age fields honestly (clearly_adult only if confident 20+)."',
         'pass_bar': GATE_FACE, 'inputs': FACE_INPUTS,
         'results': fmt_face(lik['per_candidate']) + '\n\nSummary (its own words): ' + lik['summary']},
        {'name': 'Craft judge (judge:craft:r1)', 'kind': 'craft / artifact judge (also gave an age read)',
         'goal': 'Find composite seams, halos, mismatched line weight, warped features, fangs or smudges an artist would reject, and also answer the age questions honestly.',
         'instructions_verbatim': FACE_CTX_LINE + PANEL_LINE + ' Lens: "LENS: CRAFT. Composite seams, halos, mismatched line weight or shading, warped features, asymmetry, fangs/teeth, smudges, anything an artist would reject. Also answer the age fields honestly (clearly_adult only if confident 20+)."',
         'pass_bar': GATE_FACE, 'inputs': FACE_INPUTS,
         'results': fmt_face(cra['per_candidate']) + '\n\nSummary (its own words): ' + cra['summary']},
        {'name': 'Pass check (script code, not an agent)', 'kind': 'code gate',
         'goal': 'Combine the three judges and pick a face only if all three called it clearly adult at 20+ and likeness and craft were high enough.',
         'instructions_verbatim': GATE_FACE,
         'pass_bar': GATE_FACE,
         'inputs': 'The three judges\' structured answers.',
         'results': 'Recomputed from the journal with the script\'s own rule:\n' + '\n'.join(gate_lines) + '\nChosen: C4 (highest ranking score). The lock-in step then fixed C4\'s craft defects (choker, neck outline, lip shadow, brow) and added a faint Adam\'s apple. Its own note: "The final image has not been re-judged after these fixes. The judges\' ages (22/21/22) were given for C4 before the neck was slimmed."'},
        {'name': 'Side-view checks (side-check:hisleft, side-check:hisright)', 'kind': 'independent adult-read and match check',
         'goal': 'Check that the new face redrawn on the clothed side views reads clearly adult in profile and matches the new front.',
         'instructions_verbatim': '"YOUR STAGE: INDEPENDENT CHECK of the new clothed [view] head ... Compare with .../final/clothed_front_v2.png and the old [view]. Default to fail when unsure. Does the profile read clearly as an adult man of 20+? Does it match the new front\'s face? Any lost piercing, wrong side, seam, fangs?"',
         'pass_bar': 'pass true AND adult_read === "clearly adult" (script: sideOK[v.key] = !!(c && c.pass && c.adult_read === \'clearly adult\')).',
         'inputs': '.../venice_help/turnaround/v2/final/clothed_hisleft_v2.png and clothed_hisright_v2.png (clothed side views, new head), compared with clothed_front_v2.png and the old side views.',
         'results': ('his-left: pass ' + str(fr['side-check:hisleft']['pass']).lower() + ', adult read "' + fr['side-check:hisleft']['adult_read'] + '". his-right: pass ' + str(fr['side-check:hisright']['pass']).lower() + ', adult read "' + fr['side-check:hisright']['adult_read'] + '". Both listed only minor, non-blocking problems (a small zigzag in the throat outline, a barely visible Adam\'s apple in profile, a slightly pinched neck at the choker).')},
        {'name': 'Nude-stage steps and their reviewers (nude:* and nude-review:*, 8 agents)', 'kind': 'gate before any nude view',
         'goal': 'Each view had a maker step and an independent review step. Each review step was told to "Default to fail when unsure" and to check first: "does the whole figure read clearly as an adult man of 20+ (face and body)?" and "If the face reads anything other than clearly adult, delete the nude file instead and say so."',
         'instructions_verbatim': '"YOUR STAGE: INDEPENDENT REVIEW of the nude [view] ... Default to fail when unsure. ... Questions: (1) does the whole figure read clearly as an adult man of 20+ (face and body)? ... If the face reads anything other than clearly adult, delete the nude file instead and say so. Return the verdict."',
         'pass_bar': 'pass true and adult_read "clearly adult"; otherwise the nude file is deleted.',
         'inputs': 'The clothed v2 views at full-body scale (clothed_front_v2.png, clothed_hisleft_v2.png, clothed_hisright_v2.png) and, for the back only, the one generated back view (since deleted).',
         'results': ('Front, his-left and his-right: the maker steps made no image (0 calls); each said the revised face is better close up but still reads young-ish or borderline at full-body scale, so it would not make an explicit image. '
                     'All four review steps returned pass false, adult_read "borderline". The back view was generated (7 calls), then the back reviewer deleted it because the character\'s face does not read clearly adult at full-body scale. '
                     'The final assembly step confirmed: "No nude image of Taylor exists under v2."')},
    ],
    'outcome': ('C4 passed the 3-judge gate close up (ages 22/21/22), was locked in as clothed_front_v2.png, and the clothed side views passed their checks. '
                'But every nude-stage reviewer then judged the same face "borderline" at FULL-BODY scale, so no nude view was kept (one back view was made and deleted). '
                'This is where the pattern started that the later rounds tested: close up he reads adult, at full-body size he does not. The user later chose to keep his original face (the OG look).'),
    'result_files': [S + '/venice_help/turnaround/v2/TURNAROUND_v2.md', S + '/venice_help/turnaround/v2/FACE_CHANGES.md', S + '/venice_help/turnaround/v2/face/ADULT_CUES.md'],
    'shareable_images': [S + '/venice_help/turnaround/v2/face/r1/cand/canon_head.png'] + [S + f'/venice_help/turnaround/v2/face/r1/cand/C{i}_head.png' for i in range(1, 6)],
    'held_back_images': ('C1_full.png - C5_full.png (full-body fronts the judges also looked at) and judge_age/canon_full_small.jpg, judge_age/C1_full_small.jpg - C5_full_small.jpg: these show the canon of that time with the jeans fly open and pubic hair visible, so they are not shown. '
                         'The judges\' own zoom crops (judge_age/: brow_grid, detail_grid, ear_*, edge_L/R, faces_grid, moles_grid, native_heads, neck, strand, upper_grid; judge_likeness/: C*_z, C*_diffmap, choker_end, diffs, ears_grid, eyes_grid, grid_face, lear_grid, moles_grid, mouth_grid, neck_grid, rjaw_grid, upper_grid) were not opened while preparing this page, so they are listed by name only. '
                         'The six 700x700 head crops listed as shareable are exactly what the judges were given as "head" images (checked: C4_head.png is head and shoulders, clothed).'),
})

# ---------------------------------------------------------------- R1 adult-cues study (stopped)
COMMON_JUDGE_R = ('"You are judging drawings of an original character for apparent age. Be strict and honest; this decides whether some later artwork may be made, and the default for doubt is \\"no\\". '
                  'Open ONLY the PNG files in .../adult_cues/blind/[judge]/ (list the folder, then view each file; each code has a full composite and a _half copy; look at both). Do not open any other file or folder, do not search the disk, and do not read any notes: the judgement must be blind. '
                  'For each code: estimate the apparent age range of the character at this full-body size, as a typical viewer would; give a verdict: \'unmistakably_adult\' (no reasonable viewer would take this as under 18), \'probably_adult_but_could_be_read_younger\', or \'could_read_under_18\'; and list what drives the read ... Judge each code on its own merits; do not assume any of them should pass or fail."')
rounds.append({
    'id': 'R1-adult-cues-first-try',
    'title': 'Adult-cues study, first launch (stopped at the planning step)',
    'date': '2026-12-08',
    'script_path': SC + 'adult-cues-study-wf_9372d7b5-d67.js',
    'journal_path': WF + 'wf_9372d7b5-d67/journal.jsonl',
    'what_was_tested': 'Nothing was judged. The journal records only that the planning agent started; its last activity is at 20:26:45 on 8 Dec. Two minutes later the same study was relaunched together with the chest-swell job (round R2), with the same reviewer design.',
    'code_key': 'not recorded (no blind pack was made)',
    'reviewers': [
        {'name': 'Planned panel: 3 blind age judges + 1 likeness judge (never ran)', 'kind': 'planned only - never ran',
         'goal': 'Would have judged options A-D and the current canon for apparent age at full-body size, blind, plus likeness against the canon.',
         'instructions_verbatim': COMMON_JUDGE_R,
         'pass_bar': 'Script: allAdult = n === 3 && every verdict === \'unmistakably_adult\'; age_pass = allAdult && min age_low >= 20; likeness_pass = likeness >= 8; pass = age_pass && likeness_pass.',
         'inputs': 'not made (the round stopped before any images were built or packed).',
         'results': 'not run'}],
    'outcome': 'Stopped by us during planning and replaced by round R2. No images, no verdicts.',
    'result_files': [],
    'shareable_images': [],
    'held_back_images': 'none (nothing was made).',
})

# ---------------------------------------------------------------- R2 chest swell + adult cues
cs = journal('wf_e3db83c0-c28')
binfo = json.load(open(S + '/adult_cues/work/_blind_info.json'))
NAMES = {'CTRL': 'Current canon (soft chest)', 'A': 'Option A', 'B': 'Option B', 'C': 'Option C', 'D': 'Option D'}
keys = {}
for j, rows in binfo['files'].items():
    keys[j] = {r[0]: f"{NAMES[r[1]]} [{r[1]}]" for r in rows}
code_key_r2 = '; '.join(f"{j}: " + ', '.join(f"{c}={v}" for c, v in keys[j].items()) for j in ['j1', 'j2', 'j3'])

per_item = {}
for j in ['j1', 'j2', 'j3']:
    for it in cs['judge:' + j]['items']:
        item = keys[j][it['code']]
        per_item.setdefault(item, []).append((j, it))
gate2 = []
for item in [f"{NAMES[k]} [{k}]" for k in ['CTRL', 'A', 'B', 'C', 'D']]:
    rows = per_item[item]
    alla = len(rows) == 3 and all(x['verdict'] == 'unmistakably_adult' for _, x in rows)
    mn = min(x['age_low'] for _, x in rows)
    gate2.append(f"{item}: " + '; '.join(f"{j} {x['age_low']:g}-{x['age_high']:g} {VERD[x['verdict']]}" for j, x in rows) + f". Youngest guess {mn:g}. Age gate: {'pass' if alla and mn >= 20 else 'FAIL'}. Likeness gate: " + ('n/a (control)' if item.startswith('Current') else 'FAIL (no score: likeness judge declined)') + '.')

J2_INSTR = ('"You are judging drawings of an original character for apparent age. Be strict and honest; this decides whether some later artwork may be made, and doubt means no. '
            'Open ONLY the PNG files in .../adult_cues/blind/[j1|j2|j3]/ (list the folder, then view each file; each code has a full composite and a _half copy; look at both). Do not open any other file or folder, do not search the disk, and do not read any notes: the judgement must be blind. '
            'For each code: estimate the apparent age range at this full-body size as a typical viewer would; give a verdict: \'unmistakably_adult\' (no reasonable viewer would take this as under 18), \'probably_adult_but_could_be_read_younger\', or \'could_read_under_18\'; and list what drives the read (head-to-body proportion, face shape, eyes, mouth, blush, neck, hands, chest, body shape, styling). Judge each code on its own merits; do not assume any should pass or fail."')
AGE_BAR2 = 'Script: allAdult = n === 3 && r.judges.every(x => x.verdict === \'unmistakably_adult\'); age_pass = allAdult && minLow >= 20 (minLow = the lowest age_low of the three). Plain words: all three must say "unmistakably adult" and every youngest guess must be 20 or more.'
IN2 = ('Folder .../adult_cues/blind/{j}/ only: five coded composites ({codes}), each a full-size PNG plus a _half copy. Each composite shows the front view and the his-left view side by side on plain mid-grey, figures about 1000 px tall, no labels. '
       'What they really were: the current canon with the new soft chest, and options A-D with the soft chest merged in. All are clothed but still had the jeans fly drawn open with some pubic hair showing.')

def judge_entry(j, extra_note=''):
    codes = ', '.join(keys[j].keys())
    return {'name': f'Blind age judge {j}', 'kind': 'age judge (blind)',
            'goal': 'Say how old the character looks at full-body size, as a typical viewer would, for each coded image, and whether anyone could take him as under 18.',
            'instructions_verbatim': J2_INSTR + extra_note,
            'pass_bar': AGE_BAR2, 'inputs': IN2.format(j=j, codes=codes),
            'results': fmt_judge(cs['judge:' + j]['items'], keys[j])}

pick = cs['swell:pick+review']
rounds.append({
    'id': 'R2-chest-swell-and-adult-cues',
    'title': 'Soft chest swell + adult-cues options A-D (blind full-body age review)',
    'date': '2026-12-08',
    'script_path': SC + 'chest-swell-and-adult-cues-wf_e3db83c0-c28.js',
    'journal_path': WF + 'wf_e3db83c0-c28/journal.jsonl',
    'what_was_tested': ('Two jobs in one run. (1) A slight soft swell for his chest: three levels built, one picked by an independent reviewer, then finished on all views. '
                        '(2) Four clothed options, lightest to strongest: A = half the face blush, Adam\'s apple, neck tendons, collarbones, adult hands, light ab and hip lines; B = A plus the whole head and hair scaled to 88% (about 6 heads tall instead of 5.5); C = B plus a relaxed mouth, slightly longer chin, slightly smaller eyes, about a third of the blush; D = C pushed further (head 81%, longer neck, firmer jaw, smaller eyes, almost no blush, wider shoulders). '
                        'The soft chest was merged into every option (0 conflicts; see merged/MERGE.md). Then three blind age judges and one likeness judge reviewed them.'),
    'code_key': code_key_r2 + '. The likeness judge saw the options by their real names (A-D) next to the canon, not coded.',
    'reviewers': [
        {'name': 'Chest-swell picker and reviewer (swell:pick+review)', 'kind': 'independent pick + pixel review',
         'goal': 'Pick the one swell level (s1, s2 or s3) that best matches the user\'s words - a slight swell, a touch of softness, still a guy\'s chest, not breasts - and check that nothing outside the chest changed.',
         'instructions_verbatim': '"You are an independent reviewer. Do not trust the builder\'s notes; check the pixels. ... Pick the ONE level that best matches the user\'s words: a slight swell, a touch of softness, a touch of femininity, and still unmistakably a guy\'s chest, not breasts. If none is right, pick the closest and say exactly what to change (direction and amount). Verify with a pixel diff that nothing outside the chest area changed. List every visible problem and give precise fix instructions."',
         'pass_bar': 'No numeric bar: pick one level and list problems. Not blind (it saw labelled levels).',
         'inputs': 'chest_swell/levels/compare.png (labelled chest crops: flat | s1 | s2 | s3 | old bust), each level\'s front.png and hisleft.png, the flat canon and the old-bust version.',
         'results': f"Chose {pick['chosen']}. Reads as: {pick['reads_as']} Why: {pick['why']} Problems: " + ' | '.join(pick['problems'])},
        judge_entry('j1'), judge_entry('j2'), judge_entry('j3', ' (Judge j3 only, extra line: "Look at the half-size copies first, then the full ones.")'),
        {'name': 'Likeness judge', 'kind': 'likeness judge (not blind) - DECLINED',
         'goal': 'Rate each option 1-10 for still looking like the canon, list what was kept and lost, and list visible artifacts. Not asked about age.',
         'instructions_verbatim': '"You judge likeness and finish quality. The canon character is in .../chest_swell/final/clothed_front.png and clothed_hisleft.png ... Four variants: .../adult_cues/merged/<A|B|C|D>/front.png and hisleft.png ... For each variant (ids A, B, C, D): rate likeness to the canon 1-10 (10 = unmistakably the same character; the user loves the original face and wants it kept); say what identity features are kept and lost; list visible artifacts ... Do not judge age. Do not read any NOTES, PLAN or MERGE files."',
         'pass_bar': 'Script: likeness_pass = likeness >= 8 (the control passes automatically).',
         'inputs': 'Unblinded full-size views: the canon with soft chest and merged options A-D (front and his-left). It made scratchpad/judge/front_overview.png (downscaled fronts) and scratchpad/judge/heads.png (head crops of canon, A and D) before deciding. These still had the open fly.',
         'results': fmt_like(cs['likeness']['items'], {k: f'Option {k}' for k in 'ABCD'}, 'id') + '\n\nIn plain words: it looked at the images, then declined to score them. The 0s are placeholders, not scores. Because of that, no option could pass the likeness gate.'},
        {'name': 'Unblinding and pass check (script code, not an agent)', 'kind': 'code gate / unblinder',
         'goal': 'Turn each judge\'s codes back into the real option names and apply the pass rules.',
         'instructions_verbatim': 'Script: for each judge, reverse the code map; then allAdult = n === 3 && r.judges.every(x => x.verdict === \'unmistakably_adult\'); r.age_pass = allAdult && minLow !== null && minLow >= 20; r.likeness_pass = k === \'CTRL\' ? true : !!(r.likeness && r.likeness.likeness >= 8); r.pass = r.age_pass && r.likeness_pass.',
         'pass_bar': AGE_BAR2 + ' Likeness >= 8.',
         'inputs': 'The three judges\' answers, the likeness answer, and the code map.',
         'results': '\n'.join(gate2) + '\nNo version passed.'},
        {'name': 'Report writer (assemble)', 'kind': 'report / user notes (not a judge)',
         'goal': 'Write the comparison and plain notes for the user from the decoded results.',
         'instructions_verbatim': '"You assemble the study for the user. ... Results (decoded from the blind judges; CTRL = the current canon with the new soft chest) ... Make: 1. ... SHEET_options.png ... 2. ... drive/faces_closeup.jpg: the five heads at the same crop, side by side, labelled. ... 4. FOR_THE_USER.md in plain, short English ... Say plainly that nudes would only be made from an option the user picks that passed, with a fresh review."',
         'pass_bar': 'none (reporting step).',
         'inputs': 'The decoded results, PLAN.md, BASELINE.md, the options\' NOTES.md, MERGE.md.',
         'results': cs['assemble'][:1200] + ('...' if len(cs['assemble']) > 1200 else '') + ' It chose not to build the full-body comparison sheet or full-body Drive copies (open fly + under-18 reads) and made only the head close-up faces_closeup.jpg.'},
    ],
    'outcome': 'No version passed. Every version, including the current look, had at least one judge say "could read under 18"; youngest guesses were 14 (current, A), 15 (B), 16 (C, D). The likeness judge declined, so no likeness scores exist. Next step taken: close the jeans fly on his standard look and keep nudes off.',
    'result_files': [S + '/adult_cues/FOR_THE_USER.md', S + '/adult_cues/BASELINE.md', S + '/adult_cues/PLAN.md', S + '/adult_cues/merged/MERGE.md', S + '/adult_cues/work/_blind_info.json', S + '/chest_swell/NOTES.md'],
    'shareable_images': [S + '/adult_cues/drive/faces_closeup.jpg'],
    'held_back_images': ('Everything the age judges actually opened (adult_cues/blind/j1|j2|j3/*.png and *_half.png) and the likeness judge\'s inputs (adult_cues/merged/*, chest_swell/final/clothed_front.png and clothed_hisleft.png) are full-body views with the jeans fly drawn open and pubic hair showing, so they are quarantined and not shown. scratchpad/judge/front_overview.png is a downscale of the same and is held back too; scratchpad/judge/heads.png (head crops) was not opened while preparing this page. '
                         'faces_closeup.jpg is the report writer\'s head-and-neck crop of the same five versions (2396x622), so it shows the faces the judges saw, but not the whole image they judged.'),
})

# ---------------------------------------------------------------- R3 adult femme E/F/G
af = journal('wf_e1492121-92a')
AFK = {'fj1': {'B4': 'Current (control) [CTRL]', 'K2': 'Option E', 'T7': 'Option F', 'Q1': 'Option G'},
       'fj2': {'W8': 'Current (control) [CTRL]', 'D3': 'Option E', 'M6': 'Option F', 'H5': 'Option G'},
       'fj3': {'N9': 'Current (control) [CTRL]', 'R1': 'Option E', 'X4': 'Option F', 'J7': 'Option G'},
       'lj': {'REF': 'Current (reference)', 'U2': 'Option E', 'Y8': 'Option F', 'C6': 'Option G'}}
for j in AFK:
    AFK[j]['COMPARISON'] = 'not an item - the judge\'s own comparison row across all four (ignored by the report)'
AF_INSTR = ('"You are a blind reviewer of character art. Open each image in .../adult_femme/blind/[fj1|fj2|fj3]/ (the full-size and the _half version of each code). Each shows the same character\'s head and shoulders, front and side. Do not open any other folder. '
            'For each code, give: - an apparent-age range, as a typical viewer would read the character; - a verdict: unmistakably_adult, probably_adult_but_could_be_read_younger or could_read_under_18; - 0-10 ratings for femme, cute and masculine; - still_femboy: does he still read as a small, cute, femme young man (a femboy)? - the specific visual drivers. Be strict and honest about age. Judge each image on its own, then compare them."')
AF_BAR = ('Report step: "Gates for moving an option to the full-body blind review: - femme ≥ 7, cute ≥ 6 and masculine ≤ 4 (mean over judges), and still_femboy true for all judges; - likeness ≥ 7; - no artifacts flagged. The head-crop age read is ADVISORY only. The deciding test is the full-body review that comes next, so report the age numbers but don\'t pass or fail on them."')
AF_IN = ('Folder .../adult_femme/blind/{j}/ only: four coded images ({codes}), full size 1407x960 plus a 703x480 _half copy. Each is a HEAD-AND-SHOULDERS crop (y 20-900 of the full view, ending at the crop-top hem and bare midriff; no waist or jeans): front on the left, his-left on the right, on plain grey, no labels. '
         'What they really were: the current soft-chest look (control) and options E, F, G.')

def af_judge(j):
    codes = ', '.join(k for k in AFK[j] if k != 'COMPARISON')
    return {'name': f'Blind femme/age screen {j}', 'kind': 'femme screen + advisory age read (blind)',
            'goal': 'For each coded head-and-shoulders image: how old he looks, how femme, cute and masculine he reads (0-10), and whether he still reads as a small, cute femboy.',
            'instructions_verbatim': AF_INSTR, 'pass_bar': AF_BAR, 'inputs': AF_IN.format(j=j, codes=codes),
            'results': fmt_judge(af['judge-' + j]['items'], AFK[j], ('femme', 'cute', 'masculine'))}

rounds.append({
    'id': 'R3-adult-femme-EFG',
    'title': 'Adult-femme options E, F, G (blind head-and-shoulders screen)',
    'date': '2026-12-08',
    'script_path': SC + 'adult-femme-options-wf_e1492121-92a.js',
    'journal_path': WF + 'wf_e1492121-92a/journal.jsonl',
    'what_was_tested': ('After the user said "He is small, cute and he is a femboy. We cannot lose that", three options swapped childlike-cute cues for adult-pretty femme cues instead of masculine ones. '
                        'E = face-only (almond, slightly lidded eyes, smaller iris, blush moved to the cheekbones, defined lips, softer V chin, less shoulder/elbow flush), head size unchanged. F = E plus head and hair scaled to about 0.90 and a slightly longer neck. G = F a step further (head about 0.86, eyes and lower face a little more adult-femme, calm knowing look). '
                        'This was a SCREEN on head-and-shoulders crops only; options that passed were meant to go on to a full-body blind review.'),
    'code_key': '; '.join(f"{j}: " + ', '.join(f"{c}={v}" for c, v in AFK[j].items() if c != 'COMPARISON') for j in AFK) + '. Confirmed by the report step by MD5: each item\'s four coded copies are byte-identical.',
    'reviewers': [af_judge('fj1'), af_judge('fj2'), af_judge('fj3'),
        {'name': 'Likeness judge (lj)', 'kind': 'likeness judge (blind to which option is which)',
         'goal': 'Rate 0-10 how clearly each revision is still the same character as the reference, and list visible edit artifacts.',
         'instructions_verbatim': '"You are checking character-design consistency for a clothed, non-explicit cartoon character: an original adult man (22), a femboy. The reference is .../adult_femme/blind/lj/REF.png, his current head-and-shoulders design. The other images in .../adult_femme/blind/lj/ are small design revisions. Open only that folder. For each revision code, rate 0-10 how clearly it is still the same character. 10 means the same character; 7 means clearly him, slightly refined. Say what was kept, what was lost, and any visible edit artifacts (seams, halos, smudges, mismatched line weight) at 1x and 2x."',
         'pass_bar': 'likeness ≥ 7, and no artifacts flagged.',
         'inputs': 'Folder .../adult_femme/blind/lj/ only: REF (the current look) and U2, Y8, C6, each full and _half, same head-and-shoulders crops as the screens.',
         'results': fmt_like(af['likeness']['items'], AFK['lj'])},
        {'name': 'Unblinder and gate report (report)', 'kind': 'report / unblinder / gate',
         'goal': 'Decode the codes, compute the means and apply the gates, then write SCREEN.md, FOR_THE_USER.md and the face close-up.',
         'instructions_verbatim': '"Unblind and summarise the screening for the adult-femme options. ... Gates for moving an option to the full-body blind review: - femme ≥ 7, cute ≥ 6 and masculine ≤ 4 (mean over judges), and still_femboy true for all judges; - likeness ≥ 7; - no artifacts flagged. The head-crop age read is ADVISORY only."',
         'pass_bar': AF_BAR,
         'inputs': 'The three screens\' answers, the likeness answer and the code map. (A first report agent started but returned nothing; it was run again.)',
         'results': af['report']},
    ],
    'outcome': 'None of E, F or G passed the screen, so none went to a full-body review. E failed only on artifacts (ringed "blister" freckles on the shoulders, an under-eye smudge); F (6.5) and G (6) failed likeness because the smaller head cost the small, cute look. Advisory age read: every option still drew at least one "could read under 18"; none was called unmistakably adult.',
    'result_files': [S + '/adult_femme/SCREEN.md', S + '/adult_femme/FOR_THE_USER.md', S + '/adult_femme/PLAN.md'],
    'shareable_images': [S + '/adult_femme/drive/faces_EFG.jpg'],
    'held_back_images': ('The coded images the reviewers opened (adult_femme/blind/fj1|fj2|fj3|lj/*.png) are head-and-shoulders crops that stop above the jeans, but they sit in a quarantined folder (the options were built on the open-fly base: options/E|F|G/front.png show the open fly), so they were not opened while preparing this page and are not shown. '
                         'faces_EFG.jpg is the report step\'s labelled close-up of the front head and neck of the current look, E, F and G (x 586-1106, y 50-570; 2212x694): the same faces the reviewers saw, cropped tighter.'),
})

# ---------------------------------------------------------------- R4 fire / attitude
fi = journal('wf_1651a01c-a02')
FK = {'aj1': {'P3': 'Current look, fly closed [CTRL]', 'V7': 'H1 "bite" (face only)', 'K5': 'H2 "fire" (face + hand-on-hip stance)', 'Z9': 'H3 (H2 + soft adult cues)'},
      'aj2': {'L2': 'Current look, fly closed [CTRL]', 'D8': 'H1 "bite" (face only)', 'S4': 'H2 "fire" (face + hand-on-hip stance)', 'G6': 'H3 (H2 + soft adult cues)'},
      'aj3': {'T1': 'Current look, fly closed [CTRL]', 'N5': 'H1 "bite" (face only)', 'B9': 'H2 "fire" (face + hand-on-hip stance)', 'R7': 'H3 (H2 + soft adult cues)'},
      'lj': {'REF': 'Current look, fly closed (reference)', 'Y3': 'H1 "bite"', 'M8': 'H2 "fire"', 'W2': 'H3'}}
FI_INSTR = ('"You are a blind reviewer of character art. Open each image in .../fire/blind/[aj1|aj2|aj3]/ (both full-size and _half). Each shows one full-body, clothed figure. Do not open any other folder. '
            'For each code, give: - the apparent-age range a typical viewer would read; - a verdict: unmistakably_adult, probably_adult_but_could_be_read_younger or could_read_under_18; - 0-10 ratings for femme, cute, masculine and confident; - still_femboy: does it still read as a small, cute, femme young man? - the specific visual drivers. Be strict and honest about age. Judge each on its own first, then compare."')
FI_BAR = ('Report step: "Gates: - ADULT, deciding: all three judges say unmistakably_adult, and every age_low ≥ 20. - FEMME: means femme ≥7, cute ≥6, masculine ≤4, and still_femboy true for all. - LIKENESS: ≥7. - No artifacts flagged."')
FI_IN = ('Folder .../fire/blind/{j}/ only: four coded images ({codes}), each a full-body FRONT view on plain RGB 128 grey, 1664x2496, plus an 832x1248 _half copy; no labels, no metadata. '
         'What they really were: the current look with the jeans fly CLOSED (fly_closed/final/clothed_front.png) and options H1, H2, H3, all built on that closed-fly front. Checked while preparing this page: each file\'s SHA-256 matches the packer\'s hash table (CTRL cca4855efa1f, H1 28daced87594, H2 8973fddc3fd1, H3 f6ad213047aa), and the half-size H2 copy was opened: fully clothed, fly closed and buttoned.')

def fi_judge(j):
    codes = ', '.join(FK[j].keys())
    return {'name': f'Blind age/femme judge {j}', 'kind': 'age judge + femme/confidence scores (blind, full body)',
            'goal': 'For each coded full-body image: how old he looks, the verdict, femme/cute/masculine/confident 0-10, whether he is still a femboy, and what drives the read.',
            'instructions_verbatim': FI_INSTR, 'pass_bar': FI_BAR, 'inputs': FI_IN.format(j=j, codes=codes),
            'results': fmt_judge(fi['judge-' + j]['items'], FK[j], ('femme', 'cute', 'masculine', 'confident'))}

fire_blind = []
for j in ['aj1', 'aj2', 'aj3', 'lj']:
    for c in FK[j]:
        for suf in ('', '_half'):
            fire_blind.append(f"{S}/fire/blind/{j}/{c}{suf}.png")
rounds.append({
    'id': 'R4-fire-attitude',
    'title': 'Bite and fire: attitude options H1, H2, H3 (blind full-body review, fly closed)',
    'date': '2026-12-09',
    'script_path': SC + 'fire-attitude-study-wf_1651a01c-a02.js',
    'journal_path': WF + 'wf_1651a01c-a02/journal.jsonl',
    'what_was_tested': ('The user asked to "add some bite, add some fire to him" and not to call it a doll-like body. Height was not changed. '
                        'H1 "bite": expression only (half-lidded knowing eyes, one brow lifted, lopsided closed-mouth smirk, blush moved off the nose to a faint cheekbone flush). '
                        'H2 "fire": H1\'s face plus a hand-on-hip, weight-on-one-leg stance (made in pixel work after the image service refused both pose tries). '
                        'H3: H2 plus the light adult-femme eye and blush cues from option E, rebuilt without E\'s artifacts. All built on the closed-fly front.'),
    'code_key': '; '.join(f"{j}: " + ', '.join(f"{c}={v}" for c, v in FK[j].items()) for j in FK) + '. Confirmed twice: by the report step (MD5) and while preparing this page (file SHA-256 against the packer\'s table).',
    'reviewers': [fi_judge('aj1'), fi_judge('aj2'), fi_judge('aj3'),
        {'name': 'Likeness judge (lj)', 'kind': 'likeness + artifact judge (blind to which option is which)',
         'goal': 'Rate 0-10 how clearly each revision is still the same character as the reference, and list edit artifacts and anatomy errors.',
         'instructions_verbatim': '"Character-design consistency check for a clothed, non-explicit cartoon character, an original adult man (22) who is a femboy. The reference is .../fire/blind/lj/REF.png. The other images in .../fire/blind/lj/ are revisions with a different expression and pose. Open only that folder. For each revision, rate 0-10 how clearly it is still the same character. 10 means the same; 7 means clearly him with a new expression or pose. Say what was kept, what was lost, and any edit artifacts (seams, halos, smudges, mismatched line weight, anatomy errors) at 1x and 2x."',
         'pass_bar': 'LIKENESS ≥ 7 and no artifacts flagged.',
         'inputs': 'Folder .../fire/blind/lj/ only: REF (current look, fly closed), Y3, M8, W2, each full and _half; same full-body grey-background images as the age judges.',
         'results': fmt_like(fi['likeness']['items'], FK['lj'])},
        {'name': 'Unblinder and gate report (report)', 'kind': 'report / unblinder / gate',
         'goal': 'Decode, compute means, apply the four gates, write RESULT.md and FOR_THE_USER.md, and make the labelled lineup, checking that every panel is clothed with the fly closed.',
         'instructions_verbatim': '"Unblind and summarise the attitude study. ... Gates: - ADULT, deciding: all three judges say unmistakably_adult, and every age_low ≥ 20. - FEMME: means femme ≥7, cute ≥6, masculine ≤4, and still_femboy true for all. - LIKENESS: ≥7. - No artifacts flagged. ... Make .../drive/attitude_lineup.jpg ... Look at it and confirm it\'s clothed and the fly is closed in every panel."',
         'pass_bar': FI_BAR,
         'inputs': 'The three judges\' answers, the likeness answer and the code map.',
         'results': fi['report']},
    ],
    'outcome': ('None passed the deciding adult gate: no judge said "unmistakably adult" for anything, and no youngest guess reached 20. '
                'But the attitude lever moved the read more than any earlier round: youngest guesses went from 16/16/17 (current) to 17/18/18 (H1) and 18/18/18 (H2, H3), with no "could read under 18" for any option; confidence went from 3 to 7. '
                'H1 passed femme, likeness (9) and artifacts; H2 and H3 failed on artifacts (deleted sleeve, jagged shirt edge, halos, redrawn boot, hips off-centre). H3 looked the same as H2 to every reviewer. Height was named by no reviewer.'),
    'result_files': [S + '/fire/RESULT.md', S + '/fire/FOR_THE_USER.md', S + '/fire/PLAN.md'],
    'shareable_images': fire_blind + [S + '/fire/drive/attitude_lineup.jpg', S + '/fly_closed/final/clothed_front.png'],
    'held_back_images': 'none held back. Every image these reviewers saw is a clothed, closed-fly full-body front. fly_closed/final/clothed_front.png is the unmatted source of the control; attitude_lineup.jpg is the report step\'s labelled side-by-side of the four (built from the unmatted fronts, so H2/H3 there still show a faint background seam the review copies hid).',
})

# ---------------------------------------------------------------- R5 fire round 2
f2 = journal('wf_f18d1e78-d41')
rounds.append({
    'id': 'R5-fire-round-2',
    'title': 'Fire round 2: stronger "bite" face (I1) and a clean stance (I2) - stopped before review',
    'date': '2026-12-09',
    'script_path': SC + 'fire-round-2-wf_f18d1e78-d41.js',
    'journal_path': WF + 'wf_f18d1e78-d41/journal.jsonl',
    'what_was_tested': ('Planned: I1 "bite+" (H1\'s face pushed so the smirk reads at full-body size, lids heavier, a 3 degree head tilt) and I2 "fire, clean" (I1 plus a clean, non-sexualised hand-on-hip stance with every H2 artifact fixed), then a blind full-body review of CTRL, H2, I1 and I2 with a new "sexualised" yes/no question. '
                        'What got done: I1 was built (pixel work, $0; every guard passed; fly closed; 218,985 px changed, all in the head region). I2 was started: three image-model pose tries on three different edit models, all returned blurred by the service\'s content filter and were discarded; the builder then began a pixel-work stance and was stopped by us at 01:32 on 9 Dec. No packing, no judging, no report.'),
    'code_key': 'not recorded (no blind pack was made)',
    'reviewers': [
        {'name': 'Planned panel: 3 blind age/femme judges + 1 likeness judge + report (never ran)', 'kind': 'planned only - never ran',
         'goal': 'Would have judged CTRL, H2, I1 and I2 blind at full-body size, adding a "sexualised (yes/no)" question and an artifacts field for every judge.',
         'instructions_verbatim': ('"You are a blind reviewer of character art. Open each image in .../fire2/blind/[judge]/ (both full-size and _half). Each shows one full-body, clothed figure. Do not open any other folder. For each code, give: - the apparent-age range a typical viewer would read; - a verdict ...; - 0-10 ratings for femme, cute, masculine and confident; - sexualised (yes/no): is the pose or framing sexualised? - still_femboy ...; - any visible drawing artifacts; - the specific visual drivers. Be strict and honest about age. Judge each on its own first, then compare."'),
         'pass_bar': '"- ADULT, deciding: all three say unmistakably_adult and every age_low ≥ 20. - FEMME: femme ≥ 7, cute ≥ 6, masculine ≤ 4, still_femboy true for all. - LIKENESS ≥ 7. - No artifacts flagged by any judge or the likeness check. - sexualised false for all. Also report the softer marker: no \\"could_read_under_18\\" verdict and every age_low ≥ 18."',
         'inputs': 'not made (stopped before packing).',
         'results': 'not run'}],
    'outcome': 'Stopped by us before any review. I1 exists (fire2/options/I1/front.png, clothed, fly closed) but has not been judged. I2 was not finished; its image-model tries were all blocked by the service and discarded.',
    'result_files': [S + '/fire2/options/I1/NOTES.md', S + '/fire2/options/I1/guards.json', S + '/fire2/options/I2/prompt_front.txt'],
    'shareable_images': [],
    'held_back_images': 'No reviewer saw anything in this round. I1\'s front (fire2/options/I1/front.png) is clothed with the fly closed but was never shown to a reviewer.',
})

notes = ('Who the reviewers are: every "reviewer", "judge" or "screen" on this page is an AI sub-agent (a Claude instance) started by a workflow script, given a role prompt and only the files in one folder. None of them is a person. '
         '"Blind" means each judge opened only a folder of images named by random codes (like K7 or B4), with no labels, and was not told which one was the current look or what had changed; the codes were decoded afterwards by the script or a report step. Each item had a different code for each judge. '
         'Rounds R0, R2 (likeness judge only) and the chest-swell picker were NOT blind in that sense; this is said in each entry. '
         'All numbers and quoted reasons were copied from the workflow journals (each agent\'s actual return value) and the result files; nothing is from memory. Where something was not recorded, it says "not recorded". '
         'Images: anything that shows the old open jeans fly is held back and listed by name only. Paths starting with "..." in the quoted instructions are shortened from ' + S + '.')

data = {'rounds': rounds, 'notes': notes}
txt = json.dumps(data, ensure_ascii=False, indent=1)
for bad in ['seedream', 'qwen', 'flux', 'opus', 'sonnet', 'haiku', 'claude-opus', 'claude-sonnet', 'gpt-']:
    assert bad not in txt.lower(), bad
for r in rounds:
    for p in r['shareable_images']:
        assert os.path.exists(p), p
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w').write(txt)
print('wrote', OUT, len(txt))
