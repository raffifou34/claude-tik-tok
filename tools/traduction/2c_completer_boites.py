import json, sys
D = sys.argv[1]; o = {int(k): v for k, v in json.load(open(f"{D}/ocr.json")).items()}
W = json.load(open(f"{D}/words.json")); FPS = 30
for k in o: o[k] = [b for b in o[k] if b[2] - b[0] >= 50]
vis = lambda t: any(a - 0.05 <= t <= b + 0.3 for a, b, _ in W)
n = 0; orig = {k: list(v) for k, v in o.items()}
for k in sorted(o):
    if orig[k] or not vis(k / FPS): continue
    for d in range(3, 19, 3):
        nb = orig.get(k - d) or orig.get(k + d)
        if nb: o[k] = [list(b) for b in nb]; n += 1; break
json.dump(o, open(f"{D}/ocr.json", "w")); print(D, "complétées", n)
