"""The linear model of the REY_PLL loop.

The numbers are the typical corner of the extracted layout: the oscillator
gain at 512 MHz, the pump current, and all the capacitance on the two nodes
of the filter, with the wires.
"""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "py"))
from tikzplot import Figure

N = 64
FREF = 8e6
R = 363e3

#- icp [A], kosc [Hz/V], c1 [F], c2 [F]. The pump current is the charge per
#- phase error close to lock. The static current is 1.4 uA, but each pulse
#- must first charge the nodes between the transistors.
PLL = dict(icp=1.23e-6, kosc=293e6, c1=3.90e-12, c2=0.330e-12)


def loop(f, icp, kosc, c1, c2):
    """Loop gain. The sign of the oscillator gain is left out."""
    s = 2j*np.pi*f
    kpd = icp/(2*np.pi)
    hlp = 1/(s*(c1 + c2))*(1 + s*R*c1)/(1 + s*R*c1*c2/(c1 + c2))
    return 2*np.pi*kosc*kpd*hlp/(N*s)


def sampled(f, **par):
    """Loop gain when the phase is only compared once per reference period."""
    return sum(loop(f + k*FREF, **par) for k in range(-200, 201))


def margin(fun, par):
    """Unity gain frequency and phase margin."""
    f = np.logspace(4, np.log10(0.45*FREF), 40000)
    g = fun(f, **par)
    i = int(np.where(np.abs(g) < 1)[0][0])
    return f[i], np.angle(g[i], deg=True) % 360 - 180


def main():
    f = np.logspace(3.5, 7.5, 800)
    for name, fun in (("linear", loop), ("sampled", sampled)):
        fc, pm = margin(fun, PLL)
        print(f"{name}: crossover {fc/1e6:.3f} MHz, margin {pm:.1f} deg")
    fa, pa = margin(loop, PLL)

    fig = Figure(f"""Loop gain of the REY_PLL, magnitude above and phase below.

Black is the loop gain. It crosses 0 dB at {fa/1e6:.2f} MHz with {pa:.0f} degrees of
phase margin, marked by the vertical line. The dashed red curve is the closed
loop. The phase has a maximum between the zero and the second pole of the
filter, and the crossing is close to it.""", columns=1)

    ax = fig.axes(xlabel="Frequency [Hz]", ylabel="Magnitude [dB]",
                  xlog=True, width=10.0, height=4.6, xlim=(f[0], f[-1]),
                  ylim=(-60, 80), legend_pos="north east")
    db = lambda x: 20*np.log10(np.abs(x))
    la = loop(f, **PLL)
    ax.plot(f, db(la), colour="black", label="$L(s)$", decimate=False)
    ax.plot(f, db(la/(1 + la)), colour="red", style="dashed, thick",
            label="$\\phi_{div}/\\phi_{in}$", decimate=False)
    ax.hline(0, colour="black", style="dashed, thin")

    ax = fig.axes(xlabel="Frequency [Hz]", ylabel="Phase [degrees]",
                  xlog=True, width=10.0, height=4.6, xlim=(f[0], f[-1]),
                  ylim=(-185, -95))
    ph = lambda x: np.angle(x, deg=True) % 360 - 360
    ax.plot(f, ph(la), colour="black", decimate=False)
    ax.vline(fa, colour="black", style="dashed, thin")
    ax.annotate(fa*0.9, -108, f"{pa:.0f}$^\\circ$", anchor="east")
    fig.save("rey_pll_loop")


if __name__ == "__main__":
    main()
