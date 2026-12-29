# Christoffel 1768: processes and materials

## 1. Aim

Fonts rebuilt from six founts cut by Christoffel van Dijck (1606–1669, Amsterdam), as
they were printed in Johannes Enschedé's type specimen *Proef van Letteren, welke gegooten
worden in de Nieuwe Haarlemsche Lettergieterij van J. Enschedé* (Haarlem, 1768). Van Dijck's
foundry passed after his death through the Elzeviers and Athias, and some of his matrices
reached Enschedé; the 1768 specimen marks those founts "Chr. van Dyk sculpsit."

The fonts are measured, not drawn. Every letter shape is the registered average of real
impressions in two copies of the specimen, and every sidebearing is solved from the
distances between printed neighbours. The same pipeline made Caslon 1734
(github.com/nathanmsolomon/caslon-1734) and Colines Gros-romain
(github.com/nathanmsolomon/colines-1531).

**The rule: measure, never invent.** A letter is in a font only when real impressions of
it exist in the fount's 1768 block. Nothing is borrowed from another size or face, and
nothing is drawn or completed by hand. A letter the block does not show is missing here.

## 2. Materials

### 2.1 The two copies

| Copy | Holder | Internet Archive | Resolution |
|---|---|---|---|
| 0 | St Bride Library, London | `20248_202208` | about 476 ppi on the type (used at its own scale) |
| 1 | Wellcome Collection, London | `b30530398` | scaled ×1.1622 to the St Bride copy's frame, measured from the line pitch (the IA ppi metadata is wrong) |

Each fount is one block of text on one page, so each font has exactly two impressions'
worth of text: the same block in each copy. The Wellcome page number is the St Bride page
number + 5.

### 2.2 The founts

| Fount | Published as | St Bride / Wellcome page | Measured body |
|---|---|---|---|
| Joly Romein No. 2 | Christoffel 1768 Joly, Regular | n102 / n107 | 6.6 pt |
| Joly Curcyf No. 2 | Christoffel 1768 Joly, Italic | n102 / n107 | 6.6 pt |
| Parel Romein No. 3 | Christoffel 1768 Parel, Regular | n104 / n109 | 5.9 pt |
| Parel Curcyf No. 3 | Christoffel 1768 Parel, Italic | n106 / n111 | 5.6 pt |
| Robyn Romein No. 2 | Christoffel 1768 Robyn, Regular | n106 / n111 | 4.6 pt |
| Robyn Curcyf | Christoffel 1768 Robyn, Italic | n106 / n111 | 4.6 pt |

The specimen also shows three blackletter founts marked as Van Dijck's (Augustyn, Mediaan and
Descendiaan Duits No. 2, pages n116–n120). They were in release 1.0 and are no longer part of
the project from 1.1; their configs and transcriptions are not included. The Descendiaan
Psalm-Nooten (music type, n130) has no letters and is not used. The body
is the line pitch measured on the scans.

### 2.3 Searched and not used

- Enschedé's 1748 and 1757 specimens (Internet Archive `20246`, `20249`): more impressions
  of some founts may be there; not yet harvested.
- Selden, *Opera Omnia* vol. 2 (1726): its roman is a different cut.
- The 1681 specimen of Daniel Elzevier's widow (Wikimedia Commons): about 190 ppi, enough
  for large sizes only.
- John A. Lane, *The Enschedé Type Specimens of 1768 & 1773* (1993), which says which 1768
  founts are really Van Dijck's, was not available. The attributions here are Enschedé's
  own captions.

## 3. Pipeline

1. **Blocks.** `scripts/fetch_sources.py` downloads both copies and cuts every block
   (`configs/blocks.json`, made by `scripts/make_blocks.py` from `configs/vd_founts.json`
   and `configs/vd_boxes.json`). Each block is deskewed; the italics are sheared upright by
   one slant per fount for both copies (Joly 15.5°, Parel 14.75°, Robyn 15.0°), since
   automatic slant was unreliable at these sizes. Uncertain sorts are blanked on both copies.
   Re-cut blocks match the ones the fonts were built from exactly for the Wellcome copy and
   to within a fraction of a grey level on a few pixels for St Bride (JPEG 2000 decoder
   rounding).
2. **Transcription.** `transcriptions/<fount>.txt`, read by eye line by line (OCR
   fragmented these small blocks). Ligature sorts are in braces (`{ſt}`, `{ſſ}`, `{ct}`,
   `{fi}`), `ꝛ` is r rotunda, `ĳ` the Dutch ij sort, `/` the virgule. `{LIG:…}` marks a
   doubtful word or sort (turned, broken, or from another fount): alignment places it so its
   neighbours stay in step, and the build drops it.
3. **Build.** `scripts/run_size.py configs/<fount>.json`: segmentation, alignment of every
   word to its transcription (three rounds), registration and averaging of each letter's
   impressions, spacing from printed neighbours, the OpenType build, a fidelity measure and
   automatic glyph checks. `scripts/run_vd_founts.py` builds them all in turn.

## 4. Decisions per fount

Every config carries its own `_…_why` notes. The fixes, all found by eye on contact sheets
of each font's averages:

