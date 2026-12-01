#!/usr/bin/env python3
"""Étape 2 — repérer tous les textes incrustés (sous-titres + décor) par OCR, 1 image sur 3.

    python3 -I tools/traduction/2_reperer_soustitres.py <dossier>      # ~6–14 min sur CPU

Sortie : <dossier>/ocr.json  {index_image: [[x0, y0, x1, y1, "texte", confiance], ...]}
Coordonnées en pixels de la vidéo source. Les vidéos > 700 px de large sont lues à mi-résolution
(2× plus rapide, précision suffisante).
"""
import json, sys
import cv2, easyocr

D = sys.argv[1]
r = easyocr.Reader(["en"], gpu=False, verbose=False)
cap = cv2.VideoCapture(f"{D}/video.mp4"); out = {}; i = 0
while True:
    ok, f = cap.read()
    if not ok: break
    if i % 3 == 0:
        k = 0.5 if f.shape[1] > 700 else 1.0
        g = cv2.resize(f, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if k != 1 else f
        boxes = []
        for box, text, conf in r.readtext(g, mag_ratio=1.0):
            if conf < 0.25: continue
            xs = [p[0] / k for p in box]; ys = [p[1] / k for p in box]
            boxes.append([int(min(xs)), int(min(ys)), int(max(xs)), int(max(ys)), text, round(float(conf), 2)])
        out[i] = boxes
    i += 1
json.dump(out, open(f"{D}/ocr.json", "w"))
print("images", i)
