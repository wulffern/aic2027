"""Frequency of the REY_PLL ring oscillator against its control voltage.

Left the trim codes at the typical corner, right five process corners with
the trim code each of them uses.

The data is a sweep of REY_PLL_ROSC in rey_pll_sky130a: ngspice transients
on the extracted layout, and on the schematic for comparison. Typical is
27 C and 1.8 V. An empty frequency is a point where the simulated window was
too short to measure one.
"""

import csv
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "py"))
from tikzplot import Figure

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

TARGET_MHZ = 512.0
CORNERS = {"Kff": ("red", "Fast"), "Kfs": ("armygreen", "Fast-slow"),
           "Ktt": ("black", "Typical"), "Ksf": ("orange", "Slow-fast"),
           "Kss": ("blue", "Slow")}


def load():
    d = {}
    with open(os.path.join(DATA, "rey_pll_kvco.csv")) as fi:
        for r in csv.DictReader(fi):
            if not r["f_mhz"]:
                continue
            k = (r["set"], r["view"], r["process"], int(r["temp"]),
                 int(r["code"]))
            d.setdefault(k, []).append((float(r["vctrl"]), float(r["f_mhz"])))
    return {k: np.array(sorted(v)).T for k, v in d.items()}


def gain(v, f, target=TARGET_MHZ):
    """Control voltage at the target, and the slope there in MHz/V."""
    i = int(np.where(f < target)[0][0])
    k = (f[i] - f[i-1])/(v[i] - v[i-1])
    return v[i-1] + (target - f[i-1])/k, k


def main():
    d = load()
    fig = Figure("""Frequency of the REY_PLL oscillator against control voltage.

On the left the typical corner. Grey is the extracted layout with trim
codes 0 to 7, black is code 3, the one the typical corner uses. The dashed
curve is code 3 in the schematic, without the capacitance of the wires. It
is almost twice as fast.

On the right the extracted layout in five process corners at 27 C and
1.8 V, each with the trim code it uses. All of them cross 512 MHz, and that
is what the trim is for.

A higher control voltage gives a lower frequency, since it turns off a
PMOS. The curves are flat at both ends: near zero that device is fully on,
and near VDD it is off and only the fixed current is left.""", columns=2)

    ax = fig.axes(xlabel="$V_{CTRL}$ [V]", ylabel="Frequency [MHz]",
                  width=7.5, height=6.5, xlim=(0, 1.8), ylim=(0, 1600),
                  title="Typical", legend_pos="north east")
    ax.plot(*d["typ", "Sch", "Ktt", 27, 3], colour="black",
            style="dashed, very thick", label="Schematic, code 3",
            decimate=False)
    ax.plot(*d["typ", "Lay", "Ktt", 27, 3], colour="black",
            label="Layout, code 3", decimate=False)
    ax.hline(TARGET_MHZ, colour="armygreen", label="512 MHz")
    #- the legend counts every curve, also those without a label
    for code in (0, 1, 2, 4, 5, 6, 7):
        ax.plot(*d["typ", "Lay", "Ktt", 27, code], colour="gray",
                style="solid, thick" + ("" if code == 0 else ", forget plot"),
                decimate=False,
                label="Layout, other codes" if code == 0 else None)

    ax = fig.axes(xlabel="$V_{CTRL}$ [V]", ylabel="Frequency [MHz]",
                  width=7.5, height=6.5, xlim=(0, 1.8), ylim=(200, 1000),
                  title="Process corners, layout", legend_pos="north east")
    sel = {k[2]: k for k in d if k[0] == "corner" and k[3] == 27}
    for c, (colour, name) in CORNERS.items():
        ax.plot(*d[sel[c]], colour=colour, label=f"{name}, code {sel[c][4]}",
                decimate=False)
    ax.hline(TARGET_MHZ, colour="armygreen", label="512 MHz")
    fig.save("rey_pll_kvco")

    for k in sorted(d):
        if k[0] == "corner" or k[4] in (0, 3):
            if d[k][1].min() < TARGET_MHZ < d[k][1].max():
                print(k, "VCTRL %.3f V, %.0f MHz/V" % gain(*d[k]),
                      "max %.0f MHz" % d[k][1].max())


if __name__ == "__main__":
    main()
