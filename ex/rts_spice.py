#!/usr/bin/env python3
"""Can SPICE predict the GR06 trap?

1. Does the simulator's flicker noise match the measured spectrum?
   ex/rts_spice_sim.py simulates the noise of the whole GR06 current
   generator. The pulse width goes as 1/I and the temperature reading as
   1/width, so S_T = T^2 S_I/I^2. The comparator is not included, so the
   prediction is for the current alone.

2. How likely is a trap this large? Per transistor, the flicker variance
   per decade, S f ln 10, over the number of active traps per decade,
   N_t kT W L lambda ln 10 from NOIA, is the mean-square step. A trap
   with f(1-f) >= 0.2, like the measured one, lies in an energy window
   1.93 kT wide. Count those over three decades of time constant and ask
   how many have a step at least as large as the measured one. The answer
   depends on how the steps are spread; Markov's inequality bounds it for
   any spread with the simulator's mean square.
"""

import csv
import math
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "py"))
from tikzplot import Figure

DATA = Path(__file__).resolve().parent / "data"

#- sky130 NOIA [1/(J m3)] and flicker exponent EF
NOIA = {"pfet": (1.5e42, 1.0), "nfet": (2.5e42, 0.84)}
LAMBDA = 1e-10           # BSIM's tunnelling length, m
WL = 3.2e-6 * 0.94e-6
DECADES = 3              # time constants 0.1 s to 100 s
F_MID = 1 / (2 * math.pi * math.sqrt(0.1 * 100))   # their middle, in Hz
F_LOUD = (1 - math.sqrt(1 - 4 * 0.2)) / 2          # f(1-f) = 0.2
WINDOW = 2 * math.log((1 - F_LOUD) / F_LOUD)       # in kT


def rows(name):
    with open(DATA / name) as fh:
        return list(csv.DictReader(fh))


def interp(x, xs, ys):
    """Log-log interpolation."""
    k = max(0, min(len(xs) - 2, sum(v <= x for v in xs) - 1))
    a = math.log(x / xs[k]) / math.log(xs[k + 1] / xs[k])
    return math.exp(math.log(ys[k]) * (1 - a) + math.log(ys[k + 1]) * a)


