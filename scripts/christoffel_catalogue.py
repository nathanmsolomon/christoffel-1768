"""Write specimen/catalogue.typ: every glyph of the twelve Christoffel 1768 fonts, with the number
of printed impressions each clean glyph was averaged from, and what each font lacks.

Usage: python -I -X utf8 scripts/christoffel_catalogue.py
then:  typst compile --ignore-system-fonts --font-path <release>/fonts specimen/catalogue.typ catalogue.pdf
(the .typ names the published families, so compile it against the renamed release fonts).

Reads fonts/*.otf (cmap and GSUB ligatures) and each face's final averages (glyphs.json, impression
counts). Nothing is set in a fallback font: a character the font lacks is listed, not drawn.
"""
import os, json, unicodedata
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SB, WEL = "St Bride copy", "Wellcome copy"
FOUNTS = [  # (heading, file stem, published family, style, config)
    ("Joly Romein No. 2", "Joly", "Roman", "joly2_roman"),
    ("Joly Curcyf No. 2", "Joly", "Italic", "joly2_italic"),
    ("Parel Romein No. 3", "Parel", "Roman", "parel3_roman"),
    ("Parel Curcyf No. 3", "Parel", "Italic", "parel3_italic"),
    ("Robyn Romein No. 2", "Robyn", "Roman", "robyn2_roman"),
    ("Robyn Curcyf", "Robyn", "Italic", "robyn_italic"),
]
PAGES = {"Joly": "St Bride n102 / Wellcome n107", "Parel": "n104, n106 / n109, n111", "Robyn": "n106 / n111",
         "AugustynDuits": "n116 / n121", "MediaanDuits": "n118 / n123", "DescendiaanDuits": "n120 / n125"}


def short(fam):
    """The family name apps that read the legacy name (Typst, Word) see: Windows allows 31
    characters, so release_names.py shortens longer names in these steps (scripts/typelib.json)."""
    for a, b in ((" Impression", " Imp"), ("Christoffel 1768 ", "Christoffel "), (" Duits Imp", " Imp")):
        if len(fam) <= 31:
            break
        fam = fam.replace(a, b)
    return fam


def faces():
    out = []
    for head, stem, style, cfg in FOUNTS:
        r = json.load(open(os.path.join(ROOT, "work", cfg + "_result.json"), encoding="utf-8"))
        body = round(r["pitch_in"] * 72, 1)
        fam = "Christoffel 1768 " + {"AugustynDuits": "Augustyn Duits", "MediaanDuits": "Mediaan Duits",
                                     "DescendiaanDuits": "Descendiaan Duits"}.get(stem, stem)
        st = "italic" if style == "Italic" else "normal"
        src = f"Enschedé, Proef van Letteren (Haarlem, 1768): {SB} and {WEL}, Internet Archive pages {PAGES[stem]}."
        out.append((head, f"VanDijck{stem}-{style}.otf", short(fam), st, r["templates"], body, src))
        out.append((head + ", Impression", f"VanDijck{stem}Impression-{style}.otf", short(fam + " Impression"), st, None, body,
                    "As above, but each glyph is the single most typical real impression."))
    return out


# what a Dutch, Latin or German text of the time could call for; anything here a font lacks is listed
EXPECTED = (list("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789")
            + list(".,;:?!()&-'") + ["ſ", "æ"])
NEVER = set()
STANDINS = {("J", "I"), ("U", "V")}
# letters rebuilt for 1.4 from chosen prints of the Wellcome copy: their own impression counts
REPAIRS = json.load(open(os.path.join(ROOT, "configs", "repairs_1_4.json"), encoding="utf-8"))
FEATS = '("liga", "hlig", "ccmp")'
PRES = {"ﬀ": "ff", "ﬁ": "fi", "ﬂ": "fl", "ﬃ": "ffi", "ﬅ": "ſt"}  # presentation forms


def esc(s):
    return "".join("\\" + c if c in '\\#*_[]$@<>`"~=/+-' else c for c in s)


