#!/usr/bin/env python3
"""Behavioural plots for lectures/lx_converter_techniques.md.

- dct_rz: why a current DAC remembers the previous bit, and dual return to zero
- dct_pulse: the charge a jittered clock edge takes from three pulse shapes
- dct_image: the Nyquist image of one DAC, and of two DACs half a step apart
- dct_chopclock: a square chopper clock and a noise-shaped one
- dct_float: signal to quantization noise of a floating point converter
- dct_dither: idle tones of a sigma-delta modulator, without and with dither

Also checks the fractal chopping sequence, which has no figure.
"""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "py"))
from tikzplot import Figure

rng = np.random.default_rng(1)

# ----------------------------------------------------------------------
# Intersymbol interference, return to zero, dual return to zero
# ----------------------------------------------------------------------
OS = 200                    # points per clock period
RISE, FALL = 0.30, 0.10     # slow up, fast down, in clock periods
BITS = np.array([0, 1, 1, 0, 1, 0, 0, 1, 1, 1, 0, 0])


def slew(target):
    """Follow a two level waveform with different rise and fall times."""
    y = np.zeros(len(target))
    v = target[0]
    for i, g in enumerate(target):
        v = min(v + 1/(RISE*OS), g) if g > v else max(v - 1/(FALL*OS), g)
        y[i] = v
    return y


half = OS//2
hold = np.repeat(BITS, OS).astype(float)
gate = np.tile(np.r_[np.ones(half), np.zeros(half)], len(BITS))
rz1 = slew(hold*gate)
rz2 = slew(np.roll(hold*gate, half))    # the same data, half a period later
waves = {"NRZ": slew(hold), "RZ": rz1, "Dual RZ": rz1 + rz2}


def error_per_one(y):
    """Area of the waveform against the ideal, for each run of ones."""
    ideal = BITS.sum()*(0.5 if y is rz1 else 1.0)
    return (y.sum()/OS - ideal)


# The error of NRZ depends on the number of runs, that of RZ on the number of ones
runs = np.sum(np.diff(BITS) == 1)
ones = BITS.sum()
edge = (FALL - RISE)/2
assert abs(error_per_one(waves["NRZ"]) - runs*edge) < 0.02
assert abs(error_per_one(waves["RZ"]) - ones*edge) < 0.02
assert abs(error_per_one(waves["Dual RZ"]) - 2*ones*edge) < 0.02
print("NRZ: %d ones, %d edges. Error follows the edges" % (ones, runs))

fig = Figure("""Three ways to send the same bits out of a current DAC whose rising edge is
slower than its falling edge. Top: the output holds its value for the whole
clock period. A run of three ones has one slow edge, three single ones have
three, so the charge per one depends on the neighbours, and that is
distortion. Middle: return to zero. Every one has exactly one rising and one
falling edge, so all ones are equal, but the steps are large. Bottom: two
return to zero DACs with half a clock period between them, added. Every one is still equal,
and the output is almost continuous. The bits are 011010011100.""", columns=1, vsep=0.55)
t = np.arange(len(hold))/OS
for i, (name, y) in enumerate(waves.items()):
    ax = fig.axes(xlabel="Clock periods" if i == 2 else None, ylabel=name,
                  xlim=(0, len(BITS)), ylim=(-0.15, 1.35), width=11.5, height=1.9)
    ax.plot(t, hold, colour="gray", style="thin", decimate=False)
    ax.plot(t, y, colour="red" if i == 2 else "blue", style="very thick", decimate=False)
fig.save("dct_rz")

# ----------------------------------------------------------------------
# Charge lost to a late clock edge
# ----------------------------------------------------------------------
D = 0.06                    # how late the edge is, in clock periods
TAU = 1/8                   # settling of the switched capacitor
x = np.linspace(0, 1 + D, 1061)
shapes = {
    "Current": (np.ones_like(x), D),
    "Switched capacitor": (np.exp(-x/TAU)/TAU/(1 - np.exp(-1/TAU)), None),
    "Sine": (1 - np.cos(2*np.pi*x), None),
}
fig = Figure("""Current that a DAC delivers in one clock period, for three pulse shapes with
the same charge. The clock edge at the end is 6 percent of a period late, and
the extra charge is red. Top: a constant current, the error is 6 percent.
Middle: a capacitor that discharges with a time constant of one eighth of a period,
which has almost nothing left at the edge. Bottom: a current shaped like a raised sine, which is
zero when the edge comes.""", columns=1, vsep=0.75)
err = {}
for i, (name, (y, _)) in enumerate(shapes.items()):
    late = x >= 1
    err[name] = np.trapezoid(y[late], x[late])/np.trapezoid(y[~late], x[~late])
    ax = fig.axes(title=name, xlabel="$t/T$" if i == 2 else None, ylabel="Current" if i == 1 else None,
                  xlim=(0, 1.15), ylim=(0, 8.5 if i == 1 else 2.3), width=9.0, height=1.85,
                  options=[] if i == 2 else ["xticklabels=\\empty"])
    ax.plot(x[~late], y[~late], colour="blue", decimate=False)
    pts = " -- ".join("(axis cs:%.4f,%.4f)" % p for p in zip(x[late], y[late]))
    ax.extra.append("\\fill[red] (axis cs:1,0) -- %s -- (axis cs:%.3f,0) -- cycle;" % (pts, 1 + D))
    ax.extra.append("\\draw[red, dashed, thick] ({axis cs:1,0} |- {rel axis cs:0,0}) -- ({axis cs:1,0} |- {rel axis cs:0,1});")
