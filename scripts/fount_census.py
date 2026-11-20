"""Fount census: sort every text line in a set of page scans into founts, by measurement.

Usage: python -I fount_census.py <source> [<source> ...] --out <dir> [--ppi N] [--jobs N]
                                  [--pages a-b] [--min-comps 8] [--cut 0.35]

<source> is a folder of page images, an archive.org *_jp2.zip, or a single image. When
--ppi is not given, it is read from an archive.org metadata.json beside the zip (key
"ppi"); without either, sizes are reported in pixels only and books are not comparable.

No OCR and no Kraken: pure image measurement, so a 1000-page book takes minutes.

For each page: binarise (Otsu on a background-flattened image), find ink components,
join them into text lines (components that share a body band and sit within about one
letter height of each other), and measure every line with at least --min-comps letters:
  xh       x-height in px, mm and pt     (mode of the lower component heights)
  asc      tallest/xh (ascenders, capitals: about 1.35-1.6 for these old faces)
  desc     deepest below the baseline / xh
  stem     dominant horizontal run length in x-height letters / xh (weight)
  hair     dominant vertical run length / xh  (thin strokes; stem/hair = contrast)
  wid      median letter width / xh          (condensed vs wide)
  slant    shear angle that makes the strokes most vertical (italic about 12-22 deg)
  pitch    baseline to next baseline of a line of the same size (leading + body), pt
Lines are then clustered (Ward linkage on standardised features, size weighted
heaviest) and cut at --cut. Each cluster is a candidate fount.

Writes to --out:
  lines.jsonl      every measured line (source, page, box, features, cluster)
  census.md        one row per cluster: lines, pages, x-height mm/pt, body pt, roman/italic
  sheets/c##.png   contact sheet: 16 sample lines of the cluster with page numbers, for
                   the one look a person (or Claude) needs to name or reject the fount
  pages.md         which clusters appear on which page (finds specimen leaves and the
                   pages where a given fount is most plentiful, for harvesting)

Size measured from a scan is the printed size (ink spread included), not the cast
size: compare clusters with one another and with known specimens, not with nominal
point sizes to the decimal.
"""
import argparse, io, json, os, re, sys, zipfile
from multiprocessing import Pool

import cv2
import numpy as np
from scipy import ndimage
from scipy.cluster.hierarchy import fcluster, linkage

MM = 25.4
PT = 72.27


# ---------------------------------------------------------------- page sources
def list_pages(src):
    """-> list of (source_name, key) where key is a path or 'zip::member'."""
    if os.path.isdir(src):
        fs = sorted(f for f in os.listdir(src) if re.search(r"\.(jpe?g|png|tiff?|jp2)$", f, re.I))
        return [(os.path.basename(src.rstrip("/\\")), os.path.join(src, f)) for f in fs]
    if src.lower().endswith(".zip"):
        z = zipfile.ZipFile(src)
        fs = sorted(n for n in z.namelist() if re.search(r"\.(jp2|jpe?g|png|tiff?)$", n, re.I))
        name = os.path.basename(os.path.dirname(os.path.abspath(src)))
        return [(name, src + "::" + f) for f in fs]
    return [(os.path.splitext(os.path.basename(src))[0], src)]


def read_page(key):
    if "::" in key:
        zp, member = key.split("::", 1)
        with zipfile.ZipFile(zp) as z:
            b = z.read(member)
        return cv2.imdecode(np.frombuffer(b, np.uint8), cv2.IMREAD_GRAYSCALE)
    return cv2.imdecode(np.fromfile(key, np.uint8), cv2.IMREAD_GRAYSCALE)


def guess_ppi(src):
    d = src if os.path.isdir(src) else os.path.dirname(os.path.abspath(src))
    m = os.path.join(d, "metadata.json")
    if os.path.exists(m):
        try:
            md = json.load(open(m, encoding="utf-8"))
            md = md.get("metadata", md)
            if md.get("ppi"):
                return float(md["ppi"])
        except Exception:
            pass
    return None


