#!/usr/bin/env python3
"""Étape 3 — resserrer la voix FR et la caler phrase par phrase sur les phrases anglaises.

    python3 -I tools/traduction/3_caler_voix.py <dossier> --continu        # RECOMMANDÉ : voix intacte
    python3 -I tools/traduction/3_caler_voix.py <dossier> [tempo=1.18]     # ancien mode : phrases recollées

--continu : la voix ElevenLabs est gardée d'un seul tenant (ni coupe, ni accélération) avec ses pauses et
            respirations naturelles ; c'est l'image qui se cale sur elle (ancres = début de chaque phrase).
            Indispensable en version voix seule : les recollages phrase par phrase s'entendent (fins de mots
            rognées, silences numériques).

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

D = sys.argv[1]; CONTINU = "--continu" in sys.argv
_num = [x for x in sys.argv[2:] if not x.startswith("--")]
TEMPO = float(_num[0]) if _num else (1.0 if CONTINU else 1.18)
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
    segs, _ = WhisperModel("small", compute_type="int8").transcribe(a, language=os.environ.get("LANGUE", "fr"), word_timestamps=True)
    json.dump([[round(w.start, 3), round(w.end, 3), w.word.strip()] for s in segs for w in s.words],
              open(f"{D}/words_fr_raw.json", "w"), ensure_ascii=False)

en_s = sentences(json.load(open(f"{D}/words.json")))
# drop punctuation-only tokens whisper sometimes emits (a lone « or »), keep their mark on the neighbour
fr_words = []
for w in json.load(open(f"{D}/words_fr_raw.json")):
    if any(c.isalnum() for c in w[2]): fr_words.append(w)
    elif fr_words: fr_words[-1] = [fr_words[-1][0], fr_words[-1][1], fr_words[-1][2] + w[2]]
assert len(en_s) == len(SCRIPT), f"script_fr.txt a {len(SCRIPT)} lignes, l'anglais {len(en_s)} phrases"

# Re-split the FR whisper words into the script's sentences by aligning the TEXT (like a diff): each script
# sentence starts at the whisper word matched to its first word. Whisper's punctuation (it often merges short
# sentences into a comma list, or adds/drops a full stop) and its misspellings ("épade" for EHPAD) don't matter.
import difflib, re, unicodedata
def norm_pieces(t):
    t = unicodedata.normalize("NFKD", t.lower()); t = "".join(c for c in t if not unicodedata.combining(c))
    return re.findall(r"[a-z0-9]+", t)
s_tok, s_sent = [], []
for i, line in enumerate(SCRIPT):
    for p in norm_pieces(line): s_tok.append(p); s_sent.append(i)
w_tok, w_idx = [], []
for k, w in enumerate(fr_words):
    for p in norm_pieces(w[2]): w_tok.append(p); w_idx.append(k)
sm = difflib.SequenceMatcher(None, s_tok, w_tok, autojunk=False)
s2w = {}
for blk in sm.get_matching_blocks():
    for d in range(blk.size): s2w[blk.a + d] = w_idx[blk.b + d]
nW, nS = len(fr_words), len(SCRIPT)
starts = []
for i in range(nS):
    toks = [j for j in range(len(s_tok)) if s_sent[j] == i]
    hit = [s2w[j] - (toks.index(j) if False else 0) for j in toks if j in s2w]
    if hit:  # first matched token, shifted back by how many script tokens precede it in the sentence
        j0 = next(j for j in toks if j in s2w); starts.append(max(s2w[j0] - toks.index(j0), 0))
    else:
        starts.append(None)
for i in range(nS):  # sentences with no match at all: place them between their neighbours
    if starts[i] is None:
        lo = starts[i - 1] + 1 if i else 0
        hi = next((starts[k] for k in range(i + 1, nS) if starts[k] is not None), nW)
        starts[i] = (lo + hi) // 2
starts[0] = 0
for i in range(1, nS): starts[i] = min(max(starts[i], starts[i - 1] + 1), nW - (nS - i))
bounds = starts + [nW]
matched = len(s2w) / max(len(s_tok), 1)
print(f"alignement texte/voix : {matched:.0%} des mots du script retrouvés")
fr_s = [fr_words[bounds[i]:bounds[i + 1]] for i in range(len(SCRIPT))]

af = [] if TEMPO == 1.0 else ["-af", f"rubberband=tempo={TEMPO}:transients=mixed:detector=soft:formant=preserved:pitchq=quality"]
SRC = f"{D}/voice_fr_raw.wav" if os.path.exists(f"{D}/voice_fr_raw.wav") else f"{D}/voice_fr_raw.mp3"  # .wav = pauses resserrées
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, *af,
                "-ac", "1", "-ar", str(SR), f"{D}/.vfr_fast.wav"], check=True)
a, _ = sf.read(f"{D}/.vfr_fast.wav")
out = np.zeros(int((info["duration"] * 2 + 30) * SR))
cursor = 0.0; anchors = []; words = []
for i, (sw, text) in enumerate(zip(fr_s, SCRIPT)):
    s0 = max(sw[0][0] / TEMPO - 0.05, 0); s1 = sw[-1][1] / TEMPO + 0.10
    if CONTINU:  # keep the take untouched: sentence i simply starts where it starts in the take
        place = 0.0 if i == 0 else s0
    else:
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
total = round(cursor + max(tail, 1.2), 3)  # same hold after the last word as the source (>= 1.2 s)
if CONTINU:
    total = round(max(total, len(a) / SR + 0.3), 3)
    out = np.concatenate([a, np.zeros(max(int(total * SR) - len(a), 0))])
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
