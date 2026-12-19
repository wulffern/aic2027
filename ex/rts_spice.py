#!/usr/bin/env python3
"""Can SPICE predict the GR06 trap?

Two questions, one figure.

1. Does the simulator's flicker noise match the measured spectrum? The
   gate-referred noise of one GR06 current unit comes from ngspice
   (`ex/rts_spice_sim.py`, vendored as `ex/data/rts_spice_pfet.csv`).
   Multiplied by (gm/ID)^2 it is the fractional current noise of one
   unit. The pulse width goes as 1/I and the temperature reading as
   1/width, so a fractional current error is the same fractional error
   in kelvin: S_T = T^2 N (gm/ID)^2 S_VG. N = 3 units carry the ramp
   current at full gain (the PTAT output and the two mirror units); the
   PTAT core adds a few tens of percent and is left out.

2. How likely is a trap this large? The simulator's flicker noise is a
   population of traps whose steps average to its variance. Put the
   variance per decade, S f ln 10, over the number of active traps per
   decade (N_t kT W L lambda ln 10, from NOIA) and you have the
   mean-square step. A trap as loud as the GR06 one, f(1-f) >= 0.2, has
   its level within 1.89 kT of E_F. Counting those traps over three
   decades of time constant, and asking what fraction of them have a
   step at least as large as the measured one, gives the expected number
   on one chip. The answer depends on how skewed the step distribution
   is. BSIM assumes every step is the same; percolation in weak
   inversion makes them skewed. Markov's inequality bounds the answer
   for any distribution with BSIM's mean square.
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

N_UNITS = 3              # current-path units at full gain
I_RAMP = 4.5e-9          # ramp current, A
NT = 1.5e42 * 1.602e-19  # sky130 pfet NOIA, J^-1 m^-3 -> eV^-1 m^-3
LAMBDA = 1e-10           # BSIM's tunnelling length, m
WL = 3.2e-6 * 0.94e-6
DECADES = 3              # time constants 0.1 s to 100 s
WINDOW = 1.89            # f(1-f) >= 0.2 for |E_T - E_F + kT ln2| < 0.94 kT


def rows(name):
    with open(DATA / name) as fh:
        return list(csv.DictReader(fh))


def unit_noise():
    """(gm/ID, S_VG at 1 Hz) of one unit at the ramp current, log-interpolated."""
    r = sorted(rows("rts_spice_pfet.csv"), key=lambda x: float(x["id_a"]))
    li = [math.log(float(x["id_a"])) for x in r]
    t = math.log(I_RAMP)
    k = max(i for i in range(len(li) - 1) if li[i] <= t)
    a = (t - li[k]) / (li[k + 1] - li[k])
    def lerp(key):
        return float(r[k][key]) * (1 - a) + float(r[k + 1][key]) * a
    return lerp("gmid_1v"), lerp("svg_1hz_v2hz")


def q_tail(z):
    return 0.5 * math.erfc(z / math.sqrt(2))


def main():
    st = {k: float(v) for k, v in rows("jnwtt_trap_long_stats.csv")[0].items()}
    tk = st["temp_c"] + 273.15
    step_k = abs(st["level1_k"] - st["level0_k"])
    step = step_k / tk                                # fractional
    tau = (st["mean0_s"], st["mean1_s"])
    rate = 1 / tau[0] + 1 / tau[1]

    gmid, svg = unit_noise()
    sfrac1 = gmid**2 * svg                            # per unit, at 1 Hz
    st1 = tk**2 * N_UNITS * sfrac1                    # K^2 at 1 Hz, all units

    p = rows("jnwtt_trap_long_psd.csv")
    f = [float(x["f_hz"]) for x in p]
    meas = [float(x["psd_k2_hz"]) for x in p]
    hi = [m * fi / st1 for fi, m in zip(f, meas) if 1 <= fi <= 30]
    ratio = sum(hi) / len(hi)

    print(f"unit at {I_RAMP*1e9:.1f} nA: gm/ID {gmid:.1f} 1/V, "
          f"S_VG(1 Hz) {svg:.3g} V2/Hz, S_I/I2(1 Hz) {sfrac1:.3g} /Hz")
    print(f"SPICE, {N_UNITS} units: {st1:.4f} K2/Hz at 1 Hz; "
          f"measured/SPICE, 1-30 Hz: {ratio:.2f}")

    #- the odds
    kt = 8.617e-5 * tk
    n_eff = NT * kt * WL * LAMBDA * math.log(10)      # per decade, per unit
    var_dec = sfrac1 * math.log(10)                   # per decade, per unit
    rms = math.sqrt(var_dec / n_eff)                  # mean-square step
    n_loud = WINDOW * n_eff * N_UNITS * DECADES
    x = step / rms
    print(f"active traps per decade per unit {n_eff:.2f}; "
          f"rms step {rms*1e6:.0f} ppm; measured {step*1e6:.0f} ppm = {x:.1f}x")
    print(f"loud traps in {DECADES} decades, {N_UNITS} units: {n_loud:.0f}")

    def expected(xr, dist):
        if dist == "exp":
            return n_loud * math.exp(-xr * math.sqrt(2))
        if dist == "markov":
            return n_loud / xr**2
        sig = dist
        return n_loud * q_tail((math.log(xr) + sig**2) / sig)

    sig_worst = math.sqrt(math.log(x))                # maximises the tail at x
    for name, d in (("exponential", "exp"),
                    ("lognormal sigma 1", 1.0),
                    (f"lognormal sigma {sig_worst:.2f}", sig_worst),
                    ("Markov bound", "markov")):
        print(f"  {name:22s}: {expected(x, d):.3g} traps >= measured")

    fig = Figure(f"""Can SPICE predict the GR06 trap?

