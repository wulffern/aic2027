#!/usr/bin/env python3

import re
import unicodedata
import os
import click
from sys import platform
import shutil
import urllib.parse
import hashlib
import subprocess

import figtext
import mdwrap


def _youtube(m):
    """An embedded player, as the link it stands for.

    The text edition cannot show a video, but the lecture recording is
    content, not decoration, so the URL survives. The embed form is
    turned back into the watch URL a reader would actually open, keeping
    the start offset when the lecture points at one.
    """
    vid, start = m.group(1), m.group(2)
    url = "https://www.youtube.com/watch?v=" + vid
    if start:
        url += "&t=" + start + "s"
    return "Video: " + url

aic_version = "aicXX"

with open("version") as fi:
    aic_version = fi.read().strip()

year = aic_version.replace("aic","")

#- Any Deckset slide directive: [.column], [.table: margin(8)],
#  [.table-separator: #000000, stroke-width(1)], [.background-color: ...],
#  [.text: ...]. The old filters listed these one by one and the table ones
#  required two trailing spaces before ], so [.table: margin(8)] was published
#  verbatim on the site and in the book.
DECKSET_DIRECTIVE = r"\[\.[a-zA-Z-]+[^\]]*\]"

#- Placeholder the text edition leaves where an image was, so the caption
#  in the pan_doc block below it can be folded into the same figure block.
FIGURE_MARK = "@@FIGURE:%s@@"

