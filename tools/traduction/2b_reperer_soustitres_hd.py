import sys, json, cv2, easyocr
r = easyocr.Reader(["en"], gpu=False, verbose=False)
cap = cv2.VideoCapture(sys.argv[1]); out = {}; i = 0
while True:
    ok, f = cap.read()
    if not ok: break
    if i % 3 == 0:
        f = cv2.resize(f, (540, 960), interpolation=cv2.INTER_AREA); res = r.readtext(f, mag_ratio=1.0)
        boxes = []
        for box, text, conf in res:
            tl = text.lower()
            if "tik" in tl or "oddly" in tl or "logical" in tl or "@" in tl or conf < 0.25: continue
            xs = [p[0] for p in box]; ys = [p[1] for p in box]
            boxes.append([int(min(xs)*2), int(min(ys)*2), int(max(xs)*2), int(max(ys)*2), text, round(float(conf), 2)])
        out[i] = boxes
    i += 1
json.dump(out, open(sys.argv[2], "w"))
print("frames", i)
