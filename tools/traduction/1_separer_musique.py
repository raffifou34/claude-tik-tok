#!/usr/bin/env python3
"""Étape 1 — isoler la musique de la voix anglaise (demucs htdemucs, CPU ~30 s).

    python3 -I tools/traduction/1_separer_musique.py <dossier>

Entrée : orig.wav   Sorties : music.wav (tout sauf la voix), vocals_en.wav
Contrôle intégré : transcrit music.wav — si des mots ressortent, la voix « bave » dans la musique.
"""
import sys
import numpy as np, soundfile as sf, torch
from demucs.pretrained import get_model
from demucs.apply import apply_model

D = sys.argv[1]
m = get_model("htdemucs"); m.eval()
x, sr = sf.read(f"{D}/orig.wav", dtype="float32"); x = torch.from_numpy(x.T)[None]
ref = x.mean(1); x = (x - ref.mean()) / ref.std()
with torch.no_grad():
    out = apply_model(m, x, split=True, overlap=0.25)[0]
out = out * ref.std() + ref.mean()
voc = out[m.sources.index("vocals")]; acc = out.sum(0) - voc
sf.write(f"{D}/music.wav", acc.numpy().T, sr); sf.write(f"{D}/vocals_en.wav", voc.numpy().T, sr)

import scipy.signal as ss
from faster_whisper import WhisperModel
a = ss.resample_poly(acc.numpy().mean(0), 160, 441).astype(np.float32)
segs, _ = WhisperModel("small", compute_type="int8").transcribe(a, language="en", vad_filter=True)
bleed = [s.text for s in segs]
print("music.wav OK" if not bleed else f"ATTENTION voix résiduelle dans la musique : {bleed}")
