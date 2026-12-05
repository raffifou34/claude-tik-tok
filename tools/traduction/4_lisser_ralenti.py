#!/usr/bin/env python3
"""Étape 4 — courbe de vitesse de l'image, lissée (pas d'à-coups de caméra).

    python3 -I tools/traduction/4_lisser_ralenti.py <dossier> [sigma=2.0] [accel_max=1.1]

Entrée : timemap.json (étape 3)  Sortie : timemap_frames.json (temps source pour chaque image de sortie)
Vise : décalage image/voix < 0,3 s à chaque début de phrase. Si plus, baisser sigma (1,2–1,5).
accel_max : vitesse d'image max (1,1 par défaut) ; 1,3 si la voix FR va plus vite que l'EN ([fast-paced]).
Jamais d'interpolation d'images (minterpolate) : fantômes sur le dessin animé — on répète des images.
"""
import json, os, sys
import numpy as np

D = sys.argv[1]; SIGMA = float(sys.argv[2]) if len(sys.argv) > 2 else 2.0
VMAX = float(sys.argv[3]) if len(sys.argv) > 3 else 1.1
FPS = json.load(open(f"{D}/info.json"))["fps"]
anchors = np.array(json.load(open(f"{D}/timemap.json")))
total, src_end = anchors[-1]
t = np.arange(0, total, 1 / FPS)
speed = np.gradient(np.interp(t, anchors[:, 0], anchors[:, 1]), 1 / FPS)
k = np.arange(-4 * SIGMA, 4 * SIGMA + 1e-9, 1 / FPS); g = np.exp(-0.5 * (k / SIGMA) ** 2); g /= g.sum()
sp = np.clip(np.convolve(np.pad(speed, len(k) // 2, mode="edge"), g, mode="valid")[:len(t)], 1 / float(os.environ.get("RALENTI_MAX", "1.82")), VMAX)
v = np.concatenate([[0], np.cumsum(sp[:-1]) / FPS]); v *= (src_end - 1 / FPS) / v[-1]
drift = [round(float(np.interp(f, t, v) - e), 2) for f, e in anchors[:-1]]
print(f"accéléré max x{sp.max():.2f}, ralenti max x{1 / sp.min():.2f}, moyen x{total / src_end:.2f}; décalage max {max(map(abs, drift)):.2f} s")
json.dump([round(float(x), 4) for x in v], open(f"{D}/timemap_frames.json", "w"))
