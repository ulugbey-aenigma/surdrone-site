#!/usr/bin/env python3
"""Build the published page.

Reads src/index.src.html, fills in the brand tokens, inlines the fonts as base64,
draws the hero figure, and writes docs/index.html. Works from any directory:

    python3 build/build.py            # write docs/index.html
    python3 build/build.py --check    # exit 1 if docs/index.html is out of date

Needs Python 3.9+ and nothing outside the standard library.
"""
from __future__ import annotations

import base64
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "src" / "index.src.html"
OUT = ROOT / "docs" / "index.html"
FONTS = ROOT / "fonts"
FONT_FILES = ("bc600", "bc700", "b400", "b600", "m400", "m500")

PIN = "#F0441E"   # annotation-pin colour; keep in step with --pin in the stylesheet


def _favicon(shapes: str) -> str:
    svg = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'><rect width='32' height='32' fill='#0E1A2B'/>" + shapes + "</svg>")
    return svg.replace("#", "%23").replace("<", "%3C").replace(">", "%3E")


# Everything that changes with the name lives here. Change it, rebuild, and every mention on the page follows.
BRAND = {
    "name": "Surdrone",
    "domain": "surdrone.co.uk",
    "tagline": "Roof and facade surveys",   # shown beside the name; the name already says "drone"
    "note": "",                             # optional small line under the name in the footer
    # header mark: a drone seen head-on, with the camera as the annotation pin
    "mark": ('<svg viewBox="0 0 24 24" fill="none" aria-hidden="true">'
             '<path d="M2.5 6.5h7M14.5 6.5h7" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/>'
             '<path d="M6 6.5v4M18 6.5v4" stroke="currentColor" stroke-width="2"/>'
             '<rect x="4.5" y="9.5" width="15" height="5.5" rx="2.4" fill="currentColor"/>'
             f'<circle cx="12" cy="19.3" r="2.7" fill="{PIN}"/></svg>'),
    "favicon": _favicon("<path d='M4.5 9.5h9M18.5 9.5h9' stroke='#EEF1F4' stroke-width='3' stroke-linecap='round'/>"
                        "<path d='M9 9.5v5M23 9.5v5' stroke='#EEF1F4' stroke-width='2.6'/>"
                        "<rect x='6.5' y='13' width='19' height='7' rx='3' fill='#EEF1F4'/>"
                        f"<circle cx='16' cy='25.5' r='3.3' fill='{PIN}'/>"),
}


