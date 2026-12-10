"""Run by test_cut.test_master_size_memory in its own process: split and gate the made-up figure at master size and
report peak RSS (ru_maxrss), so the parent can check memory stays O(band + largest part crop)."""
import json
import os
import resource
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import cut  # noqa: E402
import synth  # noqa: E402

W, H = int(sys.argv[1]), int(sys.argv[2])
t0 = time.time()
base, lab, names = synth.big_figure(W, H)
t1 = time.time()
layers, st = cut.split_labels(base, lab, names, synth.BG, crop=True)
t2 = time.time()
g = cut.gate([layers[n] for n in names], synth.BG, base)
t3 = time.time()
print(json.dumps(dict(frame=[W, H], make_s=round(t1 - t0, 1), split_s=round(t2 - t1, 1), gate_s=round(t3 - t2, 1),
                      ok=g['ok'], max_abs_diff=g['float']['max_abs_diff'], stats=st,
                      peak_rss_gb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6, 2))))
