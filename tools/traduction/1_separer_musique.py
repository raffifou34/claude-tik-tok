import sys, torch, soundfile as sf, numpy as np
from demucs.pretrained import get_model
from demucs.apply import apply_model
m = get_model("htdemucs"); m.eval()
x, sr = sf.read(sys.argv[1], dtype="float32"); x = torch.from_numpy(x.T)[None]
ref = x.mean(1); x = (x - ref.mean()) / ref.std()
with torch.no_grad(): out = apply_model(m, x, split=True, overlap=0.25)[0]
out = out * ref.std() + ref.mean()
names = m.sources; voc = out[names.index("vocals")]; acc = out.sum(0) - voc
sf.write(sys.argv[2], acc.numpy().T, sr); sf.write(sys.argv[3], voc.numpy().T, sr); print(names)
