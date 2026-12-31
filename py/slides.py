#!/usr/bin/env python3
"""Render a Deckset lecture to a self-contained HTML slide deck.

The files in lectures/ are Deckset source. Deckset ignores HTML comments, which
is how `<!--pan_doc: ... -->` keeps the book prose out of the deck while the web
and LaTeX builds pick it up. This generator does the same split explicitly, but
the other way round from `lecture.py post`:

    pan_doc, pan_latex   dropped   (book/web prose, never on a slide)
    pan_skip             kept      (title slides, which the web build hides)
    everything else      kept

What is left is split on `---` into slides, the Deckset layout directives are
translated to CSS, and the result is one standalone HTML file per lecture.

Deviations from Deckset, both deliberate:

  * An image with no `left`/`right`/`inline` keyword is a background image in
    Deckset, so text on the same slide overlays it. Here it is stacked under the
    text instead and given the remaining height. On an image-only slide the
    result is identical; on a slide that also carries equations it is legible,
    which the overlay is not.
  * `$$...$$` is rendered as display math only when it is the whole paragraph.
    The lectures also use it mid-sentence ("Define $$x_c(t)$$ as ..."), and
    forcing that to display breaks the sentence in half.
"""

import os
import re
import click
import markdown

import slidefig
from lecture import Image

# ---------------------------------------------------------------- directives

IMG_RE = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")
SLIDE_BREAK_RE = re.compile(r"^\s*---\s*$")
PAN_OPEN_RE = re.compile(r"<!--pan_([a-z]+):")
COMMENT_CLOSE_RE = re.compile(r"--+>")

BG_RE = re.compile(r"^\s*\[\.background-color:\s*([^\]]+)\]\s*$", re.I)
FG_RE = re.compile(r"^\s*\[\.text:\s*([^\]]+)\]\s*$", re.I)
COLUMN_RE = re.compile(r"^\s*\[\.column\]\s*$", re.I)
DROP_DIRECTIVE_RE = re.compile(r"^\s*\[\.[^\]]*\]\s*$")
FIT_HEADING_RE = re.compile(r"^(#+)\s*\[\s*fit\s*\]\s*(.*)$", re.M)
# A top level heading, including Deckset's #[fit] form.
HEADING_RE = re.compile(r"^#{1,2}(?=[\s\[])")
HEADING3_RE = re.compile(r"^#{1,4}(?=[\s\[])")
# The heading a slide opens with, as python-markdown renders it.
LEAD_HEADING_RE = re.compile(r"^\s*<h([1-3])[^>]*>(.*?)</h\1>\s*", re.S)
# An inline figure that is a paragraph of its own.
FIG_PARA_RE = re.compile(r'<p>\s*(<img class="fig fig-inline[^"]*"[^>]*>)\s*</p>')

# Below this, a lecture was written as a document rather than a deck, and its
# headings are used as slide breaks instead. Five is deliberately generous:
# nothing anyone actually presents has four slide breaks in it.
AUTOSPLIT_BELOW = 5

# How much one slide can hold, in characters of running text. A slide well
# above SPLIT_ABOVE shrinks until nobody can read it, so it is cut into slides
# of about SPLIT_TARGET. Real slides stay below; prose written as notes does not.
SPLIT_ABOVE = 1100
# More lines of code than this are too small to read on one slide. A listing
# longer than CODE_WALL is there to show how long it is, and is left alone.
CODE_LINES = 17
CODE_WALL = 40
SPLIT_TARGET = 800

FENCE_RE = re.compile(r"^\s*(```|~~~)")
YOUTUBE_RE = re.compile(r"https?://(?:youtu\.be/|www\.youtube\.com/(?:watch\?v=|embed/))([\w-]+)")
CAPTION_RE = re.compile(r"<sub>\s*Figure\s+[\d.]+\s*:?\s*(.*?)</sub>", re.S)
CREDIT_RE = re.compile(r"redrawn|courtesy|copyright|licen[cs]e|CC[ -]BY|photo", re.I)
# Shown in place of the player on paper
VIDEO_LINK = '<a class="video" href="https://youtu.be/%s">youtu.be/%s</a>'
CITE_RE = re.compile(r"\s*\[@[^\]]+\]")
FOOTDEF_RE = re.compile(r"^\[\^(\w+)\]:\s*", re.M)
FOOTREF_RE = re.compile(r"\[\^(\w+)\]")

# pan_doc bodies are dropped, pan_skip bodies are kept.
DROP_PAN = {"doc", "latex"}


class Figure:
    """One image reference plus the Deckset keywords that place it."""

    def __init__(self, alt, src, options):
        words = alt.lower().split()
        self.placement = "fill"
        for word in words:
            if word in ("left", "right", "inline"):
                self.placement = word
                break
        self.scale = None
        for word in words:
            m = re.fullmatch(r"(\d+)%", word)
            if m:
                self.scale = int(m.group(1))
        self.image = Image(src, options)
        self.src = src
        self.kind = "paper"  # or "ink", a drawing that can be inverted
        self.variants = []   # slide versions of a TikZ figure, one per step

    def make_variants(self, folder):
        """Dark and light versions of a TikZ figure, for each of its steps.

        A figure that is built in steps has media/<name>_s1_tikz.svg and so
        on next to it; the figure itself is the last step."""
        m = re.search(r"media/(.+)_tikz\.(?:pdf|svg)$", self.src)
        if not m:
            if slidefig.isdrawing(os.path.join(folder, self.src)):
                self.kind = "ink"
                src = os.path.join(folder, self.src)
                if slidefig.isvector(src):
                    src = re.sub(r"\.pdf$", ".svg", src)
                    self.variants = [slidefig.write(src, os.path.basename(src))]
            return
        media = os.path.join(folder, "..", "media")
        names, k = [], 1
        while os.path.exists(f"{media}/{m.group(1)}_s{k}_tikz.svg"):
            names.append(f"{m.group(1)}_s{k}_tikz.svg")
            k += 1
        for name in names + [m.group(1) + "_tikz.svg"]:
            if os.path.exists(f"{media}/{name}"):
                self.variants.append(slidefig.write(f"{media}/{name}", name))

    @property
    def url(self):
        return "../media/" + self.image.filesrc

    def html(self):
        # Deckset plays a video written as an image
        m = YOUTUBE_RE.match(self.src)
        if m:
            return (f'<iframe src="https://www.youtube.com/embed/{m.group(1)}" '
                    f'allowfullscreen></iframe>'
                    + VIDEO_LINK % ((m.group(1),) * 2))
        style = ""
        # Above 100 % a figure leaves the slide; it already fills its box
        if self.scale and self.scale < 100:
            style = f' style="width:{self.scale}%"'
        cls = "fig fig-" + self.placement
        if not self.variants:
            return f'<img class="{cls} {self.kind}" src="{self.url}" alt=""{style}>'
        # Without the script the last step shows, which is the whole figure
        def img(base, extra=""):
            return (f'<img class="{cls}{extra}" src="../media/slides/{base}.dark.svg" '
                    f'data-base="{base}" alt=""{style}>')
        if len(self.variants) == 1:
            return img(self.variants[0])
        steps = "".join(img(b, " on" if b == self.variants[-1] else "")
                        for b in self.variants)
        return f'<div class="steps">{steps}</div>'


