# One-off patch (Nov 13 2026): adds the mark_ligs setting to build.py, typelib_profile.py and the
# Colines profile. Backups: *.before_mark_ligs_nov13. Kept as the record of what was changed.
import json, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
NL = chr(92) + "n"      # the two characters backslash-n as they stand in build.py's source

p = 'build.py'; s = open(p, encoding='utf-8').read()


def rep(a, b):
    global s
    assert s.count(a) == 1, a
    s = s.replace(a, b)


rep("""        order.append(name)
        if uni:
            cmap[uni] = name
""", """        order.append(name)
        if uni:
            cmap[uni] = name
        elif len(ch) == 2 and unicodedata.combining(ch[1]):
            mark_sorts.append((ch, name))     # a whole sort typed as letter + combining mark (p + tilde)
""")
a = """    order, cmap, charstrings, advances, bounds = [".notdef", "space"], {0x20: "space"}, {}, {}, {}
"""
rep(a, a + """    mark_sorts = []
""")
rep("""    fam = (family or "Caslon 1734 Pica") + (" Impression" if variant == "impression" else "")
""", """    # Profile mark_ligs (Colines, Nov 13 2026): a sort such as p-tilde or q-tilde has no Unicode
    # character of its own; it is typed as the letter followed by a combining mark. So that it can
    # be typed at all, the mark gets an EMPTY zero-width glyph (nothing is drawn: no accent is
    # fabricated) and letter + mark is replaced by the whole measured sort (features ccmp and liga).
    mark_rules = []
    if _prof.get("mark_ligs"):
        for ch_, name_ in mark_sorts:
            base_ = cmap.get(ord(ch_[0])); mname = "uni%04X" % ord(ch_[1])
            if not base_:
                continue
            if mname not in charstrings:
                charstrings[mname] = T2CharStringPen(0, None).getCharString(); advances[mname] = 0
                order.append(mname); cmap[ord(ch_[1])] = mname
            mark_rules.append((f"{base_} {mname}", name_))
    fam = (family or "Caslon 1734 Pica") + (" Impression" if variant == "impression" else "")
""")
a = '    liga = "' + NL + '".join(f"  sub {seq} by {lig};" for seq, lig in rules if ok(seq, lig)) or "  sub space by space;"\n'
b = ('    liga = "' + NL + '".join(f"  sub {seq} by {lig};" for seq, lig in mark_rules + rules if ok(seq, lig)) or "  sub space by space;"\n'
     '    if mark_rules:\n'
     '        FEAT = FEAT.replace("feature liga {", "feature ccmp {' + NL + '" + "' + NL + '".join(f"  sub {seq} by {lig};" for seq, lig in mark_rules) + "' + NL + '} ccmp;' + NL + 'feature liga {", 1)\n')
rep(a, b)
if "import unicodedata" not in s:
    rep("from glyphnames import glyph_name  # noqa: E402", "import unicodedata\nfrom glyphnames import glyph_name  # noqa: E402")
open(p, 'w', encoding='utf-8').write(s)

p = 'typelib_profile.py'; s = open(p, encoding='utf-8').read()
rep("    unseen_median=True,", "    mark_ligs=False,            # build.py: letter + combining mark (p + U+0303) becomes the whole sort; the mark alone is an empty glyph\n    unseen_median=True,")
open(p, 'w', encoding='utf-8').write(s)

p = 'profiles/colines.json'; J = json.load(open(p, encoding='utf-8'))
J['mark_ligs'] = True
J['_why'] = J['_why'] + " Nov 13: mark_ligs on, so p-tilde / q-tilde can be typed (p + U+0303)."
json.dump(J, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print("patched")
