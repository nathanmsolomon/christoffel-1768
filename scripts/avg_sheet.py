"""Contact sheet of a template dir's averages: python avg_sheet.py <avg dir> <out.png>"""
import sys, os, json, cv2, numpy as np
d, out = sys.argv[1], sys.argv[2]
fs = sorted(f for f in os.listdir(d) if f.startswith("avg_") and f.endswith(".png"))
lab = {}
mp = os.path.join(d, "meta.json")
tiles = []
for f in fs:
    im = cv2.imread(os.path.join(d, f), cv2.IMREAD_UNCHANGED).astype(np.float32)
    im = im / im.max() if im.max() > 0 else im
    im = 255 - np.clip(im * 255, 0, 255).astype(np.uint8) if im.mean() < 0.5 else (np.clip(im, 0, 1) * 255).astype(np.uint8)
    ys, xs = np.where(im < 160)
    if len(xs): im = im[max(0, ys.min() - 4):ys.max() + 5, max(0, xs.min() - 4):xs.max() + 5]
    h, w = im.shape[:2]; s = 90 / max(h, w)
    im = cv2.resize(im, (max(1, int(w * s)), max(1, int(h * s))))
    t = np.full((120, 100), 255, np.uint8); t[:im.shape[0], :im.shape[1]] = im
    cv2.putText(t, (chr(int(f[4:8], 16)) if len(f) == 12 else f[4:-4])[:10], (2, 115), cv2.FONT_HERSHEY_SIMPLEX, 0.35, 0, 1)
    tiles.append(t)
cols = 12; rows = [np.hstack(tiles[i:i + cols] + [np.full((120, 100), 255, np.uint8)] * (cols - len(tiles[i:i + cols]))) for i in range(0, len(tiles), cols)]
cv2.imwrite(out, np.vstack(rows)); print(len(tiles), "glyphs ->", out)
