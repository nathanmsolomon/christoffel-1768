"""Extract Wellcome 1768 Enschede pages (IA b30530398) as PNG, original pixels.
Usage: python extract_wel.py 0107 0109 ...  -> work/pages_wel/wel_<n>.png"""
import sys, zipfile, io
from PIL import Image
z = zipfile.ZipFile("sources/raw/b30530398/b30530398_jp2.zip")
for n in sys.argv[1:]:
    im = Image.open(io.BytesIO(z.read(f"b30530398_jp2/b30530398_{n}.jp2"))).convert("L")
    im.save(f"work/pages_wel/wel_{n}.png"); print(n, im.size)
    im.resize((im.width * 3 // 10, im.height * 3 // 10)).save(f"work/pages_wel/wel_{n}_small.jpg")
