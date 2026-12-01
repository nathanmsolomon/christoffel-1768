"""Re-estimate the side spacing of sorts the spacing solver could not measure, then rebuild the fonts.

Usage: python -I -X utf8 scripts/fix_widths.py <config name> [...]   (from the Van Dijck folder)
       add --dry to list the changes without writing or building

These founts give few printed pairs (two copies of a short block). A sort seen in one or two pairs gives
the solver one equation for two unknowns, and it can return a zero or negative width (Joly Curcyf s y z
k w f came out at 0, so they overprinted their neighbours). A sort is re-estimated when it was measured
from at most 2 pairs AND its width is under 0.6 of its ink, or a side is more negative than 0.25 of its
ink. The estimate, as fractions of this sort's own ink width:
  0. alternates (&.alt) and accented letters: this fount's base letter;
  1. ligatures and ae/oe: the first component's left and last component's right side, from this fount;
  2. the same character in a sister Christoffel fount of the same style, where measured from >= 3 pairs;
  3. the same character in Caslon Pica (Caslon's design follows the Dutch types), same style.
Every change is marked "source" in metrics.json (a backup metrics_before_fix_widths.json is kept once);
outlines are not touched. The fonts (clean, Impression, and the upright build for fidelity) are then
rebuilt with the same arguments run_size.py uses. Run it again after any run_size.py of these founts.
Nov 25 2026 (user: "fix them").
"""
import sys, os, json, shutil, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = "the shared library"
SISTERS = {"Roman": ["joly2_roman", "parel3_roman", "robyn2_roman"],
           "Italic": ["joly2_italic", "parel3_italic", "robyn_italic"]}
CASLON = {"Roman": "../caslon-1734/work/pica_roman_avg4",
          "Italic": "../caslon-1734/work/pica_italic_avg11"}
PARTS = {"æ": "ae", "œ": "oe", "Æ": "AE", "Œ": "OE"}


def result(nm):
    return json.load(open(f"{ROOT}/work/{nm}_result.json", encoding="utf-8"))


def metrics(avg):
    return json.load(open(os.path.join(avg, "metrics.json"), encoding="utf-8"))["glyphs"]


def sane(v):
    return v.get("pairs", 0) >= 3 and v.get("inkw", 0) > 0 and v["adv"] >= 0.6 * v["inkw"] \
        and min(v["lsb"], v["rsb"]) >= -0.25 * v["inkw"]


def degenerate(v):
    ink = v.get("inkw", 0)
    return ink > 0 and v.get("pairs", 99) <= 2 and "source" not in v and \
        (v["adv"] < 0.6 * ink or min(v["lsb"], v["rsb"]) < -0.25 * ink)


def fix(nm, dry):
    C = json.load(open(f"{ROOT}/configs/{nm}.json", encoding="utf-8")); style = C["style"]
    avg = os.path.join(ROOT, result(nm)["templates"]); mp = os.path.join(avg, "metrics.json")
    M = json.load(open(mp, encoding="utf-8")); g = M["glyphs"]
    refs = [(s, metrics(os.path.join(ROOT, result(s)["templates"]))) for s in SISTERS[style] if s != nm]
    refs.append(("Caslon Pica", metrics(CASLON[style])))
    changed = []
    for c, v in g.items():
        if not degenerate(v):
            continue
        if c.startswith("LIG:"):      # doubtful words: placed by alignment, dropped by the build
            continue
        ink = v["inkw"]
        import unicodedata
        base = c.split(".")[0] if "." in c and len(c) > 1 else (unicodedata.normalize("NFD", c)[0] if len(c) == 1 else c)
        parts = "" if base != c else PARTS.get(c, c if len(c) > 1 else "")
        if base != c and base in g and sane(g[base]):
            lsb = g[base]["lsb"] / g[base]["inkw"] * ink; rsb = g[base]["rsb"] / g[base]["inkw"] * ink
            src = f"estimated: this fount's {base} sidebearings, as fractions of ink"
        elif parts and all(p in g for p in parts) and all(sane(g[p]) for p in (parts[0], parts[-1])):
            lsb = g[parts[0]]["lsb"] / g[parts[0]]["inkw"] * ink; rsb = g[parts[-1]]["rsb"] / g[parts[-1]]["inkw"] * ink
            src = f"estimated: this fount's {parts[0]} left and {parts[-1]} right side, as fractions of ink"
        else:
            hit = next(((n, r[c]) for n, r in refs if c in r and sane(r[c])), None)
            if not hit:
                print(f"  {nm} {c}: degenerate ({v['pairs']} pairs) and no reference; left as it is"); continue
            n, r = hit; lsb, rsb = r["lsb"] / r["inkw"] * ink, r["rsb"] / r["inkw"] * ink
            src = f"estimated: {n}'s sidebearings as fractions of ink ({r['pairs']} pairs there)"
        g[c] = dict(v, adv=float(lsb + ink + rsb), lsb=float(lsb), rsb=float(rsb),
                    source=src + f"; measured from {v.get('pairs')} pair(s) here, solver gave adv {v['adv']:.1f} px")
        changed.append(f"{c} {v['adv']:.1f}->{lsb + ink + rsb:.1f}px ({src.split(':')[1].split(' as')[0].strip()})")
    print(nm + ":", "; ".join(changed) or "nothing degenerate")
    if dry or not changed:
        return bool(changed)
    bk = os.path.join(avg, "metrics_before_fix_widths.json")
    if not os.path.exists(bk):
        shutil.copy(mp, bk)
    json.dump(M, open(mp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return True


def build(nm):
    C = json.load(open(f"{ROOT}/configs/{nm}.json", encoding="utf-8")); R = result(nm)
    tpl = os.path.join(ROOT, R["templates"]); pitch = str(R["pitch_px"])
    fam, style = C["family"], C["style"]; base = fam.replace(" ", "")
    common = [f"--family={fam}", f"--style={style}"] + ([f"--slant={C['slant']}"] if C.get("slant") else [])
    env = dict(os.environ, TYPELIB_PROJECT=ROOT)
    jobs = [("clean", f"fonts/{base}-{style}.otf", common), ("impression", f"fonts/{base}Impression-{style}.otf", common),
            ("clean", f"work/{nm}_upright.otf", [f"--family={fam}", f"--style={style}"])]
    for v, out, args in jobs:
        r = subprocess.run([sys.executable, "-I", "-X", "utf8", f"{LIB}/build.py", tpl, v, pitch, out] + args,
                           cwd=ROOT, env=env, capture_output=True, text=True)
        if r.returncode:
            sys.exit(f"build failed for {out}:\n{r.stderr[-1500:]}")
    print(f"  rebuilt {nm}")


if __name__ == "__main__":
    dry = "--dry" in sys.argv
    for nm in [a for a in sys.argv[1:] if not a.startswith("--")]:
        if fix(nm, dry) and not dry:
            build(nm)