class Bibtex(dict):

    def __init__(self,filename):
        self.filename = filename

        self.counter = list()
        self.counter.append(0)
        self.referenced = dict()
        self._read()


    def _parse(self,buffer):
        """One entry: @type{name, key = "value", key = {value}, key = value}

        A comma or an = only ends a token outside quotes and braces, so a
        title can have both.
        """
        m = re.search(r'^\s*@[^\s{]+\{',buffer)
        if(not m):
            if(buffer.strip()):
                print(buffer)
            return

        tokens = [""]
        depth = 0
        quote = False
        escaped = False
        for c in buffer[m.end():]:
            if(escaped):
                escaped = False
            elif(c == "\\"):
                escaped = True
            elif(c == "{"):
                depth += 1
            elif(c == "}"):
                if(depth == 0):
                    break
                depth -= 1
            elif(c == "\"" and depth == 0):
                quote = not quote
            elif(c == "," and depth == 0 and not quote):
                tokens.append("")
                continue
            tokens[-1] += c

        name = tokens[0].strip()
        self[name] = dict()
        for t in tokens[1:]:
            key,eq,value = t.partition("=")
            if(eq):
                key = key.strip().lower()
                if(key in ("url","doi")):
                    self[name][key] = re.sub(r'[{}"\\\\\s]',"",value)
                else:
                    self[name][key] = self._clean(value)

    ACCENTS = {"'":"\u0301","`":"\u0300","^":"\u0302","\"":"\u0308","~":"\u0303",
               "=":"\u0304",".":"\u0307","u":"\u0306","v":"\u030c","H":"\u030b",
               "c":"\u0327","k":"\u0328","r":"\u030a"}
    LETTERS = {"o":"ø","O":"Ø","l":"ł","L":"Ł","ss":"ß","ae":"æ","AE":"Æ","aa":"å","AA":"Å","i":"ı"}

    def _clean(self,value):
        """Remove the delimiters and the case braces, and turn TeX accents
        into letters. Maths between dollar signs is left as it is, without
        the braces around it.
        """
        value = value.strip()
        if(len(value) > 1 and value[0] + value[-1] in ("\"\"","{}")):
            value = value[1:-1]

        def accent(m):
            letter = {"\\i":"i","\\j":"j"}.get(m.group(2),m.group(2))
            return unicodedata.normalize("NFC",letter + self.ACCENTS[m.group(1)])

        parts = re.split(r'(?<!\\)(\$[^$]*\$)',value)
        for i in range(0,len(parts),2):
            p = parts[i]
            p = re.sub(r'\\([\'`^"~=.])\s*\{?(\\[ij]|[A-Za-z])\}?',accent,p)
            p = re.sub(r'\\([uvHckr])(?:\s+|\{)([A-Za-z])\}?',accent,p)
            p = re.sub(r'\\(ss|ae|AE|aa|AA|o|O|l|L|i)(?![A-Za-z])\s*(?:\{\})?',lambda m: self.LETTERS[m.group(1)],p)
            p = re.sub(r'\\([&%#_$])',r'\1',p)
            p = p.replace("\\LaTeX","LaTeX")
            parts[i] = p.replace("{","").replace("}","").replace("~"," ")
        return re.sub(r'\s+'," ","".join(parts)).strip()

    def _read(self):

        with open(self.filename) as fi:
            item = False
            buffer = ""
            for line in fi:

                #if(re.search(r"^\@",line)):
                #    item = True
                #if(item):
                #    line = re.sub(r"\s+"," ",line)
                #    buffer += line.strip() + " "

                #if(re.search(r"}\s*;?\s*$",line)):

                if(re.search(r"^\@[^\s]+\{",line)):
                    item = True
                    self._parse(buffer)
                    buffer = ""

                #- A comment line between entries would otherwise be swallowed
                #  into the last field of the entry above it, because the
                #  buffer runs from one @ to the next
                if(re.match(r"^\s*%",line)):
                    continue

                if(item):
                    line = re.sub(r"\s+"," ",line)
                    buffer += line.strip() + " "
            self._parse(buffer)
        #    print(self)

    def addFootNote(self,nr):
        self.counter.append(int(nr))

    def sort(self):
        self.counter = sorted(self.counter)

    def toMarkdownCite(self,key):

        #print(self[key])
        if("cite_nr" not in self[key]):
            self[key]["cite_nr"] = int(self.counter[-1]) + 1
            self.counter.append(self[key]["cite_nr"])


        #print(key)
        nr = self[key]["cite_nr"]
        #print(nr)

        if(key not in self.referenced):
            self.referenced[key] = 0

        self.referenced[key] += 1


        return f"[^{nr}]"


    def authors(self,key):
        """All the authors, First Last, with commas and one and."""
        names = list()
        for n in re.split(r'\s+and\s+',self[key].get("author","")):
            #- "First Last", "Last, First" or "Last, Jr., First"
            p = [x.strip() for x in n.split(",")]
            if(len(p) == 3):
                p = [p[0] + ", " + p[1],p[2]]
            names.append(" ".join(reversed(p[:2])))
        names = [n for n in names if n]
        if(len(names) > 1):
            return ", ".join(names[:-1]) + " and " + names[-1]
        return "".join(names)

    def venue(self,key):
        """Journal or conference, with volume and number."""
        item = self[key]
        name = ""
        for field in ("journal","booktitle","school","publisher","howpublished"):
            if(item.get(field)):
                name = item[field]
                break
        #- IEEE Xplore writes "Solid-State Circuits, IEEE Journal of"
        m = re.search(r'^(.*), (IEEE (?:Journal|Transactions|J\.)(?: of| on)?)$',name)
        if(m):
            name = m.group(2) + " " + m.group(1)
        if(name and "journal" in item):
            if(item.get("volume")):
                name += ", vol. " + item["volume"]
            if(item.get("number")):
                name += ", no. " + item["number"]
        return name

    def toMarkdownRef(self):

        ss = ""
        for key in self.referenced:
            item = self[key]

            parts = list()
            if(item.get("author")):
                parts.append(self.authors(key))
            if(item.get("title")):
                parts.append("_" + item["title"] + "_")
            if(self.venue(key)):
                parts.append(self.venue(key))
            if(item.get("year")):
                parts.append(item["year"])

            ss += "[^" + str(item["cite_nr"]) + "]: " + ", ".join(parts)
            if("url" in item):
                ss += " <" + item["url"] + ">"
            if("doi" in item):
                ss += " <https://doi.org/" + item["doi"] + ">"

            ss += "\n"

        return ss



