#!/usr/bin/env python3
"""Assemble the book-style site prototype in docs-book/.

Takes the already generated Jekyll posts in docs/_posts and rewrites them
as ordered just-the-docs pages in docs-book/chapters/, one per lecture,
in the order of the FILES list in the root Makefile. Assets are shared
with docs/ through a copy.

Usage: python3 py/mkbooksite.py
"""

import html
import os
import re
import shutil
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POSTS = os.path.join(ROOT, "docs", "_posts")
BOOK = os.path.join(ROOT, "docs-book")
CHAPTERS = os.path.join(BOOK, "chapters")


def makefile_files():
    out = subprocess.check_output(
        ["make", "-s", "--no-print-directory", "print-files"], cwd=ROOT, text=True
    )
    return out.split()


def post_lecture_id(text):
    """The lecture id is in the PDF download link of every post."""
    m = re.search(r"/assets//?([a-z0-9_]+)\.pdf", text)
    return m.group(1) if m else None


# top level pages from docs/, in sidebar order ahead of the chapters
PAGES = ["plan", "syllabus", "downloads", "examples", "about"]

# titles for decks that are not lectures
DECK_TITLES = {
    "tex_intro": "LaTeX introduction",
}


def front_matter(text):
    m = re.search(r"^---\n(.*?)\n---\n", text, re.S)
    return m.group(1), text[m.end():]


# just-the-docs' collapsible in-page TOC, replacing the wall of links the
# kramdown TOC painted at the top of every chapter. The sidebar and the
# anchored headings do the heavy lifting; this stays folded until asked.
JTD_TOC = """<details markdown="block">
  <summary>Table of contents</summary>
  {: .text-delta }
- TOC
{:toc}
</details>"""


def fold_toc(body):
    return re.sub(r"\*\s*TOC\s*\n\{:toc\s*\}", JTD_TOC, body)






def write_page(path, title, nav_order, permalink, body, extra=None):
    lines = [
        "---",
        "layout: default",
        f"title: {title}",
        f"nav_order: {nav_order}",
        f"permalink: {permalink}",
    ]
    lines += extra or []
    lines += ["---", ""]
    with open(path, "w") as fo:
        fo.write("\n".join(lines) + fold_toc(body))


# The sidebar groups the chapters into collapsible parts; a flat list of
# forty entries made e.g. the ngspice pages a long scroll away. Order:
# (title, slug, permalink, lecture id regex); the last entry with regex
# None catches everything unmatched.
#- Chapters sort after the top level pages, which take nav_order 0 to 6.
CHAPTER_NAV_BASE = 10

BASEURL = "/aic2027"

#- The sidebar used to group the chapters into these parts, each with a
#  landing page at its own URL. The grouping is gone - the chapters are
#  listed in book order now - but the URLs were live and may have been
#  shared, so they stay as redirects rather than turning into 404s.
GONE_SECTIONS = ["lectures", "refreshers", "background", "extras"]

REDIRECT = """---
permalink: {perm}
nav_exclude: true
search_exclude: true
sitemap: false
---
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta http-equiv="refresh" content="0; url={to}">
<link rel="canonical" href="{to}">
<title>Moved</title>
</head>
<body>
<p>The chapters are no longer grouped into parts. They are all listed in
the order of the book at <a href="{to}">the front page</a>.</p>
</body>
</html>
"""


def write_redirects():
    """Keep the retired section URLs alive, pointing at the front page."""
    for slug in GONE_SECTIONS:
        with open(os.path.join(CHAPTERS, f"00_gone_{slug}.html"), "w") as fo:
            fo.write(REDIRECT.format(perm=f"/{slug}/", to=BASEURL + "/"))
    print(f"wrote {len(GONE_SECTIONS)} redirects for the retired part URLs")