Top: the measured spectrum of two hours of GR06 (red) against the
flicker noise ngspice predicts for the {N_UNITS} pfet units that carry the
ramp current (black, dashed), and that prediction plus Machlup's
Lorentzian for the measured trap (blue). Above 1 Hz the measurement sits
at {ratio:.2f} times the simulation. Around the trap's corner it is the
simulation plus one trap. Below 30 mHz it is temperature drift.

Bottom: the expected number of traps on one chip at least as large as a
given step, among the {n_loud:.0f} that are loud enough and slow enough to
see, for step distributions that all have the simulator's mean square,
{rms*1e6:.0f} ppm. Uniform steps, as BSIM assumes, never exceed it. An
exponential spread makes the measured {step*1e6:.0f} ppm a one in a million
event; a lognormal spread as skewed as can be makes it a few percent.
Markov's inequality bounds every distribution with this mean square.""",
                 columns=1)

    ax = fig.axes(xlabel="Frequency [Hz]", ylabel="PSD [K$^2$/Hz]",
                  xlog=True, ylog=True, xlim=(1e-3, 50), ylim=(1e-4, 3),
                  width=10.0, height=4.6, legend_pos="south west")
    ax.plot(f, meas, colour="red", label="GR06, measured", decimate=False)
    fl = [10**(-3 + i * 0.05) for i in range(96)]
    sp = [st1 / v for v in fl]
    lor = [4 * step_k**2 / ((tau[0] + tau[1]) * (rate**2 + (2*math.pi*v)**2))
           for v in fl]
    ax.plot(fl, sp, colour="black", style="thick, dashed", decimate=False,
            label=f"ngspice flicker, {N_UNITS} units")
    ax.plot(fl, [a + b for a, b in zip(sp, lor)], colour="blue",
            style="thick", decimate=False, label="ngspice + one trap")

    ax = fig.axes(xlabel="Step $\\Delta t/t$ [ppm]",
                  ylabel="Traps this large or larger",
                  xlog=True, ylog=True, xlim=(100, 5000), ylim=(1e-6, 100),
                  width=10.0, height=4.6, legend_pos="south west",
                  options=["xtick={100,200,500,1000,2000,5000}",
                           "log ticks with fixed point"])
    xs = [10**(2 + i * 0.02) for i in range(86)]
    for d, colour, style, label in (
            ("markov", "black", "thick, dashed", "any spread, upper bound"),
            (sig_worst, "red", "thick", f"lognormal, $\\sigma$ = {sig_worst:.1f}"),
            (1.0, "orange", "thick", "lognormal, $\\sigma$ = 1"),
            ("exp", "blue", "thick", "exponential")):
        ax.plot(xs, [expected(v / (rms * 1e6), d) for v in xs], colour=colour,
                style=style, decimate=False, label=label)
    ax.vline(step * 1e6, colour="armygreen")
    ax.annotate(step * 1e6 * 0.93, 3, "GR06", anchor="south east")
    fig.save("rts_spice")


if __name__ == "__main__":
    main()
