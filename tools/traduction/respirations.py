"""Atténuer les respirations / bruits de bouche entre les mots, sans jamais couper la voix.

Principe : dans chaque pause entre deux mots (minutage words_fr.json), en gardant une marge de 70 ms autour
des mots, les trames NON voisées (pas de hauteur de voix, détecteur pyin) et au-dessus du bruit de fond sont
atténuées de `depth` dB, avec des rampes en cosinus de 40 ms. La voix reste continue : rien n'est retiré.
"""
import json
import numpy as np


def soften_breaths(v, sr, words_json, depth=12.0, margin=0.07, ramp=0.04):
    import librosa
    words = json.load(open(words_json))
    hop = int(0.01 * sr)
    y16 = librosa.resample(v.astype(np.float32), orig_sr=sr, target_sr=16000)
    _, voiced, _ = librosa.pyin(y16, fmin=60, fmax=320, sr=16000, frame_length=1024, hop_length=160)
    n = len(v) // hop
    voiced = np.resize(voiced.astype(bool), n)
    lvl = np.array([20 * np.log10(np.sqrt((v[i * hop:(i + 1) * hop] ** 2).mean()) + 1e-12) for i in range(n)])
    floor = np.percentile(lvl, 10)
    target = np.zeros(n)  # dB of attenuation per 10 ms frame
    for (a0, a1, _), (b0, b1, _) in zip(words, words[1:]):
        g0, g1 = a1 + margin, b0 - margin
        if g1 - g0 < 0.08: continue
        i0, i1 = int(g0 * 100), int(g1 * 100)
        for i in range(i0, min(i1, n)):
            if not voiced[i] and lvl[i] > floor + 10:
                target[i] = depth
    # smooth the gain curve (raised-cosine ramps) so nothing clicks
    k = int(ramp * 100) * 2 + 1
    win = np.hanning(k); win /= win.sum()
    att = np.convolve(target, win, mode="same")
    gain = np.repeat(10 ** (-att / 20), hop)
    gain = np.pad(gain, (0, len(v) - len(gain)), constant_values=1.0)
    return v * gain, float((target > 0).sum()) / 100