def inventory(path):
    t = TTFont(path)
    cmap = t.getBestCmap()
    rev = {g: chr(u) for u, g in cmap.items()}
    items = {}
    for u, g in sorted(cmap.items()):
        if u in (0x20, 0x0303) or g == ".notdef":
            continue
        if (chr(u), g) in STANDINS:      # J typed as I, U as V: listed under the letter it is
            continue
        items[g] = chr(u)
    for L in t["GSUB"].table.LookupList.Lookup:
        for st in L.SubTable:
            st = getattr(st, "ExtSubTable", st)
            for first, ligs in getattr(st, "ligatures", {}).items():
                for l in ligs:
                    s = rev.get(first, "") + "".join("\u0303" if c == "uni0303" else rev.get(c, "") for c in l.Component)
                    items.setdefault(l.LigGlyph, unicodedata.normalize("NFC", s))
    return items


def counts(avg):
    if not avg:
        return {}
    g = json.load(open(os.path.join(ROOT, avg, "glyphs.json"), encoding="utf-8"))["glyphs"]
    return {unicodedata.normalize("NFC", v["ch"]): v["n"] for v in g.values()}


def sort_key(s):
    c = s[0]
    grp = 0 if c.isupper() else 1 if c.islower() or c == "ſ" else 2 if c.isdigit() else 3
    return (grp, unicodedata.normalize("NFD", s)[0].lower(), len(s), s)


def main():
    out = ['#set page(paper: "a4", margin: (x: 16mm, y: 15mm), footer: context align(center, text(size: 8pt, fill: luma(110), counter(page).display())))',
           '#set text(font: "Libertinus Serif", size: 9pt)',
           '#let lab(t) = text(size: 6.5pt, fill: luma(90), t)',
           '#align(center)[#text(size: 20pt)[Christoffel 1768] #linebreak() #text(size: 10pt)[Catalogue of the twelve fonts: every glyph, and what each lacks]]',
           '#v(4mm)',
           '#text(size: 8.5pt)[Each cell shows a glyph at 24 pt. Under the clean fonts, the number is how many printed impressions the glyph was averaged from (1 or 2: eye-checked impressions; “two V”: two V’s set close, as printers of the time did for W). Ligatures are reached by typing their letters. Nothing is set in a fallback font.]',
           '#v(3mm)']
    summary = []
    for head, fn, fam, style, avg, body, src in faces():
        items = inventory(os.path.join(ROOT, "fonts", fn))
        n = counts(avg)
        if avg:
            for g, r in REPAIRS.get(fn[8:-4], {}).items():
                if g in items:
                    n[items[g]] = r["impressions_used"]
            for w, v in (("W", "V"), ("w", "v")):      # two V's set close: no impressions of its own
                if w in items and w not in n:
                    n[w] = 0
        chars = set(items.values())
        st_ = {a for a, b in STANDINS if a not in chars and b in chars}
        missing = [c for c in EXPECTED if c not in chars and c not in st_]
        summary.append((head, len(items), missing))
        out.append(f'#block(breakable: false)[#heading(level: 2)[{esc(head)}: {len(items)} glyphs] #text(size: 8pt)[{esc(src)} Body {body} pt.]]')
        cells = []
        for s in sorted(set(items.values()), key=sort_key):
            c = PRES.get(s, s)
            k = (f" · {n[c]}" if n[c] else " · two " + ("V" if c == "W" else "v")) if c in n else ""
            name = "U+" + "+".join(f"{ord(c):04X}" for c in s) if len(s) == 1 else esc(s)
            cells.append(f'box(width: 100%)[#align(center)[#text(font: "{fam}", style: "{style}", size: 24pt, features: {FEATS}, top-edge: "ascender", bottom-edge: "descender", "{s.replace(chr(92), chr(92)*2).replace(chr(34), chr(92)+chr(34))}") #linebreak() #lab[{name}{k}]]]')
        out.append("#grid(columns: 10, row-gutter: 2.5mm, column-gutter: 1mm,\n  " + ",\n  ".join(cells) + ")")
        ms = ", ".join(("*" + esc(c) + "*" if c in NEVER else esc(c)) for c in missing)
        out.append(f'#v(2mm) #text(size: 8.5pt)[*Not in this font:* {ms or "nothing"}. {(" ".join(a + " gives " + b + "." for a, b in sorted(STANDINS) if a in st_) + " ") if st_ else ""}(Most are simply absent from the short specimen blocks; figures were not shown.)]')
        out.append("#v(6mm)")
    open(os.path.join(ROOT, "specimen", "catalogue.typ"), "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
    for head, k, m in summary:
        print(f"{head}: {k} glyphs; missing {' '.join(m)}")


if __name__ == "__main__":
    main()
