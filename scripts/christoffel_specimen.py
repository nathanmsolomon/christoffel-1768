"""Write specimen/specimen.typ: each Christoffel 1768 font set with the words of its own 1768 specimen
block, keeping only words whose every letter the font has (so nothing falls back or is invented).

Usage: python -I -X utf8 scripts/christoffel_specimen.py
then:  typst compile --ignore-system-fonts --font-path <release>/fonts specimen/specimen.typ specimen.pdf
"""
import json, os, re
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOUNTS = [  # (heading, file stem, family suffix, typst style, config)
    ("Joly Romein No. 2", "Joly", "Joly", "normal", "joly2_roman"),
    ("Joly Curcyf No. 2", "Joly", "Joly", "italic", "joly2_italic"),
    ("Parel Romein No. 3", "Parel", "Parel", "normal", "parel3_roman"),
    ("Parel Curcyf No. 3", "Parel", "Parel", "italic", "parel3_italic"),
    ("Robyn Romein No. 2", "Robyn", "Robyn", "normal", "robyn2_roman"),
    ("Robyn Curcyf", "Robyn", "Robyn", "italic", "robyn_italic"),
    ("Augustyn Duits No. 2", "AugustynDuits", "Augustyn Duits", "normal", "augustyn2_duits"),
    ("Mediaan Duits No. 2", "MediaanDuits", "Mediaan Duits", "normal", "mediaan2_duits"),
    ("Descendiaan Duits No. 2", "DescendiaanDuits", "Descendiaan Duits", "normal", "descendiaan2_duits"),
]


def short(fam):
    """The family name apps that read the legacy name (Typst, Word) see: Windows allows 31
    characters, so release_names.py shortens longer names in these steps (scripts/typelib.json)."""
    for a, b in ((" Impression", " Imp"), ("Christoffel 1768 ", "Christoffel "), (" Duits Imp", " Imp")):
        if len(fam) <= 31:
            break
        fam = fam.replace(a, b)
    return fam


def q(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def words(cfg, font):
    t = TTFont(font)
    have = set(chr(u) for u in t.getBestCmap())
    c = json.load(open(os.path.join(ROOT, "configs", cfg + ".json"), encoding="utf-8"))
    tr = c["trans"] if isinstance(c["trans"], str) else c["trans"]["0"]
    out = []
    toks = []
    for line in open(os.path.join(ROOT, tr), encoding="utf-8"):
        ws = line.split()
        if toks and toks[-1].endswith("-") and ws and len(toks[-1]) > 1:
            ws[0] = toks.pop()[:-1] + ws[0]
        toks += ws
    if True:
        for w in toks:
            if "LIG:" in w:
                continue
            plain = re.sub(r"\{([^}]*)\}", r"\1", w)
            if all(ch in have for ch in plain):
                out.append(plain)
    return out


def cut(text, n):
    if len(text) <= n:
        return text
    return text[:n].rsplit(" ", 1)[0]


def main():
    L = ['#set page(paper: "a4", margin: (x: 18mm, y: 16mm), footer: context align(center, text(font: "Libertinus Serif", size: 8pt, fill: luma(110), counter(page).display())))',
         '#set par(justify: false, spacing: 0pt)',
         '#let lab(t) = text(font: "Libertinus Serif", style: "normal", size: 8pt, fill: rgb("#8a2b1d"), t)',
         '#align(center)[#text(font: "Christoffel 1768 Joly", size: 30pt)[Christoffel 1768] #v(2mm) #text(font: "Libertinus Serif", size: 10pt)[Founts cut by Christoffel van Dijck, as printed in Enschedé\'s #emph[Proef van Letteren] (Haarlem, 1768)]]',
         '#v(3mm)',
         '#text(font: "Libertinus Serif", size: 8.5pt)[Each fount is set with words from its own specimen block, in the order printed, leaving out any word with a letter the font lacks. Each is shown at its measured body (the size it printed at), then enlarged; the Impression version follows. Nothing is set in a fallback font.]',
         '#v(6mm)']
    for head, stem, suf, st, cfg in FOUNTS:
        r = json.load(open(os.path.join(ROOT, "work", cfg + "_result.json"), encoding="utf-8"))
        body = round(r["pitch_in"] * 72, 1)
        style = "Italic" if st == "italic" else "Roman"
        ws = words(cfg, os.path.join(ROOT, "fonts", f"VanDijck{stem}-{style}.otf"))
        text = " ".join(ws)
        fam = "Christoffel 1768 " + suf
        big = 15 if "Duits" in suf else 14
        L.append(f'#block(breakable: false)[#lab[{head} · body {body} pt · {fam}{" Italic" if st == "italic" else ""}]')
        def blk(f, size, lead, n):
            return (f'#block[#set text(font: "{short(f)}", style: "{st}", size: {size}pt, features: ("hlig",))\n'
                    f'#set par(leading: {lead}pt)\n#{q(cut(text, n))}]')
        L.append('#v(1.5mm) ' + blk(fam, body, round(body * 0.25, 2), 420))
        L.append('#v(2.5mm) ' + blk(fam, big, round(big * 0.3, 1), 160))
        L.append('#v(1.5mm) #lab[Impression] #v(1mm) ' + blk(fam + " Impression", big, round(big * 0.3, 1), 160) + ']')
        L.append('#v(7mm)')
    os.makedirs(os.path.join(ROOT, "specimen"), exist_ok=True)
    open(os.path.join(ROOT, "specimen", "specimen.typ"), "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
    print("specimen/specimen.typ written")


if __name__ == "__main__":
    main()
