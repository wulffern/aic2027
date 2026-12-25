#!/usr/bin/env python3
"""Noise and one-electron steps of the GR06 ramp current, from ngspice.

Simulates the whole GR06 current generator - PTAT core with its
amplifier, bipolars and resistors, and the two tenfold mirrors - from
the schematic netlist vendored as ex/data/gr06_current.spice, sky130
typical corner, at the temperature of the two-hour measurement.

Two results, both relative to the ramp current I:

  ex/data/rts_spice_noise.csv    S_I/I^2 against frequency
  ex/data/rts_spice_devices.csv  per transistor: its flicker share
      at 1 Hz, and dI/I for one electron, q/(Cox W L), on its gate,
      from moving that gate by +-1 mV and solving again

`rts_spice_sim.py corners` prints current and noise per process corner.
`rts_spice_sim.py pulse <lpe.spi>` simulates one pulse of the whole chip
as extracted from the layout, spi/tt_um_jnw_wulffern_lpe.spi in
jnw-tt-2025, where the wiring on the ramp node is included.

ex/rts_spice.py reads both. The CSVs are committed and the book never
runs this. Needs ngspice and sky130A under $PDK_ROOT (default
/opt/pdk/share/pdk).

A minimal .spiceinit is written into the run directory: ngspice reads
that before the one in $HOME, and a home init tuned for transient runs
gave nonsense DC currents here.
"""

import csv
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
PDK = os.environ.get("PDK_ROOT", "/opt/pdk/share/pdk")
LIB = f"{PDK}/sky130A/libs.tech/ngspice/sky130.lib.spice"
TEMP_C = 31.47
#- one electron on a 3.2/0.94 um gate, V. Cox as in the chapter
DVT = {t: 1.602e-19 / (c * 3.2e-6 * 0.94e-6)
       for t, c in (("pfet", 8.2e-3), ("nfet", 8.3e-3))}

DECK = """* GR06 current generator
.lib {lib} {corner}
{net}
.temp {temp}
VDD vdd 0 dc 1.8 ac 1
X1 vdd o 0 temp_affected_current
VO o 0 0.3
H1 out 0 VO 1
.nodeset v(x1.gate)=0.81 v(x1.left_side)=0.66 v(x1.right_side)=0.66
.control
op
print i(VO)
{ctrl}
.endc
.end
"""


PULSE = """* One GR06 pulse, extracted layout
.lib {lib} tt
.include {lpe}
.temp {temp}
.option gmin=1e-15 method=gear
VDD VDPWR 0 pwl 0 0 1u 0 5u 1.8
VR ui_in_0 0 pwl 0 0 1u 0 5u 1.8 60u 1.8 60.01u 0
XD {pins} tt_um_jnw_wulffern
.save v(uo_out_2) v(ui_in_0)
.control
tran 5n 80u 0 20n uic
meas tran width trig v(ui_in_0) val=0.9 fall=1 td=59u targ v(uo_out_2) val=0.9 fall=1 td=60.1u
.endc
.end
"""

INIT = "set ngbehavior=hsa\nset ng_nomodcheck\nset skywaterpdk\n"


def corners():
    net = open(os.path.join(DATA, "gr06_current.spice")).read()
    for c in ("tt", "ff", "ss", "sf", "fs", "ll", "hh"):
        with tempfile.TemporaryDirectory() as wd:
            with open(os.path.join(wd, ".spiceinit"), "w") as fo:
                fo.write(INIT)
            i0, out = spice(net, wd, "noise v(out) VDD dec 10 0.1 100 1\n"
                            "setplot noise1\nprint onoise_spectrum", c)
        pts = [(float(f), float(v)) for f, v in
               re.findall(r"^\d+\s+(\S+)\s+(\S+)\s*$", out, re.M)]
        res = [min(pts, key=lambda p: abs(p[0] - f))[1] for f in (1, 10)]
        st = [((TEMP_C + 273.15) * v / i0)**2 for v in res]
        print(f"{c}: I = {i0 * 1e9:.2f} nA, S_T = {st[0]:.3g} K2/Hz at 1 Hz, "
              f"{st[1]:.3g} at 10 Hz")