class Image():

    def __init__(self,imgsrc,options):
        self.src = imgsrc
        self.orgsrc = imgsrc
        self.options = options
        self.directory = options["dir"]
        self.skip = False
        self.isUrl = False
        self.abstmp = os.path.abspath(os.path.normpath(options["dir"] +  "/../.build/media")) + "/"

        # exist_ok, not a prior exists() check: posts-parallel runs four
        # workers and they raced here, one of them dying with FileExistsError.
        os.makedirs(self.abstmp, exist_ok=True)


        if("/ip/" in self.src and "allowIP" not in self.options):
            self.skip = True

        if(re.search(r"\s*https?://",self.src)):
            self.isUrl = True


        #- The text edition never renders the figure, only names it, so it
        #  must not pay for a pdftocairo run per image.
        if(not self.skip and ".pdf" in self.src
           and "latex" not in self.options and "text" not in self.options):
            #- I've changed to svg, hopefully better images
            svg = self.src.replace(".pdf",".svg")
            svg_created = os.path.exists(os.path.join(self.directory,svg))
            if(not os.path.exists(os.path.join(self.directory,svg))):
                pdf_path = os.path.join(self.directory, self.src)
                svg_path = os.path.join(self.directory, svg)
                converters = [
                    ["pdftocairo", "-svg", pdf_path, svg_path],
                    ["dvisvgm", "--pdf", pdf_path, "-n", "-o", svg_path],
                ]
                for cmd in converters:
                    try:
                        result = subprocess.run(cmd, check=False, capture_output=True, text=True)
                    except FileNotFoundError:
                        continue
                    if result.returncode == 0 and os.path.exists(svg_path):
                        svg_created = True
                        break
            if(svg_created):
                self.src = svg

        if(self.isUrl and "downloadImage" in self.options):
#            print(self.src)
            url = self.src
            arr = url.split("?")
            end = arr[0].split(".")[-1]
            #print(self.src)
            self.src = self.abstmp +  hashlib.sha256(os.path.basename(self.src).encode()).hexdigest() + "." + end
            #print(self.src)
            #- An empty file is a failed download from an older build
            if(not os.path.exists(self.src) or os.path.getsize(self.src) == 0):
                self.download(url.strip(), self.src)


        self.filesrc = os.path.basename(self.src)
        self.dirsrc  = os.path.dirname(self.src)


    def download(self, url, dst):
        #- wget -O leaves an empty file when the server refuses, and LaTeX
        #  then dies much later on a figure that never converted. Retry the
        #  passing errors, and move the file in place only when it is whole.
        tmp = f"{dst}.{os.getpid()}.tmp"
        try:
            res = subprocess.run(["wget", "--tries=6", "--waitretry=20", "--timeout=30",
                                  "--retry-connrefused",
                                  "--retry-on-http-error=429,500,502,503,504",
                                  url, "-O", tmp], check=False)
            if(res.returncode != 0 or os.path.getsize(tmp) == 0):
                raise RuntimeError(f"Could not download {url} (wget exit {res.returncode})")
            os.replace(tmp, dst)
        finally:
            if(os.path.exists(tmp)):
                os.remove(tmp)

    def copy(self):

        if(self.isUrl and not ("downloadImage" in self.options) ):
            return
            
        if(self.skip):
            return

        if("jekyll" in self.options):
            #- Generated figures (media/*_tikz.*) are not committed, so a
            #  checkout that has not run `make tikz` lacks them. The no-TeX
            #  Checks workflow builds posts on such a checkout; py/check.py
            #  verifies the tikz source exists instead, so a missing
            #  generated figure is a warning here, not a crash.
            srcpath = os.path.join(self.options["dir"], self.src)
            if(not os.path.exists(srcpath)
                    and re.search(r"_tikz\.(pdf|svg)$", self.filesrc)):
                print(f"Image.copy: {srcpath} missing (run `make tikz`), skipping")
                return
            shutil.copyfile(srcpath, "docs/assets/media/" + self.filesrc)
        elif("latex" in self.options):
            os.makedirs(self.options["latex"] + "media/",exist_ok=True)
            try:
                #print(self.src)
                if(self.src.startswith("../")):
                    shutil.copyfile(os.path.join(self.options["dir"],self.src),  self.options["latex"] + "media/" + self.filesrc)
                    if("pdf" in self.src):
                        shutil.copyfile(os.path.join(self.options["dir"],self.src.replace(".pdf",".svg")),  self.options["latex"] + "media/" + self.filesrc.replace(".pdf",".svg") )
                    if("svg" in self.src):
                         shutil.copyfile(os.path.join(self.options["dir"],self.src.replace(".svg",".pdf")),  self.options["latex"] + "media/" + self.filesrc.replace(".svg",".pdf") )
            except Exception as e:
                print("Image.copy: ",e)
    def __str__(self):

        if(self.skip):
            return f"> image {self.src} removed"

        if("text" in self.options):
            #- Resolved in Text.__str__, once the caption that follows the
            #  image in the lecture is in the buffer too.
            return FIGURE_MARK % self.orgsrc

        if("jekyll" in self.options):
            path = self.options["jekyll"] + "assets/media/" + self.filesrc

            return f"![]({path})" + "{: width=\"700\" }\n"
        elif("latex" in self.options):

            if(self.dirsrc == self.abstmp):
                path = self.abstmp + self.filesrc
            else:
                path = "media/" + self.filesrc
            #print(path)

            return f"<!-- {self.orgsrc} -->\n\n![]({path})\n\n"

        return self.src