def main():
    st = {k: float(v) for k, v in rows("jnwtt_trap_long_stats.csv")[0].items()}
    tk = st["temp_c"] + 273.15
    step_k = abs(st["level1_k"] - st["level0_k"])
    step = step_k / tk                                # fractional
    tau = (st["mean0_s"], st["mean1_s"])
    rate = 1 / tau[0] + 1 / tau[1]

    def trap(v):
        return 4 * step_k**2 / ((tau[0] + tau[1])
                                * (rate**2 + (2 * math.pi * v)**2))

    n = rows("rts_spice_noise.csv")
    fs = [float(x["f_hz"]) for x in n]
    sim = [tk**2 * float(x["si_i2_hz"]) for x in n]
    p = rows("jnwtt_trap_long_psd.csv")
    f = [float(x["f_hz"]) for x in p]
    meas = [float(x["psd_k2_hz"]) for x in p]

    q = rows("jnwtt_trap_quiet_psd.csv")
    fq = [float(x["f_hz"]) for x in q]
    quiet = [float(x["psd_k2_hz"]) for x in q]
    for lo, hi in ((0.1, 0.2), (0.8, 1.25), (8, 12.5)):
        k = [i for i, v in enumerate(fq) if lo <= v <= hi]
        a = sum(quiet[i] for i in k) / len(k)
        b = sum(interp(fq[i], fs, sim) for i in k) / len(k)
        print(f"trap quiet, {lo:g} to {hi:g} Hz: {a:.2g} K2/Hz, "
              f"ngspice {b:.2g}, {b / a:.1f} times")

    print("simulated / (measured - trap), and simulated / measured")
    for lo, hi in ((0.001, 0.01), (0.2, 1), (1, 3), (5, 25)):
        k = [i for i, v in enumerate(f) if lo <= v <= hi]
        s = sum(interp(f[i], fs, sim) for i in k)
        print(f"  {lo:g} to {hi:g} Hz: "
              f"{s / sum(meas[i] - trap(f[i]) for i in k):5.1f}  "
              f"{s / sum(meas[i] for i in k):5.1f}")
    k = [i for i, v in enumerate(f) if 0.1 <= v <= 0.7]
    r = [meas[i] / trap(f[i]) for i in k]
    print(f"measured / trap alone, 0.1 to 0.7 Hz: {min(r):.2f} to {max(r):.2f}")

    #- the odds: (rms step, number of loud traps) per transistor
    devs = []
    for d in rows("rts_spice_devices.csv"):
        noia, ef = NOIA[d["type"]]
        nd = noia * 1.381e-23 * tk * WL * LAMBDA * math.log(10)
        rms = math.sqrt(float(d["si_i2_1hz"]) * math.log(10) / nd)
        devs.append((rms, WINDOW * nd * DECADES * F_MID**(1 - ef)))
    singles = [d for d in devs if d[0] > 80e-6]
    print(f"step {step * 1e6:.0f} ppm; {len(singles)} units with rms step "
          f"{min(d[0] for d in singles) * 1e6:.0f} to "
          f"{max(d[0] for d in singles) * 1e6:.0f} ppm, "
          f"{sum(d[1] for d in singles):.0f} loud traps in them, "
          f"{sum(d[1] for d in devs):.0f} in all")

    def expected(x, spread):
        tot = 0
        for rms, num in devs:
            r = x / rms
            if spread == "exp":
                q = math.exp(-r * math.sqrt(2))
            elif spread == "markov":
                q = min(1, 1 / r**2)
            else:
                q = 0.5 * math.erfc((math.log(r) + spread**2)
                                    / spread / math.sqrt(2))
            tot += num * q
        return tot

    worst = max((s / 100 for s in range(50, 300)),
                key=lambda s: expected(step, s))
    for d in ("exp", 1.0, worst, "markov"):
        print(f"  {d}: {expected(step, d):.2g} traps >= measured")

    fig = Figure(f"""Can SPICE predict the GR06 trap?

Top, log-log, 1 mHz to 50 Hz: the spectrum of two hours of GR06 (red),
Machlup's Lorentzian for the measured trap (blue), the same chip eleven
weeks later with the trap quiet (orange), and the noise ngspice predicts
for the whole GR06 current generator (black, dashed). Up to about 1 Hz
the first measurement follows the trap alone. With the trap quiet the
spectrum drops by 14 to 18 times around 0.1 Hz and rises slowly
towards low frequency, well below the simulation everywhere above
10 mHz.

Bottom: the expected number of traps on one chip at least as large as a
given step, for step distributions that all have the simulator's mean
square in every transistor. The curves fall with step size, the
exponential fastest. At the measured {step * 1e6:.0f} ppm, marked GR06,
they span seven decades, and the upper bound for any spread is just
below one.""",
                 columns=1)

    ax = fig.axes(xlabel="Frequency [Hz]", ylabel="PSD [K$^2$/Hz]",
                  xlog=True, ylog=True, xlim=(1e-3, 50), ylim=(1e-6, 30),
                  width=10.0, height=5.4, legend_pos="south west")
    ax.plot(f, meas, colour="red", label="GR06, October", decimate=False)
    ax.plot(fq, quiet, colour="orange", label="GR06, December",
            decimate=False)
    ax.plot(fs, [trap(v) for v in fs], colour="blue", style="thick",
            decimate=False, label="the trap alone")
    ax.plot(fs, sim, colour="black", style="thick, dashed", decimate=False,
            label="ngspice, current generator")

    ax = fig.axes(xlabel="Step $\\Delta t/t$ [ppm]",
                  ylabel="Traps this large or larger",
                  xlog=True, ylog=True, xlim=(100, 5000), ylim=(1e-6, 1000),
                  width=10.0, height=4.6, legend_pos="south west",
                  options=["xtick={100,200,500,1000,2000,5000}",
                           "xticklabels={100,200,500,1000,2000,5000}"])
    xs = [10**(2 + i * 0.02) for i in range(86)]
    for d, colour, style, label in (
            ("markov", "black", "thick, dashed", "any spread, upper bound"),
            (worst, "red", "thick", f"lognormal, $\\sigma$ = {worst:.1f}"),
            (1.0, "orange", "thick", "lognormal, $\\sigma$ = 1"),
            ("exp", "blue", "thick", "exponential")):
        ax.plot(xs, [expected(v * 1e-6, d) for v in xs], colour=colour,
                style=style, decimate=False, label=label)
    ax.vline(step * 1e6, colour="armygreen")
    ax.annotate(step * 1e6 * 1.03, 100, "GR06", anchor="south west")
    fig.save("rts_spice")


if __name__ == "__main__":
    main()
