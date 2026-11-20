"""Tight text boxes for each Van Dijck fount on the St Bride 1768 pages, and the
same block found on the Wellcome copy (scaled x1.1622 to St Bride's frame).
Writes configs/vd_boxes.json and a check image per fount/copy."""
import json, cv2, numpy as np
WS = 1.1622      # Wellcome -> St Bride scale (pilot, line pitch)
F = json.load(open("configs/vd_founts.json", encoding="utf-8"))
out = {}
for name, f in F.items():
    sb = cv2.imread(f"work/pages/sb_{f['sb']}.png", 0)
    x0, y0, x1, y1 = f["approx"]
    blk = sb[y0:y1, x0:x1]
    _, bw = cv2.threshold(cv2.GaussianBlur(blk, (3, 3), 0), 0, 1, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    rows = np.where(bw.sum(1) > 3)[0]; cols = np.where(bw.sum(0) > 1)[0]
    box = [max(x0, int(x0 + cols[0] - 12)), max(y0, int(y0 + rows[0] - 12)), min(x1, int(x0 + cols[-1] + 12)), min(y1, int(y0 + rows[-1] + 12))]
    wel = cv2.imread(f"work/pages_wel/wel_{f['wel']}.png", 0)
    welS = cv2.resize(wel, None, fx=WS, fy=WS, interpolation=cv2.INTER_AREA)
    t = sb[box[1]:box[3], box[0]:box[2]]
    q = 0.25
    r = cv2.matchTemplate(cv2.resize(welS, None, fx=q, fy=q), cv2.resize(t, None, fx=q, fy=q), cv2.TM_CCOEFF_NORMED)
    _, sc, _, (mx, my) = cv2.minMaxLoc(r)
    X, Y = int(mx / q), int(my / q)
    a, b = max(0, X - 40), max(0, Y - 40)
    r2 = cv2.matchTemplate(welS[b:b + t.shape[0] + 80, a:a + t.shape[1] + 80], t, cv2.TM_CCOEFF_NORMED)
    _, sc2, _, (mx2, my2) = cv2.minMaxLoc(r2)
    X, Y = a + mx2, b + my2
    wbox = [round(X / WS), round(Y / WS), round((X + t.shape[1]) / WS), round((Y + t.shape[0]) / WS)]
    wbox = [wbox[0] - 30, wbox[1] - 15, wbox[2] + 30, wbox[3] + 15]   # pad: the Wellcome frame is not an exact rescale (make_blocks.py undoes this offset)
    out[name] = dict(sb=box, wel=wbox, match=round(float(sc2), 3))
    cv2.imwrite(f"work/vd_blocks/chk_{name}_sb.jpg", cv2.resize(t, None, fx=0.5, fy=0.5))
    cv2.imwrite(f"work/vd_blocks/chk_{name}_wel.jpg", cv2.resize(wel[wbox[1]:wbox[3], wbox[0]:wbox[2]], None, fx=0.58, fy=0.58))
    print(name, out[name])
json.dump(out, open("configs/vd_boxes.json", "w"), indent=1)