class Lecture():

    #- The web posts renumber [@key] into [^N] footnotes. The LaTeX and
    #  text editions keep the key and resolve it later, pandoc --citeproc
    #  for the book, a keyed bibliography for the text edition.
    replace_cites = True

    def __init__(self,filename,options):
        self.filename = filename
        self.title = ""
        self.options = options
        self.date = None
        self.images = list()

        self.filters = {
            r"^\s*---\s*$" : "",
            DECKSET_DIRECTIVE : "",
            r"\#\s*\[\s*fit\s*\]" : "# ",
            r"\*\*Q:\*\*" : "",
            r"#(.*) Thanks!" : ""
        }

        self.bibtex = Bibtex("pdf/aic.bib")

        self._read()
        if(self.replace_cites):
            self._replaceCites()

    def copyAssets(self, images_file="images.txt"):
        # "w", not "a": the per-lecture inc must reflect this run only,
        # or an image deleted from the lecture haunts the file forever
        # (a stale ../media/cjm.png broke the build this way).
        with open(images_file,"w") as fo:
            for image in self.images:
                if(not image.skip and not image.isUrl):
                    fo.write(image.orgsrc + "\n")
                    fo.write(image.src +"\n")
                image.copy()

    def _replaceCites(self):

        #- Hand-written footnotes reserve their numbers, so the generated
        #  citations start above them. A marker glued to the previous word
        #  ("white.[^1]") has no leading space, so match on zero-or-more.
        for line in self.buffer:
            for nr in re.findall(r"\s*\[\^(\d+)\]",line):
                self.bibtex.addFootNote(nr)

        #- Sort so the last footnote is correct
        self.bibtex.sort()

        for i in range(0,len(self.buffer)):
            line = self.buffer[i]
            #- Find references, all of them: a table row can cite several
            for key in re.findall(r"\[\@([^\]]+)\]",line):
                md = self.bibtex.toMarkdownCite(key)
                line = line.replace(f"[@{key}]",md)
            self.buffer[i] = line

        self.buffer.append(self.bibtex.toMarkdownRef())

    def _read(self):

        self.buffer = list()
        first = True
        self.output = False
        self.skipslide = False
        self.removeComment = False

        with open(self.filename) as fi:
            for line in fi:

                if(first and "date:" in line):
                    (k,v) = line.split(" ")
                    self.date = v.strip()

                if(first and re.search(r"^\s*$",line)):
                    first = False
                    self.output = True


                line = self._readPan(line)

                #- Only convert images on lines that will be output:
                #  _convertImage downloads URL images (downloadImage), and a
                #  pan_skip'd slide otherwise triggers wget for content that
                #  never appears (e.g. a bare youtu.be link).
                if(line and self.output):
                    line = self._filterLine(line)
                    line = self._convertImage(line)


                if(line is not None and self.output):
                    self.buffer.append(line)



    def _readPan(self,line):

        #- Check pan tags
        m = re.search(r"<!--pan_([^:]+):(.*)$",line)
        if(m):
            key = m.groups()[0]
            val = m.groups()[1]


            if(key == "title"):
                self.title = val.replace("-->","")

            elif(key == "skip"):
                self.skipslide = True
                self.output = False

            elif(key == "author"):
                # consumed by the standalone wrapper generation; the
                # slide and post outputs drop it
                pass

            elif(key == "doc"):
                 # Start statemachine
                # 1. Skip this line, it should be <!--pan_doc:
                # 2. Enable removing -->
                # 3. When -->, assume that's the end of the pan_doc, and go back to normal
                self.removeComment = True
            else:
                print(f"Unknown key {key}")

            return None

        #- Go back to normal mode
        if(self.removeComment and re.search(r"-->",line)):
            self.removeComment = False
            return None

        if(self.skipslide and re.search(r"^\s*---\s*$",line)):
            self.output = True
        return line

    def _convertImage(self,line):
        if(re.search("^<!--",line)):
            return line

        # A Deckset line may carry several images side by side on one
        # slide. Convert every one of them, or the second and third
        # figure never reach the web page or the book.
        srcs = re.findall(r"\!\[[^\]]*\]\(([^\)]+)\)",line)
        if(not srcs):
            return line

        out = []
        for imgsrc in srcs:
            if(not "downloadImage" in self.options
               and re.search(r"\s*https://",imgsrc)):
                out.append(f"![]({imgsrc})")
                continue
            i = Image(imgsrc,self.options)
            self.images.append(i)
            out.append(str(i))
        return "\n".join(out)


    def _filterLine(self,line):
        for r,s in self.filters.items():
            line = re.sub(r,s,line)
        return line

    def __str__(self):

        ss = ""

        if("jekyll" in self.options):

            furl = f"https://github.com/wulffern/{aic_version}/tree/main/" + self.filename
            slides = ""
            if("lectures" in self.filename ):
                #slides = "[Slides](" +  self.options["jekyll"] + self.filename.replace("lectures","assets/slides").replace(".md",".pdf") +")"
                slides = " [PDF](" +  self.options["jekyll"] + self.filename.replace("lectures","assets/").replace(".md",".pdf") +")"
                #- The HTML deck built by py/slides.py, see `make slides`
                slides += " [Slides](" + self.options["jekyll"] + "assets/html/" \
                    + os.path.basename(self.filename).replace(".md",".html") + ")"

            ss += f"""---
layout: post
title: {self.title}
math: true
permalink: {self.title.strip().lower().replace(" ","_")}
---

{slides}


""" + """



* TOC
{:toc }

"""

        for l in self.buffer:
            ss += l
        return ss

