# Extending Christoffel 1768

How to rebuild the fonts or work on a fount. Read DOCUMENTATION.md first: its rule
(measure, never invent) decides what may go into a font.

## Setup

- Python 3.12+ and `pip install numpy opencv-python pillow fonttools potracer scipy`.
  The `.sh` scripts need a POSIX shell (Git Bash on Windows).
- `python -I -X utf8 scripts/fetch_sources.py` downloads both copies of the 1768 specimen
  from the Internet Archive (about 330 MB) into `sources/raw/`, extracts the pages used and
  cuts every block into `work/`.
- Typst, for the catalogue and specimen.

All intermediate data goes to `work/` (not in the repository): aligned letter crops
(`work/<fount>_al_p<copy>/`), averages (`work/<fount>_avg3/` or `_avgF/`: avg_/std_/inst_<glyph>.png,
glyphs.json, metrics.json) and run results (`work/<fount>_result.json`).

## Rebuild

```sh
python -I -X utf8 scripts/run_size.py configs/joly2_roman.json     # one fount
python -I -X utf8 scripts/run_vd_founts.py                         # the other five in turn
python -I -X utf8 scripts/make_ttf.py fonts/ttf fonts/*.otf
```

Add `--reuse` to `run_size.py` to keep the alignment and redo only the merge, averages,
spacing and build. The builds write `fonts/VanDijck*.otf` (the working name); the published
files are those renamed to "Christoffel 1768" (see DOCUMENTATION.md section 7).

## Work on a fount

1. **Look first.** Make a contact sheet of the averages
   (`python -I scripts/avg_sheet.py work/<fount>_avg3 sheet.png`) and of the impressions of
   any doubtful letter (`scripts/review_sheet.py`). A wrong letter usually means a word was
   cut in the wrong place and its neighbours took each other's labels.
2. **Fix the cause.** In order of preference: correct the transcription (a misread sort,
   two sorts set touching, a turned or foreign sort marked `{LIG:…}`); correct the block box;
   set `prefer_seg`; drop the mis-cut words of one copy with `drop_words`
   (`{"<copy>": [[line, word], …]}`, both 0-based); re-map a slid line with `relabel`; for a
   pied block, `width_cuts`.
3. **Rebuild and compare** the fidelity, the glyph checks and the contact sheet with the
   previous build. Keep a fix only if the letters get better by eye.

## Add impressions

Enschedé's 1748 and 1757 specimens (Internet Archive `20246`, `20249`) may show some of
these founts again. A new block needs its own entry in `configs/blocks.json`, a
transcription, and an added copy in the fount's config (`trans`, `images`, `boxes`). Check
the body first: the line pitch must match, or it is another fount.

**Never** draw a letter, borrow it from another fount or size, or adapt another letter.
