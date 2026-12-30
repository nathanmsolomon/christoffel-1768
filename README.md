# Christoffel 1768

Digital reconstructions of six founts cut by **Christoffel van Dijck** (1606–1669), the
Amsterdam punchcutter, as they were still printed a century later in Johannes Enschedé's
type specimen *Proef van Letteren* (Haarlem, 1768). Every fount used here is captioned
"Chr. van Dyk sculpsit." in that book. The fonts are built from impressions of the real
type on two surviving copies of the specimen, not redrawn.

![Specimen](specimen/specimen1.png)

## The fonts

Three families, each a roman (*Romein*) with its italic (*Curcyf*), named after the Dutch
size names the specimen uses.

| Family | Style | 1768 fount | Body | Glyphs | Fidelity: font vs print (print vs print) |
|---|---|---|---|---|---|
| Christoffel 1768 Joly | Regular | Joly Romein No. 2 | 6.6 pt | 41 | **0.811** (0.773) |
| | Italic | Joly Curcyf No. 2 | 6.6 pt | 57 | **0.802** (0.745) |
| Christoffel 1768 Parel | Regular | Parel Romein No. 3 | 5.9 pt | 56 | **0.795** (0.766) |
| | Italic | Parel Curcyf No. 3 | 5.6 pt | 46 | **0.768** (0.701) |
| Christoffel 1768 Robyn | Regular | Robyn Romein No. 2 | 4.6 pt | 42 | **0.769** (0.713) |
| | Italic | Robyn Curcyf | 4.6 pt | 30 | **0.721** (0.654) |

Each family comes in two versions:

- **Christoffel 1768 …**: the shape of the type itself, estimated by registering and
  averaging every impression of each letter in both copies.
- **Christoffel 1768 … Impression**: one real, typical impression of each sort, as it
  printed, with its ink spread and wear.

Fidelity is the median overlap (IoU) between each letter of the font and its printed
impressions; in every font it beats the overlap of the impressions with each other.

## Partial fonts, on purpose

A specimen shows each fount in a short block of text, often only six or eight lines, so
**no font here has a full alphabet, and none has figures**. Nothing is invented: a letter is
in a font only when real impressions of it exist in the 1768 blocks. The only stand-ins are those
printers of the time used, where a fount shows no such letter: two V's set close for W (v's for w),
I for J and V for U. The catalogue
([specimen/Christoffel1768_catalogue.pdf](specimen/Christoffel1768_catalogue.pdf)) shows
every glyph, the number of impressions it was averaged from, and what each font lacks.

Known weak letters (see DOCUMENTATION.md):

- **Robyn Curcyf** is the weakest: worn type in a block that mixes roman sorts into the
  italic. Its j comes from one worn print, and g is in the Impression version only.
- Parel Romein's j is thin and broken, and its O has a small gap, as printed.
- Joly Curcyf and Joly Romein have no Q; Robyn Romein has no ct or ſt ligature.

The two smallest founts (Robyn, about 4.6 pt; Parel, about 5.8 pt) are small for the
scans (the St Bride copy is about 476 ppi), so their outlines are softer than the larger ones.

## Using the fonts

- The body is the measured line pitch: set each font at the size in the table above to
  match the specimen at actual size, or larger for display.
- Long s: type ſ (U+017F). Ligatures such as ſt, ſſ, ſi, ct, fi and fl, where a fount has
  them, come from typing their letters (standard ligatures on).
- Parel Regular has a second, Et-form &: Stylistic Set 1.
- In Microsoft Word, Font > Advanced > Ligatures: All.

## Installing

Download the fonts from the **Releases** page: one zip of TrueType fonts, one of OpenType,
each with installation notes. Install **one** of the two sets, not both: they share font
names.

- **Microsoft Word and Office: use `fonts/ttf/`** (TrueType outlines). Word on Windows does
  not lay out OpenType fonts with CFF outlines correctly. Word shows the Impression families under
  shortened names (Windows allows 31 characters), for example "Christoffel 1768 Parel Imp".
- **Everything else (InDesign, Affinity, LibreOffice, macOS, the web): `fonts/`** (OpenType,
  CFF outlines). These are the reference versions.