class Presentation(Lecture):

    def __init__(self,filename,options):
        self.filename = filename
        self.title = filename.replace(".md","")
        self.options = options

        self.images = list()

        self.filters = {
            DECKSET_DIRECTIVE : "",
            r"\#\s*\[\s*fit\s*\]" : "## ",
            r"\!\[[^\]]+\]" : "![]",
            r"^# ":"## ",
            #"^---":"#",

        }

        self._read()

    def _read(self):

        self.buffer = list()
        first = True
        self.output = False
        self.skipslide = False
        self.removeComment = False

        with open(self.filename) as fi:
            for line in fi:

                if(first and re.search(r"^\s*$",line)):
                    first = False
                    self.output = True

                key = ""
                val = ""
                m = re.search(r"<!--pan_([^:]+):(.*)$",line)
                if(m):
                    key = m.groups()[0]
                    val = m.groups()[1]


                if(key == "title"):
                    self.title = val.replace("-->","")

                if(re.search(r"^<!--",line)):
                    self.output = False

                line = self._filterLine(line)
                line = self._convertImage(line)

                if(line is not None and self.output):
                    self.buffer.append(line)

                if(re.search(r"-->",line)):
                    self.output = True

    def __str__(self):

        ss = ""

        ss += f"""---
title: {self.title}
output:
  slidy_presentation:
    footer: "Copyright (c) {year}, Carsten Wulff"
    fig_width: 800
---

""" + """




"""
        for l in self.buffer:
            ss += l
        return ss

