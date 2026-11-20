"""Usage: python -I scripts/make_blocks.py [fount ...]   (no names: cut every block)
Write configs/blocks.json (prep_block.py spec) for the Van Dijck founts and cut every block.
Copy 0 = St Bride (IA 20248_202208), working scale 1.0 (as the Joly No. 2 pilot);
copy 1 = Wellcome (IA b30530398), scaled x1.1622 to St Bride's frame (line pitch).
Blanks are given in St Bride page px and mapped onto the Wellcome page."""
import json, subprocess, sys
WS = 1.1622
F = json.load(open("configs/vd_founts.json", encoding="utf-8"))
B = json.load(open("configs/vd_boxes.json", encoding="utf-8"))
# one slant per fount for both copies: auto_slant hit its search limit on St Bride Joly (8.0) and gave
# 21.0 on St Bride Robyn; the consistent readings (Wellcome 15.75/15.25/15.0, St Bride Parel 14.25) set these
ITALIC = {"joly2_italic": 15.5, "parel3_italic": 14.75, "robyn_italic": 15.0}
# uncertain sorts, blanked so no wrong label can enter an average (St Bride page px)
BLANK = {"augustyn2_duits": [[1395, 3570, 1595, 3740]],     # run of long-s sorts after "v" (ſſſſi? unreadable)
         "mediaan2_duits": [[1848, 3740, 1925, 3860]],      # ornate sort before "ge" (identity unknown)
         "descendiaan2_duits": [[452, 2795, 545, 2895]],
         "parel3_italic": [[1150, 2236, 2045, 2260]]}     # top of the "Chr. van Dyk sculpsit." caption    # "ffſl"-like sorts after "noſoſovy"
spec = {}
for n, f in F.items():
    sb, wb = B[n]["sb"], B[n]["wel"]
    w0x, w0y = wb[0] + 30, wb[1] + 15      # unpadded Wellcome origin of the St Bride box
    m = lambda x, y: (round(w0x + (x - sb[0]) / WS), round(w0y + (y - sb[1]) / WS))
    bl = BLANK.get(n, [])
    sl = ITALIC.get(n, 0)
    spec[f"{n}_p0"] = dict(src=f"work/pages/sb_{f['sb']}.png", box=sb, ppi=600, rotate="auto", slant=sl,
                           blank=bl, out=f"work/{n}_p0.png")
    spec[f"{n}_p1"] = dict(src=f"work/pages_wel/wel_{f['wel']}.png", box=wb, ppi=round(600 / WS, 2), rotate="auto", slant=sl,
                           blank=[[*m(a, b), *m(c, d)] for a, b, c, d in bl], out=f"work/{n}_p1.png")
json.dump(spec, open("configs/blocks.json", "w", encoding="utf-8"), indent=1)
res = {}
ONLY = sys.argv[1:]
for k in spec:
    if ONLY and k.rsplit("_p", 1)[0] not in ONLY:
        continue
    r = subprocess.run([sys.executable, "-I", "scripts/prep_block.py", "configs/blocks.json", k], capture_output=True, text=True)
    print(r.stdout.strip() or r.stderr[-500:]); res[k] = r.stdout.strip()