# ---------------------------------------------------------------- measurement
def binarise(g):
    bg = cv2.medianBlur(cv2.resize(g, None, fx=0.125, fy=0.125, interpolation=cv2.INTER_AREA), 15)
    bg = cv2.resize(bg, (g.shape[1], g.shape[0]), interpolation=cv2.INTER_LINEAR)
    flat = cv2.divide(g, np.maximum(bg, 1), scale=255)
    t, _ = cv2.threshold(flat, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    if t < 1:      # bilevel scan (e.g. Google Books 1-bit pages): Otsu returns 0, which would keep no ink
        t = 128
    # paper is ~255 after flattening; ink must be at least 30% darker, or Otsu on a
    # blank or show-through page turns paper texture into "letters"
    return flat < min(t, 178)


def components(b):
    n, lab, st, _ = cv2.connectedComponentsWithStats(b.astype(np.uint8), connectivity=8)
    st = st[1:]
    keep = (st[:, 4] >= 6) & (st[:, 3] >= 3)
    # drop rules, frames and picture blocks: very wide or very tall things
    keep &= (st[:, 2] < 0.25 * b.shape[1]) & (st[:, 3] < 0.15 * b.shape[0])
    fill = st[:, 4] / np.maximum(st[:, 2] * st[:, 3], 1)
    keep &= fill < 0.92
    idx = np.nonzero(keep)[0]
    return lab, st, idx + 1          # label ids


def group_lines(st, ids):
    """Union-find of components on the same text line."""
    if len(ids) == 0:
        return []
    S = st[ids - 1]
    x0, y0, w, h = S[:, 0], S[:, 1], S[:, 2], S[:, 3]
    x1, y1 = x0 + w, y0 + h
    # small marks (dots, commas) join only by gap; letters define the band
    order = np.argsort(x0)
    parent = list(range(len(ids)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    med = np.median(h)
    from scipy.spatial import cKDTree
    cy = (y0 + y1) / 2
    tree = cKDTree(np.c_[(x0 + x1) / 2, cy])
    for i in range(len(ids)):
        r = 1.6 * max(h[i], 0.5 * med) + w[i] / 2
        for j in tree.query_ball_point([(x0[i] + x1[i]) / 2, cy[i]], r):
            if j <= i:
                continue
            ov = min(y1[i], y1[j]) - max(y0[i], y0[j])
            if ov < 0.45 * min(h[i], h[j]):
                continue
            # centres must be close too, or tall letters chain neighbouring lines together
            if abs(cy[i] - cy[j]) > 0.4 * max(h[i], h[j]) and min(h[i], h[j]) > 0.3 * med:
                continue
            if max(h[i], h[j]) > 3.2 * min(h[i], h[j]) and min(h[i], h[j]) > 0.3 * med:
                continue
            gap = max(x0[j] - x1[i], x0[i] - x1[j], 0)
            if gap > 1.1 * max(h[i], h[j]):
                continue
            a, b = find(i), find(j)
            if a != b:
                parent[a] = b
    groups = {}
    for i in range(len(ids)):
        groups.setdefault(find(i), []).append(i)
    return [np.array(g) for g in groups.values()]


def run_mode(lengths, lo, hi):
    lengths = lengths[(lengths >= lo) & (lengths <= hi)]
    if len(lengths) < 10:
        return None
    hist = np.bincount(lengths.astype(int))
    k = np.convolve(hist, [1, 2, 1], "same")
    return float(np.argmax(k))


def runs(mask, axis):
    m = mask if axis == 1 else mask.T
    m = np.pad(m.astype(np.int8), ((0, 0), (1, 1)))
    d = np.diff(m, axis=1)
    s = np.nonzero(d == 1)
    e = np.nonzero(d == -1)
    return e[1] - s[1]


def slant_of(crop):
    best, ba = -1, 0
    ys = np.arange(crop.shape[0]) - crop.shape[0] / 2
    for a in range(-6, 31, 2):
        t = np.tan(np.radians(a))
        prof = np.zeros(crop.shape[1] + 2 * crop.shape[0] + 2)
        yy, xx = np.nonzero(crop)
        xs = np.round(xx + ys[yy] * t + crop.shape[0]).astype(int)
        np.add.at(prof, xs, 1)
        v = float((prof ** 2).sum())
        if v > best:
            best, ba = v, a
    return float(ba)


def measure_line(b, st, ids, g):
    S = st[ids[g] - 1]
    x0, y0, w, h = S[:, 0], S[:, 1], S[:, 2], S[:, 3]
    letters = h >= 0.35 * np.median(h)
    if letters.sum() < 1:
        return None
    hs = h[letters]
    # x-height: mode of heights in the lower part of the distribution
    lo = hs[hs <= np.percentile(hs, 60)]
    if len(lo) < 4:
        return None
    hist = np.bincount(lo)
    xh = float(np.argmax(np.convolve(hist, [1, 1, 1], "same")))
    if xh < 6:
        return None
    xl = letters & (np.abs(h - xh) <= 0.15 * xh)
    if xl.sum() < 4:
        return None
    base = float(np.median((y0 + h)[xl]))
    top = float(np.percentile(y0[letters], 5))
    bot = float(np.percentile((y0 + h)[letters], 97))
    X0, X1 = int(x0.min()), int((x0 + w).max())
    Y0, Y1 = int(base - 2.0 * xh), int(base + 1.0 * xh)      # the text band only, never ornaments
    Y0, Y1 = max(Y0, 0), min(Y1, b.shape[0])
    band = b[int(base - xh):int(base), X0:X1]
    stem = run_mode(runs(band, 1), 1, 0.45 * xh)
    hair = run_mode(runs(band, 0), 1, 0.35 * xh)
    crop = b[int(base - xh):int(base), X0:X1]
    if crop.shape[1] > 6 * crop.shape[0] * 8:
        crop = crop[:, :int(crop.shape[0] * 48)]
    return dict(box=[X0, Y0, X1, Y1], base=base, xh=xh,
                asc=(base - top) / xh, desc=max(bot - base, 0) / xh,
                stem=(stem or 0) / xh, hair=(hair or 0) / xh,
                wid=float(np.median(w[xl])) / xh, slant=slant_of(crop),
                n=int(letters.sum()), ink=float(band.mean()) if band.size else 0)


def do_page(args):
    src, key, pno, min_comps = args
    try:
        g = read_page(key)
        if g is None:
            return []
        b = binarise(g)
        lab, st, ids = components(b)
        out = []
        for grp in group_lines(st, ids):
            if len(grp) < min_comps:
                continue
            m = measure_line(b, st, ids, grp)
            if m and m["n"] >= min_comps:
                m.update(src=src, key=key, page=pno, H=g.shape[0])
                out.append(m)
        # pitch: nearest line below/above of similar size with overlapping columns
        for m in out:
            best = None
            for o in out:
                if o is m or abs(o["xh"] - m["xh"]) > 0.12 * m["xh"]:
                    continue
                if min(o["box"][2], m["box"][2]) - max(o["box"][0], m["box"][0]) < 0:
                    continue
                d = abs(o["base"] - m["base"])
                if 1.2 * m["xh"] < d < 6 * m["xh"] and (best is None or d < best):
                    best = d
            m["pitch_px"] = best
        return out
    except Exception as e:
        print("page failed", key, e, file=sys.stderr)
        return []


# ---------------------------------------------------------------- clustering + report
def contact_sheet(lines, path, n=16, width=1800):
    pick = sorted(lines, key=lambda m: -m["n"])
    step = max(1, len(pick) // n)
    pick = pick[::step][:n]
    rows = []
    for m in pick:
        g = read_page(m["key"])
        X0, Y0, X1, Y1 = m["box"]
        c = g[Y0:Y1, X0:X1]
        s = 60 / max(m["xh"], 1) * 0.6    # x-height to about 36 px
        c = cv2.resize(c, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        c = c[:, :width - 160]
        row = np.full((c.shape[0] + 8, width), 255, np.uint8)
        row[4:4 + c.shape[0], 160:160 + c.shape[1]] = c
        cv2.putText(row, f"{m['src'][:10]} p{m['page']}", (4, min(row.shape[0] - 4, 30)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, 0, 1)
        rows.append(row)
    if rows:
        # cv2.imwrite fails silently on non-ASCII Windows paths (e.g. "Miklós Tótfalusi Kis")
        ok, buf = cv2.imencode(".png", np.vstack(rows))
        if ok:
            buf.tofile(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sources", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--ppi", type=float)
    ap.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument("--pages")
    ap.add_argument("--min-comps", type=int, default=8)
    ap.add_argument("--cut", type=float, default=0.12)
    ap.add_argument("--min-xh-mm", type=float, default=0.55)
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "sheets"), exist_ok=True)

    tasks, ppis = [], {}
    for s in a.sources:
        pages = list_pages(s)
        if a.pages:
            lo, hi = map(int, a.pages.split("-"))
            pages = pages[lo:hi + 1]
        ppi = a.ppi or guess_ppi(s)
        for i, (name, key) in enumerate(pages):
            ppis[name] = ppi
            num = re.findall(r"(\d+)\D*$", os.path.splitext(key)[0])
            tasks.append((name, key, int(num[0]) if num else i, a.min_comps))
    print(f"{len(tasks)} pages, ppi {ppis}", flush=True)

    lines = []
    with Pool(a.jobs) as pool:
        for k, res in enumerate(pool.imap_unordered(do_page, tasks, chunksize=2)):
            lines.extend(res)
            if k % 50 == 0:
                print(f"  {k}/{len(tasks)} pages, {len(lines)} lines", flush=True)
    if not lines:
        print("no lines found"); return

    for m in lines:
        ppi = ppis.get(m["src"])
        m["xh_mm"] = m["xh"] / ppi * MM if ppi else None
        m["xh_pt"] = m["xh"] / ppi * PT if ppi else None
        m["pitch_pt"] = m["pitch_px"] / ppi * PT if (ppi and m["pitch_px"]) else None

    lines = [m for m in lines if not m["xh_mm"] or m["xh_mm"] >= a.min_xh_mm]   # smaller = specks, not type
    size = np.log([m["xh_pt"] or m["xh"] for m in lines])
    F = np.c_[size * 4.0,                      # size dominates: different bodies never merge
              np.array([m["slant"] for m in lines]) / 6.0,
              [m["stem"] * 6 for m in lines], [m["wid"] * 2 for m in lines],
              [min(m["asc"], 2.2) for m in lines], [m["ink"] for m in lines]]
    F = (F - F.mean(0)) / np.maximum(F.std(0), 1e-6) * np.array([4, 2, 1, 1, 0.7, 1.2])
    # Ward on up to 15k lines (40k needs ~13 GB); larger sets: cluster a sample, assign the rest to the nearest centre
    rng = np.random.default_rng(0)
    idx = np.arange(len(F)) if len(F) <= 15000 else rng.choice(len(F), 15000, replace=False)
    Z = linkage(F[idx], "ward")
    cut = a.cut * np.sqrt(len(idx)) * 2
    lab_s = fcluster(Z, cut, "distance")
    cent = {c: F[idx][lab_s == c].mean(0) for c in np.unique(lab_s)}
    keys = list(cent)
    C = np.array([cent[k] for k in keys])
    lab = np.array([keys[i] for i in np.argmin(((F[:, None, :] - C[None]) ** 2).sum(-1), 1)])
    # renumber by size
    order = sorted(set(lab), key=lambda c: np.median([lines[i]["xh"] for i in np.nonzero(lab == c)[0]]))
    ren = {c: i + 1 for i, c in enumerate(order)}
    for m, c in zip(lines, lab):
        m["cluster"] = ren[c]

    with open(os.path.join(a.out, "lines.jsonl"), "w", encoding="utf-8") as f:
        for m in lines:
            f.write(json.dumps(m) + "\n")

    rows, bypage = [], {}
    for c in sorted(set(m["cluster"] for m in lines)):
        L = [m for m in lines if m["cluster"] == c]
        med = lambda k: float(np.median([m[k] for m in L if m.get(k) is not None])) if any(m.get(k) is not None for m in L) else None
        pages = sorted(set((m["src"], m["page"]) for m in L))
        for p in pages:
            bypage.setdefault(p, []).append(c)
        sl = med("slant")
        rows.append((c, len(L), len(pages), med("xh_mm"), med("xh_pt"), med("pitch_pt"), sl,
                     med("stem"), med("wid"), med("asc"), "italic" if sl and sl >= 8 else "roman"))
        contact_sheet(L, os.path.join(a.out, "sheets", f"c{c:02d}.png"))

    f2 = lambda v, d=2: "" if v is None else f"{v:.{d}f}"
    with open(os.path.join(a.out, "census.md"), "w", encoding="utf-8") as f:
        f.write(f"# Fount census\n\nSources: {', '.join(a.sources)}\n\n{len(tasks)} pages, {len(lines)} lines.\n\n")
        f.write("| cluster | lines | pages | x-ht mm | x-ht pt | pitch pt | slant deg | stem/xh | width/xh | asc/xh | style |\n|---|---|---|---|---|---|---|---|---|---|---|\n")
        for r in rows:
            f.write(f"| c{r[0]:02d} | {r[1]} | {r[2]} | {f2(r[3])} | {f2(r[4])} | {f2(r[5],1)} | {f2(r[6],0)} | {f2(r[7],3)} | {f2(r[8],2)} | {f2(r[9],2)} | {r[10]} |\n")
        f.write("\nContact sheets: sheets/c##.png. Pitch = baseline to baseline (body plus leading) where measurable.\n")
    with open(os.path.join(a.out, "pages.md"), "w", encoding="utf-8") as f:
        f.write("| source | page | clusters (lines) |\n|---|---|---|\n")
        for (s, p), cs in sorted(bypage.items()):
            cnt = {c: sum(1 for m in lines if m["src"] == s and m["page"] == p and m["cluster"] == c) for c in set(cs)}
            f.write(f"| {s} | {p} | {', '.join(f'c{c:02d}({n})' for c, n in sorted(cnt.items()))} |\n")
    print(f"done: {len(rows)} clusters -> {a.out}/census.md")


if __name__ == "__main__":
    main()
