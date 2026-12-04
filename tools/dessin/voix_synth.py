"""Bruits de personnages synthétisés (souffles, rires, sanglots, toux, soupirs) : source glottique ou souffle + formants."""
import numpy as np
SR = 44100
rng = np.random.default_rng(7)

def _reson(x, f, bw):
    """résonateur 2 pôles (formant)"""
    r = np.exp(-np.pi * bw / SR); c = 2 * r * np.cos(2 * np.pi * f / SR); d = -r * r
    y = np.zeros_like(x); y1 = y2 = 0.0; g = 1 - r
    for i in range(len(x)):
        v = g * x[i] + c * y1 + d * y2; y[i] = v; y2 = y1; y1 = v
    return y

def _formants(x, F):
    return sum(_reson(x, f, bw) * a for f, bw, a in F)

A_ = [(780, 120, 1.0), (1250, 150, 0.6), (2600, 220, 0.25)]      # « a »
H_ = [(600, 300, 0.6), (1500, 400, 0.5), (2800, 500, 0.4), (4200, 800, 0.25)]  # souffle « h »
U_ = [(400, 120, 1.0), (900, 160, 0.4), (2500, 250, 0.15)]       # « eu / ou »
N_ = [(3000, 1200, 0.6), (5200, 1600, 0.5)]                       # reniflement

def _t(L): return np.arange(int(L * SR)) / SR

def _pulses(f0):
    """train d'impulsions glottiques avec f0 variable (array), un peu de jitter"""
    ph = np.cumsum(f0 * (1 + 0.01 * rng.standard_normal(len(f0))) / SR)
    saw = ph % 1.0
    return (np.exp(-saw * 12) - 0.08)

def _env(L, a, r, hold=None):
    t = _t(L); e = np.minimum(1, t / max(a, 1e-4)) * np.minimum(1, (L - t) / max(r, 1e-4))
    return np.clip(e, 0, 1)

def _norm(x): return x / (np.max(np.abs(x)) + 1e-9)

def souffle(L, F=H_, a=.03, r=.2, trem=0.0):
    x = _formants(rng.standard_normal(int(L * SR)), F) * _env(L, a, r)
    if trem: x *= 1 - 0.45 * (0.5 + 0.5 * np.sin(2 * np.pi * trem * _t(L)))
    return _norm(x)

def voix(L, f0a, f0b, F=A_, a=.02, r=.1, breath=.35):
    t = _t(L); f0 = np.linspace(f0a, f0b, len(t))
    x = _formants(_pulses(f0), F) + breath * _norm(_formants(rng.standard_normal(len(t)), H_)) * 0.3
    return _norm(x * _env(L, a, r))

def _cat(parts):
    out = np.zeros(int(sum(p[0] for p in parts) * SR) + SR)
    for off, sig, g in [(sum(p[0] for p in parts[:k]), parts[k][1], parts[k][2]) for k in range(len(parts))]:
        i = int(off * SR); out[i:i + len(sig)] += g * sig
    return out

def place(n, items):
    out = np.zeros(int(n * SR))
    for t, sig, g in items:
        i = int(t * SR); j = min(len(out), i + len(sig)); out[i:j] += g * sig[:j - i]
    return _norm(out)

BRUITS = {
    # inspiration brusque de surprise
    'v_choc': lambda: place(.6, [(0, souffle(.38, [(900, 350, .7), (1700, 400, .6), (3000, 600, .4)], a=.015, r=.12), 1.0),
                                 (0.02, voix(.12, 260, 300, U_, a=.01, r=.06, breath=1), .25)]),
    # expiration tremblante
    'v_souffle': lambda: souffle(1.1, a=.05, r=.5, trem=7),
    # petits rires « ha ha » (deux voix)
    'v_rires': lambda: place(1.6, [(k * .17, voix(.11, 300 - k * 12, 280 - k * 12, A_, a=.01, r=.05), .9 - k * .1) for k in range(5)]
                              + [(0.08 + k * .19, voix(.1, 160 - k * 6, 150 - k * 6, A_, a=.01, r=.05), .6 - k * .08) for k in range(4)]),
    # soupir ému « ah » descendant
    'v_emue': lambda: place(1.0, [(0, souffle(.18, a=.01, r=.08), .5), (.08, voix(.8, 330, 230, A_, a=.05, r=.4, breath=.8), .8)]),
    # deux reniflements
    'v_renifle': lambda: place(.8, [(0, souffle(.14, N_, a=.01, r=.05), 1.0), (.3, souffle(.2, N_, a=.01, r=.08), .8)]),
    # toux faible (deux)
    'v_toux': lambda: place(1.0, [(k * .38, souffle(.07, [(1000, 600, 1), (2200, 800, .6)], a=.003, r=.04), 1.0) for k in range(2)]
                              + [(k * .38 + .03, voix(.16, 140, 110, U_, a=.005, r=.1, breath=1.2), .7) for k in range(2)]),
    # sanglots d'homme : hoquets voisés + reniflement
    'v_sanglots_h': lambda: place(2.6, [(k * .26 + .03 * np.sin(k * 3), voix(.14, 200 + 15 * (k % 2), 170, U_, a=.01, r=.07, breath=.9), .9) for k in range(6)]
                                  + [(1.75, souffle(.18, N_, a=.01, r=.06), .7), (2.1, voix(.4, 190, 150, U_, a=.03, r=.25), .6)]),
    # pleurs de femme : plus aigus, plus doux
    'v_pleure_f': lambda: place(2.6, [(k * .24 + .03 * np.sin(k * 2), voix(.13, 380 + 25 * (k % 2), 330, U_, a=.01, r=.07, breath=.9), .8) for k in range(6)]
                                + [(1.6, souffle(.16, N_, a=.01, r=.05), .7), (1.95, voix(.5, 360, 290, U_, a=.04, r=.3), .6)]),
    # long soupir triste
    'v_soupir': lambda: place(1.4, [(0, voix(.25, 130, 115, U_, a=.04, r=.15, breath=1.5), .4), (.1, souffle(1.2, a=.08, r=.7), .9)]),
    # grande inspiration nerveuse puis expiration
    'v_respire': lambda: place(2.2, [(0, souffle(.8, [(800, 400, .7), (1600, 500, .5), (3000, 700, .4)], a=.3, r=.15), .8),
                                     (1.0, souffle(1.1, a=.05, r=.6, trem=5), .9)]),
}
