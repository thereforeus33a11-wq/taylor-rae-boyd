import json,os,hashlib
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
D=S+'drive_clean/'
P=S+'taylor_repo_work/'
draft=json.load(open(P+'drive_plan_draft.json'))
INV={x['id']:x for x in json.load(open(P+'drive_inventory.json'))['files']}
ROOT='1MIez2kzmnO5xKAzJjW6vpBXFjO1pCObJ'
F06='1_ig6oEbzX_mU6iL1U7rM5iIdDwAatHXs'; F07='13f8wfYelYQl9rH2oVC-n3I1cD8nAe3oW'; F08='1pZ6b2Xg0O8oKqyh-_25WOpO-DMRBWDt6'
R12='1rdcpQQAZvsvYN4KUmPTNKRqF4fOq0jx0'; F05L='1L2tyTIipQOegRg8z6CFNytsVisrRo9cL'
folders=[
 {"key":"@earlier06","parent_id":F06,"title":"earlier text versions (8 Dec)"},
 {"key":"@notes06","parent_id":F06,"title":"notes"},
 {"key":"@ogviewnotes08","parent_id":F08,"title":"OG view notes"},
 {"key":"@docs10","parent_id":ROOT,"title":"10 Design and build docs"},
]
def mime(p):
    e=os.path.splitext(p)[1].lower()
    return {'.md':'text/markdown','.txt':'text/plain','.json':'application/json','.zip':'application/zip'}[e]
def stem(p): return os.path.splitext(os.path.basename(p))[0]
U=[]
def up(local,dest,title,as_,rep=None):
    assert os.path.isfile(local),local
    e={"local":local,"dest_folder_id":dest,"title":title,"as":as_,"replaces_id":rep,"mime":mime(local),"bytes":os.path.getsize(local)}
    U.append(e)
