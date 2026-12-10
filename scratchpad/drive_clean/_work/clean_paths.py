import os,re
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/drive_clean/'
SP='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
skip_names={'Taylor_ID.txt','04_prompt.txt','04_prompt_short.txt','03_long_description.txt','05_opening_ives_original.txt','07_appearance_block.txt','09_appearance_tag_line.txt','09_appearance_tag_line_long.txt','Taylor1_archive_parts9-12.txt','ives_mind_archive.txt','PROVENANCE.json','HIM_PROMPT_LONG.txt','HIM_PROMPT_SHORT.txt','PASTE_1_appearance_chat.txt','PASTE_1b_turnaround_followup.txt'}
n=0
for root,_,fs in os.walk(D):
    if '/_work' in root or '/earlier' in root: continue
    for f in fs:
        if f in skip_names: continue
        p=os.path.join(root,f)
        t=open(p,encoding='utf-8').read(); o=t
        t=t.replace(SP+'/','S/').replace(SP,'S')
        t=t.replace('/home/user/kyoko-agent/taylor/live','live')
        t=t.replace('/home/user/kyoko-agent/','')
        if t!=o:
            open(p,'w',encoding='utf-8').write(t); n+=1; print('paths:',p.replace(D,''))
print(n)
