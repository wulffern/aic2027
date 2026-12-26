---
date: 2027-01-10
---

<!--pan_title: How to write a project report-->

<!--pan_doc:

**Keywords:** Writing, Paragraphs, Transitions, Structure, Introduction, Theory, Implementation, Results

-->

# Why
> Them who has a Why? in life can tolerate almost any How?

You're writing the report on the project for me to be able to see inside
your head, and grade how much of the project you have understood. 

- Have you learned what is to be expected?
- Do you understand what you're trying to explain? 

You will work on the project in groups, however, on the report, you will write
on your own.

That means, that there will be X projects reports that describe the same
circuit. You shall not copy someone elses report text. 

It's fine to share figures between reports, and also references. 

The report is short: one page of text, and one page of figures. The format is
close to what you would send to a conference like ISSCC.

# One page of text

The text of the report shall fit on one page, references included. The figures
come after the text, and do not count.

One page is harder than ten. Ten pages have room for everything you did. One
page has room for what matters, and you must decide what that is. I grade what
you chose to include, and how well you explain it.

Use the template. [How to use the template](#how-to-use-the-template) shows how.

# On writing English

Writing well is important. I would recommend that you read [On writing
Well](https://www.amazon.com/Writing-Well-Classic-Guide-Nonfiction/dp/0060891548).

Most of you won't buy the book, as such, a few tips.

## Shorter is better 

I can write the section title idea in many words: 

> A shorter text will more eloquently describe the intricacies of your thoughts
> than a long, distinguished, tirade of carefully, wonderfully, chosen words. 

or 

> Shorter is better 

Describe an idea with as few words as possible. The text will be better, and
more readable. 

## Be careful with adjectives 

Words like "very, extremely, easily, simply, ..." don't belong in a readable
text. They serve no purpose. Delete them.

## Use paragraphs

You write a text to place ideas into anothers head. Ideas and thoughts are best
communicated in chunks. I can write a dense set of text, or I can split a dense
set of text into multiple paragraphs. The more I try to cram into a paragraph,
for example, how magical the weather has been the last weeks, with lots of snow,
and good skiing, the more difficult the paragraph is to read. 

One paragraph, one thought. For example:

You write a text to place ideas into anothers head. Ideas and thoughts are best
communicated in chunks. 

I can write a dense set of text, or I can split a dense
set of text into multiple paragraphs. 

The more I try to cram into a paragraph,
for example, how magical the weather has been the last weeks, with lots of snow,
and good skiing, the more difficult the paragraph is to read. 

## Don't be afraid of I 

If you did something, then say "I" in the text. If there were more people, then
use "we". 

## Transitions are important

Sentences within a paragraph are sometimes linked. Use 

- As a result,
- As such, 
- Accordingly,
- Consequently,

And mix them up. 

## However, is not a start of a sentence 

If you have to use "However" it should come in the middle of the sentence. 

I want to go skiing, however, I cannot today due to work. 

# Report Structure

The sections below go through the expected structure of a report, and what the 
sections should contain. 

On one page, a section is a few paragraphs, and some are a few sentences. You
can merge sections, or name them after what they say. The example does both.
There is no abstract.

## Introduction

The purpose of the introduction is to put the reader into the right
frame of mind. Introduce the problem statement, key references, and the key
contribution of your work. Think of the introduction as explaining the "Why" of
the work.

Although everyone has the same assignment for the project, you have
chosen to solve the problem in different ways. Explain what you consider
the problem statement, and tailor the problem statement to what the
reader will read.

Key references are introduced. Don't copy the paper
text, write why they designed the circuit, how they chose to implement
it, and what they achieved. The reason we reference other papers in the
introduction is to show that we understand the current state-of-the-art.
Provide a summary where state-of-the-art has moved since the original paper.

End the introduction with one or two sentences on what you show. A reader
should never be surprised by the text. All concepts should be eased
into. We don't want the reader to feel like they've been thrown in at the
end of a long story. As such, if you chosen to solve the problem
statement in a way not previously solved in a key references, then you
should explain that.

A checklist for all chapters can be seen in table below.

## Theory

It is safe to assume that all readers have read the key references,
if they have not, then expect them to do so. 

The purpose of the theory section is not to demonstrate that you have read the references,
but rather, highlight theory that the reader probably does not know. 

The theory section should give sufficient explanation to bridge the gap
between references, and what you apply in this text.

## Implementation

The purpose of the implementation is to explain what you did. How have
you chosen to architect the solution, how did you split it up in analog
and digital parts? Use one paragraph per circuit.

For the analog, explain the design decisions you made, how did you pick
the transistor sizes, and the currents. Did you make other choices than in the
references? How does the circuit work?  

For the digital, how did you divide up the digital? What were the design
choices you made?  How did you implement readout of the data? Explain
what you did, and how it works. Use state diagrams and block diagrams.

Use clear figures (i.e.
circuitikz), don't use pictures from schematic editors. 

## Result

The purpose of the results is to convince the reader that what you made
actually works. To do that, explain testbenches and simulation results.
The key to good results is to be critical of your own work. Do not try
to oversell the results. Your results should speak for themselves.

For analog circuits, show results from each block. Highlight key
parameters, like current and delay of comparator. Demonstrate that the
full analog system works.

Show simulations that demonstrate that the digital works.

## Discussion

Explain what the circuit and results show. Be critical.

## Future work

Give some insight into what is missing in the work. What should be the
next steps?

## Conclusion

Summarize why, how, what and what the results show.

## Files

There is no appendix. Put the files needed to reproduce the work in a github
repository, and give a link in the text or in the references.

# How to use the template

The template does the layout, so you can spend your time on the text. 

## Get started

Download [aicpaper.zip](https://analogicus.com/aic2027/assets/paper/aicpaper.zip).
It contains

- `report.tex`: an empty report. Write here
- `references.bib`: the references. Add your own
- `figures/`: the pictures. Add your own
- `example.tex`: a finished report, see below
- `aicpaper.sty`: the layout. Leave it alone

In [Overleaf](https://overleaf.com), choose New Project, Upload Project, and
pick the zip file. Then set `report.tex` as the main document in the menu.

On your own computer, unzip the file, and run

```bash
pdflatex report
bibtex report
pdflatex report
pdflatex report
```

You need all four. The first finds the citations, the second looks them up, and
the last two get the numbers right.

Build the empty report before you write anything. If it fails, then you know
it's the installation, and not your text.

## Title and name

Fill in the top of `report.tex`.

```latex
\title{Say what you made, and the one number that matters}
\author{Your Name}
\affiliation{NTNU, Trondheim, Norway}
```

"Temperature sensor" is not a title. "A 10 µA temperature sensor with 2 °C
error in SKY130" is.

## Text

The template has four headings: Circuit, Results, Discussion and AI declaration. The
introduction has no heading, it's the first paragraphs. Rename the first
three, or add your own.

The questions in the template are there to be answered. Delete them when you
have.

## Figures

Write the figure where you first mention it, and put the picture in `figures/`.

```latex
Fig.~\ref{fig:ramp} shows the ramp.

\begin{figure}
  \includegraphics{ramp}
  \caption{The ramp at three temperatures. It is steeper when hot.}
  \label{fig:ramp}
\end{figure}
```

The template moves all figures to the end, in the same order, six to a page. It
scales them to fit, so don't set the width.

A figure is about 9 cm wide on paper. Make the text in your plots large enough
to read at that size. Use PDF for plots and schematics, they stay sharp.

Six figures are enough. If you need a seventh, ask which of the six you can
remove.

## Tables

Tables stay in the text, where they use space. To move a table to the figure
page, put the `tabular` inside a `figure`.

## References

Add the paper to `references.bib`. IEEEXplore gives you the entry under "Cite
This", "BibTeX".

```latex
@article{pertijs2005,
  author  = "M. A. P. Pertijs and others",
  title   = "A {CMOS} smart temperature sensor",
  journal = "IEEE J. Solid-State Circuits",
  year    = 2005
}
```

Then write `\cite{pertijs2005}` in the text. Only references you cite show up in
the list.

## AI declaration

You are free to use AI, but without struggle you will learn less. If you find
something interesting, choose to do it the hard way. See
[Using AI](https://analogicus.com/aic2027/the_project#using-ai).

The report must have an AI declaration, just before the references. Say which
tools you used, and what you used them for. If you did not use any, say so.

"I used AI" is not a declaration. "I used Claude to find errors in the
testbench, and to check my spelling" is.

You answer for every word and number in the report, whoever wrote it.

## Check the page count

The template does not stop you at one page. If the figures start on page two,
you're good. If they start on page three, the text is too long.

Delete words. Don't touch the font, the margins or `aicpaper.sty`.

## An example

The [example](https://analogicus.com/aic2027/assets/paper/example.pdf) is my own
temperature sensor,
[LELO\_TEMP](https://analogicus.com/lelo_temp_sky130a/). It is the same
assignment as yours. The text is cut from the documentation in the repository,
which is several times longer.

Read both, and look at what is gone. The startup circuit is not there. The
diode equation stops at $\ell$, and a reference has the rest. The result tables
are a few numbers.

Look also at what stayed. I say why I chose the bias for the OTA. I say that
mismatch puts the sensor outside the specification, and that it uses too much
current. A report that hides what does not work is worth less than one that
shows it.

Use the example for the format. Your circuit, choices and words must be your
own.


# Checklist


| **Item**                                                               | **Description**                                                                                                                                                                                                                                                                           | **OK** |
|:-----------------------------------------------------------------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:-------|
| Is the problem description clearly defined?                            | Describe which parts of the problem you chose to focus on. The problem description should match the results you've achieved.                                                                                                                                                              |        |
| Is there a clear explanation why the problem is worth solving?         | The reader might need help to understand why the problem is interesting                                                                                                                                                                                                                   |        |
| Is status of state-of-the-art clearly explained?                       | You should make sure that you know what others have done for the same problem. Check IEEEXplore. Provide summary and references. Explain how your problem or solution is different                                                                                                        |        |
| Is the key contribution clearly explained?                             | Highlight what you've achieved. What was your contribution?                                                                                                                                                                                                                               |        |
| Does the introduction say what you show?                               | One or two sentences. The reader should know the claim before the evidence                                                                                                                                                                                                                |        |
| Is it possible for a reader skilled in the art to understand the work? | Have you included references to relevant papers                                                                                                                                                                                                                                           |        |
| Is the theory section too long                                         | The theory section should be less than 10 % of the work                                                                                                                                                                                                                                   |        |
| Are all circuits explained?                                            | Have you explained how every single block works?                                                                                                                                                                                                                                          |        |
| Are figures clear?                                                     | Remember to explain all colors, and all symbols. Explain what the reader should understand from the figure. All figures must be referenced in the text.                                                                                                                                   |        |
| Is it clear how you verified the circuit?                              | It's a good idea to explain what type of testbenches you used. For example, did you use dc, ac or transient to verify your circuit?                                                                                                                                                       |        |
| Are key parameters simulated?                                          | You at least need current from VDD. Think through what you would need to simulate to prove that the circuit works.                                                                                                                                                                        |        |
| Have you tried to make the circuit fail?                               | Knowing how circuits fail will increase confidence that it will work under normal conditions.                                                                                                                                                                                             |        |
| Have you been critical of your own results?                            | Try to look at the verification from different perspectives. Play devil's advocate, try to think through what could go wrong, then explain how your verification proves that the circuit does work.                                                                                       |        |
| Have you explained the next steps?                                     | Imagine that someone reads your work. Maybe they want to reproduce it, and take one step further. What should that step be?                                                                                                                                                               |        |
| No new information in conclusion.                                      | Never put new information into conclusion. It's a summary of what's been done                                                                                                                                                                                                             |        |
| Story                                                                  | Does the work tell a story, is it readable? Don't surprise the reader by introducing new topics without background information.                                                                                                                                                           |        |
| Chronology                                                             | Don't let the report follow the timeline of the work done. What I mean by that is don't write "first I did this, then I spent huge amount of time on this, then I did that". No one cares what the timeline was. The report does not need to follow the same timeline as the actual work. |        |
| Too much time                                                          | How much time you spent on something should not be correlated to how much text there is in the report. No one cares how much time you spent on something. The report is about why, how, what and does it work.                                                                            |        |
| Length                                                                 | One page of text, references included. The figures start on page two. Only include what is necessary, but no more. Shorter is almost always better than longer.                                                                                                                           |        |
| Template                                                               | Have you used the [template](https://analogicus.com/aic2027/assets/paper/aicpaper.zip), and left `aicpaper.sty` alone? See [How to use the template](#how-to-use-the-template). Write in LaTeX. You will need LaTeX for your project and master thesis.                                   |        |
| Template questions                                                     | Have you deleted the questions, and filled in the title and your name?                                                                                                                                                                                                                    |        |
| Figure page                                                            | Six figures or fewer. Can you read all the text in the figures when you print the page?                                                                                                                                                                                                   |        |
| Reference list                                                         | Does every citation have a number? A question mark in the text means BibTeX did not find it.                                                                                                                                                                                              |        |
| Files                                                                  | Is there a link to the repository, and does the link work?                                                                                                                                                                                                                                |        |
| AI declaration                                                         | Have you declared which AI tools you used, and what you used them for? If you did not use any, say so. See [AI declaration](#ai-declaration).                                                                                                                                             |        |
| Spellcheck                                                             | Always use a spellchecker. Misspelled words are annoying, and may change content and context (peaked versus piqued)                                                                                                                                                                       |        |

---

# Summary
<!--pan_doc:

The one-page version of this chapter:

-->

- The report is the product: a reader must be able to repeat what you did and believe what you claim
- One page of text, references included, and the figures on the page after. The template does the layout
- Introduction states the why and the claim, method the how, results the evidence, conclusion the so-what
- Figures carry the argument - every one referenced, every one earning its place
- Cite what you used, and let the results speak for themselves

---

# Would you like to know more?

<!--pan_doc:

Strunk and White, *The Elements of Style* - still the shortest useful book on writing

Zinsser, *On Writing Well* - the friendliest one

A handful of JSSC papers, read for their structure rather than their content

Pictures by Carsten, Written by model, Approved by Carsten

-->
