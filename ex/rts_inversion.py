"""Burst noise against inversion level, for the noise chapter.

One trap does two things that depend on bias: it makes a step of some
size, and it is active over some range of gate voltage. This draws both
for a sky130 nfet, using the simulated gm/ID sweep vendored for the
MOSFET chapter (`ex/data/JNWATR_NCH_2C1F2_KttTtVt.csv`).

Step size, Ghibaudo's correlated number and mobility model [@hung90]:

  dI/I    = dVT (gm/ID + a mu Cox)        number + mobility fluctuation
  dV_gate = dI/gm = dVT (1 + a mu Cox ID/gm)

with dVT = q/(Cox W L) for a 1 um x 1 um device. a mu Cox is an assumed
2.5 /V (a = 1e4 Vs/C, mu = 300 cm2/Vs, Cox = 8.3 fF/um2): an order of
magnitude, not a fit to sky130.

Activity: the trap's occupancy is f = 1/(1 + tc/te), and its telegraph
variance goes as f(1-f). With the EKV normalised inversion charge q,

  tc  ~ 1/q                       capture needs channel electrons
  ln(tc/te) = (E_T - E_F)/kT - ln 2
  E_T - E_F = E_T0 - VT ln q - (xT/tox)(VGS - VT ln q)

The second term moves E_F through the surface potential, the third moves
the trap level with the oxide voltage. In weak inversion both move; in
strong inversion the surface is pinned and only the oxide term is left,
which is the slope xT/tox of the capture and emission slide.

Uniform channel only. The percolation that makes weak-inversion steps
larger than q/(Cox W L) is not in this model.
"""

import csv
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "py"))
from tikzplot import Figure

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

Q = 1.602177e-19
VT = 8.617333e-5 * (273.15 + 27)
COX = 8.3e-3                 # F/m2, sky130 nfet_01v8
TOX = 4.148e-9               # m
WL = 1e-12                   # 1 um x 1 um
AMUCOX = 2.5                 # 1/V, a mu Cox, assumed
DVT = Q / (COX * WL)         # one electron, trap at the interface


def load():
    with open(os.path.join(DATA, "JNWATR_NCH_2C1F2_KttTtVt.csv")) as fi:
        rows = list(csv.reader(fi))
    d = {h: np.array([float(r[i]) for r in rows[1:]])
         for i, h in enumerate(rows[0])}
    vgs = d["v(g)"]
    idd = np.abs(d["id"])
    gmid = d["gm"] / idd
    return vgs, idd, gmid


def step_figure():
    gmid = np.linspace(2.0, 28.0, 300)
    num = DVT * gmid
    mob = DVT * AMUCOX * np.ones_like(gmid)
    tot = num + mob
    vin = tot / gmid

    print(f"dVT = {DVT*1e6:.1f} uV")
    for g in (5, 10, 20, 25):
        k = np.argmin(np.abs(gmid - g))
        print(f"gm/ID {g:>2}: dI/I = {tot[k]*1e6:5.0f} ppm, "
              f"dVin = {vin[k]*1e6:4.1f} uV")

    fig = Figure("""One trap's step against gm/ID, 1 um x 1 um sky130 nfet.

Top: the fractional step in drain current for one electron, number
fluctuation (gm/ID times q/(Cox W L)) plus the mobility fluctuation of
the charged trap (a mu Cox times the same). The number term falls in
proportion to gm/ID; the mobility term is flat and sets a floor.

Bottom: the same step referred to the gate, dI/gm. Flat at q/(Cox W L)
where the number term dominates, rising at low gm/ID as the mobility
term takes over.

a mu Cox = 2.5 /V is an assumed order of magnitude. The uniform-channel
model leaves out percolation, which makes real weak-inversion steps
larger.""", columns=1)

    ax = fig.axes(xlabel="", ylabel="$\\Delta I_D/I_D$ [ppm]",
                  xlim=(2, 28), ylim=(0, 600), width=10.0, height=4.0,
                  legend_pos="north west")
    ax.plot(gmid, tot*1e6, colour="black", label="total", decimate=False)
    ax.plot(gmid, num*1e6, colour="blue", style="dashed, thick",
            label="number", decimate=False)
    ax.plot(gmid, mob*1e6, colour="red", style="dotted, thick",
            label="mobility", decimate=False)

    ax = fig.axes(xlabel="$g_m/I_D$ [1/V]",
                  ylabel="$\\Delta V_{G}$ [\\textmu V]",
                  xlim=(2, 28), ylim=(0, 50), width=10.0, height=4.0)
    ax.plot(gmid, vin*1e6, colour="black", label="$\\Delta I_D/g_m$",
            decimate=False)
    ax.hline(DVT*1e6, colour="blue",
             label="$q/C_{ox}WL$")
    fig.save("rts_inversion")