class Slide:
    def __init__(self):
        self.columns = [[]]
        self.bg = None
        self.fg = None
        self.media = []      # left/right/fill figures, hoisted out of the flow

    def add(self, line):
        self.columns[-1].append(line)

    def newcolumn(self):
        self.columns.append([])

    def isempty(self):
        if self.media:
            return False
        return not any(c.strip() for col in self.columns for c in col)


class Deck:
    def __init__(self, filename, options):
        self.filename = filename
        self.options = options
        self.name = os.path.basename(filename).replace(".md", "")
        self.meta = {}
        self.title = ""
        self.slides = []
        self.figures = []
        self.captions = {}
        self.running = ""    # the last title, for slides that have none
        self._read()

    # -- parsing ----------------------------------------------------------

    def _read(self):
        with open(self.filename) as fi:
            lines = fi.readlines()

        self._read_captions("".join(lines))
        body = self._frontmatter(lines)
        body = self._strip_pan(body)

        # Several lectures are prose notes with no --- breaks at all, which
        # would otherwise render as one unreadable wall. Fall back to breaking
        # on headings for those, and leave real decks alone.
        breaks = sum(1 for line in body if SLIDE_BREAK_RE.match(line))
        self.autosplit = breaks < AUTOSPLIT_BELOW

        out = []
        for i, part in enumerate(self._parts(body)):
            if i:
                out.append("---\n")
            out += part
        self._split(out)

    def _read_captions(self, text):
        """The book puts a caption after each figure. Its first sentence, and
        any credit, goes on the slide too."""
        images = list(IMG_RE.finditer(text))
        ends = [m.start() for m in images[1:]] + [len(text)]
        for m, end in zip(images, ends):
            c = CAPTION_RE.search(text, m.end(), end)
            if not c:
                continue
            parts = re.split(r"(?<=[^.\d][^.])\.\s+(?=[A-Z])",
                             " ".join(c.group(1).split()))
            keep = parts[:1] + [q for q in parts[1:] if CREDIT_RE.search(q)]
            self.captions.setdefault(m.group(2), ". ".join(keep).rstrip(". "))

    def _frontmatter(self, lines):
        """Deckset frontmatter runs to the first blank line."""
        for i, line in enumerate(lines):
            if not line.strip():
                return lines[i + 1:]
            if ":" in line:
                key, _, value = line.partition(":")
                self.meta[key.strip().lower()] = value.strip()
        return []

    def _strip_pan(self, lines):
        """Drop pan_doc/pan_latex bodies and every other HTML comment."""
        out = []
        dropping = False
        for line in lines:
            if dropping:
                if COMMENT_CLOSE_RE.search(line):
                    dropping = False
                continue

            m = PAN_OPEN_RE.search(line)
            if m:
                key = m.group(1)
                if key == "title":
                    self.title = re.sub(r"-->.*$", "", line.split(":", 1)[1]).strip()
                    continue
                if key in DROP_PAN:
                    # A one-line <!--pan_doc: ... --> closes on the same line.
                    if not COMMENT_CLOSE_RE.search(line):
                        dropping = True
                    continue
                # pan_skip: keep the body, drop only the marker.
                continue

            if line.strip().startswith("<!--") and not COMMENT_CLOSE_RE.search(line):
                dropping = True
                continue
            if line.strip().startswith("<!--"):
                continue

            out.append(line)
        return out

    # -- cutting up slides that hold too much ------------------------------

    def _parts(self, lines):
        """Yield the lines of each slide, long ones cut into several."""
        part = []
        fenced = False
        for line in lines + ["---\n"]:
            if FENCE_RE.match(line):
                fenced = not fenced
            if not fenced and SLIDE_BREAK_RE.match(line):
                yield from self._cut(part)
                part = []
            elif (self.autosplit and not fenced and HEADING_RE.match(line)
                  and any(p.strip() for p in part)):
                yield from self._cut(part)
                part = [line]
            else:
                part.append(line)

    @staticmethod
    def _weight(block):
        text = "".join(block)
        if FENCE_RE.match(block[0]):
            return 60 * len(block)
        if "<iframe" in text or IMG_RE.search(text):
            return 500
        if block[0].lstrip().startswith("|"):
            return sum(max(70, len(re.sub(r"\s+", " ", l))) for l in block)
        if "$$" in text:
            return 170 * max(1, text.count("$$") // 2)
        if re.match(r"\s*#", block[0]):
            return 100
        text = re.sub(r"\]\([^)]*\)", "]", text)
        return max(60, len(text))

    @staticmethod
    def _blocks(lines):
        """Split on blank lines, but never inside code or an equation."""
        blocks, cur, fenced, math = [], [], False, False
        for line in lines:
            if FENCE_RE.match(line):
                if not fenced and cur:
                    blocks.append(cur)
                    cur = []
                fenced = not fenced
                cur.append(line)
                if not fenced:
                    blocks.append(cur)
                    cur = []
                continue
            if not fenced and line.count("$$") % 2:
                math = not math
            if not fenced and not math and (not line.strip()
                                            or HEADING3_RE.match(line)):
                if cur:
                    blocks.append(cur)
                cur = [line] if line.strip() else []
                if cur:
                    blocks.append(cur)
                    cur = []
                continue
            cur.append(line)
        if cur:
            blocks.append(cur)
        return blocks

    def _cut(self, lines):
        placed = any(re.search(r"\b(left|right)\b", m.group(1))
                     for l in lines for m in IMG_RE.finditer(l))
        columns = any(COLUMN_RE.match(l) for l in lines)
        if placed or columns:
            # Next to something else, long code has no room: take turns
            longest = max([len(b) for b in self._blocks(lines)
                           if FENCE_RE.match(b[0])] or [0]) - 2
            if not CODE_LINES < longest <= CODE_WALL:
                return [lines]
            return self._taketurns(lines)
        blocks = self._blocks(lines)
        heads = [i for i, b in enumerate(blocks) if HEADING_RE.match(b[0])]
        if (any(i > 0 for i in heads)
                and any(IMG_RE.search("".join(b)) for b in blocks)):
            # Several headings and a figure are several slides
            cuts = sorted({0, *heads}) + [len(blocks)]
            groups = [blocks[a:b] for a, b in zip(cuts, cuts[1:])]
        else:
            groups = [blocks]
        return [part for g in groups for part in self._fill(g)]

    def _taketurns(self, lines):
        """The figures, then each column, as slides of their own."""
        title = next((l for l in lines if HEADING3_RE.match(l)), None)
        figs, cols, fenced = [], [[]], False
        for line in lines:
            if FENCE_RE.match(line):
                fenced = not fenced
            if not fenced and IMG_RE.search(line):
                figs.append(re.sub(r"\b(left|right)\b", "", line))
            elif not fenced and COLUMN_RE.match(line):
                cols.append([])
            else:
                cols[-1].append(line)
        out = []
        for col in cols:
            if not any(l.strip() and l != title for l in col):
                continue
            if title and title not in col:
                col = [title, "\n"] + col
            out += self._fill(self._blocks(col))
        if figs:
            out.append(([title, "\n"] if title else []) + figs)
        return out

    @staticmethod
    def _cutcode(block):
        """Cut a listing at blank lines into parts of CODE_LINES or less."""
        def trim(part):
            while part and not part[0].strip():
                part = part[1:]
            while part and not part[-1].strip():
                part = part[:-1]
            return part

        body = trim(block[1:-1])
        parts = -(-len(body) // CODE_LINES)
        want = len(body) / parts
        blanks = [i for i, l in enumerate(body) if not l.strip()]
        cuts = [0]
        for k in range(1, parts):
            near = [i for i in blanks
                    if abs(i - k*want) < 0.35*want and i > cuts[-1]]
            cuts.append(min(near, key=lambda i: abs(i - k*want))
                        if near else round(k*want))
        cuts.append(len(body))
        return [[block[0]] + trim(body[a:b]) + [block[-1]]
                for a, b in zip(cuts, cuts[1:])]

    def _fill(self, blocks):
        """Pack blocks into as many slides as they need."""
        def islong(b):
            return (FENCE_RE.match(b[0])
                    and CODE_LINES < len(b) - 2 <= CODE_WALL)

        if (sum(self._weight(b) for b in blocks) <= SPLIT_ABOVE
                and not any(islong(b) for b in blocks)):
            return [[l for b in blocks for l in b + ["\n"]]]

        # A long table is cut between rows, with its header repeated
        pieces = []
        for b in blocks:
            items = [i for i, l in enumerate(b) if re.match(r"[-*] ", l)]
            if islong(b):
                pieces += self._cutcode(b)
            elif len(items) > 6 and items[0] == 0 and self._weight(b) > SPLIT_ABOVE:
                half = items[len(items) // 2]
                pieces += [b[:half], b[half:]]
            elif b[0].lstrip().startswith("|") and self._weight(b) > SPLIT_TARGET:
                row = []
                rows = b[2:]
                share = self._weight(rows) / -(-self._weight(rows) // SPLIT_TARGET)
                for line in rows:
                    if row and self._weight(row + [line]) > share + 60:
                        pieces.append(b[:2] + row)
                        row = []
                    row.append(line)
                pieces.append(b[:2] + row)
            else:
                pieces.append(b)

        out, cur, size = [], [], 0
        title = None
        for i, b in enumerate(pieces):
            heading = bool(re.match(r"\s*#", b[0]))
            w = self._weight(b)
            # A heading must not be the last thing on a slide
            need = w + (self._weight(pieces[i + 1])
                        if heading and i + 1 < len(pieces) else 0)
            only_title = all(re.match(r"\s*#", c[0]) for c in cur)
            # A line or two is not worth a slide of its own
            if cur and not only_title and size > 200 and (size + need > SPLIT_TARGET
                                           or (heading and size > SPLIT_TARGET / 3)):
                out.append(cur)
                cur, size = [], 0
                if not heading and title:
                    cur, size = [title], 100
            if heading:
                title = b
            cur.append(b)
            size += w
        if cur:
            out.append(cur)
        return [[l for b in s for l in b + ["\n"]] for s in out]

    def _split(self, lines):
        slide = Slide()
        for line in lines:
            # _parts has made every break, heading or not, into a ---
            if SLIDE_BREAK_RE.match(line):
                if not slide.isempty():
                    self.slides.append(slide)
                slide = Slide()
                continue

            m = BG_RE.match(line)
            if m:
                slide.bg = m.group(1).strip()
                continue
            m = FG_RE.match(line)
            if m:
                slide.fg = m.group(1).strip()
                continue
            if COLUMN_RE.match(line):
                slide.newcolumn()
                continue
            if DROP_DIRECTIVE_RE.match(line):
                continue

            line = self._hoist_images(line, slide)
            slide.add(line)

        if not slide.isempty():
            self.slides.append(slide)

    def _hoist_images(self, line, slide):
        """Pull placed images out of the text flow; leave inline ones behind."""
        def repl(m):
            fig = Figure(m.group(1), m.group(2), self.options)
            self.figures.append(fig)
            if (fig.placement in ("inline", "fill") and slidefig.istall(
                    os.path.join(os.path.dirname(self.filename), fig.src))):
                fig.placement = "right"
            if fig.placement == "inline":
                return f"@@FIG{len(self.figures) - 1}@@"
            slide.media.append(fig)
            return ""
        return IMG_RE.sub(repl, line)

    # -- rendering --------------------------------------------------------

    def _markdown(self, text):
        # Deckset's #[fit] means "set this heading as large as it will go".
        text = FIT_HEADING_RE.sub(r"\1 \2 {: .fit}", text)

        # Code is code: a $ in Verilog does not start an equation
        code = []

        def hold(m):
            code.append(m.group(0))
            return f"@@CODE{len(code) - 1}@@"

        text = re.sub(r"^(```|~~~).*?^\1[ \t]*$", hold, text, flags=re.S | re.M)
        text = re.sub(r"`[^`\n]+`", hold, text)

        # Citation keys mean nothing on a slide, and a footnote is a number
        text = CITE_RE.sub("", text)
        text = FOOTDEF_RE.sub(r"<sup>\1</sup> ", text)
        text = FOOTREF_RE.sub(r"<sup>\1</sup>", text)

        math = []

        def keep(body, display):
            math.append((body.strip(), display))
            return f"@@MATH{len(math) - 1}@@"

        text = re.sub(r"\$\$(.+?)\$\$", lambda m: keep(m.group(1), True), text, flags=re.S)
        text = re.sub(r"\$([^$\n]+?)\$", lambda m: keep(m.group(1), False), text)

        text = re.sub(r"@@CODE(\d+)@@", lambda m: code[int(m.group(1))], text)

        out = markdown.markdown(text, extensions=["tables", "fenced_code", "attr_list"])

        # A $$...$$ that is a paragraph on its own is display math; the same
        # delimiters used mid-sentence are not.
        for i, (body, display) in enumerate(math):
            token = f"@@MATH{i}@@"
            standalone = f"<p>{token}</p>"
            if display and standalone in out:
                out = out.replace(standalone, f'<p class="katex-display">\\[{body}\\]</p>')
            else:
                out = out.replace(token, f"\\({body}\\)")

        # A player written as HTML needs its link too
        out = re.sub(r'<iframe[^>]*youtube\.com/embed/([\w-]+)[^>]*>\s*</iframe>',
                     lambda m: m.group(0) + VIDEO_LINK % ((m.group(1),) * 2), out)

        # Let a long link break after a slash or an underscore
        out = re.sub(r">([^<>\s]{18,})</a>",
                     lambda m: ">" + re.sub(r"([/_])(?=[^/_])", r"\1<wbr>", m.group(1)) + "</a>",
                     out)

        for i, fig in enumerate(self.figures):
            out = out.replace(f"@@FIG{i}@@", fig.html())
        return out

    def _slide_html(self, slide, number):
        texts = [self._markdown("".join(col)) for col in slide.columns]
        texts = [t for t in texts if t.strip()]

        left = [f for f in slide.media if f.placement == "left"]
        right = [f for f in slide.media if f.placement == "right"]
        fill = [f for f in slide.media if f.placement == "fill"]

        # Every slide title looks the same whether the source wrote #, ## or
        # #[fit]. The title is lifted out of the body and pinned to the top,
        # so it sits in the same place on every slide while the body below
        # it is centred and scaled to fill the room left. A slide with a
        # figure beside it keeps its title in the text column.
        title = ""
        if texts:
            m = LEAD_HEADING_RE.match(texts[0])
            if m:
                title = m.group(2).strip()
                texts[0] = texts[0][m.end():]
                texts = [t for t in texts if t.strip()]

        # An inline figure with nothing beside it is the slide
        if len(texts) == 1 and not slide.media:
            only = re.fullmatch(r"\s*(?:<p>\s*<img class=\"fig fig-inline[^\"]*\"[^>]*>\s*</p>\s*)+",
                                texts[0])
            if only:
                srcs = re.findall(r'src="([^"]*)"', texts[0])
                byurl = {}
                for f in self.figures:
                    byurl[f.url] = f
                    for v in f.variants:
                        byurl[f"../media/slides/{v}.dark.svg"] = f
                slide.media = [byurl[u] for u in srcs]
                fill = list(slide.media)
                texts = []

        # A heading alone is a section divider, and the first one is the
        # title slide.
        if number == 1 and title and len(texts) == 1 and not slide.media:
            # "TFE4188 - Lecture 8" over the real title
            m = re.fullmatch(r"\s*<h[1-3][^>]*>(.*?)</h[1-3]>\s*", texts[0], re.S)
            if m:
                return self._section_html(slide, number, m.group(1).strip(), title)
        if title and not texts and not slide.media:
            return self._section_html(slide, number, title)

        # A slide that is only figures: they get the whole slide. One tall
        # figure goes beside the title, which the script decides when it
        # knows the shape.
        figs = left + fill + right
        if figs and not texts:
            return self._figure_html(slide, number, title, figs)
        if title:
            self.running = title

        title_html = f'<h2 class="title">{title}</h2>' if title else ""

        # An inline figure on a line of its own takes the height left over
        # after the text, rather than its own small natural size.
        texts = [FIG_PARA_RE.sub(r'<p class="figp">\1</p>', t) for t in texts]
        has_fig = bool(fill) or any('class="figp"' in t for t in texts)

        body = ""
        if texts:
            cls = "cols" if len(texts) > 1 else "single"
            cols = "".join(f'<div class="col">{t}</div>' for t in texts)
            body = f'<div class="{cls}">{cols}</div>'

        stack = ""
        if fill:
            figs = "".join(f'<div class="cell">{f.html()}</div>' for f in fill)
            stack = f'<div class="fill">{figs}</div>'

        flowcls = "flow has-fig" if has_fig else "flow"

        if left or right:
            centre = (f'<div class="{flowcls}"><div class="inner">'
                      f'{title_html}{body}{stack}</div></div>')
            def aside(figs):
                return [f'<div class="aside">{f.html()}</div>' for f in figs]
            order = aside(left) + [centre] + aside(right)
            inner = f'<div class="split">{"".join(order)}</div>'
        else:
            inner = (f'{title_html}<div class="{flowcls}"><div class="inner">'
                     f'{body}{stack}</div></div>')

        return self._wrap(slide, number, "slide", inner)

    def _caption(self, figs):
        """The captions of these figures, as one line of HTML."""
        caps = [self.captions[f.src] for f in figs if f.src in self.captions]
        caps = [re.sub(r"</?p>", "", self._markdown(c)).strip()
                for c in dict.fromkeys(caps)]
        return " &nbsp;&middot;&nbsp; ".join(caps)

    def _figure_html(self, slide, number, title, figs):
        cells = "".join(f'<div class="cell">{f.html()}</div>' for f in figs)
        if title:
            self.running = title
            head = f'<h2 class="title">{title}</h2>'
        else:
            head = (f'<h2 class="title again">{self.running}</h2>'
                    if self.running else "")
        cap = self._caption(figs)
        cap = f'<p class="cap notes">{cap}</p>' if cap else ""
        cls = "slide figure" + (" one" if len(figs) == 1 else "")
        inner = f'{head}<div class="fill">{cells}</div>{cap}'
        return self._wrap(slide, number, cls, inner)

    def _section_html(self, slide, number, title, over=""):
        self.running = title if number > 1 else ""
        cls = "slide section"
        sub = ""
        if number == 1:
            cls += " titleslide"
            meta = [self.meta.get("footer", ""), self.meta.get("date", "")]
            meta = [m for m in meta if m]
            if meta:
                sub = f'<p class="meta">{"<br>".join(meta)}</p>'
        over = f'<p class="meta over">{over}</p>' if over else ""
        inner = f'<div class="sect"><div>{over}<h1>{title}</h1></div>{sub}</div>'
        return self._wrap(slide, number, cls, inner)

    def _wrap(self, slide, number, cls, inner):
        style = []
        if (slide.bg or "").lower() in ("#000000", "#000", "black"):
            slide.bg = slide.fg = None
        if slide.bg:
            style.append(f"--bg:{slide.bg}")
        if slide.fg:
            style.append(f"--fg:{slide.fg}")
        attr = f' style="{";".join(style)}"' if style else ""

        # The name is on the title slide; the rest of the deck needs the room
        done = 100 * number / max(1, len(self.slides))
        chrome = f'<div class="bar notes" style="width:{done:.1f}%"></div>'
        if self.meta.get("slidenumbers", "").lower() == "true":
            chrome += f'<div class="number notes">{number}</div>'

        return (f'<section class="{cls}" id="s{number}"{attr}>'
                f'<div class="canvas">{inner}{chrome}</div></section>')

    def html(self):
        title = self.title or self.name
        slides = "\n".join(self._slide_html(s, i + 1)
                           for i, s in enumerate(self.slides))
        return TEMPLATE.replace("%%TITLE%%", title).replace("%%SLIDES%%", slides)

    def copyAssets(self):
        """Copy figures into docs/assets/media/.

        A lecture that references an image which is not in media/ is a broken
        reference in the lecture, not a reason to abandon the deck. Report it
        and carry on, so one bad path cannot take out the whole build."""
        self.missing = []
        for fig in self.figures:
            try:
                fig.image.copy()
                fig.make_variants(os.path.dirname(self.filename))
            except FileNotFoundError:
                self.missing.append(fig.src)

    def warnings(self):
        for src in sorted(set(getattr(self, "missing", []))):
            print(f"Warning: {self.filename}: missing image {src}")

        """A .pdf that reaches the browser is a broken image, not a slow one.

        Image() converts PDF figures to SVG with pdftocairo or dvisvgm. If
        neither is installed the reference survives as .pdf, which no browser
        will render, so say so rather than shipping a deck full of gaps."""
        bad = sorted({f.image.filesrc for f in self.figures
                      if f.image.filesrc.lower().endswith(".pdf")})
        if bad:
            print(f"Warning: {self.filename}: {len(bad)} PDF figure(s) not "
                  f"converted to SVG; install poppler-utils (pdftocairo) or "
                  f"dvisvgm. First: {bad[0]}")
        return bad


TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%%TITLE%%</title>
<style>
/* Dark by default, in the colours of Manim: white is the circuit, red the
   problem, blue the signal, yellow what to look at. d switches to light, for
   a bright room; c shows captions and slide numbers. Nothing sits at the
   bottom otherwise, since that is where a video has its subtitles. */
:root { --bg:#1c1c1c; --fg:#f2f2f2; --muted:#a8a8a8; --line:#444444;
        --snow:#1c1c1c; --accent:#58C4DD; --head:#F7D96F; --big:#58C4DD; --code:#2a2a2a; }
:root.light { --bg:#ffffff; --fg:#13202b; --muted:#5d6b77; --line:#d5dfe7;
        --snow:#deedf9; --accent:#0b5cad; --head:#5d6b77; --big:#13202b; --code:#f1f6fa; }
:root:not(.showing) .notes { display:none; }
* { box-sizing: border-box; }
html {
  height:100%;
  overflow-y:scroll;
  scroll-snap-type: y mandatory;
  scrollbar-width:none;
}
html::-webkit-scrollbar { display:none; }
body { margin:0; padding:0; background:var(--bg);
       font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
       -webkit-font-smoothing:antialiased; }

/* Navigation is the browser's own scrolling, snapped one slide at a time.
   Scroll wheel, trackpad, swipe, arrows, space and Page Up/Down therefore all
   work with no JavaScript at all, in every browser. The script only sizes
   text and adds fullscreen; if it fails the deck still presents. */
.slide {
  display:flex; width:100vw; height:100vh;
  align-items:center; justify-content:center;
  scroll-snap-align:start;
  scroll-snap-stop:always;   /* a fast swipe advances one slide, not five */
}

.canvas {
  position:relative;
  width:min(100vw, 177.78vh);
  height:min(56.25vw, 100vh);
  /* JS resets --u in px per slide; this keeps the deck readable if it never
     does, because every size below is calc()ed from it. */
  --u: 1vw;
  background:var(--bg); color:var(--fg);
  padding: calc(var(--u) * 3.4) calc(var(--u) * 5) calc(var(--u) * 4.4);
  font-size: calc(var(--u) * 2.6);
  line-height:1.4;
  overflow:hidden;
  display:flex; flex-direction:column;
}

/* The body fills the room under the title and is centred in it. The script
   sets --k to grow or shrink the body text until it fits that room; the
   title is outside, so it stays one size on every slide. */
.flow {
  display:flex; flex-direction:column; justify-content:center;
  min-height:0; min-width:0; flex:1 1 auto;
  font-size: calc(var(--u) * 2.6 * var(--k, 1));
}
.inner { display:flex; flex-direction:column; gap: calc(var(--u) * 1.5); min-height:0; }
/* With a figure the body is not centred: the figure takes what the text
   leaves, so there is nothing left over to centre. The script shrinks the
   text until that is at least FIG_SHARE of the body. */
.has-fig { justify-content:flex-start; }
.has-fig .inner { flex:1 1 auto; }
/* Text holding an inline figure grows with it; text above a placed figure
   keeps its own height, or it would split the room with the figure. */
.has-fig .single:has(p.figp), .has-fig .cols:has(p.figp) { flex:1 1 auto; }
.has-fig .single, .has-fig .col { display:flex; flex-direction:column; min-height:0; }
.has-fig .col { flex:1 1 auto; }
p.figp { flex:1 1 0; min-height:0; margin:0; display:flex; justify-content:center; }
p.figp img.fig-inline { width:100%; height:100%; max-height:none; margin:0; object-fit:contain; }
.inner > .fill { flex:1 1 0; min-height:0; }

h2.title {
  font-size: calc(var(--u) * 3.8); line-height:1.12; font-weight:650;
  letter-spacing:-0.022em; text-wrap:balance;
  margin:0 0 calc(var(--u) * 1.6) 0; flex:0 0 auto;
}
.flow h1 { font-size:1.9em; } .flow h2 { font-size:1.5em; } .flow h3 { font-size:1.2em; }
.flow h1, .flow h2, .flow h3 { font-weight:650; letter-spacing:-0.018em; }
.flow h1.fit, .flow h2.fit { font-size: calc(var(--u) * 8); }

/* A slide that is only figures. The figure owns the slide and runs close to
   its edges; the title is one line above it, the caption one line below. */
.figure .canvas { padding: calc(var(--u) * 2.6) calc(var(--u) * 3) calc(var(--u) * 1.5); }
.figure h2.title { font-size: calc(var(--u) * 3.6); margin-bottom: calc(var(--u) * 1.2); padding-left: calc(var(--u) * 1); }
.figure .fill { flex:1 1 0; width:100%; }
.figure .cap {
  flex:0 0 auto; margin: calc(var(--u) * 1) calc(var(--u) * 6) 0 calc(var(--u) * 1);
  min-height: calc(var(--u) * 2);
  font-size: calc(var(--u) * 1.45); line-height:1.35; color:var(--muted);
}
/* The slide before this one had the title */
.again { display:none; }

/* One figure that is not much wider than it is tall: title and caption move
   beside it, and it gets the full height. */
.beside .canvas {
  display:grid; grid-template-columns:27% minmax(0,1fr); grid-template-rows:auto minmax(0,1fr);
  column-gap: calc(var(--u) * 2.5);
  padding: calc(var(--u) * 2.2) calc(var(--u) * 2.5) calc(var(--u) * 2.2) calc(var(--u) * 4);
}
.beside h2.title { grid-area:1/1; display:block; font-size: calc(var(--u) * 3.6); margin: calc(var(--u) * 1.6) 0; padding:0; }
.beside h2.again { color:var(--muted); }
.beside .cap { grid-area:2/1; margin:0; font-size: calc(var(--u) * 1.75); line-height:1.45; }
.beside .fill { grid-area:1/2/3/3; height:100%; }

/* A heading alone on a slide opens a section. */
.section .canvas { --bg:var(--snow); justify-content:flex-end; padding: calc(var(--u) * 6); }
.sect h1 { color:var(--big); font-size: calc(var(--u) * 7.6); line-height:1.02; margin:0; font-weight:700; letter-spacing:-0.035em; text-wrap:balance; }
.titleslide .canvas { justify-content:space-between; }
.titleslide .sect { display:flex; flex-direction:column; justify-content:space-between; height:100%; }
.titleslide .sect h1 { font-size: calc(var(--u) * 11); }
.sect .meta { font-size: calc(var(--u) * 2); line-height:1.5; margin:0; color:var(--muted); }
.sect .over { font-size: calc(var(--u) * 2.6); margin-bottom: calc(var(--u) * 1.4); }

/* A figure beside text gets more than half, unless the text needs the room:
   the script takes .more off again if the text would become small. */
.split { display:flex; flex-direction:row; align-items:center; gap: calc(var(--u) * 3); flex:1 1 auto; min-height:0; }
.split > .flow { align-self:stretch; }
.split > * { flex:1 1 0; min-width:0; min-height:0; }
.more .split > .aside { flex-grow:1.6; }
/* A few words beside a figure: the figure is the slide */
.most .canvas { padding: calc(var(--u) * 2.4) calc(var(--u) * 3) calc(var(--u) * 2.4) calc(var(--u) * 4); }
.most .split > .aside { flex-grow:2.7; }
.most .split > .flow { padding: calc(var(--u) * 1) 0; }
.most h2.title { font-size: calc(var(--u) * 3.6); }
.most .single > .col > p { margin: calc(var(--u) * 1.4) 0; line-height:1.3; }
.aside { display:flex; align-items:center; justify-content:center; height:100%; }
.cols { display:flex; flex-direction:row; gap: calc(var(--u) * 4); flex:0 0 auto; }
.cols > .col { flex:1 1 0; min-width:0; }
.fill { flex:1 1 auto; min-height:0; min-width:0; display:flex; align-items:center; justify-content:center; gap: calc(var(--u) * 2); }
.cell { flex:1 1 0; min-width:0; min-height:0; height:100%; display:flex; align-items:center; }

/* A placed figure fills its box in both directions: Deckset's `fit` scales an
   image up as well as down, and max-width alone only ever shrinks. object-fit
   keeps the aspect ratio, so this letterboxes rather than distorts. */
img.fig { display:block; margin:0 auto; object-fit:contain; }
.fill img.fig, .aside img.fig { width:100%; height:100%; max-height:none; margin:0; }
/* A photo or a layout keeps its colours and brings its own paper; a drawing
   turns to white on dark, with its hues kept */
img.paper { background:#fff; }
:root:not(.light) img.ink { filter:invert(1) hue-rotate(180deg); mix-blend-mode:screen; }
/* A figure built in steps: the steps lie on top of each other, and the next
   one fades in over the one before */
.steps { position:relative; width:100%; height:100%; }
.steps img.fig { position:absolute; inset:0; opacity:0; transition:opacity .05s linear .45s; }
.steps img.on { opacity:1; transition:opacity .45s ease; }
iframe { display:block; border:0; width: calc(var(--u) * 60); height: calc(var(--u) * 33.75); max-width:100%; margin:0 auto; }
.fill iframe, .aside iframe { width:100%; height:100%; }

/* A wide equation must shrink to its column, not run into the next one.
   MathJax's SVG output has an intrinsic width, so without this a long inline
   formula overflows silently. */
mjx-container { max-width:100%; }
mjx-container svg { max-width:100%; height:auto; }
.col { min-width:0; overflow:hidden; }
img.fig-inline { max-width:100%; max-height: calc(var(--u) * 34); margin: calc(var(--u) * 1) auto; }
.fill img.fig-inline { max-height:none; margin:0; }

h1 { margin:0 0 calc(var(--u) * 2) 0; line-height:1.1; }
h2 { margin:0 0 calc(var(--u) * 1.5) 0; line-height:1.15; }
h3 { margin:0 0 calc(var(--u) * 1) 0; }
p { margin: calc(var(--u) * 0.8) 0; }
/* A list is a few statements with room between them, not bullets */
ul { list-style:none; margin: calc(var(--u) * 0.8) 0; padding:0; }
ul > li { margin: 0.6em 0; }
li ul { padding-left:1.2em; font-size:0.88em; color:var(--muted); }
ol { margin: calc(var(--u) * 0.8) 0; padding-left:1.5em; }
ol > li { margin: 0.6em 0; } ol > li::marker { color:var(--muted); }
blockquote { margin:0; padding:0; font-size:1.15em; line-height:1.35; letter-spacing:-0.01em; }
a { color:var(--accent); text-decoration-thickness:1px; text-underline-offset:0.15em; }
code, pre { font-family: "SF Mono", Menlo, Consolas, monospace; font-size:0.85em; }
pre { background:var(--code); border-radius: calc(var(--u) * 0.6); padding: calc(var(--u) * 1.4); overflow:auto; }
pre.wrap, pre.wrap code { white-space:pre-wrap; overflow-wrap:anywhere; }
table { border-collapse:collapse; font-size:0.92em; line-height:1.3; font-variant-numeric:tabular-nums; }
th { font-weight:500; font-size:0.86em; color:var(--head); }
th, td { border-bottom:1px solid var(--line); padding: 0.42em 1.1em 0.42em 0; text-align:left; }
tr:last-child td { border-bottom:0; }
/* A whole line in <sub> is a remark: quieter, but still readable */
p > sub:only-child, p > sub:only-child sub { font-size:1em; vertical-align:baseline; color:var(--muted); }
sub sub { font-size:0.7em; }

.number {
  position:absolute; bottom: calc(var(--u) * 1.4); right: calc(var(--u) * 2);
  font-size: calc(var(--u) * 1.2); color:var(--muted); font-variant-numeric:tabular-nums;
}
.beside .number { left: calc(var(--u) * 4); right:auto; }
/* How far into the deck this is */
.bar { position:absolute; left:0; bottom:0; height: calc(var(--u) * 0.3); background:var(--accent); opacity:.75; }

/* One slide per page, each at the size the script fitted it for */
@page { size:1280px 720px; margin:0; }
.printing .slide { width:1280px; height:720px; }
.printing .canvas { width:1280px; height:720px; }
a.video { display:none; }
@media print {
  html, body { background:var(--bg); -webkit-print-color-adjust:exact; print-color-adjust:exact; }
  .slide { width:1280px; height:720px; break-after:page; break-inside:avoid; overflow:hidden; }
  .slide:last-of-type { break-after:auto; }
  .canvas { width:1280px; height:720px; }
  .steps img.fig { opacity:0 !important; } .steps img:last-child { opacity:1 !important; }
  iframe { display:none; } a.video { display:block; margin:auto; }
}
</style>
</head>
<body>
%%SLIDES%%
<script>
// Everything here is an enhancement. Navigation is native scrolling (see the
// scroll-snap rules above), so a failure in this block costs text fitting and
// the fullscreen key, never the deck itself.
const slides = [...document.querySelectorAll('.slide')];
const fitted = new Set();
// A figure gets at least this share of the body height; the text shrinks to make room.
const FIG_SHARE = 0.66;
// Below this width to height ratio a figure is larger beside its title than under it.
const BESIDE = 1.55;
// Text smaller than this gets half the slide back from the figure next to it.
const SMALL = 0.8;
// Fewer characters than this beside a figure, and the figure gets most of the slide.
const FEW = 200;

function autoscale(canvas) {
  const slide = canvas.parentElement;
  if (slide.classList.contains('one')) {
    const img = [...canvas.querySelectorAll('img.fig')].find(i => i.naturalHeight);
    const shape = img && img.naturalHeight ? img.naturalWidth / img.naturalHeight : 9;
    slide.classList.toggle('beside', shape < BESIDE
      && (!!canvas.querySelector('.title') || (!!canvas.querySelector('.cap')
          && document.documentElement.classList.contains('showing'))));
  }
  // Sizes are calc()ed from --u, so shrinking one number shrinks the slide.
  const base = canvas.clientWidth / 100;
  let k = 1;
  canvas.style.setProperty('--u', base + 'px');
  // Overflow goes both ways: too much text, or one equation too wide to wrap.
  const over = () => canvas.scrollHeight > canvas.clientHeight + 1
                  || canvas.scrollWidth > canvas.clientWidth + 1;

  // The body text is scaled on its own (--k), between a floor and a cap:
  // a slide of one equation grows to use the room, a dense one shrinks. A
  // slide with a figure does not grow, since the figure already takes the
  // room the text leaves.
  const flows = [...canvas.querySelectorAll('.flow')];
  if (flows.length) {
    const grow = !flows.some(f => f.classList.contains('has-fig'));
    // Columns and code clip what is too wide, so ask them too
    const wide = e => e.scrollWidth <= e.clientWidth + 1;
    const pres = [...canvas.querySelectorAll('pre')];
    pres.forEach(p => p.classList.remove('wrap'));
    let wrapped = false, share = FIG_SHARE;
    const fits = kk => {
      flows.forEach(f => f.style.setProperty('--k', kk));
      return !over() && flows.every(f => {
        const inner = f.firstElementChild;
        const figs = f.querySelectorAll('p.figp, .inner > .fill');
        const room = [...figs].reduce((s, e) => s + e.clientHeight, 0);
        return inner.scrollHeight <= f.clientHeight + 1
            && inner.scrollWidth <= f.clientWidth + 1
            && [...f.querySelectorAll('.col')].every(c =>
                 [...c.querySelectorAll('h1, h2, h3, a, table')].every(e =>
                   e.getBoundingClientRect().right <= c.getBoundingClientRect().right + 1
                   && (e.tagName == 'A' || wide(e))))
            && (wrapped || [...f.querySelectorAll('pre')].every(wide))
            && (!figs.length || room >= share * f.clientHeight);
      });
    };
    const search = () => {
      let lo = 0.5, hi = grow && !slide.classList.contains('most') ? 1.6 : 1;
      if (fits(hi)) return hi;
      if (fits(lo)) {
        for (let i = 0; i < 8; i++) {
          const mid = (lo + hi) / 2;
          if (fits(mid)) lo = mid; else hi = mid;
        }
      }
      return lo;
    };
    // A figure next to text: try to give it more room than the text
    const aside = canvas.querySelector('.aside');
    const words = flows[0].textContent.trim().length;
    slide.classList.remove('most');
    if (aside) slide.classList.add('more');
    // An equation cannot wrap, so it keeps the wider column
    const eq = [...flows[0].querySelectorAll('mjx-container')].some(m =>
      m.getAttribute('display') == 'true'
      || m.parentElement.textContent.trim() == m.textContent.trim());
    if (aside && words < FEW && !eq) slide.classList.add('most');
    let kk = search();
    if (aside && kk < 1 && slide.classList.contains('most')) {
      slide.classList.remove('most');
      kk = search();
    }
    if (aside && kk < SMALL) {
      slide.classList.remove('more');
      kk = search();
    }
    // Text over a figure that would be tiny gets some of the figure's room
    if (kk < 0.65 && !grow) { share = 0.5; kk = search(); }
    // Better a wrapped line of code than a page of tiny code
    if (kk < 0.7 && pres.some(p => { fits(0.8); return !wide(p); })) {
      wrapped = true;
      pres.forEach(p => p.classList.add('wrap'));
      kk = search();
    }
    fits(kk);
  }

  // object-fit would paint the whole box white: give a picture that has its
  // own paper the size it is shown at
  canvas.querySelectorAll('.fill img.paper, .aside img.paper').forEach(i => {
    if (!i.naturalWidth) return;
    i.style.width = i.style.height = '';
    const box = i.parentElement;
    const z = Math.min(box.clientWidth / i.naturalWidth, box.clientHeight / i.naturalHeight);
    i.style.width = i.naturalWidth * z + 'px';
    i.style.height = i.naturalHeight * z + 'px';
  });

  // Still too big at the floor: shrink everything, title included.
  for (let i = 0; i < 24 && over(); i++) {
    k *= 0.97;
    canvas.style.setProperty('--u', (base * k) + 'px');
  }
  fitted.add(canvas);
}

function fitAll() { slides.forEach(s => autoscale(s.querySelector('.canvas'))); }

// Fit slides as they come near the viewport rather than all at once: the
// longest deck here is 121 slides, and each fit costs a few forced layouts.
if (window.IntersectionObserver) {
  const io = new IntersectionObserver(entries => {
    for (const e of entries) {
      const canvas = e.target.querySelector('.canvas');
      if (e.isIntersecting && !fitted.has(canvas)) autoscale(canvas);
    }
  }, { rootMargin: '200% 0px' });
  slides.forEach(s => io.observe(s));
} else {
  fitAll();
}

// The shape of a figure is known once it has loaded
slides.forEach(s => s.querySelectorAll('img.fig').forEach(i =>
  i.complete || i.addEventListener('load', () => {
    const canvas = s.querySelector('.canvas');
    if (fitted.has(canvas)) autoscale(canvas);
  })));

let resizeTimer;
addEventListener('resize', () => {
  clearTimeout(resizeTimer);
  resizeTimer = setTimeout(() => { fitted.clear(); fitAll(); }, 150);
});

function current() {
  const mid = innerHeight / 2;
  return Math.max(0, slides.findIndex(s => {
    const r = s.getBoundingClientRect();
    return r.top <= mid && r.bottom > mid;
  }));
}
// ---- figures that are built in steps
const stepsOf = s => [...s.querySelectorAll('.steps')];
const at = f => [...f.children].findIndex(i => i.classList.contains('on'));
function show(f, k) {
  [...f.children].forEach((i, n) => i.classList.toggle('on', n === k));
}
// Take one step on this slide; false when there is none left to take
function step(s, d) {
  let moved = false;
  for (const f of stepsOf(s || document.createElement('i'))) {
    const k = at(f) + d;
    if (k >= 0 && k < f.children.length) { show(f, k); moved = true; }
  }
  return moved;
}
document.querySelectorAll('.steps').forEach(f => {
  show(f, 0);
  // A tap takes a step too, and starts over after the last one
  f.addEventListener('click', () => show(f, (at(f) + 1) % f.children.length));
});

function next() { if (!step(slides[current()], 1)) go(current() + 1); }
function back() { if (!step(slides[current()], -1)) go(current() - 1); }

// ---- looks, remembered in this browser
const root = document.documentElement;
function look() {
  const kind = root.classList.contains('light') ? 'light' : 'dark';
  document.querySelectorAll('img[data-base]').forEach(i => {
    const src = `../media/slides/${i.dataset.base}.${kind}.svg`;
    if (i.getAttribute('src') !== src) i.src = src;
  });
}
function toggle(name) {
  const on = root.classList.toggle(name);
  try { localStorage.setItem('slides-' + name, on ? '1' : ''); } catch (e) {}
  look();
  if (name === 'showing') { fitted.clear(); fitAll(); }
}
for (const name of ['light', 'showing']) {
  try { if (localStorage.getItem('slides-' + name)) root.classList.add(name); } catch (e) {}
}
// ?print: what py/slidepdf.py prints, light and with captions
if (location.search === '?print') root.className = 'light showing printing';
look();

// Printing from the browser: fit the slides to the page, then back
addEventListener('beforeprint', () => { root.classList.add('printing'); fitAll(); });
addEventListener('afterprint', () => {
  if (location.search !== '?print') { root.classList.remove('printing'); fitAll(); }
});

function go(n) {
  const t = slides[Math.max(0, Math.min(slides.length - 1, n))];
  if (t) t.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// The browser already scrolls on these keys; taking them over just makes each
// press move exactly one slide.
addEventListener('keydown', e => {
  if (e.metaKey || e.ctrlKey || e.altKey) return;
  const k = e.key;
  if (['ArrowRight', 'ArrowDown', 'PageDown', ' '].includes(k)) { next(); e.preventDefault(); }
  else if (['ArrowLeft', 'ArrowUp', 'PageUp'].includes(k)) { back(); e.preventDefault(); }
  else if (k === 'Home') { go(0); e.preventDefault(); }
  else if (k === 'End') { go(slides.length - 1); e.preventDefault(); }
  else if (k === 'd') toggle('light');
  else if (k === 'c') toggle('showing');
  else if (k === 'f') {
    const el = document.documentElement;
    // Safari still only has the prefixed call.
    (el.requestFullscreen || el.webkitRequestFullscreen)?.call(el);
  }
});

window.MathJax = {
  tex: { inlineMath: [['\\(', '\\)']], displayMath: [['\\[', '\\]']] },
  svg: { fontCache: 'local' },
  // Refit once the maths is typeset, so the measurements are of the rendered
  // equations rather than the placeholder text.
  startup: {
    pageReady: () => MathJax.startup.defaultPageReady().then(() => {
      fitted.clear();
      fitAll();
      if (location.hash) document.querySelector(location.hash)?.scrollIntoView();
    })
  }
};
</script>
<script src="vendor/tex-svg.js"></script>
</body>
</html>
"""


@click.command()
@click.argument("filename")
@click.option("--outdir", default="docs/assets/html", help="Where to write the deck")
def slides(filename, outdir):
    """Render FILENAME, a Deckset lecture, to an HTML slide deck."""
    options = dict()
    options["jekyll"] = "/"          # Image copies to docs/assets/media/
    options["dir"] = os.path.dirname(filename)

    os.makedirs(outdir, exist_ok=True)
    os.makedirs("docs/assets/media/", exist_ok=True)

    deck = Deck(filename, options)
    deck.copyAssets()
    deck.warnings()

    out = os.path.join(outdir, deck.name + ".html")
    with open(out, "w") as fo:
        fo.write(deck.html())
    print(f"Info: {filename} -> {out} ({len(deck.slides)} slides)")


if __name__ == "__main__":
    slides()
