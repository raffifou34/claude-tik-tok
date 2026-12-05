#!/usr/bin/env python3
"""Étape 2 bis (quand easyocr/torch ne peuvent pas être téléchargés) : repère les sous-titres EN
(lettres blanches épaisses à contour sombre) sans OCR. Usage : 2_reperer_sans_ocr.py <dossier> <image_de_bascule>
Bandes verticales codées pour une source 576×1024 : à adapter. Config : "keep_solid": false (lettres grasses en basse déf)."""
# Détecteur de sous-titres incrustés (lettres blanches épaisses à contour sombre), remplace easyocr indisponible.
# Sortie au format ocr.json : seules les lignes de sous-titres, texte "CAP".
import cv2, json, sys, itertools, numpy as np
_ID = itertools.count()  # libellés uniques : 5_montage recolle les boîtes dont le texte se termine pareil
D = sys.argv[1]; SPLIT = int(sys.argv[2])  # image où les sous-titres montent (écran partagé)
BANDS = [tuple(map(int, b.split(":"))) for b in sys.argv[3].split(",")] if len(sys.argv) > 3 else None  # "y0:y1,..." bandes fixes
def detect(f, i):
    if BANDS: return [b for y0, y1 in BANDS for b in detect_band(f, y0, y1)]
    y0, y1 = (620, 730) if i < SPLIT else (430, 540)
    return detect_band(f, y0, y1)
def detect_band(f, y0, y1):
    band = f[y0:y1]; mn = band.min(2); mx = band.max(2).astype(int)
    white = ((mn > 200) & (mx - mn < 40)).astype(np.uint8)
    dark = (mx < 90).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(white)
    keep = np.zeros_like(white)
    for c in range(1, n):
        x, y, w, h, a = st[c]
        if a < 25 or h < 12 or h > 60 or w > 90: continue
        comp = (lab[max(y-4,0):y+h+4, max(x-4,0):x+w+4] == c).astype(np.uint8)
        ring = cv2.dilate(comp, np.ones((7, 7), np.uint8)) - comp
        d = dark[max(y-4,0):y+h+4, max(x-4,0):x+w+4]
        if ring.sum() and (d * ring).sum() / ring.sum() > 0.45: keep[lab == c] = 1
    g = cv2.dilate(keep, cv2.getStructuringElement(cv2.MORPH_RECT, (31, 15)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(g)
    boxes = []
    for c in range(1, n):
        x, y, w, h, a = st[c]
        sub = keep[y:y+h, x:x+w]
        if sub.sum() < 300: continue
        ys, xs = np.nonzero(sub)
        bx = [x + xs.min(), y0 + y + ys.min(), x + xs.max(), y0 + y + ys.max()]
        if bx[3] - bx[1] < 22: continue
        if abs((bx[0] + bx[2]) / 2 - 288) > 120: continue
        boxes.append([int(v) for v in bx] + [f"C{next(_ID)}", 0.9])
    return boxes
cap = cv2.VideoCapture(f"{D}/video.mp4"); out = {}; i = 0
while True:
    ok, f = cap.read()
    if not ok: break
    if i % 3 == 0: out[i] = detect(f, i)
    i += 1
json.dump(out, open(f"{D}/ocr.json", "w"))
print("images", i)
