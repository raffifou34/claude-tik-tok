#!/usr/bin/env python3
"""Étape 5a (optionnelle, recommandée si l'effacement laisse des taches) — effacer les sous-titres anglais avec le
VRAI décor pris dans les images voisines, au lieu de le « deviner » (inpainting).

    python3 -I tools/traduction/2b_effacer_temporel.py <dossier>        # -> video_clean.mp4 (sans perte)

Pour chaque tache à effacer (masque calculé exactement comme 5_montage.py, config.json compris) :
  1. on cherche l'image voisine la plus proche (±45 images) où cette zone n'est PAS couverte par un sous-titre ;
  2. on la recale sur l'image courante (mouvement de caméra : transformation affine ECC, hors zones de texte) ;
  3. on vérifie que l'anneau autour de la tache colle (écart moyen < 6/255) : sinon (personnage qui bouge,
     changement de plan) on essaie l'image suivante ;
  4. à défaut, on garde l'inpainting classique pour cette tache.
5_montage.py utilise ensuite automatiquement video_clean.mp4 s'il existe (supprimer le fichier pour revenir).
"""
import os, runpy, subprocess, sys
import cv2, numpy as np

D = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.argv = ["5_montage.py", D]
g = runpy.run_path(os.path.join(HERE, "5_montage.py"), run_name="module")
W, H, N, FPS = g["W"], g["H"], g["NSRC"], g["FPS"]

cap = cv2.VideoCapture(f"{D}/video.mp4"); F = []
while len(F) < N:
    ok, f = cap.read()
    if not ok: break
    F.append(f)
N = len(F)

# 1. masks + classic inpaint result (fallback), frames in order (label logic is stateful)
M = [None] * N; FALLBACK = [None] * N
for s in range(N):
    g["LAST_MASK"].clear(); f = F[s].copy()
    g["erase_captions"](f, s)
    if "m" in g["LAST_MASK"]:
        full = np.zeros((H, W), np.uint8); y0 = g["LAST_MASK"]["y0"]; m = g["LAST_MASK"]["m"]
        full[y0:y0 + m.shape[0]] = m
        M[s] = cv2.dilate(full, np.ones((5, 5), np.uint8)); FALLBACK[s] = f
print(f"{sum(m is not None for m in M)} images avec sous-titre à effacer")

SC = 0.25
small = [cv2.cvtColor(cv2.resize(f, None, fx=SC, fy=SC, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) for f in F]
def free(t):  # pixels usable in frame t (not covered by a caption)
    return np.ones((H, W), np.uint8) * 255 if M[t] is None else 255 - M[t]

_warp = {}
def warp_to(s, t):
    """Affine map from frame t to frame s (full-res 2x3), or None."""
    if (s, t) in _warp: return _warp[(s, t)]
    w = np.eye(2, 3, dtype=np.float32)
    msk = cv2.resize(cv2.erode(cv2.bitwise_and(free(s), free(t)), np.ones((9, 9), np.uint8)), None, fx=SC, fy=SC,
                     interpolation=cv2.INTER_NEAREST)
    try:
        _, w = cv2.findTransformECC(small[s], small[t], w, cv2.MOTION_AFFINE,
                                    (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 30, 1e-4), msk, 1)
        w = w.copy(); w[:, 2] /= SC
    except cv2.error:
        w = None
    _warp[(s, t)] = w
    return w

out = []; n_tmp = n_inp = 0; px_left = []
for s in range(N):
    if M[s] is None: out.append(F[s]); continue
    res = FALLBACK[s].copy()
    groups = cv2.dilate(M[s], np.ones((15, 15), np.uint8))
    n, lab = cv2.connectedComponents(groups)
    todo = []
    for c in range(1, n):
        comp = ((lab == c) & (M[s] > 0)).astype(np.uint8) * 255
        ring = cv2.subtract(cv2.dilate(comp, np.ones((13, 13), np.uint8)), cv2.dilate(comp, np.ones((5, 5), np.uint8)))
        ring = cv2.bitwise_and(ring, free(s))
        todo.append((comp, ring))
    done = [False] * len(todo)
    for d in range(1, 61):
        if all(done): break
        for t in (s - d, s + d):
            if t < 0 or t >= N or all(done): continue
            w = None
            for i, (comp, ring) in enumerate(todo):
                if done[i]: continue
                if w is None:  # static camera first (no alignment needed), else ECC affine
                    still = np.abs(small[s].astype(int) - small[t].astype(int))[cv2.resize(cv2.bitwise_and(free(s), free(t)), small[s].shape[::-1], interpolation=cv2.INTER_NEAREST) > 0].mean() < 2.5
                    if still:
                        w = np.eye(2, 3, dtype=np.float32); wf = F[t]; wfree = free(t)
                    else:
                        w = warp_to(s, t)
                        if w is None: break
                        wf = cv2.warpAffine(F[t], w, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
                        wfree = cv2.warpAffine(free(t), w, (W, H), flags=cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP, borderValue=0)
                rp = ring > 0
                if rp.sum() < 20: continue
                diff = np.abs(wf[rp].astype(int) - F[s][rp].astype(int)).mean(1)
                if diff.mean() > 6 or np.percentile(diff, 90) > 18: continue  # background moved / other shot
                take = (comp > 0) & (wfree >= 128)  # the part of the stain visible in frame t (piece by piece)
                res[take] = wf[take]; comp[take] = 0; todo[i] = (comp, ring)
                if not comp.any(): done[i] = True
    n_tmp += sum(done); n_inp += len(done) - sum(done)
    left = sum(int((c > 0).sum()) for c, _ in todo); px_left.append(left)
    out.append(res)
    if s % 50 == 0: print(f"image {s}/{N} : {n_tmp} taches remplies par le décor voisin, {n_inp} par inpainting", flush=True)

print(f"total : {n_tmp} taches remplies par le décor réel, {n_inp} en inpainting classique")
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                        "-i", "-", "-c:v", "libx264", "-qp", "0", "-preset", "veryfast", "-pix_fmt", "yuv444p",
                        f"{D}/video_clean.mp4"], stdin=subprocess.PIPE)
for f in out: enc.stdin.write(f.tobytes())
enc.stdin.close(); enc.wait(); print("video_clean.mp4 OK")
