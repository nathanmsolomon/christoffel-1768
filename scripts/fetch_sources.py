"""Download the two copies of Enschede's Proef van Letteren (Haarlem 1768) and cut every text block
the fount configs use.

Usage: python -I -X utf8 scripts/fetch_sources.py [--zips DIR]      (from the project folder)

copy 0  St Bride Library copy, Internet Archive 20248_202208 (20248_PDFa_jp2.zip, ~155 MB)
copy 1  Wellcome Collection copy, Internet Archive b30530398 (b30530398_jp2.zip, ~171 MB)

The zips go to sources/raw/<id>/ (skipped when already there; --zips DIR uses DIR/<id>/<zip> instead).
The pages named in configs/blocks.json are extracted as greyscale PNG with their original pixels
(work/pages/sb_<n>.png, work/pages_wel/wel_<n>.png), and each block is cut by prep_block.py
(deskew, shear of the italics, blanked uncertain sorts) to work/<fount>_p0.png / _p1.png.
Joly Romein, the pilot, reads whole pages instead: work/page0.png and work/page1.png.
"""
import io, json, os, subprocess, sys, time, urllib.request, zipfile
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
UA = {"User-Agent": "Christoffel-1768-fetch"}
COPIES = {  # page-file prefix -> (IA identifier, zip name, member pattern)
    "work/pages/sb_": ("20248_202208", "20248_PDFa_jp2.zip", "20248_PDFa_jp2/20248_PDFa_{n}.jp2"),
    "work/pages_wel/wel_": ("b30530398", "b30530398_jp2.zip", "b30530398_jp2/b30530398_{n}.jp2"),
}


def fetch(ident, name, local=None):
    dest = os.path.join("sources", "raw", ident, name)
    if local and os.path.exists(os.path.join(local, ident, name)):
        return os.path.join(local, ident, name)
    if os.path.exists(dest):
        return dest
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    url = f"https://archive.org/download/{ident}/{name}"
    for k in range(5):
        try:
            print("downloading", url)
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=300) as r, \
                    open(dest + ".part", "wb") as f:
                while True:
                    b = r.read(1 << 20)
                    if not b:
                        break
                    f.write(b)
            os.replace(dest + ".part", dest)
            return dest
        except Exception as e:
            print("retry", e); time.sleep(15 * (k + 1))
    sys.exit("download failed: " + url)


def main():
    local = sys.argv[sys.argv.index("--zips") + 1] if "--zips" in sys.argv else None
    spec = json.load(open("configs/blocks.json", encoding="utf-8"))
    for pre, (ident, name, member) in COPIES.items():
        pages = sorted({v["src"][len(pre):-4] for v in spec.values() if v["src"].startswith(pre)})
        need = [n for n in pages if not os.path.exists(f"{pre}{n}.png")]
        if not need:
            continue
        z = zipfile.ZipFile(fetch(ident, name, local))
        os.makedirs(os.path.dirname(pre), exist_ok=True)
        for n in need:
            Image.open(io.BytesIO(z.read(member.format(n=n)))).convert("L").save(f"{pre}{n}.png")
            print("page", f"{pre}{n}.png")
    # Joly Romein (the pilot, configs/joly2_roman.json) reads whole pages: St Bride n102 as it is,
    # and Wellcome n107 scaled x1.1622 (cubic) to St Bride's frame
    if not os.path.exists("work/page0.png"):
        Image.open("work/pages/sb_0102.png").save("work/page0.png")
    if not os.path.exists("work/page1.png"):
        import cv2
        w = cv2.imread("work/pages_wel/wel_0107.png", 0)
        cv2.imwrite("work/page1.png", cv2.resize(w, None, fx=1.1622, fy=1.1622, interpolation=cv2.INTER_CUBIC))
    for k, v in spec.items():
        if not os.path.exists(v["out"]):
            subprocess.run([sys.executable, "-I", "-X", "utf8", "scripts/prep_block.py", "configs/blocks.json", k],
                           check=True, stdout=subprocess.DEVNULL)
    print(len(spec), "blocks ready")


if __name__ == "__main__":
    main()