def pulse(lpe):
    """Every other input is tied low: the clock would only slow it down."""
    lpe = os.path.abspath(lpe)
    text = re.sub(r"\n\+", " ", open(lpe).read())
    pins = []
    for p in re.search(r"^\.subckt tt_um_jnw_wulffern (.*)$", text,
                       re.M).group(1).split():
        tied = p != "ui_in<0>" and re.match(r"VGND|ui_in|uio_in|clk|ena|rst", p)
        pins.append("0" if tied else p.replace("<", "_").replace(">", ""))
    with tempfile.TemporaryDirectory() as wd:
        with open(os.path.join(wd, ".spiceinit"), "w") as fo:
            fo.write(INIT)
        with open(os.path.join(wd, "p.cir"), "w") as fo:
            fo.write(PULSE.format(lib=LIB, lpe=lpe, temp=TEMP_C,
                                  pins=" ".join(pins)))
        out = subprocess.run(["ngspice", "-b", "p.cir"], cwd=wd, text=True,
                             capture_output=True).stdout
    w = float(re.search(r"^width\s*=\s*(\S+)", out, re.M).group(1))
    print(f"pulse width {w * 1e6:.2f} us")


def spice(net, wd, ctrl="", corner="tt"):
    with open(os.path.join(wd, "d.cir"), "w") as fo:
        fo.write(DECK.format(lib=LIB, corner=corner, net=net, temp=TEMP_C, ctrl=ctrl))
    out = subprocess.run(["ngspice", "-b", "d.cir"], cwd=wd, text=True,
                         capture_output=True).stdout
    return float(re.search(r"^i\(vo\) = (\S+)", out, re.M).group(1)), out


def main():
    net = open(os.path.join(DATA, "gr06_current.spice")).read()
    with tempfile.TemporaryDirectory() as wd:
        with open(os.path.join(wd, ".spiceinit"), "w") as fo:
            fo.write(INIT)
        i0, out = spice(net, wd, "noise v(out) VDD dec 10 0.001 100 1\n"
                        "setplot noise1\nset wr_singlescale\n"
                        "set wr_vecnames\nset filetype=ascii\nwrite n.raw")
        raw = open(os.path.join(wd, "n.raw")).read()

        head, body = raw.split("Values:\n")
        names = [ln.split()[1] for ln in
                 head.split("Variables:\n")[1].strip().splitlines()]
        vals = [float(v.split(",")[0]) for v in body.split()]
        w = len(names) + 1                      # each point leads with its index
        pts = [dict(zip(names, vals[k + 1:k + w]))
               for k in range(0, len(vals), w)]

        with open(os.path.join(DATA, "rts_spice_noise.csv"), "w",
                  newline="") as fo:
            c = csv.writer(fo)
            c.writerow(["f_hz", "si_i2_hz"])
            for p in pts:
                c.writerow([f"{p['frequency']:.4g}",
                            f"{(p['onoise_spectrum'] / i0)**2:.4e}"])

        one = min(pts, key=lambda p: abs(p["frequency"] - 1))
        tot = (one["onoise_spectrum"] / i0)**2
        share = {}
        for n, v in one.items():
            m = re.match(r"onoise[._]m\.x1\.(\S+)\.xm1\.\S*?([np]fet)\S*1overf", n)
            if m:
                share[m.group(1)] = (m.group(2), (v / i0)**2)

        rows = []
        for inst, (typ, s) in sorted(share.items(), key=lambda x: -x[1][1]):
            #- a source in series with this one gate. The amplifier is
            #  used once, so editing its subcircuit is editing the device
            name = inst.split(".")[-1]
            sub = "OTA" if "." in inst else "temp_affected_current"
            a = net.index(f".subckt {sub} ")
            b = net.index(".ends", a)
            res = []
            for dv in (1e-3, -1e-3):
                block = re.sub(rf"(?m)^{name} (\S+) (\S+) (.*)$",
                               lambda m: f"{name} {m[1]} gprt {m[3]}\n"
                                         f"Vprt gprt {m[2]} {dv}",
                               net[a:b], count=1)
                assert "gprt" in block, inst
                res.append(spice(net[:a] + block + net[b:], wd)[0])
            gain = (res[0] - res[1]) / 2e-3 / i0          # dI/I per volt
            rows.append([inst, typ, f"{s:.4e}", f"{gain:.3f}",
                         f"{abs(gain) * DVT[typ] * 1e6:.1f}"])
            print(*rows[-1], f"{s / tot:.1%}")
        with open(os.path.join(DATA, "rts_spice_devices.csv"), "w",
                  newline="") as fo:
            c = csv.writer(fo)
            c.writerow(["device", "type", "si_i2_1hz", "gain_1v",
                        "electron_ppm"])
            c.writerows(rows)
    print(f"I = {i0 * 1e9:.2f} nA, S_I/I2(1 Hz) = {tot:.3g} /Hz, "
          f"flicker from transistors {sum(s for _, s in share.values()) / tot:.1%}")


if __name__ == "__main__":
    if sys.argv[1:2] == ["corners"]:
        corners()
    elif sys.argv[1:2] == ["pulse"]:
        pulse(sys.argv[2])
    else:
        main()
