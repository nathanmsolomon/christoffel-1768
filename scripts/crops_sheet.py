"""Sheet of the impressions behind chosen glyphs of an averages folder (for checking flags by eye).

Usage: python -I -X utf8 crops_sheet.py <avg dir> <out.png> <char> [<char> ...] [--max=16]
For each character: the average as traced, then the crops labelled with it in the folder's
source dirs (found through glyphs.json "copies" and the <name>_sources.txt list beside it, or
work/<copy>); crops the averager rejected are framed in grey. Reads only.
"""
import os, sys, json, glob
import numpy as np, cv2


def tile(a, T=120, frame=0):
    s = min(T / a.shape[0], T / a.shape[1])
    a = cv2.resize(a, (max(1, int(a.shape[1] * s)), max(1, int(a.shape[0] * s))), interpolation=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA)
    t = np.full((T, T), 255, np.uint8); t[:a.shape[0], :a.shape[1]] = a
    return np.pad(t, 3, constant_values=frame)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    mx = int(next((a[6:] for a in sys.argv[1:] if a.startswith("--max=")), 16))
    avg, out, chars = os.path.normpath(args[0]), args[1], args[2:]
    work = os.path.dirname(avg); G = json.load(open(os.path.join(avg, "glyphs.json"), encoding="utf-8"))
    paths = {}
    for lst in glob.glob(os.path.join(work, "*_sources.txt")) + glob.glob(os.path.join(work, "*_supp.txt")):
        for l in open(lst, encoding="utf-8").read().split():
            l = l.lstrip("+"); paths.setdefault(os.path.basename(os.path.normpath(l)), l)
    rows = []
    for ch in chars:
        gid, v = next(((k, v) for k, v in G["glyphs"].items() if v["ch"] == ch), (None, None))
        if gid is None:
            print(ch, "not in", avg); continue
        a = cv2.imread(os.path.join(avg, f"avg_{gid}.png"), -1)
        a = 255 - (a.astype(np.float32) / 65535 * 255).astype(np.uint8); ys, xs = np.where(a < 128)
        tiles = [tile(a[max(0, ys.min() - 16):ys.max() + 16, max(0, xs.min() - 16):xs.max() + 16], frame=0)]
        rej = {r["file"].replace("\\", "/") for r in v.get("rejected", [])}
        n = 0
        for c in v.get("copies", []):
            d = paths.get(c) or os.path.join(work, c)
            if not os.path.isabs(d) and not os.path.exists(d):
                d = os.path.join(os.path.dirname(work), d)
            jp = os.path.join(d, "instances.json")
            if not os.path.exists(jp):
                continue
            for it in json.load(open(jp, encoding="utf-8"))["instances"]:
                if it["ch"] == ch and n < mx:
                    im = cv2.imread(os.path.join(d, it.get("dir", ""), it["file"]), 0)
                    if im is not None:
                        tiles.append(tile(im, frame=170 if f"{c}/{it['file']}" in rej else 255)); n += 1
        print(ch, "n", v["n"], "crops shown", n)
        rows.append(np.hstack(tiles + [np.full_like(tiles[0], 255)] * (mx + 1 - len(tiles))))
    cv2.imwrite(out, np.vstack(rows))


if __name__ == "__main__":
    main()
