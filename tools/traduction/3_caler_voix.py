"""Place French sentences on the English sentence timings, build caption words."""
import json, subprocess, sys, re
import numpy as np, soundfile as sf

P = sys.argv[1]
TEMPO = 1.12
SR = 44100
SCRIPT = """Ton père vient de griller un feu rouge, sans jamais voir la petite fille sur le passage piéton.
Elle a traversé juste à temps.
Il a 87 ans, sa vue baisse.
Il rentrait de la tombe de ta mère.
Elle est morte il y a trois ans.
Depuis, chaque dimanche, il va la voir.
Il lui apporte des fleurs fraîches et lui raconte sa semaine.
« Je reviens dimanche prochain, ma chérie. »
Son médecin dit qu'il ne devrait plus conduire.
Tu vis à quatre heures d'ici, et aucun bus ne va jusqu'au cimetière.
Si tu lui prends ses clés, personne n'est blessé.
Mais il ne reverra plus jamais la tombe de ta mère.
Si tu le laisses conduire, il garde ses dimanches avec elle.
Mais la prochaine fois, cette petite fille n'aura peut-être pas le temps de traverser.
Alors, ce dimanche, tu fais quoi ?
Tu lui prends ses clés… ou tu le laisses conduire ?""".split("\n")
EN_STARTS = [0.00, 3.94, 5.88, 8.22, 10.04, 11.50, 13.88, 16.34, 18.94, 21.44, 25.16, 27.74, 30.18, 33.30, 36.84, 38.22]

w = json.load(open(f"{P}/words_fr_raw.json"))
# split whisper words into sentences
sents, cur = [], []
for x in w:
    cur.append(x)
    if x[2][-1:] in ".?!":
        sents.append(cur); cur = []
if cur: sents.append(cur)
assert len(sents) == len(SCRIPT) == len(EN_STARTS), (len(sents), len(SCRIPT))

subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{P}/voice_fr_raw.mp3", "-af", f"atempo={TEMPO}",
                "-ac", "1", "-ar", str(SR), f"{P}/vfr_fast.wav"], check=True)
a, _ = sf.read(f"{P}/vfr_fast.wav")
out = np.zeros(int(60 * SR))
cursor = 0.0
caption_words = []
for i, (sw, text) in enumerate(zip(sents, SCRIPT)):
    s0 = max(sw[0][0] / TEMPO - 0.06, 0)
    s1 = sw[-1][1] / TEMPO + 0.12
    place = max(EN_STARTS[i], cursor + 0.22 if i else 0)
    seg = a[int(s0 * SR):int(s1 * SR)]
    fade = int(0.02 * SR)
    seg = seg.copy(); seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
    out[int(place * SR):int(place * SR) + len(seg)] += seg
    shift = place - s0
    cursor = place + (s1 - s0)
    # caption words: script tokens, times distributed over whisper word times
    toks = text.split()
    wt = [(x[0] / TEMPO + shift, x[1] / TEMPO + shift) for x in sw]
    if len(toks) == len(wt):
        times = wt
    else:  # distribute by character length across the sentence span
        t0, t1 = wt[0][0], wt[-1][1]
        L = [len(t) + 1 for t in toks]; tot = sum(L); acc = 0; times = []
        for l in L:
            times.append((t0 + (t1 - t0) * acc / tot, t0 + (t1 - t0) * (acc + l) / tot)); acc += l
    for (b, e), t in zip(times, toks):
        caption_words.append([round(b, 3), round(e, 3), t])
    print(f"{i:2d} EN {EN_STARTS[i]:5.2f}  FR {place:5.2f}-{cursor:5.2f}  {'ok' if len(toks)==len(wt) else 'distrib'}")
end = cursor
out = out[:int((end + 0.1) * SR)]
sf.write(f"{P}/voice_fr.wav", out, SR)
# keep « » attached to neighbours for captions
cw = []
for x in caption_words:
    if x[2] in ("«", "»") and cw:
        if x[2] == "»": cw[-1][2] += " »"
        else: cw.append([x[0], x[1], "«"])
        continue
    if cw and cw[-1][2] == "«":
        cw[-1] = [cw[-1][0], x[1], "« " + x[2]]; continue
    cw.append(x)
json.dump(cw, open(f"{P}/words_fr.json", "w"), ensure_ascii=False)
print("voice end", round(end, 2))
