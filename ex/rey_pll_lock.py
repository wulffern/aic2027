"""The REY_PLL from power-up to lock.

Control voltage and output frequency against time, from an ngspice transient
on the extracted layout, typical corner, 27 C and 1.8 V, 8 MHz reference. The
frequency is an average over 64 periods, one period of the divided clock. The
samples are 20 ns apart.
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


def main():
    with open(os.path.join(DATA, "rey_pll_lock.csv")) as fi:
        rows = list(csv.DictReader(fi))
    t, f, v = (np.array([float(r[k]) for r in rows])
               for k in ("time_us", "f_ck_MHz", "vctrl_V"))
    out = np.abs(f/TARGET_MHZ - 1) > 0.005
    lock = t[out][-1]
    end = t > t[-1] - 2
    print(f"max {f.max():.1f} MHz at {t[f.argmax()]:.1f} us, within 0.5 % "
          f"after {lock:.1f} us, ends at {f[end].mean():.2f} MHz "
          f"and {v[end].mean():.3f} V")

    fig = Figure(f"""The REY_PLL from power-up to lock, typical corner.

Above the control voltage, below the output frequency. The control voltage
starts at VDD, where the oscillator is slowest, and falls in steps, one for
each reference period. While the frequency is wrong the phase error goes
round, and the frequency goes up and down with it. After about 3 microseconds
it passes 512 MHz, goes up to {f.max():.0f} MHz, and it stays within half a
percent from {lock:.0f} microseconds.""", columns=1)
    ax = fig.axes(xlabel="Time [$\\mu$s]", ylabel="$V_{CTRL}$ [V]",
                  width=10.0, height=4.2, xlim=(0, 12), ylim=(0.6, 1.9))
    s = t > 0.1
    ax.plot(t[s], v[s], colour="black")
    ax = fig.axes(xlabel="Time [$\\mu$s]", ylabel="Frequency [MHz]",
                  width=10.0, height=4.2, xlim=(0, 12), ylim=(300, 580),
                  legend_pos="south east")
    s = f > 0
    ax.plot(t[s], f[s], colour="black", label="CK")
    ax.hline(TARGET_MHZ, colour="armygreen", label="512 MHz")
    fig.save("rey_pll_lock")


if __name__ == "__main__":
    main()