class Latex(Lecture):

    replace_cites = False

    def __init__(self,filename,options):
        self.filename = filename
        self.title = filename.replace(".md","")
        self.options = options

        self.images = list()

        self.filters = {
             r"^\s*---\s*$" : "",
            DECKSET_DIRECTIVE : "",
            r"\#\s*\[\s*fit\s*\]" : "# ",
            r"\#\#\s*\[\s*fit\s*\]" : "## ",
            #"^## \*\*Q:\*\*.*$" : "",
            r"^[.table.*]$": "",
            r"^\* TOC":"",
            r"^{:toc }":"",
            r"\*\*Q:\*\*" : "",
            r"#(.*) Thanks!" : "",
            r"<sub>" :"<small><sub>_",
            r"</sub>" :"_</sub></small>"
            #"^---":"#",
        }

        self._read()



    def __str__(self):

        ss = ""

        ss += f"""

""" + """




"""
        for l in self.buffer:
            ss += l
        return ss


class Text(Lecture):
    """The lecture as plain Markdown, for the text edition read by machines.

    Same pan_doc/pan_skip walk as the other two outputs. What differs is
    what gets thrown away — anything that only means something to a
    browser or a slide projector — and what figures turn into: a
    delimited block carrying the caption and a written description
    instead of a link to an image nobody can see.
    """

    replace_cites = False

    #- An image is followed, in the lecture, by its own pan_doc block
    #  holding <sub>Figure N: ...</sub>. By the time the buffer is joined
    #  the wrapper is gone and the caption is a plain paragraph, so the
    #  marker and the paragraph under it are one figure.
    #  The caption may wrap, so it runs to the first blank line; "Figure
    #  N:" with the colon is the form py/lint_lectures.py enforces, and
    #  requiring it keeps prose that merely opens with "Figure 3 shows"
    #  from being eaten as a caption.
    FIGURE = re.compile(
        r"@@FIGURE:(?P<src>[^@]+)@@[ \t]*\n+"
        r"(?:(?P<cap>Figure[ \t]+\d+:[^\n]*(?:\n[ \t]*\S[^\n]*)*)\n)?")

    def __init__(self,filename,options):
        self.filename = filename
        self.title = os.path.basename(filename).replace(".md","")
        self.options = options
        self.date = None
        self.images = list()

        self.filters = {
            r"^\s*---\s*$" : "",
            DECKSET_DIRECTIVE : "",
            r"\#\s*\[\s*fit\s*\]" : "# ",
            r"\#\#\s*\[\s*fit\s*\]" : "## ",
            r"\*\*Q:\*\*" : "",
            r"#(.*) Thanks!" : "",
            #- An embedded lecture recording becomes a plain link; any
            #  other player, and the markup around all of them, goes.
            #  Tables of contents and Jekyll attribute lists are
            #  navigation for a browser, and in a text file they are
            #  angle brackets between two paragraphs of electronics.
            r"<iframe[^>]*youtube\.com/embed/([^\"?]+)"
            r"(?:[^\"]*?[?&](?:amp;)?start=(\d+))?[^>]*>" : _youtube,
            r"<iframe[^>]*>.*?</iframe>" : "",
            r"<iframe[^>]*>" : "",
            r"</iframe>" : "",
            r"^\* TOC\s*$" : "",
            r"^\{:toc\s*\}\s*$" : "",
            r"\{:\s*[^}]*\}" : "",
            #- Commented-out slide content, mostly images the author
            #  parked. The pan_ tags are handled by _readPan and must
            #  survive this.
            r"<!--(?!pan_).*?-->" : "",
            #- The caption wrapper, dropped rather than translated: the
            #  figure block below says it is a caption.
            r"</?sub>" : "",
            r"</?small>" : "",
        }

        self._read()

    def _figure(self,m):
        src = m.group("src").strip()
        cap = (m.group("cap") or "").strip()
        cap = re.sub(r"\s*\n\s*"," ",cap)

        out = "[FIGURE " + figtext.figure_id(src) + "]\n"
        if(cap):
            out += "Caption: " + cap + "\n"
        desc = figtext.description(src)
        if(desc):
            #- Indented by mdwrap, which knows it is inside a figure.
            out += "Description: " + desc + "\n"
        out += "[/FIGURE]\n"
        return "\n" + out + "\n"

    def __str__(self):

        ss = "# " + self.title.strip() + "\n\n"
        ss += "".join(self.buffer)

        ss = self.FIGURE.sub(self._figure,ss)

        #- Three or more blank lines happen wherever a slide separator and
        #  a pan_doc wrapper were removed from the same gap.
        ss = re.sub(r"\n{3,}","\n\n",ss)
        ss = re.sub(r"[ \t]+\n","\n",ss)

        return mdwrap.wrap(ss).strip() + "\n"


