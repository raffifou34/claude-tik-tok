"""Smooth the FR->EN video time map: playback speed varies gently instead of jumping per sentence."""
import json, sys
import numpy as np

D = sys.argv[1]; SIGMA = float(sys.argv[2]) if len(sys.argv) > 2 else 1.2
FPS = 30
anchors = np.array(json.load(open(f"{D}/timemap.json")))
total = anchors[-1, 0]; src_end = anchors[-1, 1]
t = np.arange(0, total, 1 / FPS)
v_strict = np.interp(t, anchors[:, 0], anchors[:, 1])
speed = np.gradient(v_strict, 1 / FPS)
k = np.arange(-4 * SIGMA, 4 * SIGMA + 1e-9, 1 / FPS); g = np.exp(-0.5 * (k / SIGMA) ** 2); g /= g.sum()
pad = len(k) // 2
sp = np.convolve(np.pad(speed, pad, mode="edge"), g, mode="valid")[:len(t)]
sp = np.clip(sp, 0.55, 1.1)
v = np.concatenate([[0], np.cumsum(sp[:-1]) / FPS])
v *= (src_end - 1 / FPS) / v[-1]  # land exactly on the last source frame
drift = [round(float(np.interp(f, t, v) - e), 2) for f, e in anchors[:-1]]
print("speed range", round(sp.min(), 2), round(sp.max(), 2), " (1/speed = slow-down x", round(1 / sp.min(), 2), ")")
print("visual drift at each sentence start (s, + = image ahead of voice):", drift)
json.dump([round(float(x), 4) for x in v], open(f"{D}/timemap_frames.json", "w"))
