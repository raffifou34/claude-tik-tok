#!/usr/bin/env python3
"""Étape 3a (optionnelle) — raccourcir les longues pauses d'une prise SANS toucher au son de la voix.

    python3 -I tools/traduction/resserrer_pauses.py <dossier> [silence_max=0.5] [seuil_dB]

seuil_dB (ex. -60) : pour une prise du site sans silence numérique ; le souffle (-35/-25 dB) reste au-dessus.

Les balises d'émotion d'eleven_v3 ([sighs], [pause], [thoughtful]…) rendent la lecture plus humaine mais
ajoutent ~1–1,6 s de pause par balise, presque entièrement du silence numérique (≈ -85 dB). On ne retire que
ce silence pur (trames < fond + 6 dB), en gardant au moins `silence_max` s de silence dans chaque pause ;
soupirs, souffles et fins de mots ne sont jamais touchés. Raccords en fondu de 10 ms dans le silence.

Entrées : voice_fr_raw.mp3, words_fr_raw.json (transcription mot à mot, créée par 3_caler_voix si absente)
Sorties : voice_fr_raw.wav (utilisé ensuite par 3_caler_voix à la place du mp3), words_fr_raw.json recalé
          (l'original est gardé dans words_fr_raw.orig.json)
"""
import json, os, shutil, subprocess, sys
import numpy as np, soundfile as sf

D = sys.argv[1]; KEEP = float(sys.argv[2]) if len(sys.argv) > 2 else 0.5
THR = float(sys.argv[3]) if len(sys.argv) > 3 else None  # seuil absolu en dB (ex. -60) ; défaut fond + 6 dB
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{D}/voice_fr_raw.mp3", "-ac", "1", "-ar", "44100", f"{D}/.raw44.wav"], check=True)
y, sr = sf.read(f"{D}/.raw44.wav")
hop = sr // 100
lv = 20 * np.log10(np.sqrt((y[:len(y) // hop * hop].reshape(-1, hop) ** 2).mean(1)) + 1e-12)
floor = np.percentile(lv, 10); quiet = lv < (THR if THR is not None else floor + 6)

_wj = f"{D}/words_fr_raw.orig.json" if os.path.exists(f"{D}/words_fr_raw.orig.json") else f"{D}/words_fr_raw.json"
_w = json.load(open(_wj)) if os.path.exists(_wj) else []
GAPS = [(a[1], b[0]) for a, b in zip(_w, _w[1:]) if b[0] - a[1] > 0.3]
cuts = []  # (start_s, end_s) of pure silence to remove
i = 0
while i < len(quiet):
    if quiet[i]:
        j = i
        while j < len(quiet) and quiet[j]: j += 1
        run = (j - i) / 100
        keep = KEEP
        for a0, a1 in GAPS:  # a pause that is pure silence (no breath) is a deliberate beat: keep >= 0.4 s of it
            if min(j / 100, a1) - max(i / 100, a0) >= 0.8 * (a1 - a0): keep = max(KEEP, 0.4)  # run covers the word gap
        if run > keep + 0.05 and i > 0 and j < len(quiet):  # never trim the very start/end
            excess = run - keep
            mid = (i + j) / 200
            cuts.append((mid - excess / 2, mid + excess / 2))
        i = j
    else:
        i += 1

xf = int(0.01 * sr); pieces = []; pos = 0
for a, b in cuts:
    a_i, b_i = int(a * sr), int(b * sr)
    seg = y[pos:a_i].copy()
    if pieces and xf < len(seg):
        seg[:xf] = seg[:xf] * np.linspace(0, 1, xf) + pieces[-1][-xf:] * np.linspace(1, 0, xf); pieces[-1] = pieces[-1][:-xf]
    pieces.append(seg); pos = b_i
tail = y[pos:].copy()
if pieces and xf < len(tail):
    tail[:xf] = tail[:xf] * np.linspace(0, 1, xf) + pieces[-1][-xf:] * np.linspace(1, 0, xf); pieces[-1] = pieces[-1][:-xf]
out = np.concatenate(pieces + [tail])
sf.write(f"{D}/voice_fr_raw.wav", out, sr)

removed = sum(b - a for a, b in cuts)
def remap(t):
    return t - sum(min(max(t - a, 0), b - a) for a, b in cuts)
if os.path.exists(f"{D}/words_fr_raw.json"):
    if not os.path.exists(f"{D}/words_fr_raw.orig.json"): shutil.copy(f"{D}/words_fr_raw.json", f"{D}/words_fr_raw.orig.json")
    w = json.load(open(f"{D}/words_fr_raw.orig.json"))
    json.dump([[round(remap(a), 3), round(remap(b), 3), t] for a, b, t in w], open(f"{D}/words_fr_raw.json", "w"), ensure_ascii=False)
print(f"{len(cuts)} pauses raccourcies, {removed:.1f} s de silence pur retiré : {len(y) / sr:.1f} s -> {len(out) / sr:.1f} s")
