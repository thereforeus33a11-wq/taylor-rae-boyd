"""Trial D: run Real-CUGAN pro conservative 2x and waifu2x swin art 2x on a padded window (CPU, onnxruntime).
Same runner as trial A (reflect pad 32 px inside the model call, cut back exactly)."""
import time, numpy as np, onnxruntime as ort
ort.set_default_logger_severity(3)
M = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/models/'
MODELS = {'cugan': 'cugan_pro_conservative_2x.onnx', 'swin': 'w2x_swin_art_2x.onnx'}
_S = {}

def run(tag, x8, P=32):
    mf = MODELS[tag]
    if mf not in _S:
        so = ort.SessionOptions(); so.intra_op_num_threads = 4
        _S[mf] = ort.InferenceSession(M + mf, so, providers=['CPUExecutionProvider'])
    s = _S[mf]; inp = s.get_inputs()
    x = x8.astype(np.float32) / 255.; H, W = x.shape[:2]
    eh = (-(H + 2 * P)) % 4; ew = (-(W + 2 * P)) % 4
    xp = np.pad(x, ((P, P + eh), (P, P + ew), (0, 0)), mode='reflect'); Hp, Wp = xp.shape[:2]
    feed = {inp[0].name: xp.transpose(2, 0, 1)[None]}
    if len(inp) > 1: feed[inp[1].name] = np.array(1.0, np.float32)
    t0 = time.time(); y = s.run(None, feed)[0][0].transpose(1, 2, 0); dt = time.time() - t0
    oy = (2 * Hp - y.shape[0]) // 2; ox = (2 * Wp - y.shape[1]) // 2
    y = y[2 * P - oy:2 * P - oy + 2 * H, 2 * P - ox:2 * P - ox + 2 * W]
    if y.max() <= 1.5: y = y * 255
    return np.clip(y, 0, 255).astype(np.float32), dt