# root
up(D+'root/00 Start here.md',ROOT,'00 Start here','google_doc')
up(D+'root/Taylor - decisions (current).md',ROOT,'Taylor - decisions (current)','google_doc')
# 06
A=D+'06_appearance/'
up(A+'00_README.txt',F06,'00_README','google_doc','1X7bGpIhYuybXLgpJdZ9CnuD-tVaZTG_n')
up(A+'HIM_DETAILS.md',F06,'HIM_DETAILS - his look, every detail of his best picture','google_doc','1eY32FG91csWo22pUUiKydjbsHhg4w7Tx')
up(A+'HIM_PROMPT_LONG.txt',F06,'HIM_PROMPT_LONG.txt','file','1eUuWerIrKOnkc4xLtSth2Pq5RZK6kIFu')
up(A+'HIM_PROMPT_SHORT.txt',F06,'HIM_PROMPT_SHORT.txt','file','1MVs7sX0KTXhdu-XiizBG1X3a_CsGCd99')
up(A+'CANON_APPEARANCE.md',F06,'CANON_APPEARANCE','google_doc','1vnElJokEwLTZdziK1pqcfMZq1riJrlBA')
up(A+'CONFLICTS.md',F06,'CONFLICTS','google_doc','1aDj2EczrGJfyysIwFc7dR2bPwnyJpiB5')
up(A+'PASTE_1_appearance_chat.txt',F06,'PASTE_1_appearance_chat.txt','file','10rvc960vIA9vHf-HmcTWguAeds_okCMN')
up(A+'PASTE_1b_turnaround_followup.txt',F06,'PASTE_1b_turnaround_followup.txt','file','1JvqC4Xk7-tVCguzeU7xQ9lzPeZ6JuNbn')
up(A+'PASTE_2_mind_appearance.txt',F06,'PASTE_2_mind_appearance.txt','file')
up(A+'VENICE_PROTOCOL.md',F06,'VENICE_PROTOCOL','google_doc','1GP053ijWztAPiV9b4i3nqYDp7pBbASjW')
for f in sorted(os.listdir(A+'notes')): up(A+'notes/'+f,'@notes06',stem(f),'google_doc')
for f in sorted(os.listdir(A+'earlier')): up(A+'earlier/'+f,'@earlier06',f,'file')
# 07
M=D+'07_mind/'
up(M+'00_HOW_TO_PASTE.md',F07,'00_HOW_TO_PASTE','google_doc','1eCTNOsH8G61it9pV_hGxwUJ7LKUeEXOe')
up(M+'03_long_description.txt',F07,'03_long_description.txt','file','1R_OxrU4aNpWfCWSZ5izQ6rpCMwD0ENf-')
up(M+'04_prompt.txt',F07,'04_prompt.txt','file','1rkZxV_XXSEAUfg3xSl--w29Hn88CHbeQ')
up(M+'04_prompt_short.txt',F07,'04_prompt_short.txt (only if Venice says too long)','file','1iBw1fygPlPjWc9AyuYxSwOlMkz4AFuvY')
up(M+'05_opening_ives_original.txt',F07,'05_opening_ives_original.txt','file')
up(M+'07_appearance_block.txt',F07,'07_appearance_block.txt','file')
up(M+'09_appearance_tag_line.txt',F07,'09_appearance_tag_line.txt','file','1-vUTlKZh8f54-RGc5byxeKRP3ooEsV5f')
up(M+'09_appearance_tag_line_long.txt',F07,'09_appearance_tag_line_long.txt','file')
up(M+'Taylor_ID.txt',F07,'Taylor_ID.txt (his phone doc)','file')
up(M+'Taylor1_archive_parts9-12.txt',F07,'Taylor1_archive_parts9-12.txt (your archive Parts 9, 10, 12)','file')
up(M+'ives_mind_archive.txt',F07,'ives_mind_archive.txt (the Ives mind, as you sent it)','file')
up(M+'Archive Parts 9-10-12 - what changed in him (8 Dec).md',F07,'Archive Parts 9-10-12 - what changed in him (8 Dec)','google_doc','1iwsPFWvn0D0GIBPD-eFCbBHb3AE_QYcP')
# 08
T=D+'08_turnaround/'
up(T+'TURNAROUND.md',F08,'TURNAROUND','google_doc','1LTeYXf5BhPJsRZ7pCi107u6Sc6rqAdKt')
up(T+'KEEP_OG.md',F08,'KEEP_OG - where the OG look is (9 Dec)','google_doc')
up(T+'age review - what it found (8 Dec).md',F08,'age review - what it found (8 Dec)','google_doc','1iZMCDfUJqX-jCWrX0IrCN_pu3ADAifWJ')
for f in sorted(os.listdir(T+'og_view_notes')): up(T+'og_view_notes/'+f,'@ogviewnotes08',stem(f),'google_doc')
# 04 voice r12
V=D+'04_voice_r12/'
up(V+'LISTEN.md',R12,'LISTEN','google_doc','1lmdzFvG0sxA4_OqxEchG9IkbwA_dlAe_')
up(V+'JUDGE.md',R12,'JUDGE','google_doc')
up(V+'PROVENANCE.json',R12,'PROVENANCE.json','file')
# 05 live app
up(D+'05_live_app/INSTALL.md',F05L,'INSTALL.md','file')
up(S+'phone_swap/zips_update/taylor-live.zip',F05L,'taylor-live.zip','file')
# 10 docs
for f in sorted(os.listdir(D+'10_docs')): up(D+'10_docs/'+f,'@docs10',stem(f),'google_doc')

