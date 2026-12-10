"""Run by test_pipeline.test_master_size_pipeline_memory in its own process: the pipeline path (cut_stack with hidden
paint, then a skinned mesh, weights and overlaps for every part) on the made-up figure at master size. Prints the
peak RSS (ru_maxrss), times, and the sizes an estimate at more parts is built from."""
import json
import os
import resource
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import cut  # noqa: E402
import pipeline  # noqa: E402
import skeleton  # noqa: E402
import synth  # noqa: E402

W, H = int(sys.argv[1]), int(sys.argv[2])
rss = lambda: resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024
t0 = time.time()
base, lab, names, crops = synth.big_figure(W, H, paint=True)
paint = {n: cut.Crop(x0, y0, a, (W, H)) for n, (x0, y0, a) in crops.items()}
fixed = base.nbytes + lab.nbytes
t1 = time.time()
layers, rep = pipeline.cut_stack(base, lab, names, synth.BG, paint)
t2 = time.time()
# every layer (cut, then merged with its hidden paint) must still be a Crop: a frame-sized layer would not show in
# RSS (np.zeros pages that are never touched cost nothing), so check the types and the bytes, not only the peak
not_crops = [n for n, L in layers.items() if not isinstance(L, cut.Crop)]
if not_crops:
    raise SystemExit('layers are not Crops: %s' % not_crops)
from scipy import ndimage  # noqa: E402
objs = ndimage.find_objects(lab + 1, max_label=len(names))
g = rep['split']['halo_dist'] + 1
crop_total = 0
for i, n in enumerate(names):
    sl = objs[i]
    y0, y1, x0, x1 = sl[0].start - g, sl[0].stop + g, sl[1].start - g, sl[1].stop + g
    px0, py0, px1, py1 = paint[n].box()
    crop_total += (max(y1, py1) - min(y0, py0)) * (max(x1, px1) - min(x0, px0)) * 4
layer_bytes_now = sum(L.rgba.nbytes for L in layers.values())
if layer_bytes_now > 1.5 * crop_total:
    raise SystemExit('layer bytes %d are over 1.5 x the crop total %d' % (layer_bytes_now, crop_total))
bone_of = {p[0]: p[1] for p in synth.PARTS}
piv = synth.big_pivots(W, H)
ref = dict(name='big', md5='0' * 32)
n_tri = 0
for i, n in enumerate(names):
    p = pipeline.make_piece('skin.' + n, layers[n], bone_of[n], 100 + i, 'skin', piv, dict(skeleton.BODY), (W, H), ref,
                            cell=64, joint_cell=16, joint_radius=200, blend_radius=80)
    n_tri += len(p['mesh']['tri'])
t3 = time.time()
layer_bytes = sum(L.rgba.nbytes for L in layers.values())
paint_bytes = sum(L.rgba.nbytes for L in paint.values())
print(json.dumps(dict(frame=[W, H], parts=len(names), gate=rep['gate']['ok'], halo_dist=rep['split']['halo_dist'],
                      hidden_px=sum(v['hidden_px'] for v in rep['hidden'].values()), triangles=n_tri,
                      make_s=round(t1 - t0, 1), cut_stack_s=round(t2 - t1, 1), meshes_s=round(t3 - t2, 1),
                      frame_maps_mb=round(fixed / 1e6, 1), layer_crops_mb=round(layer_bytes / 1e6, 1),
                      paint_crops_mb=round(paint_bytes / 1e6, 1), crop_total_mb=round(crop_total / 1e6, 1),
                      all_crops=True, peak_rss_gb=round(rss() / 1e9, 2))))
