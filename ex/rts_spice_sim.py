#!/usr/bin/env python3
"""Gate-referred flicker noise of one GR06 current unit, from ngspice.

Simulates a sky130 pfet_01v8, W/L = 3.2/0.94 um, nf = 2, the unit every
analog transistor in GR06 is built from, at 31 C. For a range of gate
voltages it runs .op and .noise and records the drain current, gm, and
the gate-referred noise density at 1 Hz.

Writes ex/data/rts_spice_pfet.csv, which ex/rts_spice.py reads. Like the
other vendored data, the CSV is committed and the book never runs this.
Needs ngspice and the sky130A PDK under $PDK_ROOT (default
/opt/pdk/share/pdk).

A minimal .spiceinit is written into the run directory. ngspice reads
the one in the current directory before the one in $HOME, and a home
init tuned for transient runs (optran, sparse) gave nonsense DC currents
here.
"""

import csv
import os
import re
import subprocess
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data", "rts_spice_pfet.csv")
PDK = os.environ.get("PDK_ROOT", "/opt/pdk/share/pdk")
LIB = f"{PDK}/sky130A/libs.tech/ngspice/sky130.lib.spice"

DECK = """* sky130 pfet 3.2/0.94 unit, gate-referred flicker noise
.lib {lib} tt
.temp 31
VS s 0 1.8
VG g 0 dc {vg} ac 1
XM1 d g s s sky130_fd_pr__pfet_01v8 L=0.94 W=3.2 nf=2
VM d 0 0
H1 out 0 VM 1
.control
op
print vm#branch @m.xm1.msky130_fd_pr__pfet_01v8[gm]
noise v(out) VG dec 1 0.1 1000
setplot noise1
print inoise_spectrum
.endc
.end
"""

VGS = [1.20, 1.15, 1.10, 1.05, 1.00, 0.95, 0.90, 0.80, 0.70, 0.60]


def run(vg, wd):
    cir = os.path.join(wd, "p.cir")
    with open(cir, "w") as fo:
        fo.write(DECK.format(lib=LIB, vg=vg))
    out = subprocess.run(["ngspice", "-b", cir], cwd=wd, text=True,
                         capture_output=True).stdout
    idd = float(re.search(r"vm#branch = (\S+)", out).group(1))
    gm = float(re.search(r"\[gm\] = (\S+)", out).group(1))
    #- index 1 of the dec-1 sweep from 0.1 Hz is 1 Hz; ngspice gives V/rtHz
    rows = re.findall(r"^\d+\s+(\S+)\s+(\S+)", out, re.M)
    s1 = {float(f): float(v) for f, v in rows}[1.0] ** 2
    return idd, gm, s1


def main():
    with tempfile.TemporaryDirectory() as wd:
        with open(os.path.join(wd, ".spiceinit"), "w") as fo:
            fo.write("set ngbehavior=hsa\nset ng_nomodcheck\nset skywaterpdk\n")
        res = [(vg, *run(vg, wd)) for vg in VGS]
    with open(OUT, "w", newline="") as fo:
        w = csv.writer(fo)
        w.writerow(["vsg_v", "id_a", "gm_s", "gmid_1v", "svg_1hz_v2hz"])
        for vg, idd, gm, s1 in res:
            w.writerow([f"{1.8-vg:.3f}", f"{idd:.4e}", f"{gm:.4e}",
                        f"{gm/idd:.3f}", f"{s1:.4e}"])
            print(f"VSG {1.8-vg:.2f} V  ID {idd*1e9:9.2f} nA  "
                  f"gm/ID {gm/idd:5.1f}  S_VG(1 Hz) {s1:.3e} V2/Hz")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