def figure() -> str:
    o = []
    a = o.append
    a('<svg class="fig" id="fig" viewBox="0 34 480 496" role="img" aria-labelledby="figt figd" xmlns="http://www.w3.org/2000/svg">')
    a('<title id="figt">Illustrative annotated elevation</title>')
    a('<desc id="figd">Line drawing of a seven-storey building. A drone flight path scans the roof and the facade, and four numbered pins mark example defects.</desc>')
    a('<defs><pattern id="hatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
      '<line x1="0" y1="0" x2="0" y2="7" class="k" stroke-width="1" opacity=".45"/></pattern></defs>')

    # ground
    a('<rect x="12" y="471" width="456" height="9" fill="url(#hatch)"/>')
    a('<path class="k" d="M12 470H468" stroke-width="2"/>')

    # roof plant and mast
    a('<rect class="wall" x="196" y="94" width="54" height="24" stroke-width="1.4"/>')
    a('<path class="k" d="M203 101h40M203 106h40M203 111h40" stroke-width=".9"/>')
    a('<path class="k" d="M292 118V82M286 90h12M288 96h8" stroke-width="1.2"/>')

    # body and parapet
    a('<rect class="wall" x="104" y="138" width="272" height="332" stroke-width="1.8"/>')
    a('<rect class="wall" x="100" y="118" width="280" height="20" stroke-width="1.6"/>')
    a('<path class="k" d="M96 118H384" stroke-width="2.8"/>')

    # windows
    for r in range(6):
        y0 = 148 + 46 * r
        for c in range(5):
            x0 = 124 + 50 * c
            a(f'<rect class="glass" x="{x0}" y="{y0}" width="32" height="26" stroke-width="1.1"/>')
            a(f'<path class="k" d="M{x0 + 16} {y0}v26M{x0 - 2} {y0 + 27.5}h36" stroke-width="1"/>')

    # balconies on column 3
    for r in (1, 3, 5):
        y0 = 148 + 46 * r
        a(f'<path class="k" d="M267 {y0 + 26}v-13h46v13" stroke-width="1"/>')
        a('<path class="k" d="' + "".join(f"M{x} {y0 + 13}v13" for x in (275, 283, 291, 299, 307)) + '" stroke-width=".8"/>')
        a(f'<rect class="kf" x="266" y="{y0 + 26}" width="48" height="3.2"/>')

    # downpipe
    a('<path class="kf" d="M110 140h9l-2 7h-5z"/>')
    a('<path class="k" d="M114.5 147V470" stroke-width="2.2"/>')
    a('<path class="k" d="M110.5 206h8M110.5 298h8M110.5 436h8" stroke-width="1.2"/>')

    # ground floor
    a('<path class="k" d="M104 414H376" stroke-width="1.2"/>')
    a('<rect class="glass" x="124" y="426" width="82" height="44" stroke-width="1.1"/>')
    a('<rect class="glass" x="274" y="426" width="82" height="44" stroke-width="1.1"/>')
    a('<rect class="glass" x="224" y="426" width="32" height="44" stroke-width="1.1"/>')
    a('<path class="k" d="M165 426v44M315 426v44M240 426v44" stroke-width="1"/>')
    a('<path class="k" d="M218 423H262" stroke-width="2.2"/>')

    # dimension line with the 18 m datum
    a('<path class="k soft" d="M390 118H446" stroke-width=".8"/>')
    a('<path class="k" d="M440 118V470" stroke-width="1"/>')
    a('<path class="k" d="M435 123l10-10M435 475l10-10M434 211h12" stroke-width="1.2"/>')
    a('<text class="lbl" x="449" y="214.5">18 m</text>')
    a('<text class="lbl" transform="translate(455 356) rotate(-90)" text-anchor="middle">24.5 m</text>')

    # grid bubbles
    for x, letter in ((104, "A"), (240, "B"), (376, "C")):
        a(f'<path class="k soft" d="M{x} 484v12" stroke-width="1" stroke-dasharray="2 2"/>')
        a(f'<circle class="wall" cx="{x}" cy="508" r="10" stroke-width="1.1"/>')
        a(f'<text class="lbl" x="{x}" y="511.8" text-anchor="middle">{letter}</text>')

    # take-off pad
    a('<rect class="bf" x="24" y="465.5" width="24" height="4.5"/>')
    a('<text class="lbl sm" x="36" y="494" text-anchor="middle">TAKE-OFF</text>')

    # flight plan (dashed) and flown track (solid, drawn in)
    plan = ("M36 462V100Q36 72 64 72H382Q410 72 410 100V156Q410 184 382 184H98Q70 184 70 212V248"
            "Q70 276 98 276H382Q410 276 410 304V340Q410 368 382 368H98Q70 368 70 396V434Q70 462 48 462")
    tail = ("v-362q0-28 28-28h318q28 0 28 28v56q0 28-28 28h-284q-28 0-28 28v36"
            "q0 28 28 28h284q28 0 28 28v36q0 28-28 28h-232")
    dur = "3.6s"
    a(f'<path class="b" d="{plan}" stroke-width="1.3" stroke-dasharray="4 5" opacity=".55"/>')
    a(f'<path class="b" d="M36 462{tail}" stroke-width="2.2" stroke-linecap="round" pathLength="1000" stroke-dasharray="1000" stroke-dashoffset="0">'
      f'<animate attributeName="stroke-dashoffset" values="1000;0" dur="{dur}" fill="freeze"/></path>')

    # pins: (x, y, label, time fraction at which the drone passes)
    pins = ((330, 104, "01", 0.35), (215, 231, "02", 0.54), (290, 327, "03", 0.765), (114.5, 392, "04", 0.9))
    a('<path class="pk" d="M330 114v11" stroke-width="1.6"/>')
    for x, y, label, t in pins:
        t2, t3 = round(t + 0.045, 3), round(min(t + 0.1, 1), 3)
        values, times = ("0;0;1.35;1", f"0;{t};{t2};1") if t3 >= 1 else ("0;0;1.35;1;1", f"0;{t};{t2};{t3};1")
        a(f'<g transform="translate({x} {y})"><g>'
          f'<animateTransform attributeName="transform" type="scale" values="{values}" keyTimes="{times}" dur="{dur}" fill="freeze"/>'
          f'<circle class="pin" r="11" stroke-width="2"/><text class="pinno" y="3.8" text-anchor="middle">{label}</text></g></g>')

    # drone, resting at the end of the flown track
    a('<g transform="translate(150 368)"><g>'
      f'<animateMotion dur="{dur}" fill="freeze" path="M-114 94{tail}"/>'
      '<circle class="bf" r="23" opacity=".1"/>'
      '<ellipse class="wallf" rx="27" ry="11" cy="-1" opacity=".92"/>'
      '<path class="k" d="M-17-3H17M-17-3v-4M17-3v-4M-6 3l-3 6M6 3l3 6" stroke-width="1.7" stroke-linecap="round"/>'
      '<ellipse class="kf" cx="-17" cy="-7.6" rx="9" ry="1.7"/><ellipse class="kf" cx="17" cy="-7.6" rx="9" ry="1.7"/>'
      '<rect class="kf" x="-8" y="-6.5" width="16" height="9.5" rx="3"/>'
      '<circle class="bf" cy="5.5" r="3.2" stroke="#FBFCFD" stroke-width="1"/>'
      '</g></g>')

    a('</svg>')
    return "".join(o)


def build() -> str:
    src = SRC.read_text(encoding="utf-8")
    for name in FONT_FILES:
        token = f"%%FONT_{name}%%"
        assert token in src, f"font token missing: {token}"
        src = src.replace(token, base64.b64encode((FONTS / f"{name}.woff2").read_bytes()).decode())
    tokens = (("%%MARK%%", BRAND["mark"]), ("%%FAVICON%%", BRAND["favicon"]), ("%%TAGLINE_LC%%", BRAND["tagline"].lower()),
              ("%%TAGLINE%%", BRAND["tagline"]), ("%%BRAND_NOTE%%", BRAND["note"]), ("%%BRAND%%", BRAND["name"]),
              ("%%DOMAIN%%", BRAND["domain"]))
    for token, value in tokens:
        assert token in src, f"token missing: {token}"
        src = src.replace(token, value)
    if not BRAND["note"]:
        empty = '<span class="foot-note" data-cfg="brandNote"></span>'
        assert empty in src
        src = src.replace(empty, '<span class="foot-note" data-cfg="brandNote" hidden></span>')
    assert "<!--FIGURE-->" in src
    src = src.replace("<!--FIGURE-->", figure())
    assert "%%" not in src, "unreplaced token"
    return src


def main() -> int:
    html = build()
    if "--check" in sys.argv[1:]:
        current = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
        if current != html:
            print(f"{OUT.relative_to(ROOT)} is out of date: run python3 build/build.py")
            return 1
        print(f"{OUT.relative_to(ROOT)} is up to date")
        return 0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size / 1024:.0f} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
