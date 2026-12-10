import sys, os, time, pickle, numpy as np
FR="/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles"
sys.path.insert(0, FR)
import freckles14 as F
FIX13="/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix13"
OUT=FR+"/check_look/run"
os.makedirs(OUT, exist_ok=True)
for name in sys.argv[1:]:
    t=time.time()
    view=F.load_view(name)
    c=F.load_rgb(f"{FIX13}/{name}/clothed_v13.png"); b=F.load_rgb(f"{FIX13}/{name}/bare_v13.png")
    res=F.apply_view(view,c,b,erase=True,maps_dir=os.path.join(FR,"maps"))
    # match demo?
    import PIL.Image as I
    dc=np.array(I.open(f"{FR}/demo/{name}_clothed.png").convert("RGB")); db=np.array(I.open(f"{FR}/demo/{name}_bare.png").convert("RGB"))
    print(name, "same as demo:", (dc==res["clothed"]).all(), (db==res["bare"]).all(), "t", time.time()-t)
    # re-render to get kept indices
    allD=np.concatenate([res["dots"][n] for n in view["areas"]],0)
    pr=F.apply_pair(res["clean_clothed"],res["clean_bare"],allD,masks=res["masks"])
    names=[];
    for n in view["areas"]: names += [n]*len(res["dots"][n])
    pickle.dump(dict(view=view, dots=res["dots"], allD=allD, area_of=np.array(names), kept_bare=pr["kept_bare"], kept_clothed=pr["kept_clothed"],
                     tan=res["masks"]["tan"], vis_bare=res["masks"]["vis_bare"], vis_clothed=res["masks"]["vis_clothed"],
                     lines_bare=res["masks"]["lines_bare"], lines_clothed=res["masks"]["lines_clothed"],
                     clean_clothed=res["clean_clothed"], clean_bare=res["clean_bare"], dens=res["dens"],
                     alpha_bare=res["alpha_bare"], alpha_clothed=res["alpha_clothed"]), open(f"{OUT}/{name}.pkl","wb"))