def activity_figure():
    vgs, idd, gmid = load()
    n = 1 / (np.max(gmid[vgs < 0.4]) * VT)

    #- EKV: gm/ID nVT = 1/(1+q). Read the specific current where q = 1,
    #  then get q from ID, which is well conditioned everywhere
    m = (vgs > 0.2) & (idd > 0)
    vgs, idd, gmid = vgs[m], idd[m], gmid[m]
    k = np.argmin(np.abs(gmid*n*VT - 0.5))
    ispec = idd[k] / 2.0
    ic = idd / ispec
    q = (np.sqrt(1 + 4*ic) - 1) / 2
    print(f"n = {n:.2f}, I_spec = {ispec*1e6:.2f} uA, "
          f"q = 1 at VGS = {vgs[k]:.2f} V")

    xt = 1.0e-9              # trap depth
    tc0 = 1e-3               # capture time at q = 1

    def trap(vhalf):
        """Occupancy and time constants of a trap that is half full at vhalf."""
        ef = VT*np.log(q) + (xt/TOX)*(vgs - VT*np.log(q))
        j = np.argmin(np.abs(vgs - vhalf))
        et0 = ef[j] + VT*np.log(2)          # tc = te at vhalf
        lnratio = (et0 - ef)/VT - np.log(2)
        tc = tc0 / q
        te = tc / np.exp(lnratio)
        f = 1/(1 + np.exp(lnratio))
        return tc, te, f

    fig = Figure("""When one trap is active, against gate voltage.

Top: capture and emission time of one trap 1 nm into the oxide, against
VGS for the simulated sky130 nfet. Capture speeds up as the inversion
charge grows; emission slows down as the Fermi level rises past the
trap. Where they cross, the trap spends half its time full and is at its
loudest. In weak inversion the ratio moves by a decade per 1/(nVT) ln
10 of gate voltage; in strong inversion only by the oxide fraction
xT/tox.

Bottom: telegraph variance 4f(1-f) for three traps at different
energies, times (gm/ID)^2 normalised to its weak-inversion value, so
each bump is that trap's current-noise power. The trap that switches in
weak inversion is both narrow in VGS and loud; the one in strong
inversion is wide and quiet. Inversion charge from EKV fitted to the
simulated gm/ID; the trap energies are chosen, not measured.""",
                 columns=1)

    tc, te, f = trap(0.55)
    ax = fig.axes(xlabel="", ylabel="Time constant [s]",
                  xlim=(0.3, 1.8), ylim=(1e-6, 1e2), ylog=True,
                  width=10.0, height=4.0, legend_pos="south west")
    ax.plot(vgs, tc, colour="blue", label="$\\tau_c$, capture",
            decimate=False)
    ax.plot(vgs, te, colour="red", label="$\\tau_e$, emission",
            decimate=False)

    ax = fig.axes(xlabel="$V_{GS}$ [V]",
                  ylabel="Relative $\\Delta I_D^2$ noise",
                  xlim=(0.3, 1.8), ylim=(0, 1.1),
                  width=10.0, height=4.0)
    amp = (gmid + AMUCOX)**2
    amp = amp / np.max(amp)
    for vhalf, colour in ((0.4, "black"), (0.7, "blue"), (1.3, "red")):
        _, _, f = trap(vhalf)
        act = 4*f*(1 - f)*amp
        w = vgs[act > 0.5*act.max()]
        print(f"trap at {vhalf} V: peak {act.max():.2f}, "
              f"half-width {w.max()-w.min():.2f} V")
        ax.plot(vgs, act, colour=colour,
                label=f"$\\tau_c = \\tau_e$ at {vhalf} V", decimate=False)
    fig.save("rts_activity")


if __name__ == "__main__":
    step_figure()
    activity_figure()
