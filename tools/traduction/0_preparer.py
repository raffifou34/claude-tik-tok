#!/usr/bin/env python3
"""Étape 0 — préparer un dossier de travail à partir d'une vidéo source.

    python3 -I tools/traduction/0_preparer.py <video.mp4> <dossier>

Produit dans <dossier> :
    video.mp4         copie de la source
    orig.wav          audio stéréo 44,1 kHz
    words.json        transcription anglaise mot à mot [[début, fin, "mot"], ...]
    en_sentences.txt  une phrase anglaise par ligne, avec son minutage
    sheet.png         planche contact (1 image/s) pour repérer scènes, textes du décor, écran de fin
    info.json         largeur, hauteur, fps, nombre d'images, durée
"""
import json, os, shutil, subprocess, sys, wave
import numpy as np

src, D = sys.argv[1], sys.argv[2]
os.makedirs(D, exist_ok=True)
shutil.copy(src, f"{D}/video.mp4")
probe = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames",
    "-show_entries", "stream=width,height,r_frame_rate,nb_read_frames:format=duration", "-of", "json", f"{D}/video.mp4"]))
st = probe["streams"][0]; num, den = map(int, st["r_frame_rate"].split("/"))
info = dict(width=st["width"], height=st["height"], fps=num / den, frames=int(st["nb_read_frames"]),
            duration=float(probe["format"]["duration"]))
json.dump(info, open(f"{D}/info.json", "w"), indent=1)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{D}/video.mp4", "-vn", "-ac", "2", "-ar", "44100", f"{D}/orig.wav"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{D}/video.mp4", "-ac", "1", "-ar", "16000", f"{D}/.a16.wav"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{D}/video.mp4", "-vf", "fps=1,scale=160:-1,tile=10x6",
                "-frames:v", "1", f"{D}/sheet.png"], check=True)

from faster_whisper import WhisperModel
a = np.frombuffer(wave.open(f"{D}/.a16.wav").readframes(10**9), np.int16).astype(np.float32) / 32768
segs, _ = WhisperModel("small", compute_type="int8").transcribe(a, language="en", word_timestamps=True)
words = [[round(w.start, 3), round(w.end, 3), w.word.strip()] for s in segs for w in s.words]
json.dump(words, open(f"{D}/words.json", "w"))
lines, cur = [], []
for w in words:
    cur.append(w)
    if w[2][-1:] in ".?!":
        lines.append(cur); cur = []
if cur: lines.append(cur)
with open(f"{D}/en_sentences.txt", "w") as f:
    for i, l in enumerate(lines):
        f.write(f"{i:02d}  {l[0][0]:6.2f}-{l[-1][1]:6.2f}  {' '.join(x[2] for x in l)}\n")
print(json.dumps(info))
print(open(f"{D}/en_sentences.txt").read())
print(f"{len(words)} mots, {len(lines)} phrases. Écris script_fr.txt avec EXACTEMENT {len(lines)} lignes (une par phrase).")
