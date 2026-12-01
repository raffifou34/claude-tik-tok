"""Tighten the FR voice, then build a FR->EN video time map so every shot stays on its sentence."""
import json, subprocess, sys
import numpy as np, soundfile as sf

D = sys.argv[1]
TEMPO = float(sys.argv[2]) if len(sys.argv) > 2 else 1.18
SR = 44100
SCRIPT = """Ton père a 82 ans.
Il ne peut plus vivre seul.
Il y a des années, il t'a fait promettre quelque chose.
« Ne me mets jamais dans un EHPAD. »
Tu as dit oui.
C'était facile à dire.
Aujourd'hui, tu as 40 ans.
Deux enfants.
Un crédit immobilier.
Un travail qui a besoin de toi chaque jour.
Hier soir, il est tombé dans la cuisine.
Le médecin dit qu'il lui faut quelqu'un, jour et nuit.
Tu pourrais le prendre chez toi.
Tu tiendrais ta promesse.
Il resterait en famille.
Mais tu serais debout toutes les nuits.
Ta femme est déjà épuisée.
Tes enfants ne te voient presque plus.
Ou tu pourrais le placer dans un EHPAD, avec des infirmières.
Un jardin.
Quelqu'un qui veille toute la nuit.
Mais tu aurais rompu ta promesse.
Et il le saurait.
Tenir ta promesse.
Ou protéger ta famille.""".split("\n")

en = json.load(open(f"{D}/words.json"))
def sentences(words, merge_after=()):
    out, cur = [], []
    for x in words:
        cur.append(x)
        if x[2][-1:] in ".?!":
            out.append(cur); cur = []
    if cur: out.append(cur)
    return out
en_s = sentences(en)
fr_s = sentences(json.load(open(f"{D}/words_fr_raw.json")))
# whisper split "…dans un EHPAD. Avec des infirmières." in two: merge back
for i, s in enumerate(fr_s):
    if s[-1][2].lower().startswith("épad") or "ehpad" in s[-1][2].lower():
        if i + 1 < len(fr_s) and fr_s[i + 1][0][2].lower().startswith("avec"):
            fr_s[i] = s + fr_s.pop(i + 1); break
assert len(en_s) == len(fr_s) == len(SCRIPT), (len(en_s), len(fr_s), len(SCRIPT))

subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{D}/voice_fr_raw.mp3", "-af", f"rubberband=tempo={TEMPO}:transients=mixed:detector=soft:formant=preserved:pitchq=quality:window=standard",
                "-ac", "1", "-ar", str(SR), f"{D}/vfr_fast.wav"], check=True)
a, _ = sf.read(f"{D}/vfr_fast.wav")
out = np.zeros(int(90 * SR))
cursor = 0.0; anchors = []; words = []
for i, (sw, text) in enumerate(zip(fr_s, SCRIPT)):
    s0 = max(sw[0][0] / TEMPO - 0.05, 0); s1 = sw[-1][1] / TEMPO + 0.10
    if i == 0:
        place = 0.0
    else:
        en_gap = en_s[i][0][0] - en_s[i - 1][-1][1]
        place = cursor + max(0.2, min(en_gap * 0.9, 0.45))
    seg = a[int(s0 * SR):int(s1 * SR)].copy(); f = int(0.015 * SR)
    seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
    out[int(place * SR):int(place * SR) + len(seg)] += seg
    shift = place - s0; cursor = place + (s1 - s0)
    anchors.append([round(place, 3), en_s[i][0][0]])
    toks = text.split(); wt = [(x[0] / TEMPO + shift, x[1] / TEMPO + shift) for x in sw]
    if len(toks) != len(wt):
        t0, t1 = wt[0][0], wt[-1][1]; L = [len(t) + 1 for t in toks]; tot = sum(L); acc = 0; wt = []
        for l in L:
            wt.append((t0 + (t1 - t0) * acc / tot, t0 + (t1 - t0) * (acc + l) / tot)); acc += l
    for (b, e), t in zip(wt, toks):
        words.append([round(b, 3), round(e, 3), t])
SRC_DUR = 1062 / 30
tail = SRC_DUR - en_s[-1][-1][1]
total = round(cursor + max(tail, 1.6), 3)
anchors.append([total, SRC_DUR])
sf.write(f"{D}/voice_fr.wav", out[:int(total * SR)], SR)
# attach lone guillemets to their neighbours
cw = []
for x in words:
    if cw and cw[-1][2] == "«":
        cw[-1] = [cw[-1][0], x[1], "« " + x[2]]; continue
    if x[2] == "»" and cw:
        cw[-1][2] += " »"; continue
    cw.append(x)
json.dump(cw, open(f"{D}/words_fr.json", "w"), ensure_ascii=False)
json.dump(anchors, open(f"{D}/timemap.json", "w"))
for i in range(len(anchors) - 1):
    (f0, e0), (f1, e1) = anchors[i], anchors[i + 1]
    print(f"{i:2d} FR {f0:5.2f}  EN {e0:5.2f}  slow x{(f1 - f0) / max(e1 - e0, 1e-3):.2f}  {SCRIPT[i] if i < len(SCRIPT) else ''}")
print("total", total)
