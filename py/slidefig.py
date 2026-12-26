"""Slide versions of the figures: thicker lines, and colours for a screen.

The figures in media/ are drawn for paper: thin black lines on white. On a
slide, and more so in a compressed video on a phone, thin lines and pale
colours disappear. For each TikZ figure this writes two SVGs to
docs/assets/media/slides/:

    <name>.dark.svg    white lines on dark grey, in the colours of Manim
    <name>.light.svg   black lines on white, with a darker blue and orange

A colour keeps its meaning in both: red is still red. Anything that is not
one of the house colours keeps its hue and has its lightness turned over.
"""

import colorsys
import os
import re

OUT = "docs/assets/media/slides"
BG = (0x1c, 0x1c, 0x1c)
WIDER = 1.6

#- the house colours in tikz/fig_header.tex, and what they become
RED, BLUE = (160, 25, 35), (85, 155, 235)
GREEN, ORANGE = (70, 130, 60), (240, 150, 40)
DARK = {RED: "#FC6255", BLUE: "#58C4DD", GREEN: "#83C167", ORANGE: "#F7D96F"}
LIGHT = {BLUE: "#1F6FC4", ORANGE: "#B85C00"}

RGB_RE = re.compile(r"rgb\(([\d.]+)%, ([\d.]+)%, ([\d.]+)%\)")
TAG_RE = re.compile(r"<[^>]*stroke-width=\"[\d.]+\"[^>]*>")
WIDTH_RE = re.compile(r'stroke-width="([\d.]+)"')


def _isgrey(rgb):
    return max(rgb) - min(rgb) < 12


def _house(rgb, table):
    for k, v in table.items():
        if all(abs(a - b) < 4 for a, b in zip(rgb, k)):
            return v
    return None


def _colour(m, dark, area=False):
    rgb = [float(x)*2.55 for x in m.groups()]
    named = _house(rgb, DARK if dark else LIGHT)
    if named:
        return named
    if not dark:
        return m.group(0)
    h, l, s = colorsys.rgb_to_hls(*[c/255 for c in rgb])
    low, high = BG[0]/255, 0.95
    l = high - (high - low)*l        # white becomes the background
    if _isgrey(rgb):
        s = 0
    else:
        s = min(s, 0.6)
        if l > 0.45 and not area:
            l = max(l, 0.72)         # a dark label becomes a light one
    return "#%02x%02x%02x" % tuple(
        round(255*c) for c in colorsys.hls_to_rgb(h, l, s))


def _widen(m):
    """Thicker lines, but leave grey ones: they are grids and guides."""
    tag = m.group(0)
    c = re.search(r'stroke="rgb\(([\d.]+)%, ([\d.]+)%, ([\d.]+)%\)"', tag)
    if c:
        rgb = [float(x)*2.55 for x in c.groups()]
        if _isgrey(rgb) and rgb[0] > 40:
            return tag
    return WIDTH_RE.sub(
        lambda w: f'stroke-width="{float(w.group(1))*WIDER:.4g}"', tag)


def _attributes(svg):
    """style="fill:x;stroke:y" as fill="x" stroke="y".

    Older versions of cairo, as in the CI image, write the first form and
    newer ones the second."""
    def split(m):
        pairs = [q.split(":", 1) for q in m.group(1).split(";") if ":" in q]
        return " ".join(f'{k.strip()}="{v.strip()}"' for k, v in pairs)
    svg = re.sub(r'(?<= )style="([^"]*)"', split, svg)
    return re.sub(r"rgb\(([\d.]+)%, ?([\d.]+)%, ?([\d.]+)%\)",
                  r"rgb(\1%, \2%, \3%)", svg)


def convert(svg, dark):
    svg = _attributes(svg)
    svg = TAG_RE.sub(_widen, svg)
    if dark:
        #- white text sits on a coloured area, and stays white
        svg = svg.replace('<g fill="rgb(100%, 100%, 100%)"', '<g fill="#f2f2f2"')
    #- a filled area may stay dark: only lines and text must stand out
    svg = re.sub(r'(<path[^>]*? fill=")(rgb\([^)]*\))',
                 lambda p: p.group(1) + RGB_RE.sub(
                     lambda m: _colour(m, dark, True), p.group(2)), svg)
    return RGB_RE.sub(lambda m: _colour(m, dark), svg)


def write(src, name):
    """Make both versions of media/<...>_tikz.svg; return their base name."""
    base = name.replace(".svg", "").replace("/", "_")
    os.makedirs(OUT, exist_ok=True)
    with open(src) as fi:
        svg = fi.read()
    for kind in ("dark", "light"):
        with open(os.path.join(OUT, f"{base}.{kind}.svg"), "w") as fo:
            fo.write(convert(svg, kind == "dark"))
    return base


# ---------------------------------------------------------------- the rest

#- Pictures that keep their own white background on a dark slide although
#  they are SVG or mostly white: layouts, logos, and objects in colour.
KEEP = {
    "standard_model.svg", "l00_layout.svg", "aic2026_project.svg",
    "l06_fig_layout.svg", "l06_fig_toplevel.svg", "l06_fig_saremx.svg",
    "l06_fig_dmos.svg", "harald_layout.svg", "fig_methodology.svg",
    "fig_capacitors_vertical.svg", "JNWATR_PCH_2C1F2.svg",
    "JNWATR_PCH_2C5F0.svg", "bluetooth-logo-color-black.svg",
    "esd_hbm_finger.svg", "1280px-Voyager_spacecraft_model.png",
    "layout_ota_m1.png", "layout_ota_m2.png", "sun_pll_layout0.png",
}


#- Black and white, but with too much black for the rule below
INK = {"Band_filling_diagram.png", "Rubidium-oscillator.jpg",
       "l6_harald_arch.gif"}


def isvector(path):
    """A drawing in the same kind of SVG as the TikZ figures, so it can get
    the same thicker lines and colours."""
    path = re.sub(r"\.pdf$", ".svg", path)
    if not path.endswith(".svg") or not os.path.exists(path):
        return False
    with open(path, errors="ignore") as fi:
        svg = fi.read()
    return "<image" not in svg and len(RGB_RE.findall(_attributes(svg))) > 5


def isdrawing(path):
    """Is this a drawing on white, which can be turned to white on dark?

    An SVG is, unless it is in KEEP. A bitmap is if four fifths of it is
    white or transparent; a photo or a screenshot of a layout is not."""
    #- a .pdf is shown as the .svg made from it
    path = re.sub(r"\.pdf$", ".svg", path)
    if os.path.basename(path) in KEEP:
        return False
    if path.endswith(".svg") or os.path.basename(path) in INK:
        return True
    if not os.path.exists(path):
        return False
    try:
        from PIL import Image
    except ImportError:
        return False
    with Image.open(path) as im:
        im = im.convert("RGBA")
        im.thumbnail((200, 200))
        page = Image.new("RGBA", im.size, "white")
        page.alpha_composite(im)
    pixels = list(page.convert("RGB").getdata())
    return sum(min(p) > 225 for p in pixels) > 0.8*len(pixels)


def istall(path):
    """Is this a bitmap that is much taller than it is wide?"""
    if not re.search(r"\.(png|jpg|jpeg|gif)$", path) or not os.path.exists(path):
        return False
    try:
        from PIL import Image
    except ImportError:
        return False
    with Image.open(path) as im:
        return im.height > 1.5*im.width
