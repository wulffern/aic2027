#!/usr/bin/env python3
"""More behavioural plots for lectures/lx_converter_techniques.md.

- dct_vcospec: spectrum of an open loop VCO converter, with a straight and a
  curved tuning curve, and with two rings
- dct_gradient: switching order of a current source array with a gradient
- dct_levelcross: events from a converter without a clock
"""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "py"))
from tikzplot import Figure

# ----------------------------------------------------------------------
# Spectrum of an open loop VCO converter
# ----------------------------------------------------------------------
N = 2**16
CYC = 37                 # input cycles in the record, so the tone is on a bin
OSR = 64
PHASES = 31              # counted edges per oscillator period


def vco(x, curve):
    """Count edges of a ring with PHASES stages. `curve` is the size of the
    second order term in the tuning curve, relative to full scale."""
    f = 0.35 + 0.15*(x + curve*x**2)        # periods per clock
    theta = np.concatenate([[0.0], np.cumsum(f)]) + 0.123
    return np.diff(np.floor(PHASES*theta))


def spectrum(y):
    w = 0.5 - 0.5*np.cos(2*np.pi*np.arange(N)/N)
    return np.abs(np.fft.rfft((y - np.mean(y))*w))**2


def sndr(Y):
    band = N//2//OSR
    sig = np.sum(Y[CYC-2:CYC+3])
    return 10*np.log10(sig/(np.sum(Y[4:band]) - sig))


x = 0.9*np.sin(2*np.pi*CYC*np.arange(N)/N)
CURVE = 0.05
runs = {
    "Straight tuning curve": vco(x, 0.0),
    "Curved, one ring": vco(x, CURVE),
    "Curved, two rings": vco(x, CURVE) - vco(-x, CURVE),
}
hd2 = 20*np.log10(0.9*CURVE/2)
fig = Figure("""Modelled output spectrum of an open loop VCO converter with a 31 stage
ring. Logarithmic frequency axis, 0 dB is the input tone, and the shaded band
is the signal band for an oversampling ratio of 64. Top: with a straight
tuning curve the quantization noise rises by 20 dB per decade, which is first
order noise shaping with no feedback loop anywhere. Middle: a second order
term of 5 percent in the tuning curve gives a second harmonic at %.0f dB, which
is above the noise in the band. Bottom: two rings driven in opposite
directions, and the difference of their outputs. The second harmonic
cancels.""" % hd2, columns=1, vsep=0.75)
res = {}
for i, (title, y) in enumerate(runs.items()):
    Y = spectrum(y)
    res[title] = sndr(Y)
    p = Y/np.max(Y) + 1e-16
    # Every bin at the low end, power averaged in log spaced bins above it
    edges = np.unique(np.concatenate([
        np.arange(4, 200),
        np.logspace(np.log10(200), np.log10(N/2), 260).astype(int)]))
    fx = [np.sqrt(a*b)/N for a, b in zip(edges, edges[1:])]
    py = [10*np.log10(np.mean(p[a:b])) for a, b in zip(edges, edges[1:])]
    ax = fig.axes(title=title, xlabel="$f/f_s$" if i == 2 else None,
                  ylabel="Power [dB]" if i == 1 else None,
                  xlog=True, xlim=(1e-4, 0.5), ylim=(-140, 5),
                  width=9.2, height=1.95,
                  options=[] if i == 2 else ["xticklabels=\\empty"])
    ax.vspan(1e-4, 0.5/OSR, colour="red", opacity=0.08)
    ax.plot(fx, py, colour="blue", style="thick", decimate=False)
print("SNDR at OSR 64:", {k: round(float(v), 1) for k, v in res.items()},
      "HD2 expected %.1f dB" % hd2)
# First order theory: signal over 1/12 LSB^2, pi^2/3 from the shaping, and 9 dB
# per octave of oversampling. The curved ring is limited by its second harmonic.
theory = (10*np.log10((PHASES*0.15*0.9)**2/2*12) - 10*np.log10(np.pi**2/3)
          + 30*np.log10(OSR))
print("theory, straight: %.1f dB" % theory)
assert abs(res["Straight tuning curve"] - theory) < 4
assert abs(res["Curved, one ring"] + hd2) < 1
fig.save("dct_vcospec")

# ----------------------------------------------------------------------
# Switching order in a current source array with a gradient
# ----------------------------------------------------------------------
M = 32
err = 0.02*np.linspace(-1, 1, M)     # 2 percent from the middle to each end


def inl_order(order):
    s = np.concatenate([[0], np.cumsum(1 + err[order])])
    return s - np.arange(M + 1)*s[-1]/M


mid = M//2
sym = np.array([v for k in range(mid) for v in (mid + k, mid - 1 - k)])
a, b = inl_order(np.arange(M)), inl_order(sym)
pa, pb = np.max(np.abs(a)), np.max(np.abs(b))
print("gradient INL: %.3f and %.3f LSB" % (pa, pb))
fig = Figure("""Integral nonlinearity of a current source DAC with 32 equal elements in
a row and a gradient of plus and minus 2 percent across the row. Red: the
elements turn on from one end to the other, and the errors pile up to %.2f
LSB in the middle. Blue: the elements turn on alternately on each side of the
center, and every second element cancels the one before it, so the peak is
%.2f LSB.""" % (pa, pb))
ax = fig.axes(xlabel="Code", ylabel="INL [LSB]", xlim=(0, M),
              ylim=(-0.2, 0.12), width=9.0, height=4.8,
              legend_pos="north east", yprecision=2)
ax.plot(np.arange(M + 1), a, colour="red", decimate=False,
        label="One end to the other")
ax.plot(np.arange(M + 1), b, colour="blue", decimate=False,
        label="Alternating around the center")
fig.save("dct_gradient")

# ----------------------------------------------------------------------
# Level crossing sampling
# ----------------------------------------------------------------------
t = np.linspace(0, 10, 20001)
burst = 3.4*np.sin(2*np.pi*t/2.0)*np.sin(np.pi*t/4.0)**2
s = np.where(t < 4.0, burst, 0.0) + 0.55
levels = np.arange(-3, 5)
cross = [t[i] for L in levels for i in np.nonzero(np.diff(np.sign(s - L)))[0]]
print("level crossings:", len(cross), "last at %.2f" % max(cross))
fig = Figure("""Level crossing conversion of a burst followed by silence. Top: the input
and the quantization levels. Bottom: an event every time the input crosses a
level. The events are dense where the signal is fast, and there are none at
all after the burst, when nothing happens. A clocked converter would
have kept sampling.""", columns=1, vsep=1.0)
ax = fig.axes(ylabel="Input [LSB]", xlim=(0, 10), ylim=(-3.5, 4.8),
              width=11.0, height=3.6)
for L in levels:
    ax.hline(L, colour="gray", style="thin")
ax.plot(t, s, colour="blue")
ax = fig.axes(xlabel="Time", ylabel="Events", xlim=(0, 10), ylim=(0, 1.2),
              width=11.0, height=1.3)
ax.stem(cross, [1]*len(cross), colour="red")
fig.save("dct_levelcross")
