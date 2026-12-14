# Fonts

Subsets of three typefaces, inlined into the page as base64 by `build/build.py` so the page makes no font requests:

| File | Face | Used for |
| --- | --- | --- |
| `bc600.woff2`, `bc700.woff2` | Barlow Condensed 600 and 700 | headings, wordmark |
| `b400.woff2`, `b600.woff2` | Barlow 400 and 600 | body text, buttons |
| `m400.woff2`, `m500.woff2` | IBM Plex Mono 400 and 500 | labels, drawing annotations |

All three are under the SIL Open Font License 1.1. The licence texts are in `licenses/`.

## How they were made

From the latin woff2 files in the `@fontsource/barlow-condensed`, `@fontsource/barlow` (5.3.1) and `@fontsource/ibm-plex-mono` (5.3.2) npm packages, with fonttools:

```
pip install fonttools brotli
pyftsubset SOURCE.woff2 --output-file=OUT.woff2 --flavor=woff2 --no-hinting --desubroutinize \
  --layout-features=kern,liga,calt,tnum \
  --unicodes=U+0020-007E,U+00A0,U+00A3,U+00A9,U+00B0,U+00B7,U+00D7,U+2013,U+2014,U+2018,U+2019,U+201C,U+201D,U+2022,U+2026,U+2192,U+2248
```

The subset covers basic Latin plus `£ © ° · × – — ‘ ’ “ ” • … → ≈`, where the typeface has the glyph. If the copy needs a character outside it, such as an accented letter or `€`, regenerate the subsets with that character added. Otherwise it falls back to a system font and looks wrong.