# updates: moves into earlier folder
mv=[('1-vUTlKZh8f54-RGc5byxeKRP3ooEsV5f','09_appearance_tag_line - b before vampire bites (8 Dec 12-03).txt'),
 ('1eY32FG91csWo22pUUiKydjbsHhg4w7Tx','HIM_DETAILS - c before vampire bites (8 Dec 12-00).md'),
 ('1eUuWerIrKOnkc4xLtSth2Pq5RZK6kIFu','HIM_PROMPT_LONG - c before vampire bites (8 Dec 12-00).txt'),
 ('1MVs7sX0KTXhdu-XiizBG1X3a_CsGCd99','HIM_PROMPT_SHORT - b before vampire bites (8 Dec 12-00).txt'),
 ('1vnElJokEwLTZdziK1pqcfMZq1riJrlBA','CANON_APPEARANCE - b before flat chest (8 Dec 11-56).md'),
 ('1aDj2EczrGJfyysIwFc7dR2bPwnyJpiB5','CONFLICTS - b before flat chest (8 Dec 11-56).md'),
 ('10rvc960vIA9vHf-HmcTWguAeds_okCMN','PASTE_1_appearance_chat - b before flat chest (8 Dec 11-56).txt'),
 ('1JvqC4Xk7-tVCguzeU7xQ9lzPeZ6JuNbn','PASTE_1b_turnaround_followup - b before flat chest (8 Dec 11-56).txt'),
 ('1LTeYXf5BhPJsRZ7pCi107u6Sc6rqAdKt','TURNAROUND - b before vampire bites (8 Dec 13-12).md'),
 ('1mLWPIkMZvDjDRP-ZPcLOxNt8qNMbA8F6','TURNAROUND - v2 revised face, not used (8 Dec 19-01).md'),
]
UPD=[]
for i,t in mv:
    x=INV[i]
    UPD.append({"id":i,"local":"","why":"Earlier version of a look text (kept as the record of his look before the fixes); its current version is uploaded fresh. Metadata only: rename and move into the new 06 'earlier text versions (8 Dec)' folder.","current_title":x['title'],"current_path":x['parent_path'],"set_title":t,"move_to":"@earlier06","canEdit":x['canEdit']})
moved={i for i,_ in mv}

# trash
drop_from_draft={'1ZUk3hf2b7YgbtbskVxNfW1xVrJPGEUpV','1h-XLCsQx2Zuy_b2AbigyNcpwLkLwudCX','17ekRbWupHIlvLAhd1oQIE6ZcQzhe9Eno'}|moved
TR=[]
def after_for(path):
    if '06 Code' in path: return 'only after the repo push is confirmed'
    if 'v2 revised face' in path: return 'after TURNAROUND_v2.md is moved out (updates)'
    return None
for t in draft['trash']:
    if t['id'] in drop_from_draft: continue
    x=INV[t['id']]
    e={"id":t['id'],"path":t['path'],"why":t['why'],"canTrash":x['canTrash']}
    a=after_for(t['path'])
    if a: e['after']=a
    TR.append(e)
def add(i,why,after=None):
    x=INV[i]; e={"id":i,"path":(x['parent_path']+'/'+x['title']),"why":why,"canTrash":x['canTrash']}
    if after: e['after']=after
    TR.append(e)
add('1X7bGpIhYuybXLgpJdZ9CnuD-tVaZTG_n','Old read-me (8 Dec 11:56): stale nude-set step and chest note; replaced by the cleaned 00_README (uploads).','after the replacement upload')
add('1GP053ijWztAPiV9b4i3nqYDp7pBbASjW','Old VENICE_PROTOCOL; its look content is uploaded as "VENICE_PROTOCOL - b before flat chest" in earlier text versions, and the cleaned current one replaces it.','after the replacement and the earlier-version uploads')
add('1eCTNOsH8G61it9pV_hGxwUJ7LKUeEXOe','Old 00_HOW_TO_PASTE (8 Dec 12:12): stale test 3, retired fully-human step, files not on Drive; replaced by the cleaned one.','after the replacement upload')
add('1R_OxrU4aNpWfCWSZ5izQ6rpCMwD0ENf-','Old 03_long_description (8 Dec 12:12); its look sentence is word for word in the current 03.','after the replacement upload')
add('1rkZxV_XXSEAUfg3xSl--w29Hn88CHbeQ','Old 04_prompt (8 Dec 12:12, 18.6k); every look paragraph in it is in the current 04 or in earlier text versions.','after the replacement upload')
add('1iBw1fygPlPjWc9AyuYxSwOlMkz4AFuvY','Old 04_prompt_short (8 Dec 12:13); look paragraphs kept as above.','after the replacement upload')
add('17kc0FWAlIbIm_nNbdCOfjMrrOscSec5j','Old working notes for the 8 Dec 12:12 paste (how he answered then); superseded by the 9 Dec paste, not a look text.')
add('1iwsPFWvn0D0GIBPD-eFCbBHb3AE_QYcP','Old Archive Parts doc with the hold banner and unanswered questions; replaced by the cleaned doc with your answers.','after the replacement upload')
add('1iZMCDfUJqX-jCWrX0IrCN_pu3ADAifWJ','Old age review text that called the closed fly his standard look; replaced by the relabelled one (same findings).','after the replacement upload')
add('1lmdzFvG0sxA4_OqxEchG9IkbwA_dlAe_','Round 12 LISTEN.md with the "not Taylor yet" banner; replaced by the cleaned LISTEN (same results).','after the replacement upload')
add('1ktUqnxakdioe2TLVt5DF64agJe87ndhL','Bite-and-fire round 1 lineup (9 Dec): a retired try; you chose to keep the A-pose and his expression (BW).')
add('1y7spBimxa9Kx7Tr6eDrlX3tB5VdK7R8l','Femme E/F/G face tries (8 Dec): retired; none was used and you chose the OG look.')
for i in ['1v3dNMWHRl2ugyFIeFIpHc7vzhfMZqmiQ','1y3MA6CdKXwCNXJi3ZSa5nSIjze2S8nE_']:
    add(i,'Round 10 voice (8 Dec): superseded by rounds 11-12; its VCTK attribution is carried in the round 12 PROVENANCE.json.' if i.startswith('1y3') else 'Round 10 voice folder; every file in it is on this list.','after the round 12 PROVENANCE.json upload')
