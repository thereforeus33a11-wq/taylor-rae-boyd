import shutil,os,json
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
D=S+'drive_clean/'
M=[
# (src, dest relative)
('venice_help/out/00_README.txt','06_appearance/00_README.txt'),
('venice_help/out/CANON_APPEARANCE.md','06_appearance/CANON_APPEARANCE.md'),
('venice_help/out/CONFLICTS.md','06_appearance/CONFLICTS.md'),
('venice_help/him/HIM_DETAILS.md','06_appearance/HIM_DETAILS.md'),
('venice_help/him/HIM_PROMPT_LONG.txt','06_appearance/HIM_PROMPT_LONG.txt'),
('venice_help/him/HIM_PROMPT_SHORT.txt','06_appearance/HIM_PROMPT_SHORT.txt'),
('venice_help/out/PASTE_1_appearance_chat.txt','06_appearance/PASTE_1_appearance_chat.txt'),
('venice_help/out/PASTE_1b_turnaround_followup.txt','06_appearance/PASTE_1b_turnaround_followup.txt'),
('venice_help/out/PASTE_2_mind_appearance.txt','06_appearance/PASTE_2_mind_appearance.txt'),
('venice_help/out/VENICE_PROTOCOL.md','06_appearance/VENICE_PROTOCOL.md'),
('venice_help/him/detail_notes_lead.md','06_appearance/notes/HIM_DETAILS notes - lead notes.md'),
('venice_help/him/detail_work/inv_head.md','06_appearance/notes/HIM_DETAILS notes - head.md'),
('venice_help/him/detail_work/inv_upper.md','06_appearance/notes/HIM_DETAILS notes - upper body.md'),
('venice_help/him/detail_work/inv_lower.md','06_appearance/notes/HIM_DETAILS notes - lower body.md'),
('venice_help/him/detail_work/inv_global.md','06_appearance/notes/HIM_DETAILS notes - whole figure.md'),
('venice_help/piercing_detail/PIERCING_STYLE.md','06_appearance/notes/Piercings - style.md'),
('venice_help/piercing_detail/RECIPE.md','06_appearance/notes/Piercings - recipe.md'),
('venice_help/piercing_detail/SPEC_LINES.md','06_appearance/notes/Piercings - spec lines.md'),
('chest_flat/NOTES.md','06_appearance/notes/Chest - flat (8 Dec) notes.md'),
('chest_swell/NOTES.md','06_appearance/notes/Chest - soft swell (8 Dec) notes.md'),
('chest_swell/final/MEASURE.md','06_appearance/notes/Chest - soft swell measurements.md'),
('fly_closed/NOTES.md','06_appearance/notes/Display version (closed fly) - notes.md'),
('fly_closed/MEASURE.md','06_appearance/notes/Display version (closed fly) - measurements.md'),
('venice_help/out_mind/venice_paste/final/00_HOW_TO_PASTE.md','07_mind/00_HOW_TO_PASTE.md'),
('venice_help/out_mind/venice_paste/final/03_long_description.txt','07_mind/03_long_description.txt'),
('venice_help/out_mind/venice_paste/final/04_prompt.txt','07_mind/04_prompt.txt'),
('venice_help/out_mind/venice_paste/final/04_prompt_short.txt','07_mind/04_prompt_short.txt'),
('venice_help/out_mind/venice_paste/final/05_opening_ives_original.txt','07_mind/05_opening_ives_original.txt'),
('venice_help/out_mind/venice_paste/final/07_appearance_block.txt','07_mind/07_appearance_block.txt'),
('venice_help/out_mind/venice_paste/final/09_appearance_tag_line.txt','07_mind/09_appearance_tag_line.txt'),
('venice_help/out_mind/venice_paste/final/09_appearance_tag_line_long.txt','07_mind/09_appearance_tag_line_long.txt'),
('alive2/doc/out/Taylor_ID.amended.txt','07_mind/Taylor_ID.txt'),
('venice_help/src/Taylor1_archive_parts9-12.txt','07_mind/Taylor1_archive_parts9-12.txt'),
('venice_help/src/ives_mind_archive.txt','07_mind/ives_mind_archive.txt'),
('venice_help/turnaround/TURNAROUND.md','08_turnaround/TURNAROUND.md'),
('venice_help/turnaround/KEEP_OG.md','08_turnaround/KEEP_OG.md'),
('venice_help/turnaround/clothed_back/NOTES.md','08_turnaround/og_view_notes/OG back view - notes.md'),
('venice_help/turnaround/clothed_hisleft/NOTES.md','08_turnaround/og_view_notes/OG his-left view - notes.md'),
('venice_help/turnaround/clothed_hisright/NOTES.md','08_turnaround/og_view_notes/OG his-right view - notes.md'),
('venice_help/turnaround/vampire_fix/NOTES.md','08_turnaround/og_view_notes/Vampire bites fix - notes.md'),
('voice12/listen/LISTEN.md','04_voice_r12/LISTEN.md'),
('voice12/listen/PROVENANCE.json','04_voice_r12/PROVENANCE.json'),
('voice12/judge/JUDGE.md','04_voice_r12/JUDGE.md'),
('phone_swap/zips_update/INSTALL.md','05_live_app/INSTALL.md'),
('alive2/DESIGN_mind.md','10_docs/Relationships, look state and human goal - DESIGN_mind.md'),
('alive2/DESIGN_look.md','10_docs/Relationships, look state and human goal - DESIGN_look.md'),
('alive2/BUILD_PLAN.md','10_docs/Relationships, look state and human goal - BUILD_PLAN.md'),
('alive2/FOR_THE_USER.md','10_docs/Relationships, look state and human goal - for you.md'),
('alive2/build/REPORT_A.md','10_docs/Relationships, look state and human goal - build report A.md'),
('alive2/build/REPORT_BC.md','10_docs/Relationships, look state and human goal - build report B and C.md'),
('layers/RECOMMENDATION.md','10_docs/Layered body - RECOMMENDATION.md'),
('layers/IMPRESSION_SPEC.md','10_docs/Layered body - shirt impression spec.md'),
('layers/audit/DRIFT_AUDIT.md','10_docs/Layered body - drift audit.md'),
('safety/DESIGN.md','10_docs/Safety switch - DESIGN.md'),
('safety/BUILD_REPORT.md','10_docs/Safety switch - build report.md'),
('freewill/FREEWILL_DESIGN.md','10_docs/Free will - DESIGN.md'),
('freewill/BUILD_REPORT.md','10_docs/Free will - build report.md'),
('phone_swap/DESIGN.md','10_docs/Phone app (him) - DESIGN.md'),
('phone_swap/FINAL_REPORT.md','10_docs/Phone app (him) - build report.md'),
('hands/PHASE1_DESIGN.md','10_docs/His hands - Phase 1 DESIGN.md'),
('hands/PHASE2_OUTLINE.md','10_docs/His hands - Phase 2 outline.md'),
('hands/FOR_THE_USER.md','10_docs/His hands - for you.md'),
('hands/RESEARCH.md','10_docs/His hands - research.md'),
]
os.makedirs(D+'_work/orig',exist_ok=True)
rec=[]
for s,d in M:
    src=S+s; dst=D+d
    os.makedirs(os.path.dirname(dst),exist_ok=True)
    shutil.copy2(src,dst)
    rec.append({'src':src,'dst':dst})
json.dump(rec,open(D+'_work/stage_map.json','w'),indent=1)
print(len(rec))
