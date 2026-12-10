import json, sys, collections
W = sys.argv[1]; OUT = sys.argv[2]
d = {}
for l in open(f"{W}/raw.jsonl"):
    r = json.loads(l); d[r['id']] = r
trashed_now = json.load(open(f"{W}/trashed_now.json"))
R='1MIez2kzmnO5xKAzJjW6vpBXFjO1pCObJ'
d[R] = {"id":R,"t":"Taylor","m":"folder","s":0,"c":"2026-12-05T00:52:52.567Z","mod":"2026-12-05T00:53:09.437Z","p":"0AJQag5g0kUuFUk9PVA","ct":False,"ce":False}
F = dict(ART01='11fsLRrheqlVjMRDkxnj-6UiHPZVoZWmx', ART02='1JxDoKUlaZEa0fLFLEzADj55Kzc0eJJNZ', DOCS03='1nn306op-MEYTd-JNlXMwoXo4Is9F1fiX',
 VOICE='1ch-azUi5PWoLDRCzUjA_jj2JavqNocR1', VDEC='1piuPhjukuNGALFFCt9fGTaZHWiw3fCrv', VAUD='1kQURGkHZrDO3KaCvAATQaU091hYZ1j3t',
 VCLIPS='1fYJ75ArmZjbgcbDWkD-_e367ZtCVZuOz', R7='1tiSgRWq78-w5tmLkcRdbpHUretAdilWD', R8='1FiHltjO74Gtg4oQGJRw5xntqoLkvtqTK',
 R9='1MsC0ZX0lMDDCYiGLhN5d9QdsP6DioLx9', R10='1v3dNMWHRl2ugyFIeFIpHc7vzhfMZqmiQ', R12='1rdcpQQAZvsvYN4KUmPTNKRqF4fOq0jx0',
 LIVE='1L2tyTIipQOegRg8z6CFNytsVisrRo9cL', VIMG='1jVUD08Da12xAvtULdUKhCBYs45zbUNkY', CODE='1-xKApAIFkjWvirQcEVBqfTGi2ZiUKuYp',
 APP='1_ig6oEbzX_mU6iL1U7rM5iIdDwAatHXs', MIND='13f8wfYelYQl9rH2oVC-n3I1cD8nAe3oW', TURN='1pZ6b2Xg0O8oKqyh-_25WOpO-DMRBWDt6',
 FLAT='1yo5dVaajDctgLn-6474qrkpkN8TKB20l', OG='1nMQ6wvSwJH3ZDcPixTsqJmd0SdTOtawS', CTRL='1KF6j7uXFnycRIYF8IDihCrNk9-uLSELP',
 V2='1WugM6lnQxbFiTxP20OtDPH2pTTkXGbEM', RIG='1804ammiKl6m3ZrYf1iJw_S9xCliEen45',
 YOURDOCS='1j1SQp8vJdEAneljQlzVCBpMJgOUWZOrW', BRAIN='1SiRqTov1obdyzviMQemE0rRqhexFMzUq')
kids = collections.defaultdict(list)
for k,v in d.items():
    if k!=R: kids[v['p']].append(k)
def is_folder(v): return v['m'] in ('folder','application/vnd.google-apps.folder')
def path(i):
    parts=[]
    while i in d:
        parts.append(d[i]['t'])
        if i==R: break
        i=d[i]['p']
    return "/".join(reversed(parts))
def desc(i):
    out=[]; st=[i]
    while st:
        x=st.pop()
        for k in kids[x]: out.append(k); st.append(k)
    return out
already_trashed = set(trashed_now) | {k for k,v in d.items() if v.get('trashed_before')}