| Fount | Problem | Fix |
|---|---|---|
| Joly Curcyf | the swash Q's tail runs under R, so Q+R were cut as one piece and later capitals slid; "Z." cut as one piece slid the lowercase | Q R as a doubtful word (Q dropped); `prefer_seg`, `relabel` and `drop_words` for the lowercase line |
| Parel Romein | "AB" set touching | transcribed as one word |
| Robyn Romein | box cut the last line's descenders; ct and ſt words slid on the last line | box extended; those words dropped (`drop_words`), so no ct or ſt ligature |
| Robyn Curcyf | a pied block: roman sorts in italic words, wide gaps inside words, specks, margin marks in the Wellcome copy | re-transcribed with roman and broken words as doubtful; box moved past the margin marks; word breaks fitted to expected word widths (`width_cuts`, `scripts/word_cuts.py`) instead of the widest gaps |

Config options: `prefer_seg` uses clean gap-cut words from segmentation where available;
`relabel` re-maps one line's labels; `drop_words` removes words found mis-cut in one copy;
`check_refs` names the reference averages for the glyph checker.

**Spacing (Nov 2026).** Two changes to how the sidebearings are solved:
- A letter built symmetrically, like n or o, now gets equal left and right sidebearings. The old
  solver's rows gave it a right side twice its left, which put symmetric letters off centre and
  showed most next to capitals.
- Letters whose sides have the same shape share one sidebearing (`side_groups` in each config).
  The groups are n-like and o-like left sides, and stem-like and bowl-like right sides. They are
  set per style: roman and italic. Before this, a side measured from only a few
  printed pairs could drift on its own.

Sorts measured from two pairs or fewer whose solved width was impossible (narrower than
0.6× their own ink) get their sides by `scripts/fix_widths.py`. It takes them in order from
the base letter, the ligature's own letters, a sister Christoffel fount of the same style, or,
last, Caslon Pica. Each one is marked in metrics.json. The fonts changed are Joly Curcyf (f, k,
s, w, y, z), Parel Romein (w and the Et-form &) and Robyn Curcyf (à).

A lighter tracing (a fixed 0.44 level with a heavier blur) was also tried and rejected. It
lowered the fidelity by 0.02–0.045 and left Parel Romein below the print. The outlines are
the area-matched trace, as in Caslon 1734 and Colines.

Two further experiments were tried on Robyn and rejected: harvesting the roman sorts of the
Robyn Curcyf block into Robyn Romein (they came out italic or mixed; 7 → 19 flagged glyphs),
and taking capitals from the same block into Robyn Curcyf (B, H and I came out upright).

## 5. Checks

- **Fidelity**: the median IoU between each font glyph and its printed impressions, against
  the IoU of the impressions with each other (README table). The font beats the print in
  every case.
- **Glyph checks** (`check_glyphs.py`): shape and proportion tests against reference
  averages. Flags remaining at release: Joly Romein 1 (J), Joly Curcyf 9, Parel Romein 2 (j v),
  Parel Curcyf 7 (mostly false alarms; the swash Q is genuine), Robyn Romein 7, Robyn
  Curcyf 12.
- **Eye review**: a contact sheet of every font's averages, and per-impression sheets for
  flagged letters.

## 6. What each font contains

Clean versions (the Impression versions match, except that Robyn Curcyf Impression also
has g). No font has figures.

| Font | Capitals | Lowercase | Punctuation | Ligatures |
|---|---|---|---|---|
| Joly Regular | AIJMNPRSU | abcdefghijlmnopqrstuvwæſ | & , - . : ; | ſi ſt ſſ |
| Joly Italic | ABCDEFGHIJKLNOPRSTUVWXYZ | abcdefghijklmnopqrstuvwxyzæſ | & , . | ſt ſſ |
| Parel Regular | ABCDEGHIKLMNOPRTWXYZ | abcdefghijklmnopqrstuvwxæſ | & , - . | ct fi ſi ſt ſſ |
| Parel Italic | ACDEFILMNPQTVW | abcdefghijlmnopqrstuvwyſ | & , - . : | ct fi fl ſt ſſ |
| Robyn Regular | BCEIJMNPRTVW | abcdefghijlmnopqrstuvwxyæſ | & , - . ; | ſſ |
| Robyn Italic | AMPTVWZ | abcdeijlmnopqrstuàſ | , . ; | ct ſt |

W in Parel Italic and in both Robyn fonts, and w in Joly Regular, Parel Italic and Robyn Regular, are two
V's or v's set close. Where a font has no J it gives I, and where it has V but no U it gives V.

### Letters rebuilt for 1.4

45 letters were cut again from chosen prints in the Wellcome copy, which is much sharper than the St Bride one, at the
true scale of the block and seated on their own printed line. Most rest on a single print; Robyn Curcyf c and p average
five and four. `configs/repairs_1_4.json` gives the block, line and position of each. The fidelity of a few of them reads low because
the measure compares them with pieces the alignment had labelled wrongly.

### Known weak glyphs

- **Robyn Curcyf**: the weakest font. j rests on one worn print; g failed the clean build and is
  in the Impression version only.
- Parel Romein: j is thin and broken; O has a small gap at the lower left, as printed.
- Joly Curcyf: k, w and y have one impression each; U is soft.
- Robyn Romein: ſſ carries a speck.
- The Impression versions use one real impression per glyph, and some of those are damaged:
  Robyn Romein Impression's M is a broken sort.

## 7. Names

Published as **Christoffel 1768**, after the punchcutter and the specimen. "Van Dijck" is
the name of a Monotype typeface, and "DTL Elzevir" is the Dutch Type Library's revival of
Van Dijck's types; these fonts are unrelated to either. The working files in the pipeline
use the name "Van Dijck" (`fonts/VanDijck*.otf`, configs, scripts); the release step
renames them.
