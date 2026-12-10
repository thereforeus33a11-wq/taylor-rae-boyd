import shutil,os,json
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
D=S+'drive_clean/06_appearance/earlier/'
E=[
(95,'07_appearance_block - a Ives-spine draft (8 Dec 11-19).txt'),
(96,'07_appearance_block - b human-first draft (8 Dec 11-21).txt'),
(97,'04_prompt - human-first draft, its look paragraph (8 Dec 11-21).txt'),
(94,'07_appearance_block - c before revision 2 (8 Dec 12-01).txt'),
(98,'07_appearance_block - d vampire bites, before archive Parts (8 Dec 12-02).txt'),
(99,'07_appearance_block - e archive Parts, soft A-cup chest (8 Dec 18-54).txt'),
(101,'07_appearance_block - f variant, natural brown roots (8 Dec 20-20).txt'),
(100,'07_appearance_block - g variant, long glossy black nails (8 Dec 20-57).txt'),
(108,'09_appearance_tag_line - a before revision 2 (8 Dec 12-01).txt'),
(107,'09_appearance_tag_line_long - b before vampire bites (8 Dec 12-02).txt'),
(104,'09_appearance_tag_line - c vampire bites, before flat chest (8 Dec 17-54).txt'),
(105,'09_appearance_tag_line_long - c vampire bites, before flat chest (8 Dec 17-54).txt'),
(102,'09_appearance_tag_line - d full wording, flat chest (8 Dec 20-19).txt'),
(103,'09_appearance_tag_line_long - d full wording, flat chest (8 Dec 20-19).txt'),
(114,'HIM_DETAILS - a first draft (8 Dec 11-46).md'),
(113,'HIM_DETAILS - b before completeness check (8 Dec 11-58).md'),
(111,'HIM_DETAILS - d vampire bites, before archive Parts (8 Dec 17-39).md'),
(109,'HIM_DETAILS - e after archive Parts (8 Dec 18-56).md'),
(110,'HIM_DETAILS - f before flat chest (8 Dec 19-18).md'),
(117,'HIM_PROMPT_LONG - a first version (8 Dec 11-46).txt'),
(118,'HIM_PROMPT_LONG - b draft (8 Dec 11-49).txt'),
(115,'HIM_PROMPT_LONG - d vampire bites, before flat chest (8 Dec 17-39).txt'),
(121,'HIM_PROMPT_SHORT - a first version (8 Dec 11-46).txt'),
(119,'HIM_PROMPT_SHORT - d vampire bites, before flat chest (8 Dec 17-38).txt'),
(123,'CANON_APPEARANCE - a before review (8 Dec 11-42).md'),
(125,'CONFLICTS - a before review (8 Dec 11-42).md'),
(127,'PASTE_1_appearance_chat - a before review (8 Dec 11-42).txt'),
(129,'PASTE_1b_turnaround_followup - a before review (8 Dec 11-42).txt'),
(131,'PASTE_2_mind_appearance - a before review (8 Dec 11-42).txt'),
(130,'PASTE_2_mind_appearance - b before flat chest (8 Dec 11-52).txt'),
(133,'VENICE_PROTOCOL - a before review (8 Dec 11-42).md'),
(132,'VENICE_PROTOCOL - b before flat chest (8 Dec 11-49).md'),
(134,'TURNAROUND - c vampire bites, before flat chest (8 Dec 17-55).md'),
(136,'HIM_DETAILS notes - lead notes, before vampire bites (8 Dec 10-48).md'),
(137,'OG his-left view notes - before vampire bites fix (8 Dec 12-23).md'),
(138,'OG his-right view notes - before vampire bites fix (8 Dec 12-42).md'),
]
d=json.load(open(S+'taylor_repo_work/manifest_docs.json'))
rec=[]
for i,name in E:
    src=d['entries'][i]['src']; dst=D+name
    shutil.copy2(src,dst); rec.append({'idx':i,'src':src,'dst':dst})
json.dump(rec,open(S+'drive_clean/_work/stage_earlier.json','w'),indent=1)
print(len(rec))
