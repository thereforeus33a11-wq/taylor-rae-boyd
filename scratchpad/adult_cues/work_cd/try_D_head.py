import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/adult_cues/tools')
import canon as C, opt_C, numpy as np
P=dict(opt_C.P); P.update(s=0.81, chin=10.0, flat=11.0, jaw=5.0, k=0.85, lid=3.0, face_frac=0.85, body_frac=0.5)
for v in ['front','hisleft']:
    can,out,log=opt_C.build(v,P)
    C.save(out, C.BASE+'/work_cd/D_head_%s.png'%v)
    print(v, {k:log[k] for k in log if k in ('anchor_eff','chin_on_sheet','corner_on_sheet','chin_warped_canon_size')})