ids=[t['id'] for t in TR]; assert len(ids)==len(set(ids)),'dup'
trash_ids=set(ids)

# folder completeness check
kids={}
for x in INV.values(): kids.setdefault(x['parent_id'],[]).append(x['id'])
def desc(i):
    out=[]
    for k in kids.get(i,[]): out.append(k); out+=desc(k)
    return out
bad=[]
for t in TR:
    if INV[t['id']]['mimeType']=='application/vnd.google-apps.folder':
        miss=[k for k in desc(t['id']) if k not in trash_ids and k not in moved and not INV[k].get('trashed')]
        if miss: bad.append((t['path'],[INV[m]['title'] for m in miss]))
print('folder check problems:',bad)
print('canTrash false in trash:',[t['path'] for t in TR if not t['canTrash']])

# keep untouched
keep=[]
keep_ids=set()
for k in draft['keep']:
    if k['id'] in trash_ids or k['id'] in moved: continue
    if INV.get(k['id'],{}).get('trashed'): continue
    keep.append({"id":k['id'],"path":k['path']}); keep_ids.add(k['id'])
for i in ['1ZUk3hf2b7YgbtbskVxNfW1xVrJPGEUpV','1h-XLCsQx2Zuy_b2AbigyNcpwLkLwudCX','17ekRbWupHIlvLAhd1oQIE6ZcQzhe9Eno']:
    x=INV[i]; keep.append({"id":i,"path":x['parent_path']+'/'+x['title']}); keep_ids.add(i)
keep.append({"id":"1ainpJC90GWhQRyxveS5vMofXZ0zpy3pf","path":"My Drive (outside Taylor)/your Venice appearance chat export"})
# sanity: everything in inventory accounted for
acc=trash_ids|moved|keep_ids|{'1ainpJC90GWhQRyxveS5vMofXZ0zpy3pf'}
unacc=[(x['parent_path']+'/'+x['title']) for x in INV.values() if x['id'] not in acc and not x.get('trashed')]
print('unaccounted (not trashed):',unacc)
replaced={u['replaces_id'] for u in U if u['replaces_id']}
print('replaced but neither moved nor trashed:',[r for r in replaced if r not in moved and r not in trash_ids])
plan={"uploads":U,"updates":UPD,"trash":TR,"keep_untouched":keep,"folders_to_create":folders}
json.dump(plan,open(D+'PLAN.json','w'),indent=1,ensure_ascii=False)
print('uploads',len(U),'updates',len(UPD),'trash',len(TR),'keep',len(keep))
print('google_doc',sum(u['as']=='google_doc' for u in U),'file',sum(u['as']=='file' for u in U))