def make_pages():
    pagedir = os.path.join(BOOK, "pages")
    os.makedirs(pagedir, exist_ok=True)
    for f in os.listdir(pagedir):
        os.remove(os.path.join(pagedir, f))

    # the landing page keeps the current site's content
    with open(os.path.join(ROOT, "docs", "index.md")) as fi:
        _, body = front_matter(fi.read())
    write_page(os.path.join(BOOK, "index.md"), "Home", 0, "/", body)

    n = 0
    for name in PAGES:
        src = os.path.join(ROOT, "docs", f"{name}.md")
        if not os.path.exists(src):
            print(f"no page found for: {name}")
            continue
        with open(src) as fi:
            head, body = front_matter(fi.read())
        title = re.search(r"title:\s*(.*)", head).group(1).strip()
        perm = re.search(r"permalink:\s*(.*)", head).group(1).strip()
        n += 1
        write_page(os.path.join(pagedir, f"{n:02d}_{name}.md"), title, n, perm, body)
    print(f"wrote {n + 1} pages to docs-book/")


def main():
    make_pages()
    os.makedirs(CHAPTERS, exist_ok=True)
    for f in os.listdir(CHAPTERS):
        os.remove(os.path.join(CHAPTERS, f))

    posts = {}
    for fname in sorted(os.listdir(POSTS)):
        if not fname.endswith(".markdown"):
            continue
        with open(os.path.join(POSTS, fname)) as fi:
            text = fi.read()
        lid = post_lecture_id(text)
        if lid:
            posts[lid] = text

    order = [f for f in makefile_files() if f in posts]
    missing = set(makefile_files()) - set(order)
    if missing:
        print("no post found for: " + " ".join(sorted(missing)))

    # posts outside the FILES list (guest lectures etc.) keep their URLs:
    # they go in after the ordered chapters
    extras = sorted(set(posts) - set(order))
    if extras:
        print("extra posts appended: " + " ".join(extras))
    order += extras

    write_redirects()

    # One scrollable page per chapter, listed flat in the order of the
    # Makefile FILES list, which is the order of the book. They were
    # grouped into Lectures, Refreshers and Background for a while, which
    # suits browsing for a topic but hides where a chapter sits in the
    # book, and the book order is the one that matters here. The sidebar
    # heading dropdown comes from _includes/js/custom.js.
    for n, lid in enumerate(order, start=1):
        text = posts[lid]
        head, body = front_matter(text)
        title = re.search(r"title:\s*(.*)", head).group(1).strip()
        permalink = re.search(r"permalink:\s*(.*)", head).group(1).strip()
        #- A chapter with an embedded recording gets a play mark in the
        #  sidebar (head_custom.html), so a student can see which
        #  chapters have a lecture video without opening each one.
        extra = ["video: true"] if "youtube.com/embed" in body else None
        write_page(os.path.join(CHAPTERS, f"{n:02d}_{lid}.md"),
                   title, CHAPTER_NAV_BASE + n, permalink, body, extra)
    print(f"wrote {len(order)} chapters to docs-book/chapters/ "
          "in book order")

    make_slides_page(order, posts)


#- The figure on the front of each deck on the slides page. A deck that is not
#  here gets its first TikZ figure, and one without figures only its title.
COVERS = {
    "l00_diode": "antenna_diode_leak_tikz", "l01_intro": "l01_universe_tikz",
    "l00_sv": "mixed_simulator_tikz", "l01_project": "l03_ptat_tikz",
    "l01_silicon": "jnwtt_transfer_tikz", "l02_esd": "esd_ggnmos_xsec_tikz",
    "l03_refbias": "l03_vref1_tikz", "l04_afe": "l4_radio_tikz",
    "l04_dac": "dac_bin_states_tikz", "l05_sc": "l5_shaaf_tikz",
    "l06_adc": "l6_ct_tikz", "l07_vreg": "l7_ind_boost_tikz",
    "l08_pll": "l08_pll_2mod_tikz", "l09_osc": "at_crystal_tikz",
    "l10_lpradio": "ble_channel_map_tikz", "l11_aver": "tt06_sar_top_tikz",
    "lr0_circuits": "amp_diff_tikz", "lr0_maxwell": "mx_antenna_tikz",
    "lr0_mosfet": "mosfet_strong_inversion_tikz",
    "lr0_noise": "noise_gate_diode_tikz", "lr0_ota": "l04_ota_diff_tikz",
    "lr0_passives": "pas_pn_tikz", "lx_energysrc": "l11_pv_pn_tikz",
}

