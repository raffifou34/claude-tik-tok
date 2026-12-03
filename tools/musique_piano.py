"""Musique de fond originale : piano + nappe mélancoliques (La m – Fa – Do – Sol), synthèse locale.
usage: python3 tools/musique_piano.py sortie.wav [durée_s]"""
import sys, numpy as np, wave
SR = 44100
dur = float(sys.argv[2]) if len(sys.argv) > 2 else 50
N = int(SR * dur); out = np.zeros(N)
def f(m): return 440 * 2 ** ((m - 69) / 12)
def piano(t0, m, v=0.25, L=3.5):
    n = int(L * SR); t = np.arange(n) / SR
    env = np.exp(-t * 1.6) * (1 - np.exp(-t * 300))
    w = sum(a * np.sin(2 * np.pi * f(m) * k * t) * np.exp(-t * k * 0.6) for k, a in ((1, 1), (2, .45), (3, .2), (4, .08)))
    i = int(t0 * SR); j = min(N, i + n)
    if i < N: out[i:j] += v * (env * w)[:j - i]
def pad(t0, notes, L, v=0.05):
    n = int(L * SR); t = np.arange(n) / SR
    env = np.minimum(1, t / 1.2) * np.minimum(1, (L - t) / 1.2)
    w = sum(np.sin(2 * np.pi * f(m) * t) + .5 * np.sin(2 * np.pi * f(m) * 1.003 * t) for m in notes)
    i = int(t0 * SR); j = min(N, i + n)
    if i < N: out[i:j] += v * (env * w)[:j - i]
chords = [(57, [57, 60, 64]), (53, [53, 57, 60]), (48, [55, 60, 64]), (55, [55, 59, 62])]  # Am F C G
melo = [76, 72, 71, 72, 69, 72, 67, 71]
bar = 4.0; t = 0; k = 0
while t < dur:
    root, ch = chords[k % 4]
    pad(t, [n - 12 for n in ch], bar + 1)
    piano(t, root - 12, .22, 4)
    for b, n in enumerate(ch + [ch[1]]):
        piano(t + b * 1.0, n, .12, 2.5)
    if k >= 2:
        piano(t + 0.5, melo[(2 * k) % 8], .10, 3); piano(t + 2.5, melo[(2 * k + 1) % 8], .09, 3)
    t += bar; k += 1
# réverbe simple
for d, g in ((0.11, .35), (0.23, .25), (0.37, .18), (0.53, .12)):
    s = int(d * SR); out[s:] += g * out[:-s]
fade = int(3 * SR); out[-fade:] *= np.linspace(1, 0, fade); out[:int(SR)] *= np.linspace(0, 1, int(SR))
out = out / np.max(np.abs(out)) * 0.8
pcm = (np.repeat(out[:, None], 2, 1) * 32767).astype(np.int16)
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes()); w.close()