## Repository

- `fonts/`: the twelve OpenType (CFF) fonts; `fonts/ttf/`: the same with TrueType outlines.
- `specimen/`: a specimen and the catalogue, with their Typst sources.
- `DOCUMENTATION.md`: sources, the pipeline, decisions, checks, and what each font contains.
- `EXTENDING.md`: how to rebuild the fonts or work on a fount.
- `scripts/`, `configs/`, `transcriptions/`: the complete pipeline (Python), the block
  settings and the hand-checked transcriptions.
- The scans are not redistributed: `scripts/fetch_sources.py` downloads both copies from the
  Internet Archive and cuts the exact blocks used.

## Why "Christoffel 1768"

The fonts are named after the punchcutter and the specimen they come from. "Van Dijck" is
the name of a Monotype typeface, and DTL Elzevir is another revival of Van Dijck's types;
these fonts are unrelated to either.

## Changes

- **1.4.1** (December 2026): no letter changes its look. The w of three Impression fonts, two v's set close, had overlapping
  outlines, which could leave small gaps in cutting or engraving software; it is now one outline.
  The box shown for a missing character is an open box again, not a black one.
- **1.4** (December 2026): 45 more letters rebuilt, each from one to five chosen prints in the sharper
  Wellcome copy (`configs/repairs_1_4.json` lists them). Among them the W and w of Joly Curcyf and Parel
  Romein, which had filled in, and the c, P, T and V of Robyn Curcyf, which had been cut from other letters.
  Letters set much too loose or too tight are respaced. Joly Romein, Parel Romein and Robyn Curcyf
  now stand on the baseline (they floated 56, 17 and 47 units above it), so text set with an earlier version shifts slightly.
  New: W and w from two V's or v's, J from I and U from V where a font lacks them; the Et-form & of Parel Regular can be typed.
  These letters were set into the finished fonts, so a plain run of the scripts does not reproduce them.
- **1.3** (December 2026): 65 badly formed letters rebuilt, in the regular fonts. Some averages had wrong letters, blotted or broken
  impressions among their copies; those copies are left out and the letter averaged again from the
  good ones, or taken from the only good one. No shape is invented.
  In the Impression fonts 72 letters change; twelve of these capitals (Joly Curcyf A P W and Romein P,
  Parel Romein O W Y, Robyn Curcyf M V Z and Romein P T) had lost part of the letter at a break in
  the print. These letters were picked by hand and set into the
  finished fonts, so a plain run of the scripts does not reproduce them.
- **1.2** (December 2026): no more ink wedges where two strokes nearly meet. The tracing step
  that restores faint hairlines used to fill the narrow gap between close strokes, capping a
  stroke with a small diamond or joining two strokes. 47 letters across the six founts lose
  such a wedge; nothing else changes.
- **1.1** (December 2026): spacing re-solved. Symmetric letters such as n and o now get equal
  sidebearings; before, the solver gave them a right side twice the left. Letters whose sides
  have the same shape share one sidebearing, and a few sorts measured from too few printed
  pairs to give a possible width (Joly Curcyf f k s w y z, Parel Romein w and the Et-form &,
  Robyn Curcyf à) take their sides from related letters. The letter shapes are unchanged.
  The three blackletter founts of 1.0 (Augustyn, Mediaan and Descendiaan Duits) are no
  longer part of the project; they remain in the 1.0 release.
- **1.0** (November 2026): first release, nine founts.

## Credits

Scans: **St Bride Library**, London, and the **Wellcome Collection**, via the **Internet
Archive**. Attributions follow the captions in Enschedé's 1768 specimen; they have not yet
been checked against John A. Lane, *The Enschedé Type Specimens of 1768 & 1773* (1993).

Made with the same pipeline as [Caslon 1734](https://github.com/nathanmsolomon/caslon-1734)
and [Colines Gros-romain](https://github.com/nathanmsolomon/colines-1531).

## Licence

Fonts: [SIL Open Font License 1.1](OFL.txt), Reserved Font Name "Christoffel 1768".
Code and documentation: [MIT](LICENSE).
