"""Alignement texte/voix sans modèle (Whisper indisponible) : pauses détectées par ffmpeg,
répartition proportionnelle aux caractères, frontières de phrase calées sur les pauses.
usage: python3 tools/aligner.py voice.mp3 script.txt words.json"""
import re, subprocess, sys, json
voice, script, out = sys.argv[1:4]
text = re.sub(r'\[[^\]]*\]', ' ', open(script).read())
text = re.sub(r'\s+', ' ', text).strip()
dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', voice]))
log = subprocess.run(['ffmpeg', '-i', voice, '-af', 'silencedetect=noise=-38dB:d=0.15', '-f', 'null', '-'],
                     capture_output=True, text=True).stderr
st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', log)]
en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', log)]
sil = list(zip(st, en + [dur] * (len(st) - len(en))))
t0 = sil[0][1] if sil and sil[0][0] < 0.05 else 0.0
sil = [s for s in sil if s[0] > 0.05]
t1 = sil[-1][0] if sil and sil[-1][1] >= dur - 0.05 else dur
sil = [s for s in sil if s[1] < dur - 0.05]
# phrases (les guillemets restent collés)
text = text.replace('« ', '«').replace(' »', '»')
phr = [p.strip() for p in re.split(r'(?<=[,.:?!…»])\s+', text) if p.strip()]
w = lambda p: len(re.sub(r'[^\wÀ-ÿ]', '', p)) + 2 * len(p.split())  # poids d'un mot dans son segment
segs = []  # segments de parole entre pauses
c = t0
for a_, b_ in sil:
    segs.append((c, a_)); c = b_
segs.append((c, t1))
# noyaux syllabiques (pics d'énergie) pour compter les syllabes de chaque segment
import numpy as np
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', voice, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
au = np.frombuffer(raw, np.int16).astype(float) / 32768
env = np.sqrt(np.convolve(au ** 2, np.ones(400) / 400, 'same'))[::160]
db = 20 * np.log10(env + 1e-6); kk = np.hanning(7); db = np.convolve(db, kk / kk.sum(), 'same')
nuc = np.array([i for i in range(8, len(db) - 8) if db[i] == db[i-6:i+7].max() and db[i] > -32
                and db[i] - db[max(0, i-12):i+1].min() > 2.5]) * 0.01
cnt = lambda a_, b_: int(((nuc >= a_) & (nuc < b_)).sum())
segs = [g for g in segs if not (cnt(*g) <= 1 and g[1] - g[0] < 0.5) and cnt(*g) > 0]  # souffles
def syl(x):
    x = x.lower(); x = re.sub(r"[^a-zàâäéèêëîïôöùûüÿœæ]", '', x)
    n = len(re.findall(r'[aeiouyàâäéèêëîïôöùûüÿœæ]+', x))
    if re.search(r'[^aeiouy](e|es|ent)$', x) and n > 1: n -= 1
    return max(n, 1)
pw = [sum(syl(x) for x in p.split()) for p in phr]
rate = sum(b_ - a_ for a_, b_ in segs) / sum(pw)
nrate = sum(cnt(*g) for g in segs) / sum(pw)
strong = [p[-1] in '.?!:»' for p in phr]
# DP : découper les phrases en len(segs) groupes consécutifs non vides
import functools
n, m = len(phr), len(segs)
INF = float('inf')
@functools.lru_cache(None)
def best(i, j):  # phrases i.. dans segments j..
    if j == m: return (0, ()) if i == n else (INF, ())
    if n - i < m - j: return (INF, ())
    res = (INF, ())
    for k in range(i + 1, n - (m - j - 1) + 1):
        dur = segs[j][1] - segs[j][0]
        cost = (dur - rate * sum(pw[i:k])) ** 2 + 0.15 * (cnt(*segs[j]) - nrate * sum(pw[i:k])) ** 2
        cost += sum(1.5 for q in range(i, k - 1) if strong[q])  # fin de phrase sans pause
        sub = best(k, j + 1)
        if cost + sub[0] < res[0]: res = (cost + sub[0], (k,) + sub[1])
    return res
cuts = best(0, 0)[1]
words = []; i = 0
for j, k in enumerate(cuts):
    a_, b_ = segs[j]; grp = phr[i:k]; ws = [x for p in grp for x in p.split()]
    tw = sum(w(x) for x in ws); c = a_
    print(f'{a_:6.2f}-{b_:6.2f}  ' + ' | '.join(grp))
    for x in ws:
        d = (b_ - a_) * w(x) / tw
        words.append([round(c, 3), round(c + d, 3), x]); c += d
    i = k
json.dump(words, open(out, 'w'), ensure_ascii=False, indent=0)
print(len(phr), 'phrases', len(words), 'mots', len(segs), 'segments')