# ---------- inventory ----------
inv=[]
for k,v in sorted(d.items(), key=lambda kv: path(kv[0])):
    e = {"id":k, "title":v['t'], "mimeType":"application/vnd.google-apps.folder" if is_folder(v) else v['m'],
         "size": None if is_folder(v) else v['s'], "modified":v['mod'], "created":v['c'], "parent_id":v['p'],
         "parent_path": "My Drive" if k==R else path(v['p']), "md5":None,
         "canTrash":bool(v['ct']), "canEdit":bool(v['ce']), "created_by_connector_guess":bool(v['ct'] and v['ce'])}
    if v.get('d'): e["description"]=v['d']
    if k in trashed_now:
        e["trashed"]=True; e["title_now"]=trashed_now[k]["title_now"]; e["modified"]=trashed_now[k]["modified"]
        e["description"]="Fixed version of this doc from 2026-12-05, with corrections to Taylor's canon details (set 9 Dec, then trashed)"
    elif v.get('trashed_before'):
        e["trashed"]=True
    else:
        e["trashed"]=False
    inv.append(e)
json.dump({"root_id":R, "walked_utc":"2026-12-09", "files":inv}, open(f"{OUT}/drive_inventory.json","w"), indent=1, ensure_ascii=False)

# ---------- plan ----------
trash={}; keep={}
def T(i, why): trash[i]=why
def K(i, why): keep[i]=why
FEMALE="Female-era Taylor (5 Dec, before he became him on 8 Dec); superseded."
subtree_why = {
 F['ART01']: "Female-era art v14 (5 Dec, before he became him on 8 Dec); superseded by his 8 Dec turnaround.",
 F['ART02']: "Female-era art versions v01-v16 and rejected contact sheets (5 Dec, before he became him on 8 Dec); superseded.",
 F['DOCS03']: "Female-era spec, decisions, art reviews and research (5 Dec); superseded by the 8 Dec appearance (06) and mind (07) folders.",
 F['VDEC']: "Female-era voice research and decisions (5 Dec); superseded by voice rounds 10-12.",
 F['VAUD']: "Old audition packages (5 Dec zips of rounds 1-7, female voices).",
 F['R7']: "Voice round 7 (5 Dec), rejected by the user as 'old lady voices'.",
 F['R8']: "Voice round 8 lineup of young women's voices; superseded (Voice 02 was picked from it and carried into rounds 9-12).",
 F['R9']: "Voice round 9, built and judged as a woman's voice before he became him; superseded by rounds 10-12.",
 F['CODE']: "Old 5 Dec code/docs snapshot packages (female era, split tgz + zips); no newer package exists on Drive. Trash only once the code is safe in the new private repo.",
 F['V2']: "Shelved v2 revised face (8 Dec, 'NOT USED, back to the original face'); retired experiment.",
}
for root, why in subtree_why.items():
    for k in [root]+desc(root):
        if k in already_trashed: continue
        w = why
        if d[root]['p']==F['DOCS03'] or root==F['DOCS03']:
            pass
        T(k, w)
# special whys inside trashed subtrees
for k in [F['YOURDOCS']]+desc(F['YOURDOCS']):
    trash[k] = "Corrected copies of the user's own 5 Dec docs (female era: Taylor_ID, Canon pack, Build spec, CHANGES). Superseded, but they are the user's own writing: confirm the user's originals are kept elsewhere before trashing."
for k in [F['BRAIN']]+desc(F['BRAIN']):
    trash[k] = "5 Dec notes on choosing the AI model (female-era project); superseded by 07/06_model_tools.txt."
trash['1kpRNzfyCKQoMG674zoMKr2en80tDQW_8'] = "Female-era chest preview (her breasts, 8 Dec 06:38, before he became him); superseded by his flat chest."
trash['1ucRg31oSIG4ANjCbM4IH4pj3zUMsPuF1'] = "The user's markup on the rejected female-era chest attempt (5 Dec); superseded."
# round 10: all but provenance
for k in desc(F['R10']):
    if k=='1y3MA6CdKXwCNXJi3ZSa5nSIjze2S8nE_': continue
    T(k, "Voice round 10 (8 Dec): none passed and round 12 supersedes it. Round9_Taylor_A_female.mp3 and Starting_point_Voice02.mp3 are same-size copies of round 9 files.")
# loose 5 Dec wavs in clips
for k in kids[F['VCLIPS']]:
    if not is_folder(d[k]): T(k, "Loose 5 Dec voice clips (female-era rounds 4-6); superseded.")