@click.group()
def cli():
    """
    Convert a lecture to something
    """
    pass

@cli.command()
@click.argument("filename")
@click.option("--root",default=f"/{aic_version}/",help="Root of jekyll site")
@click.option("--date",default=None,help="Date to use")
@click.option("--images-file",default="images.txt",help="File to write image list to")
def post(filename,root,date,images_file):
    options = dict()
    options["jekyll"] = root
    options["dir"] = os.path.dirname(filename)

    os.makedirs("docs/assets/media/", exist_ok=True)
    os.makedirs("docs/_posts", exist_ok=True)

    print(f"Info: {filename}")
    #- Post
    l = Lecture(filename,options=options)

    if(date is None and l.date is not None):
        date = l.date
    else:
        raise Exception(f"I need a date, either in the frontmatter, or the option for {filename}")

    l.copyAssets(images_file=images_file)
    fname = "docs/_posts/" + date +"-"+ l.title.strip().replace(" ","-") + ".markdown"

    with open(fname,"w") as fo:
        fo.write(str(l))



    


@cli.command()
@click.argument("filename")
@click.option("--root",default=".build/",help="output root")
def text(filename,root):
    """Write the lecture as plain Markdown for the text edition."""
    options = dict()
    options["text"] = True
    options["dir"] = os.path.dirname(filename)

    os.makedirs(root, exist_ok=True)

    #- Named by lecture id, not by pan_title: py/mkllms.py orders the book
    #  by the Makefile FILES list, and that list holds ids.
    basename = os.path.basename(filename).replace(".md","")

    print(f"Info: {filename}")
    t = Text(filename,options)

    with open(os.path.join(root, basename + ".llm.md"),"w") as fo:
        fo.write(str(t))


