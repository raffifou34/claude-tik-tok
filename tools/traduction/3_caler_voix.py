#!/usr/bin/env python3
"""Étape 3 — resserrer la voix FR et la caler phrase par phrase sur les phrases anglaises.

    python3 -I tools/traduction/3_caler_voix.py <dossier> [tempo=1.18]

Entrées : voice_fr_raw.mp3 (une seule prise ElevenLabs), script_fr.txt (1 ligne = 1 phrase EN),
          words.json (EN), info.json
Fait   : transcrit la voix FR (words_fr_raw.json, si absent), l'accélère avec Rubber Band
         (timbre préservé), place chaque phrase après la précédente avec une pause = 90 % de la pause
         anglaise (bornée 0,20–0,45 s).
Sorties: voice_fr.wav, words_fr.json (texte EXACT du script + minutage), timemap.json
         (ancres [temps_FR, temps_EN] = début de chaque phrase → sert au ralenti de l'image)
Affiche le ralenti local nécessaire par phrase : au-delà de ~1,4× partout, augmenter le tempo
(max ~1,22) ou raccourcir le texte FR.
"""
import json, os, subprocess, sys, wave
import numpy as np, soundfile as sf

D = sys.argv[1]; TEMPO = float(sys.argv[2]) if len(sys.argv) > 2 else 1.18
SR = 44100
SCRIPT = [l.strip() for l in open(f"{D}/script_fr.txt", encoding="utf-8") if l.strip()]
info = json.load(open(f"{D}/info.json"))

def sentences(words):
    out, cur = [], []
    for x in words:
        cur.append(x)
        if x[2][-1:] in ".?!": out.append(cur); cur = []
    if cur: out.append(cur)
    return out

if not os.path.exists(f"{D}/words_fr_raw.json"):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{D}/voice_fr_raw.mp3", "-ac", "1", "-ar", "16000", f"{D}/.vfr16.wav"], check=True)
    from faster_whisper import WhisperModel
    a = np.frombuffer(wave.open(f"{D}/.vfr16.wav").readframes(10**9), np.int16).astype(np.float32) / 32768
    segs, _ = WhisperModel("small", compute_type="int8").transcribe(a, language="fr", word_timestamps=True)
    json.dump([[round(w.start, 3), round(w.end, 3), w.word.strip()] for s in segs for w in s.words],
              open(f"{D}/words_fr_raw.json", "w"), ensure_ascii=False)

en_s = sentences(json.load(open(f"{D}/words.json")))
fr_words = json.load(open(f"{D}/words_fr_raw.json"))
assert len(en_s) == len(SCRIPT), f"script_fr.txt a {len(SCRIPT)} lignes, l'anglais {len(en_s)} phrases"

# Re-split the FR whisper words into the script's sentences. Whisper sometimes adds or drops a full stop,
# so choose the n-1 cut points by dynamic programming: candidates are words after a .?!» or a pause
# >= 0.25 s; cost = distance to the expected position (by character share) + penalty if no punctuation.
nW, nS = len(fr_words), len(SCRIPT)
chars = np.cumsum([len(s) for s in SCRIPT]); expect = chars[:-1] / chars[-1] * nW
wchars = np.cumsum([len(w[2]) + 1 for w in fr_words]); wpos = wchars / wchars[-1] * nW  # char-based word position
cand = [k for k in range(1, nW) if fr_words[k - 1][2][-1:] in ".?!»" or fr_words[k][0] - fr_words[k - 1][1] >= 0.25]
def cost(i, k):
    return (wpos[k - 1] - expect[i]) ** 2 + (0 if fr_words[k - 1][2][-1:] in ".?!»" else 6.0)
INF = 1e18; best = [[INF] * len(cand) for _ in range(nS - 1)]; prev = [[-1] * len(cand) for _ in range(nS - 1)]
for j, k in enumerate(cand): best[0][j] = cost(0, k)
for i in range(1, nS - 1):
    for j, k in enumerate(cand):
        for jj in range(j):
            if best[i - 1][jj] + cost(i, k) < best[i][j]: best[i][j] = best[i - 1][jj] + cost(i, k); prev[i][j] = jj
j = int(np.argmin(best[nS - 2])); cuts = []
for i in range(nS - 2, -1, -1): cuts.append(cand[j]); j = prev[i][j]
bounds = [0] + cuts[::-1] + [nW]
fr_s = [fr_words[bounds[i]:bounds[i + 1]] for i in range(len(SCRIPT))]

subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{D}/voice_fr_raw.mp3", "-af",
                f"rubberband=tempo={TEMPO}:transients=mixed:detector=soft:formant=preserved:pitchq=quality",
                "-ac", "1", "-ar", str(SR), f"{D}/.vfr_fast.wav"], check=True)
a, _ = sf.read(f"{D}/.vfr_fast.wav")
out = np.zeros(int((info["duration"] * 2 + 30) * SR))
cursor = 0.0; anchors = []; words = []
for i, (sw, text) in enumerate(zip(fr_s, SCRIPT)):
    s0 = max(sw[0][0] / TEMPO - 0.05, 0); s1 = sw[-1][1] / TEMPO + 0.10
    place = 0.0 if i == 0 else cursor + max(0.2, min((en_s[i][0][0] - en_s[i - 1][-1][1]) * 0.9, 0.45))
    seg = a[int(s0 * SR):int(s1 * SR)].copy(); f = int(0.015 * SR)
    seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
    out[int(place * SR):int(place * SR) + len(seg)] += seg
    shift = place - s0; cursor = place + (s1 - s0)
    anchors.append([round(place, 3), en_s[i][0][0]])
    toks = text.split(); wt = [(x[0] / TEMPO + shift, x[1] / TEMPO + shift) for x in sw]
    if len(toks) != len(wt):  # distribute the script tokens over the sentence by character length
        t0, t1 = wt[0][0], wt[-1][1]; L = [len(t) + 1 for t in toks]; tot = sum(L); acc = 0; wt = []
        for l in L:
            wt.append((t0 + (t1 - t0) * acc / tot, t0 + (t1 - t0) * (acc + l) / tot)); acc += l
    words += [[round(b, 3), round(e, 3), t] for (b, e), t in zip(wt, toks)]
tail = info["duration"] - en_s[-1][-1][1]
total = round(cursor + max(tail, 1.6), 3)
anchors.append([total, info["frames"] / info["fps"]])
sf.write(f"{D}/voice_fr.wav", out[:int(total * SR)], SR)
cw = []  # glue lone « » to their neighbours
for x in words:
    if cw and cw[-1][2] == "«": cw[-1] = [cw[-1][0], x[1], "« " + x[2]]; continue
    if x[2] == "»" and cw: cw[-1][2] += " »"; continue
    cw.append(x)
json.dump(cw, open(f"{D}/words_fr.json", "w"), ensure_ascii=False)
json.dump(anchors, open(f"{D}/timemap.json", "w"))
for i in range(len(anchors) - 1):
    (f0, e0), (f1, e1) = anchors[i], anchors[i + 1]
    print(f"{i:2d} FR {f0:5.2f}  EN {e0:5.2f}  ralenti x{(f1 - f0) / max(e1 - e0, 1e-3):.2f}  {SCRIPT[i]}")
print(f"durée finale {total:.2f} s (source {info['duration']:.2f} s)")