# 08 work comparisons
T('1ZUk3hf2b7YgbtbskVxNfW1xVrJPGEUpV', "Work comparison (bust chest vs flat chest); both sides are kept as full sets (loose 8 Dec views and the flat/OG sets).")
T('1h-XLCsQx2Zuy_b2AbigyNcpwLkLwudCX', "Work comparison sheet (piercings before vs after); not a look file.")
T('17ekRbWupHIlvLAhd1oQIE6ZcQzhe9Eno', "Work comparison sheet (vampire bites before vs after); the fixed side views are kept as their own files.")
# root old status pages
T('1Rfmk8LYxJPc7lGKaLu3t-9w2TiEltWhY8_DH7xGHwUo', "Superseded 5 Dec morning status page (female era).")
T('1vdzaZo8OHseC2DiMt952v51GCwL6gFlKt1AnkvaUtJY', "Superseded 5 Dec status page from before the voice results (female era).")

LOOK = "fully open zipper V, small neat dark pubic tuft, bulge, bare midriff, moles, blush, V-lines, piercings, and the clothes he picks"
for k in [F['OG']]+desc(F['OG']):
    K(k, f"His OG look, the user's fallback (flat chest, open fly: {LOOK}). Full size. Leave exactly as it is: never move, rename, edit or duplicate.")
for k in [F['CTRL']]+desc(F['CTRL']):
    K(k, "Display version (soft chest, fly closed): what his phone avatar shows now. NOT his look. Inside the OG keep folder, so leave exactly as it is.")
K('15PzUZuAbBFFqDZiXy_l35J1b8kF96mRPKoBWumewmA8', "READ ME for the OG fallback: md5s and where every OG file lives. Leave exactly as it is.")
for k in [F['FLAT']]+desc(F['FLAT']):
    if k in trash: continue
    K(k, f"His look with the flat chest he chose, open fly ({LOOK}). Small jpg copies of the OG set, uploaded 8 Dec 20:22 before the fly was closed for display. Newest turnaround sheet.")
for k in ['1SvoqBL-fFwoVxnG6KCCgCIWPOdeYeNWE','1L4t2MeG08aetrbDhDVtEQQL1EDCoVMBz','1nz_Zbb7MytQgZftbdwAhW-F5mM1-PX7-','1Gcg5FkLTUKLlrXoorQxDWwF_03mQHtJ-','1yxAZ3UQoUKzAblInnR0DeAS2PM0xPdFU']:
    K(k, "His first male-era turnaround (8 Dec 13:12): open fly as drawn, rounder chest before the flat-chest change. Records his look before the later fixes; the user asked that none of it be deleted.")
K('1LTeYXf5BhPJsRZ7pCi107u6Sc6rqAdKt', "TURNAROUND.md: how the first male-era turnaround was built, measured and reviewed (guide rows, side checks). Record of his look before the fixes.")
for k in ['1hFieiQ-hBFBUiwJ4HYdpB-tqUJh8MjxR','13dcT5OWq48sTLF8LXyuiUORlhe3dJuSo']:
    K(k, "His side views (open-fly look) with the vampire-bite lip piercings placed right, 8 Dec 18:03. Male-era look record.")
K('1x_IilRlSIQyYAxX3VUxRV_axqx9W1yGe', "The layers proof: his picture split into 22 layers that recombine exactly. Basis for the layered body: clothes as separate, removable layers over his full skin body, never baked into the skin.")
K('1zWNVQtvUzhyhwLXMQBCO9lMosqGO1k5S', "Picture evidence for the layers proof (test copies). Keep with the layers doc.")
K('1iZMCDfUJqX-jCWrX0IrCN_pu3ADAifWJ', "Record of the 8 Dec blind age review (no version passed, so no nude views). Needed for any future art decision.")
K('12XQKQIs3pn5bb6b3iab-9uvE5WVslHkc', "Faces close-up that goes with the age review.")
K('1ktUqnxakdioe2TLVt5DF64agJe87ndhL', "Newest experiment lineup (9 Dec, bite and fire H1-H3). Not canon. Keep until the user picks or rejects it.")
K('1VHu8vdzcq2w-cXKFVnxtDQL1GEXBW7cv', "Soft-chest display decision sheet; the soft-chest choice is still open with the user. Not his look.")
K('1y7spBimxa9Kx7Tr6eDrlX3tB5VdK7R8l', "Experiment faces (femme versions E-G, 8 Dec). Not canon. Keep until the user picks or rejects them.")
for k in kids[F['RIG']]:
    K(k, "Phone rig previews (current rig, 8 Dec). The phone avatar shows the display version with the fly closed, not his full look.")