print("charge error for a 6 percent late edge:", {k: "%.4f %%" % (100*v) for k, v in err.items()})
assert abs(err["Current"] - D) < 2e-3
assert abs(err["Sine"] - 2*np.pi**2/3*D**3) < 1e-4
fig.save("dct_pulse")

# ----------------------------------------------------------------------
# Nyquist image of one and two DACs
# ----------------------------------------------------------------------
N, K, F = 1000, 16, 390     # samples, points per sample, signal cycles: 0.39 fs


def held(phase):
    """A zero order hold DAC at fs that samples and updates `phase` periods late."""
    n = np.arange(N*K)
    ts = (np.floor((n - phase*K)/K) + phase)/N
    return np.cos(2*np.pi*F*ts)


one = np.abs(np.fft.rfft(held(0)))/(N*K/2)
two = np.abs(np.fft.rfft(0.5*(held(0) + held(0.5))))/(N*K/2)
sinc = lambda f: np.abs(np.sinc(f))
assert abs(one[F] - sinc(F/N)) < 0.01 and abs(one[N - F] - sinc(1 - F/N)) < 0.01
assert two[N - F] < 0.01 and two[N + F] < 0.01
fig = Figure("""Output spectrum of a DAC with a signal at 0.39 times the clock frequency.
Top: one DAC. The image at 0.61 times the clock is almost as large as the signal, and a
filter must separate them. Bottom: two DACs at the same clock, one half a
period later, each with its own samples of the signal. The images around the clock have opposite signs
in the two and cancel. The first ones left are around twice the clock. The
dashed line is the sinc envelope of one DAC.""", columns=1, vsep=0.8)
f = np.arange(len(one))/N
for name, Y in (("One DAC", one), ("Two DACs, half a period apart", two)):
    ax = fig.axes(title=name, xlabel="$f/f_s$" if Y is two else None, ylabel="Amplitude",
                  xlim=(0, 3), ylim=(0, 1.05), width=9.2, height=2.8,
                  options=[] if Y is two else ["xticklabels=\\empty"])
    ff = np.linspace(0, 3, 200)
    ax.plot(ff, sinc(ff), colour="gray", style="thick, dashed", decimate=False)
    k = [i for i in np.where(Y > 0.01)[0] if f[i] < 3]
    ax.stem([f[i] for i in k if i == F], [Y[i] for i in k if i == F], colour="blue")
    ax.stem([f[i] for i in k if i != F], [Y[i] for i in k if i != F], colour="red")
fig.save("dct_image")

# ----------------------------------------------------------------------
# Chopper clocks
# ----------------------------------------------------------------------
M = 2**15


def psd(y, n=M):
    w = 0.5 - 0.5*np.cos(2*np.pi*np.arange(n)/n)
    return np.abs(np.fft.rfft(y*w))**2/np.sum(w)**2*4


def logbins(P, n, lo=3, bins=220):
    e = np.unique(np.logspace(np.log10(lo), np.log10(n/2), bins).astype(int))
    fx = [np.sqrt(a*b)/n for a, b in zip(e, e[1:])]
    return fx, [10*np.log10(np.mean(P[a:b]) + 1e-20) for a, b in zip(e, e[1:])]


def sd1(u, dither):
    """First order modulator, dither added in front of the comparator."""
    v, s = np.empty(len(u)), 0.137
    d = dither*(rng.random(len(u)) - 0.5)
    for i in range(len(u)):
        v[i] = 1.0 if s + d[i] >= 0 else -1.0
        s += u[i] - v[i]
    return v


