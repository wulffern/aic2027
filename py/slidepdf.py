#!/usr/bin/env python3
"""Print the HTML slide decks to PDF with Chrome.

    make slides-pdf                  # every deck, to docs/assets/slides/
    make slides-pdf-one FNAME=l05_sc

The PDF is for reading and for paper, so it is the light version with the
captions on, which is what `?print` on the address of a deck gives. A figure
that is built in steps is printed complete. Run `make slides` first.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HTML = "docs/assets/html"
OUT = "docs/assets/slides"
CHROMES = ["google-chrome", "google-chrome-stable", "chromium",
           "chromium-browser",
           "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]


def chrome():
    for c in [os.environ.get("CHROME")] + CHROMES:
        if c and shutil.which(c):
            return c
    sys.exit("slidepdf: no Chrome found; set CHROME to the binary")


def pages(pdf):
    with open(pdf, "rb") as fi:
        return len(re.findall(rb"/Type\s*/Page\b(?!s)", fi.read()))


def printdeck(name, exe, tries=3):
    #- Chrome now and then gives up on a deck when several run at once
    return any(printonce(name, exe) for _ in range(tries))


def printonce(name, exe):
    src = os.path.abspath(f"{HTML}/{name}.html")
    out = os.path.abspath(f"{OUT}/{name}.pdf")
    with open(src) as fi:
        slides = fi.read().count('<section class="slide')
    if os.path.exists(out):
        os.remove(out)
    with tempfile.TemporaryDirectory() as profile:
        subprocess.run(
            [exe, "--headless", "--disable-gpu", "--allow-file-access-from-files",
             "--no-pdf-header-footer", f"--user-data-dir={profile}",
             "--window-size=1280,720", "--virtual-time-budget=30000",
             f"--print-to-pdf={out}", f"file://{src}?print"],
            stderr=subprocess.DEVNULL, timeout=300)
    got = pages(out) if os.path.exists(out) else 0
    print(f"slidepdf: {name} {got} pages of {slides} slides")
    return got == slides


def main():
    names = sys.argv[1:] or sorted(
        f[:-5] for f in os.listdir(HTML) if f.endswith(".html"))
    os.makedirs(OUT, exist_ok=True)
    exe = chrome()
    with ThreadPoolExecutor(4) as pool:
        ok = list(pool.map(lambda n: printdeck(n, exe), names))
    if not all(ok):
        sys.exit("slidepdf: some decks did not print one page per slide")


if __name__ == "__main__":
    main()