@cli.command()
@click.argument("filename")
@click.option("--root",default=".build/",help="output root")
@click.option("--no-append",is_flag=True,default=False,help="Skip appending to shared files (for parallel builds)")
def latex(filename,root,no_append):
    options = dict()
    options["latex"] = root
    options["downloadImage"] = True
    options["allowIP"] = True
    options["dir"] = os.path.dirname(filename)

    basename = os.path.basename(filename).replace(".md","")

    p = Latex(filename,options)
    p.copyAssets()


    fname = root + os.path.sep + p.title.strip().replace(" ","_").lower() + ".md"
    with open(fname,"w") as fo:
        fo.write(str(p))

    foname_fixed = p.title.strip().replace(" ","_").lower()+"_fiximg.tex"
    foname = os.path.basename(filename).replace(".md",".tex")

    title = p.title.strip()
    title = re.sub(r"Lecture\s+[\d|X]*\s+-\s+","",title)

    #- The lecture's keywords become index entries anchored at the
    #  chapter start, alongside the per-section entries fix_svg.py adds.
    with open(filename) as fi:
        kwm = re.search(r"\*\*Keywords:\*\*\s*(.+)", fi.read())
    kw_index = ""
    if kwm:
        for kw in kwm.group(1).split(","):
            kw = kw.strip()
            #- Keywords must start with a letter, and plain Title Case
            #  multiword keywords are sentence-cased so they merge with
            #  the matching section headings in the index.
            if kw and re.match(r"[A-Za-z]", kw) and not re.search(r"[{}\\$]", kw):
                words = kw.split()
                if (len(words) > 1 and
                        all(w[0].isupper() and w[1:].islower()
                            for w in words if w.isalpha())):
                    kw = kw[0].upper() + kw[1:].lower()
                for c in "_&%#":
                    kw = kw.replace(c, "\\" + c)
                kw_index += r"\index{" + kw.lower() + "@" + kw + "}"

    #- Chapters written by Claude get wrapped in \aicontent, which the
    #  book-ai build renders in colour and the normal build ignores.
    with open(filename) as fi:
        ai_written = "Claude" in (re.search(
            r"<!--pan_author:\s*(.+?)\s*-->", fi.read()) or ["", ""])[1]

    #- The contents in the margin has to fit on one page. A chapter with many
    #  headings lists the sections only, in a smaller size.
    with open(filename) as fi:
        long_toc = len(re.findall(r"^##? |^#\[fit\]", fi.read(), re.M)) > 60

    chapter_text = (r"\setchapterstyle{kao}" + "\n"
        + (r"\setchapterpreamble[u]{{\def\small{\footnotesize\mdseries}\margintoc}}"
           if long_toc else r"\setchapterpreamble[u]{\margintoc}") + "\n"
        + (r"\setcounter{margintocdepth}{\sectiontocdepth}" + "\n" if long_toc else "")
        + r"\chapter{" + title + "}" + kw_index + "\n"
        + (r"\setcounter{margintocdepth}{\subsectiontocdepth}" + "\n" if long_toc else "")
        + r"\input{" + foname_fixed + "}" + "\n\n")
    if ai_written:
        chapter_text = ("\\begin{aicontent}\n" + chapter_text
                        + "\\end{aicontent}\n\n")

    #- The chapter PDF and, beside it, the HTML deck built by py/slides.py
    download_text = (f"- [{title}](/{aic_version}/assets/{basename}.pdf)"
                     f" [[slides]](/{aic_version}/assets/html/{basename}.html)\n")

    with open(os.path.join(root, f"{basename}_chapter.inc"),"w") as fo:
        fo.write(chapter_text)
    with open(os.path.join(root, f"{basename}_download.inc"),"w") as fo:
        fo.write(download_text)

    if not no_append:
        with open(os.path.join(root, "chapters.tex"),"a") as fo:
            fo.write(chapter_text)
        with open("docs/downloads.md","a") as fo:
            fo.write(download_text)

    with open(os.path.join(root, "version_short.tex")) as fi:
        version = fi.read()

    #- An optional <!--pan_author: ... --> overrides the standalone byline,
    #  used by the chapters written with AI assistance.
    author = "Carsten~Wulff, carsten@wulff.no "
    pdfauthor = "Carsten~Wulff"
    with open(filename) as fi:
        am = re.search(r"<!--pan_author:\s*(.+?)\s*-->", fi.read())
    if am:
        author = am.group(1)
        pdfauthor = author.split(",")[0]

    with open("pdf/short_tmplt.tex") as fi:
        buff = fi.read()
        with open(os.path.join(root, foname),"w") as fo:
            fo.write(buff.replace("__title__",title).replace("__file__",foname_fixed)
                         .replace("__version__",version)
                         .replace("__author__",author).replace("__pdfauthor__",pdfauthor))

    flatex = fname.replace(".md",".latex")
    # link-citations makes citeproc wrap the resolved number in \citeproc,
    # which the preamble turns into a link to the reference entry. Without
    # it the number is emitted as bare text and nothing is clickable.
    cmd = f"pandoc --citeproc -M link-citations=true --bibliography=pdf/aic.bib --csl=pdf/ieee-with-url.csl  -o {flatex} {fname}  "
    os.system(cmd)
    with open(flatex) as fi:
        buff = fi.read()

    # Pandoc citeproc changed the LaTeX emitted for CSL references from
    # \bibitem-based entries to bare hypertarget-prefixed blocks. The local
    # templates and standalone/book builds expect the legacy form, so normalize
    # the generated references immediately after pandoc runs.
    buff = re.sub(
        r"\\leavevmode\\vadjust pre\{\\hypertarget\{(ref-[^}]+)\}\{\}\}%",
        r"\\bibitem[\\citeproctext]{\1}",
        buff,
    )

    with open(flatex,"w") as fo:
        fo.write(buff)
    #cmd = f"pandoc -s --citeproc --bibliography=pdf/aic.bib --csl=pdf/ieee-with-url.csl  -o {flatex}_standalone.tex {fname}  "
    #os.system(cmd)




if __name__ == "__main__":
    cli()
