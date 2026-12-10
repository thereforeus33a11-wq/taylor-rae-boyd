import numpy as np
from math import gcd
from scipy.signal import resample_poly
def resample(a, orig_sr, target_sr):
    k = gcd(int(orig_sr), int(target_sr)); return resample_poly(a, target_sr // k, orig_sr // k).astype('float32')
