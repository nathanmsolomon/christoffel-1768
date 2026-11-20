# Christoffel 1768

Digital reconstructions of nine founts cut by **Christoffel van Dijck** (1606–1669), the
Amsterdam punchcutter, as they were still printed a century later in Johannes Enschedé's
type specimen *Proef van Letteren* (Haarlem, 1768). Every fount used here is captioned
"Chr. van Dyk sculpsit." in that book. The fonts are built from impressions of the real
type on two surviving copies of the specimen, not redrawn.

![Specimen](specimen/specimen1.png)

## The fonts

Six families: three of roman (*Romein*) with italic (*Curcyf*), and three blackletter
(*Duits*, "German"), named after the Dutch size names the specimen uses.

| Family | Style | 1768 fount | Body | Glyphs | Fidelity: font vs print (print vs print) |
|---|---|---|---|---|---|
| Christoffel 1768 Joly | Regular | Joly Romein No. 2 | 6.6 pt | 41 | **0.809** (0.773) |
| | Italic | Joly Curcyf No. 2 | 6.6 pt | 57 | **0.804** (0.745) |
| Christoffel 1768 Parel | Regular | Parel Romein No. 3 | 5.9 pt | 55 | **0.788** (0.766) |
| | Italic | Parel Curcyf No. 3 | 5.6 pt | 46 | **0.763** (0.701) |
| Christoffel 1768 Robyn | Regular | Robyn Romein No. 2 | 4.6 pt | 42 | **0.765** (0.713) |
| | Italic | Robyn Curcyf | 4.6 pt | 30 | **0.728** (0.654) |
| Christoffel 1768 Augustyn Duits | Regular | Augustyn Duits No. 2 | 13.4 pt | 49 | **0.882** (0.851) |
| Christoffel 1768 Mediaan Duits | Regular | Mediaan Duits No. 2 | 11.9 pt | 45 | **0.897** (0.863) |
| Christoffel 1768 Descendiaan Duits | Regular | Descendiaan Duits No. 2 | 9.8 pt | 42 | **0.880** (0.842) |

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
in a font only when real impressions of it exist in the 1768 blocks. The catalogue
([specimen/Christoffel1768_catalogue.pdf](specimen/Christoffel1768_catalogue.pdf)) shows
every glyph, the number of impressions it was averaged from, and what each font lacks.

Known weak letters (see DOCUMENTATION.md):

- **Robyn Curcyf** is the weakest: worn type in a block that mixes roman sorts into the
  italic. Its lowercase is good, but c, p, j, P, T and M rest on one or two poor impressions,
  and g is in the Impression version only.
- Joly Curcyf has no Q; Robyn Romein has no ct or ſt ligature; Descendiaan Duits has rough
  r, s and ĳ.

The two smallest founts (Robyn, about 4.6 pt; Parel, about 5.8 pt) are small for the
scans (the St Bride copy is about 476 ppi), so their outlines are softer than the larger ones.

## Using the fonts

- The body is the measured line pitch: set each font at the size in the table above to
  match the specimen at actual size, or larger for display.
- Long s: type ſ (U+017F). Ligatures such as ſt, ſſ, ſi, ct, fi and fl, where a fount has
  them, come from typing their letters (standard ligatures on).
- Blackletter: r rotunda is ꝛ (U+A75B), the Dutch ij sort is ĳ (U+0133), and the virgule
  (slash used as a comma) is /.
- In Microsoft Word, Font > Advanced > Ligatures: All.

## Installing

Download the fonts from the **Releases** page: one zip of TrueType fonts, one of OpenType,
each with installation notes. Install **one** of the two sets, not both: they share font
names.

- **Microsoft Word and Office: use `fonts/ttf/`** (TrueType outlines). Word on Windows does
  not lay out OpenType fonts with CFF outlines correctly. Word shows the longer families under
  shortened names (Windows allows 31 characters), for example "Christoffel Descendiaan Duits".
- **Everything else (InDesign, Affinity, LibreOffice, macOS, the web): `fonts/`** (OpenType,
  CFF outlines). These are the reference versions.

## Repository

- `fonts/`: the eighteen OpenType (CFF) fonts; `fonts/ttf/`: the same with TrueType outlines.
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

## Credits

Scans: **St Bride Library**, London, and the **Wellcome Collection**, via the **Internet
Archive**. Attributions follow the captions in Enschedé's 1768 specimen; they have not yet
been checked against John A. Lane, *The Enschedé Type Specimens of 1768 & 1773* (1993).

Made with the same pipeline as [Caslon 1734](https://github.com/nathanmsolomon/caslon-1734)
and [Colines Gros-romain](https://github.com/nathanmsolomon/colines-1531).

## Licence

Fonts: [SIL Open Font License 1.1](OFL.txt), Reserved Font Name "Christoffel 1768".
Code and documentation: [MIT](LICENSE).