K('10O78eAeZhAsKklS4RTq4AFGUet6-i99p', "Phone app icon (current rig).")
for k in kids[F['APP']]:
    K(k, "Male-era (8 Dec) appearance text: records his OG look in words. Keep.")
K('1eY32FG91csWo22pUUiKydjbsHhg4w7Tx', f"HIM_DETAILS: every verified detail and measurement of his best picture ({LOOK}). The master record of his look.")
K('1LTKe7RwbEL5nwCIKVhfVz_RRP84TWG8B', "Male-era appearance text (nude-set paste). Kept as a record of his look; parked, because the 8 Dec age review says no nude views are made from any current version.")
for k in kids[F['MIND']]:
    K(k, "Newest Venice mind paste (8 Dec).")
K('17kc0FWAlIbIm_nNbdCOfjMrrOscSec5j', "How he answers with the current Venice prompt (newest).")
K('1iwsPFWvn0D0GIBPD-eFCbBHb3AE_QYcP', "What changed in him from the user's archive Parts 9, 10 and 12 (8 Dec): look and personality canon in the user's own words.")
for k in kids[F['VIMG']]:
    K(k, "The user's own upload (Venice image of him; dFKJniAN79LI9h.0 is the A-pose he named his best). This connector cannot trash or edit it.")
for k in kids[F['R12']]:
    K(k, "Newest voice round (12): clips the user still has to judge.")
K('1y3MA6CdKXwCNXJi3ZSa5nSIjze2S8nE_', "Licence and attribution record for the voice sources (CC BY credits) behind rounds 10-12; round 12 has no provenance file of its own.")
K(F['LIVE'], "Empty. Meant for the newest app zip and INSTALL, which are not on Drive.")
for f_,w in [('VOICE',"Holds voice round 12 and the voice provenance record."),('VCLIPS',"Holds round 12 and round 10's provenance record."),('R10',"Kept only because it holds PROVENANCE.json."),
             ('R12',"Newest voice round (12)."),('VIMG',"The user's uploads of him."),('APP',"Male-era appearance texts."),('MIND',"Newest Venice mind pastes."),
             ('TURN',"His turnaround and look records."),('RIG',"Phone rig previews.")]:
    K(F[f_], w)

# checks
allids=set(d)-{R}
unassigned=[k for k in allids if k not in keep and k not in trash and k not in already_trashed]
both=[k for k in keep if k in trash]
bad_folder=[]
for k in trash:
    if is_folder(d[k]):
        for x in desc(k):
            if x not in trash and x not in already_trashed: bad_folder.append((d[k]['t'], d[x]['t']))
cant=[k for k in trash if not (d[k]['ct'])]
print("unassigned", [(d[k]['t'], path(d[k]['p'])) for k in unassigned])
print("both", both); print("bad_folder", bad_folder); print("cant", cant)
json.dump({"keep":keep,"trash":trash,"paths":{k:path(k) for k in d}}, open(f"{W}/plan_raw.json","w"))
print("keep",len(keep),"trash",len(trash),"trash folders",sum(1 for k in trash if is_folder(d[k])),"already",len(already_trashed),"inv",len(inv))
# duplicate-size groups (non-folder)
g=collections.defaultdict(list)
for k,v in d.items():
    if not is_folder(v) and v['s']>100000: g[v['s']].append(path(k))
for s,ps in g.items():
    if len(ps)>1: print("SAME SIZE",s,ps)
