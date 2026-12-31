#!/usr/bin/env python3
"""Behavioural plots for lectures/lx_converter_techniques.md.

Three small models, each showing a problem and the technique that fixes it:

- dct_redundancy: a wrong first decision in a SAR, with and without an
  extra step
- dct_residue: the residue of a 1-bit and a 1.5-bit pipeline stage when the
  comparators have offset
- dct_calib: a 12-bit pipeline with too low stage gain, summed with ideal
  and with real weights
"""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "py"))
from tikzplot import Figure


# ----------------------------------------------------------------------
# Redundancy in a SAR
# ----------------------------------------------------------------------
def sar(x, weights, wrong):
    """Binary search by trial. Decision number `wrong` is inverted."""
    kept = 0.0
    trace = [kept]
    for i, w in enumerate(weights):
        keep = x >= kept + w
        if i == wrong:
            keep = not keep
        if keep:
            kept += w
        trace.append(kept)
    return trace


def steps(trace):
    """Staircase coordinates: value k holds from k to k+1."""
    px, py = [], []
    for k, v in enumerate(trace):
        px += [k, k + 1]
        py += [v, v]
    return px, py


X = 8.4
BINARY = [8, 4, 2, 1]
REDUNDANT = [8, 4, 2, 2, 1]
binary, redundant = sar(X, BINARY, 0), sar(X, REDUNDANT, 0)
assert binary[-1] == 7 and redundant[-1] == 8 and sar(X, BINARY, None)[-1] == 8

fig = Figure("""What one wrong decision does to a successive approximation search.
The input is 8.4 LSB and the first comparison, against 8, comes out wrong
because the DAC had not settled. Top: with steps 8, 4, 2, 1 the largest
value still within reach is 7. Bottom: with one extra step of 2 the search
gets back to 8, the right answer. x is the decision number, y the value the
DAC has kept so far.""", columns=1, vsep=0.8)
for title, tr, w in (("Steps 8, 4, 2, 1", binary, BINARY),
                     ("Steps 8, 4, 2, 2, 1", redundant, REDUNDANT)):
    ax = fig.axes(title=title, xlabel="Decision" if tr is redundant else None, ylabel="Kept value [LSB]",
                  xlim=(0, 6), ylim=(0, 10), width=9.0, height=2.9,
                  options=[] if tr is redundant else ["xticklabels=\\empty"])
    ax.plot(*steps(tr), colour="blue", decimate=False)
    ax.hline(X, colour="red")
    ax.annotate(0.15, 8.45, "input 8.4", colour="red")
    ax.annotate(len(w) + 0.05, tr[-1] - 0.15, f"{tr[-1]:.0f}", anchor="north west", colour="blue")
fig.save("dct_redundancy")


# ----------------------------------------------------------------------
# Residue of a pipeline stage with comparator offset
# ----------------------------------------------------------------------
v = np.linspace(-1, 1, 2001)


def residue1(v, off):
    return 2*v - np.where(v > off, 1, -1)


def residue15(v, off_lo, off_hi):
    d = np.where(v > 0.25 + off_hi, 1, np.where(v > -0.25 + off_lo, 0, -1))
    return 2*v - d


fig = Figure("""Residue against input for one pipeline stage, both axes in units of V_R.
Black is the ideal stage, red has comparator offset of 0.12 V_R. The next
stage accepts -1 to +1, marked with dashed lines. Top: one comparator at 0.
The ideal residue already touches the limit at the decision level, and the
offset takes it to 1.24. Bottom: two comparators at +-0.25. The ideal residue
is 0.5 at the decision levels, and with offset it stays inside the range.
The offset moves the position of the step.""", columns=1, vsep=0.8)
for title, ideal, real in (
        ("1 bit, one comparator", residue1(v, 0), residue1(v, 0.12)),
        ("1.5 bit, two comparators", residue15(v, 0, 0), residue15(v, 0.12, 0.12))):
    ax = fig.axes(title=title, xlabel="$V_{in}/V_R$" if title[1] == "." else None, ylabel="$V_{res}/V_R$",
                  xlim=(-1, 1), ylim=(-1.5, 1.5), width=9.0, height=2.9,
                  options=[] if title[1] == "." else ["xticklabels=\\empty"])
    ax.plot(v, real, colour="red", decimate=False)
    ax.plot(v, ideal, colour="black", decimate=False, style="thick")
    ax.hline(1)
    ax.hline(-1)
assert np.max(residue1(v, 0.12)) > 1.2
assert np.max(np.abs(residue15(v, 0.12, 0.12))) <= 1.0
fig.save("dct_residue")


# ----------------------------------------------------------------------
# Digital calibration of the stage gain
# ----------------------------------------------------------------------
STAGES, BACK = 3, 9     # three real stages, then an ideal 9 bit back end
GAIN = 2*0.99


def pipeline(v, g):
    """Decisions of the first stages, and the quantized last residue."""
    ds, r = [], v
    for _ in range(STAGES):
        d = np.where(r > 0.25, 1, np.where(r > -0.25, 0, -1))
        ds.append(d)
        r = g*r - (g/2)*d       # the same capacitors set gain and DAC step
    lsb = 2/2**BACK
    return ds, np.clip(np.floor(r/lsb)*lsb + lsb/2, -1, 1)


def combine(ds, back, g):
    """Sum of decisions times weights, for an assumed stage gain g."""
    return sum(d*(g/2)/g**(i + 1) for i, d in enumerate(ds)) + back/g**STAGES


vin = np.linspace(-0.98, 0.98, 200001)
ds, back = pipeline(vin, GAIN)
LSB12 = 2/2**12


def inl(out):
    """Deviation from the best straight line in 12 bit LSB, bin averaged so
    the quantization staircase itself does not fill the plot."""
    e = out - np.polyval(np.polyfit(vin, out, 1), vin)
    n = 400
    m = len(vin)//n
    return (vin[:m*n].reshape(n, m).mean(1),
            (e[:m*n].reshape(n, m).mean(1))/LSB12)


x0, raw = inl(combine(ds, back, 2.0))
x1, cal = inl(combine(ds, back, GAIN))
print("INL peak, ideal weights: %.2f LSB, real weights: %.2f LSB"
      % (np.max(np.abs(raw)), np.max(np.abs(cal))))
assert np.max(np.abs(raw)) > 5*np.max(np.abs(cal))

fig = Figure("""Integral non-linearity in 12 bit LSB against input, for a modelled
pipeline with three 1.5 bit stages of gain 1.98 and an ideal 9 bit back end.
Top: the decisions are summed with the weights the designer intended, gain
2, and the INL jumps where the first stages change decision. Bottom: the same
decisions summed with the weights the circuit has. The jumps are gone. The
analog circuit is identical in both.""", columns=1, vsep=0.8)
top = np.ceil(np.max(np.abs(raw))/2)*2
for title, x, y, c in (("Weights as designed", x0, raw, "red"),
                       ("Weights as measured", x1, cal, "blue")):
    ax = fig.axes(title=title, xlabel="$V_{in}/V_R$" if c == "blue" else None, ylabel="INL [LSB]",
                  xlim=(-1, 1), ylim=(-top, top), width=9.0, height=2.9,
                  options=[] if c == "blue" else ["xticklabels=\\empty"])
    ax.plot(x, y, colour=c, style="thick", decimate=False)
fig.save("dct_calib")