square = np.tile([1.0, -1.0], M//2)
shaped = sd1(np.zeros(M), 2.0)
print("chopper clocks, mean: %.4f and %.4f" % (square.mean(), shaped.mean()))
fig = Figure("""Spectrum of two clocks for a chopper in a sigma-delta modulator. Blue: a
square wave at half the sampling frequency. All its power is in one tone, and
if the modulator has tones near the same place they mix down to the signal
band. Red: the output of a small digital first order sigma-delta modulator
with no input. It has the same power, but spread out, and it still has
little at low frequencies, so it moves offset and 1/f noise away.""")
ax = fig.axes(xlabel="$f/f_s$", ylabel="Power [dB]", xlog=True, xlim=(1e-4, 0.6),
              ylim=(-100, 10), width=9.0, height=6.2)
fx, py = logbins(psd(shaped), M)
ax.plot(fx, py, colour="red", decimate=False)
ax.stem([0.5], [0.0], colour="blue", baseline=-100)
ax.annotate(0.42, -8, "square wave", anchor="east", colour="blue")
ax.annotate(0.004, -48, "noise-shaped", anchor="south east", colour="red")
fig.save("dct_chopclock")

# ----------------------------------------------------------------------
# Floating point converter
# ----------------------------------------------------------------------
B, E = 10, 5
lev = np.arange(-90, 0.01, 0.5)


def sqnr(db, bits, gains):
    a = 10**(db/20)
    u = a*np.sin(2*np.pi*(np.arange(4096)*1021/4096) + 0.3)
    g = np.max(np.where(np.abs(u)[:, None]*gains <= 1, gains, 1), axis=1)
    q = 2.0**(1 - bits)
    e = np.round(u*g/q)*q/g - u
    return 10*np.log10(np.mean(u**2)/np.mean(e**2))


fp = [sqnr(d, B, 2.0**np.arange(E + 1)) for d in lev]
u10 = [sqnr(d, B, np.array([1.0])) for d in lev]
u15 = [sqnr(d, B + E, np.array([1.0])) for d in lev]
at = lambda v, d: v[int(np.argmin(np.abs(lev - d)))]
print("SQNR at -50 dB: floating %.1f, 10 bit %.1f, 15 bit %.1f" % (at(fp, -50), at(u10, -50), at(u15, -50)))
assert at(fp, -50) - at(u10, -50) > 25 and abs(at(fp, 0) - 62) < 3
fig = Figure("""Signal to quantization noise against input level for three converters. Gray: uniform
converters with 10 and 15 bits. Red: a floating point converter with a 10 bit
mantissa and gains from 1 to 32 in front. For small signals the SQNR is equal
to the 15 bit converter. For large signals it is limited to that of the 10 bit
converter.""")
ax = fig.axes(xlabel="Input level [dBFS]", ylabel="SQNR [dB]", xlim=(-90, 0), ylim=(0, 100),
              width=9.0, height=4.6)
ax.plot(lev, u15, colour="gray", style="thick", decimate=False)
ax.plot(lev, u10, colour="gray", style="thick", decimate=False)
ax.plot(lev, fp, colour="red", decimate=False)
ax.annotate(-22, 72, "15 bit", anchor="south east", colour="gray")
ax.annotate(-26, 34, "10 bit", anchor="north west", colour="gray")
ax.annotate(-52, 52, "floating\\\\point", anchor="south east", colour="red")
fig.save("dct_float")

# ----------------------------------------------------------------------
# Idle tones and dither
# ----------------------------------------------------------------------


def sd2(dc, dither, n=M):
    """Second order modulator with one bit, dither in front of the comparator."""
    v = np.empty(n)
    a = b = 0.0
    d = dither*(rng.random(n) - 0.5)
    for i in range(n):
        v[i] = 1.0 if b + d[i] >= 0 else -1.0
        a += 0.5*(dc - v[i])
        b += 0.5*(a - v[i])*1.0
    return v


OSR = 64
res = []
fig = Figure("""Simulated output spectrum of a second order sigma-delta modulator with one bit and a small DC
input. Top: no dither. The quantization error is periodic, so it lands in
tones, and some of them are in the signal band (shaded, oversampling ratio 64). Bottom: random
noise is added in front of the comparator, where the loop shapes it like
quantization noise. The tones are gone, and the noise floor is somewhat
higher.""", columns=1, vsep=0.8)
for name, dith in (("No dither", 0.0), ("Dither at the comparator", 1.0)):
    v = sd2(1/256, dith)
    P = psd(v - v.mean())
    band = P[4:M//2//OSR]
    res.append((10*np.log10(band.sum()), 10*np.log10(band.max()/np.median(band))))
    ax = fig.axes(title=name, xlabel="$f/f_s$" if dith else None, ylabel="Power [dB]",
                  xlog=True, xlim=(1e-4, 0.5), ylim=(-150, 0), width=9.2, height=2.9,
                  options=[] if dith else ["xticklabels=\\empty"])
    ax.vspan(1e-4, 0.5/OSR, colour="red", opacity=0.08)
    ax.plot(np.arange(4, M//2)/M, 10*np.log10(P[4:M//2] + 1e-20), colour="blue", style="thin")
print("in band power and peak over median [dB]:", [tuple(round(float(q), 1) for q in r) for r in res])
assert res[0][1] > res[1][1] + 10
fig.save("dct_dither")

# ----------------------------------------------------------------------
# Fractal chopping: offset polarity in a chain of integrators
# ----------------------------------------------------------------------
seq = np.array([1])
for order in (1, 2, 3):
    seq = np.concatenate([seq, -seq])
    s = seq.astype(float)
    for _ in range(order):
        s = np.cumsum(s)
    plain = np.tile([1, -1], len(seq)//2).astype(float)
    for _ in range(order):
        plain = np.cumsum(plain)
    print("order %d: %s ends at %g, plain chopping ends at %g"
          % (order, "".join("+" if v > 0 else "-" for v in seq), s[-1], plain[-1]))
    assert s[-1] == 0