SLIDES_HEAD = """\
<style>
.decks { display:grid; grid-template-columns:repeat(auto-fill, minmax(230px, 1fr)); gap:1.25rem; }
.decks .deck { display:block; color:inherit; text-decoration:none; }
.decks span { display:block; line-height:1.35; }
.decks .front { aspect-ratio:16/9; background:#1c1c1c; color:#58C4DD; border-radius:4px;
  padding:7%; display:flex; align-items:flex-end; font-size:1.35rem; font-weight:650; line-height:1.1; }
/* the dark theme gives every SVG white paper; these are drawn for dark */
.decks .front img { width:100%; height:100%; object-fit:contain; background:none !important; padding:0 !important; border-radius:0 !important; }
.decks .name { margin-top:.5rem; font-weight:600; }
.decks .count { font-size:.85rem; opacity:.8; }
.decks .deck:hover .name, .decks .deck:focus-visible .name { text-decoration:underline; }
</style>

The slides of every lecture. Scroll, swipe or use the arrow keys to move. Press
`f` for fullscreen, `d` to switch between dark and light, and `c` to show the
captions. Tap a figure that is built in steps to see the next step. The PDFs are
light, for reading and printing.

"""


def make_slides_page(order, posts):
    """One page with a picture of every HTML slide deck, in book order."""
    htmldir = os.path.join(ROOT, "docs", "assets", "html")
    if not os.path.isdir(htmldir):
        print("no docs/assets/html - skipping the slides page")
        return

    cards = []
    for lid in order:
        deck = os.path.join(htmldir, lid + ".html")
        if not os.path.exists(deck):
            continue
        with open(deck) as fi:
            text = fi.read()
        title = html.escape(
            re.search(r"title:\s*(.*)", posts[lid]).group(1).strip())
        count = text.count('<section class="slide')
        figures = re.findall(r'data-base="([^"]+)"', text)
        cover = COVERS.get(lid)
        if cover not in figures:
            if cover:
                print(f"slides page: {lid} no longer has {cover}")
            cover = figures[0] if figures else None
        front = (f'<img src="/aic2027/assets/media/slides/{cover}.dark.svg" '
                 f'alt="" loading="lazy">' if cover else title)
        pdf = os.path.join(ROOT, "docs", "assets", "slides", lid + ".pdf")
        pdf = (f' &middot; <a href="/aic2027/assets/slides/{lid}.pdf">PDF</a>'
               if os.path.exists(pdf) else "")
        cards.append(
            f'<div><a class="deck" href="/aic2027/assets/html/{lid}.html">'
            f'<span class="front">{front}</span>'
            f'<span class="name">{title}</span></a>'
            f'<span class="count">{count} slides{pdf}</span></div>')

    write_page(
        os.path.join(BOOK, "pages", "06_slides.md"),
        "Slides", 6, "/slides/",
        SLIDES_HEAD + '<div class="decks">\n' + "\n".join(cards) + "\n</div>\n",
    )
    print(f"wrote slides page with {len(cards)} decks")

    # keep the 404 page working
    src404 = os.path.join(ROOT, "docs", "404.html")
    if os.path.exists(src404):
        with open(src404) as fi:
            _, body = front_matter(fi.read())
        with open(os.path.join(BOOK, "404.html"), "w") as fo:
            fo.write("---\nlayout: default\npermalink: /404.html\n"
                     "nav_exclude: true\n---\n" + body)

    # share the assets with the existing site - except the old theme's
    # stylesheet, which imports minima and breaks the just-the-docs build
    src = os.path.join(ROOT, "docs", "assets")
    dst = os.path.join(BOOK, "assets")
    if os.path.isdir(src):
        shutil.copytree(src, dst, dirs_exist_ok=True)
        css = os.path.join(dst, "css")
        if os.path.isdir(css):
            shutil.rmtree(css)
        print("copied docs/assets -> docs-book/assets (minus css/)")


if __name__ == "__main__":
    main()
