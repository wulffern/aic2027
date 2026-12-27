#!/usr/bin/env python3
"""Copy the simulation data the plot scripts need into ex/data/.

Several figures are drawn from simulations that live in other
repositories. Depending on those directly means the figures can only be
regenerated on a machine that happens to have them checked out in the
right place, and it means a script fails with a confusing path error
rather than an explanation.

So the data is vendored: this script reads the source repositories,
keeps only the columns the figures actually use, and writes plain CSV
into `ex/data/`, which is committed. Everything in `ex/` then reads from
there and needs nothing but numpy.

Run this only when a simulation has been re-run:

    python3 ex/fetch_data.py

It needs, at the paths below:

  * github.com/wulffern/aicex   at ~/pro/aicex
  * github.com/wulffern/dicex   at ~/pro/dicex
  * sun_pll_sky130nm            at ~/pro/aicex/ip/sun_pll_sky130nm

The gm/ID sweeps are different: ngspice runs here, on two transistors from
rey_atr_sky130a, so it needs ngspice and the sky130 PDK. `PDK_ROOT` says
where the PDK is.
"""

import csv
import os
import re
import shutil
import subprocess
import sys
import tempfile

HOME = os.path.expanduser("~")
AICEX = os.environ.get("AICEX", f"{HOME}/pro/aicex")
DICEX = os.environ.get("DICEX", f"{HOME}/pro/dicex")
SUNPLL = os.environ.get("SUNPLL", f"{AICEX}/ip/sun_pll_sky130nm")
CNRATR = os.environ.get("CNRATR", f"{AICEX}/ip/cnr_atr_sky130nm")
JNWTT = os.environ.get("JNWTT", f"{HOME}/pro/jnw-tt-2025")

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")

#- gm/ID sweeps: device, process, temperature. 1.8 V on the drain, source and
#- bulk at 0 V.
REYATR = f"{AICEX}/ip/rey_atr_sky130a"
REY_WANT = ("gm", "gds", "id", "vth", "vdsat")
REY_RUNS = [
    ("REYATR_NCH_2C1F2", "Ktt", 27),
    ("REYATR_NCH_2C5F0", "Ktt", 27),
    ("REYATR_NCH_2C1F2", "Kss", -40),
    ("REYATR_NCH_2C1F2", "Kss", 105),
    ("REYATR_NCH_2C1F2", "Kff", -40),
    ("REYATR_NCH_2C1F2", "Kff", 105),
]

#- straight copies, source relative to DICEX
DICEX_FILES = [
    f"lectures/l14/dff_{n}.csv" for n in
    ("setup_8", "setup_10", "hold_-40", "hold_-30")
] + [
    "ex4/rosc_temp.yaml",
    "ex4/rosc_vdd.yaml",
    "sim/spice/NCHIO/vgate.csv",
    "sim/spice/NCHIO/vdrain.csv",
    "sim/spice/NCHIO/vgaini.csv",
]


def rey_device(name):
    """The transistor as a netlist line, with the size from its schematic."""
    sch = open(f"{REYATR}/design/REY_ATR_SKY130A/{name}.sch").read()
    sch = sch[sch.index("name=M1"):]
    p = {k: re.search(rf"(?m)^{k}=(\S+)", sch)[1]
         for k in ("L", "W", "nf", "mult", "model")}
    ends = " ".join(re.findall(r"(?m)^(?:ad|pd|as|ps|nrd)=.*$", sch))
    return (f"sky130_fd_pr__{p['model']}",
            f"XM1 D G S B sky130_fd_pr__{p['model']} L={p['L']} W={p['W']} "
            f"nf={p['nf']} {ends.replace(chr(34), '')} sa=0 sb=0 sd=0 "
            f"mult={p['mult']}")


def rey_models(process):
    """The model files of a corner, from the library's own cicsim.yaml."""
    pdk = os.environ.get("PDK_ROOT", "/opt/pdk/share/pdk")
    text = open(f"{REYATR}/tech/cicsim/cicsim.yaml").read()
    m = re.search(rf"^  {process}: \|\n((?:    .*\n)+)", text, re.M)[1]
    return re.sub(r"(?m)^    ", "", m).replace("$PDK_ROOT", pdk)


def fetch_rey():
    """Sweep the gate of two transistors from the REY library with ngspice."""
    if not os.path.isdir(REYATR) or not shutil.which("ngspice"):
        print("  skipped gm/ID sweeps: rey_atr_sky130a or ngspice not found")
        return 0
    n = 0
    for name, process, temp in REY_RUNS:
        model, device = rey_device(name)
        save = [f"@m.xm1.m{model}[{k}]" for k in REY_WANT]
        with tempfile.TemporaryDirectory() as tmp:
            with open(f"{tmp}/dc.cir", "w") as fo:
                fo.write(f"""* {name} {process} {temp} C
{rey_models(process)}
.temp {temp}
.option TNOM=27 GMIN=1e-15 reltol=1e-4
VD D 0 dc 1.8
VG G 0 dc 0
VS S 0 dc 0
VB B 0 dc 0
{device}
.control
save v(g) {" ".join(save)}
dc VG 0 1.8 0.01
set wr_singlescale
set wr_vecnames
wrdata dc.txt v(g) {" ".join(save)}
quit
.endc
.end
""")
            #- -n: do not read ~/.spiceinit, so the data is the same anywhere.
            #- hsa is needed to read the PDK right: without it vth is 50 mV
            #- lower for a transistor with two fingers.
            subprocess.run(["ngspice", "-n", "-D", "ngbehavior=hsa", "-b",
                            "dc.cir"], cwd=tmp, capture_output=True)
            if not os.path.exists(f"{tmp}/dc.txt"):
                print(f"  failed {name} {process} {temp}")
                continue
            rows = [l.split() for l in open(f"{tmp}/dc.txt")][1:]
        out = os.path.join(DATA, f"{name}_{process}_{temp}.csv")
        with open(out, "w", newline="") as fo:
            w = csv.writer(fo, lineterminator="\n")
            w.writerow(["v(g)", *REY_WANT])
            for r in rows:
                w.writerow([f"{float(v):.7g}" for v in r[1:]])
        print(f"  {os.path.basename(out)} ({len(rows)} rows)")
        n += 1
    return n


def fetch_dicex():
    n = 0
    for rel in DICEX_FILES:
        src = os.path.join(DICEX, rel)
        if not os.path.exists(src):
            print(f"  missing {src}")
            continue
        dst = os.path.join(DATA, os.path.basename(rel))
        with open(src) as fi, open(dst, "w") as fo:
            fo.write(fi.read())
        print(f"  {os.path.basename(dst)}")
        n += 1
    return n


def fetch_rosc_kvco():
    """Ring oscillator frequency against control voltage, all corners.

    cicsim leaves the measurements in the ngspice log rather than in a
    data file, so they are parsed out here: a `vrosc = ` line sets the
    control voltage and the `tpd = ` line after it gives the period.
    A corner where the oscillator was too slow to produce enough edges
    inside the simulated window logs `Error: measure` instead, and that
    point is simply absent — which is itself a result worth keeping.
    """
    import glob
    import re
    logs = sorted(glob.glob(f"{SUNPLL}/sim/ROSC/output_tran/*.log"))
    if not logs:
        print(f"  missing {SUNPLL}/sim/ROSC/output_tran/*.log")
        return 0
    out = os.path.join(DATA, "rosc_kvco.csv")
    n = 0
    with open(out, "w", newline="") as fo:
        w = csv.writer(fo)
        w.writerow(["corner", "vrosc", "freq"])
        for path in logs:
            corner = (os.path.basename(path)
                      .replace("tran_LayGt", "").replace("Vt.log", ""))
            v = None
            for line in open(path):
                m = re.match(r"^vrosc\s+=\s+(\S+)", line)
                if m:
                    v = float(m.group(1))
                    continue
                m = re.match(r"^tpd\s+=\s+(\S+)", line)
                if m and v is not None:
                    w.writerow([corner, f"{v:.4g}", f"{1/float(m.group(1)):.7g}"])
                    n += 1
    print(f"  rosc_kvco.csv ({n} points from {len(logs)} corners)")
    return 1


def fetch_pll_settling():
    """PLL output frequency against time, from power-up to lock.

    The transient .raw is 35 MB; what the figure needs is the rising
    edge times of v(CK) and the period between them, which is a few
    thousand rows. Extracted here so the book does not carry the
    waveform.
    """
    try:
        import cicsim as cs
    except ImportError:
        print("  skipped PLL settling: cicsim not installed")
        return 0
    src = f"{SUNPLL}/sim/SUN_PLL/output_tran/full_1e4.raw"
    if not os.path.exists(src):
        print(f"  missing {src}")
        return 0
    df = cs.toDataFrames(cs.ngRawRead(src))[0].set_index("time")
    prev, falling, vth = 0.0, False, 0.8
    rows = []
    for t, v in df["v(ck)"].items():
        if not falling and v > vth:
            rows.append((t, t - prev))
            prev = t
            falling = True
        if falling and v < vth - 0.2:
            falling = False
    rows.pop(0)
    out = os.path.join(DATA, "pll_settling.csv")
    with open(out, "w", newline="") as fo:
        w = csv.writer(fo)
        w.writerow(["time", "period"])
        for t, p in rows:
            w.writerow([f"{t:.10g}", f"{p:.7g}"])
    print(f"  pll_settling.csv ({len(rows)} edges)")
    return 1


def fetch_loadreg():
    """LDO pass-fet current against gate drive.

    The testbench ramps a load current and lets a behavioural OTA hold
    the output at 0.8 V, so sweeping time sweeps the operating point.
    What the figure needs is the current against V_GS, which is
    V(VDD) - V(G); neither is saved under that name, so both are
    computed here.
    """
    try:
        import cicsim as cs
    except ImportError:
        print("  skipped loadreg: cicsim not installed")
        return 0
    src = f"{CNRATR}/sim/LDO_PFET/output_loadreg/loadreg_SchGtKttTtVt.raw"
    if not os.path.exists(src):
        print(f"  missing {src}")
        return 0
    import numpy as np
    df = cs.toDataFrames(cs.ngRawRead(src))[0]
    vgs = np.asarray(df["v(vdd)"], float) - np.asarray(df["v(g)"], float)
    il = np.asarray(df["v(il)"], float)
    #- below a hundred nanoamps the behavioural OTA has not settled and
    #- the current is not a transistor measurement
    keep = il > 1e-7
    out = os.path.join(DATA, "ldo_loadreg.csv")
    with open(out, "w", newline="") as fo:
        w = csv.writer(fo)
        w.writerow(["vgs", "id"])
        for a, b in zip(vgs[keep], il[keep]):
            w.writerow([f"{a:.6g}", f"{b:.6g}"])
    print(f"  ldo_loadreg.csv ({int(keep.sum())} points)")
    return 1


def _num(v):
    """The two sensors are sampled independently, so a row may carry a
    value for only one of them."""
    return "" if v is None else f"{float(v):.6g}"


def fetch_jnwtt():
    """The measured silicon: two student temperature sensors on Tiny
    Tapeout project 258, characterised against a climate chamber.

    Everything here is already reduced - the analysis lives in
    jnw-tt-2025/meas, not in this book - so this only trims it to the
    columns the figures draw and writes plain CSV.
    """
    import json

    src = f"{JNWTT}/meas/data"
    if not os.path.isdir(src):
        print(f"  {src} not found, skipping")
        return 0
    n = 0

    #- the chamber sweep: 5 to 70 C in 5 K steps, both sensors
    chamber = os.path.join(src, "2026-08-03_chamber_summary.csv")
    if os.path.isfile(chamber):
        keep = ["set_c", "ref_c", "GR07_rate_hz", "GR07_sigma_hz",
                "GR06_rate_hz", "GR06_sigma_hz",
                "GR07_clock_cycles", "GR07_dist_to_whole_cycle"]
        with open(chamber) as fi:
            rows = list(csv.DictReader(fi))
        with open(os.path.join(DATA, "jnwtt_chamber.csv"), "w", newline="") as fo:
            w = csv.writer(fo)
            w.writerow(keep)
            for r in rows:
                w.writerow([f"{float(r[k]):.6g}" for k in keep])
        print(f"  jnwtt_chamber.csv ({len(rows)} set points)")
        n += 1

    #- everything the slides computed, keyed by figure
    deck = os.path.join(src, "deck_data.json")
    if os.path.isfile(deck):
        d = json.load(open(deck))

        allan = {s: dict(d["sensors"][s]["allan_curve"]) for s in ("GR07", "GR06")}
        taus = sorted({t for s in allan for t in allan[s]})
        with open(os.path.join(DATA, "jnwtt_allan.csv"), "w", newline="") as fo:
            w = csv.writer(fo)
            w.writerow(["tau_s", "GR07_dev_c", "GR06_dev_c"])
            for tau in taus:
                w.writerow([f"{tau:.6g}",
                            f"{allan['GR07'].get(tau, float('nan')):.6g}",
                            f"{allan['GR06'].get(tau, float('nan')):.6g}"])
        print(f"  jnwtt_allan.csv ({len(taus)} points)")
        n += 1

        ch = d["chamber"]
        with open(os.path.join(DATA, "jnwtt_inl.csv"), "w", newline="") as fo:
            w = csv.writer(fo)
            w.writerow(["ref_c", "GR07_inl_k", "GR06_inl_k",
                        "GR07_noise_mk", "GR06_noise_mk"])
            for i, ref in enumerate(ch["ref_c"]):
                w.writerow([f"{ref:.6g}",
                            f"{ch['sensors']['GR07']['inl_k'][i]:.6g}",
                            f"{ch['sensors']['GR06']['inl_k'][i]:.6g}",
                            f"{ch['sensors']['GR07']['noise_mk'][i]:.6g}",
                            f"{ch['sensors']['GR06']['noise_mk'][i]:.6g}"])
        print(f"  jnwtt_inl.csv ({len(ch['ref_c'])} points)")
        n += 1

        #- what one, two and three oven visits buy
        with open(os.path.join(DATA, "jnwtt_cal.csv"), "w", newline="") as fo:
            w = csv.writer(fo)
            names = [c["name"] for c in ch["sensors"]["GR07"]["cal"]]
            w.writerow(["ref_c"] + [f"GR07_{i}" for i in range(len(names))]
                       + [f"GR06_{i}" for i in range(len(names))])
            for i, ref in enumerate(ch["ref_c"]):
                row = [f"{ref:.6g}"]
                for s in ("GR07", "GR06"):
                    row += [f"{c['err_k'][i]:.6g}" for c in ch["sensors"][s]["cal"]]
                w.writerow(row)
        with open(os.path.join(DATA, "jnwtt_cal_names.csv"), "w", newline="") as fo:
            w = csv.writer(fo)
            w.writerow(["index", "name", "GR07_max_k", "GR06_max_k"])
            for i, c in enumerate(ch["sensors"]["GR07"]["cal"]):
                w.writerow([i, c["name"], f"{c['max_k']:.6g}",
                            f"{ch['sensors']['GR06']['cal'][i]['max_k']:.6g}"])
        print(f"  jnwtt_cal.csv, jnwtt_cal_names.csv ({len(names)} schemes)")
        n += 2

        #- the single charge trap in GR06
        b = ch["burst"]
        with open(os.path.join(DATA, "jnwtt_rts.csv"), "w", newline="") as fo:
            w = csv.writer(fo)
            w.writerow(["t_s", "dev_mk"])
            for t, v in b["trace_mk"]:
                w.writerow([f"{t:.6g}", f"{v:.6g}"])
        with open(os.path.join(DATA, "jnwtt_rts_life.csv"), "w", newline="") as fo:
            w = csv.writer(fo)
            w.writerow(["ref_c", "step_mk", "life_ms", "frac", "resolved"])
            for r in b["per_dwell"]:
                w.writerow([f"{r['ref_c']:.6g}", f"{r['step_mk']:.6g}",
                            f"{r['life_ms']:.6g}", f"{r['frac']:.6g}",
                            int(r["resolved"])])
        print(f"  jnwtt_rts.csv, jnwtt_rts_life.csv")
        n += 2

        #- a can of freeze spray, then a fingertip on the package
        with open(os.path.join(DATA, "jnwtt_spray.csv"), "w", newline="") as fo:
            w = csv.writer(fo)
            w.writerow(["t_s", "GR07_c", "GR06_c"])
            #- keys forced to float: the source is a rolling display
            #- buffer and can hand back its tail before its head
            a = {float(k): v for k, v in d["sensors"]["GR07"]["trace"]}
            b = {float(k): v for k, v in d["sensors"]["GR06"]["trace"]}
            for ts in sorted(set(a) | set(b)):
                w.writerow([f"{ts:.6g}", _num(a.get(ts)), _num(b.get(ts))])
        print(f"  jnwtt_spray.csv ({len(a)} + {len(b)} points)")
        n += 1

        #- four breaths on the package: the same event, two sensors
        with open(os.path.join(DATA, "jnwtt_breath.csv"), "w", newline="") as fo:
            w = csv.writer(fo)
            w.writerow(["t_s", "GR07_c", "GR06_c"])
            a = {float(k): v for k, v in d["breath"]["trace"]["GR07"]}
            b = {float(k): v for k, v in d["breath"]["trace"]["GR06"]}
            for ts in sorted(set(a) | set(b)):
                w.writerow([f"{ts:.6g}", _num(a.get(ts)), _num(b.get(ts))])
        print(f"  jnwtt_breath.csv ({len(a)} points)")
        n += 1

        #- fifteen minutes of both sensors in a quiet room
        with open(os.path.join(DATA, "jnwtt_dual.csv"), "w", newline="") as fo:
            w = csv.writer(fo)
            w.writerow(["t_min", "GR07_c", "GR06_c"])
            for t, a, b2 in zip(d["series"]["t_min"], d["series"]["GR07"],
                                d["series"]["GR06"]):
                w.writerow([f"{t:.6g}", f"{a:.6g}", f"{b2:.6g}"])
        print(f"  jnwtt_dual.csv ({len(d['series']['t_min'])} readings)")
        n += 1
    n += fetch_jnwtt_trap(src)
    return n


def _two_state(x, enter, leave):
    """Label each sample 0 or 1 with hysteresis: enter state 1 when x
    crosses `enter`, leave it when x crosses back past `leave`. Two
    thresholds keep the white noise from chattering the label."""
    import numpy as np

    up = enter > leave
    st = np.zeros(x.size, dtype=int)
    cur = 0
    for i, v in enumerate(x):
        if cur == 0 and ((v > enter) if up else (v < enter)):
            cur = 1
        elif cur == 1 and ((v < leave) if up else (v > leave)):
            cur = 0
        st[i] = cur
    return st


def _dwells(st, dt):
    """Run lengths of a 0/1 label, in seconds. The first and last runs
    are cut by the record and are dropped."""
    import numpy as np

    edges = np.flatnonzero(np.diff(st)) + 1
    bounds = np.concatenate(([0], edges, [st.size]))
    runs = [(st[a], (b - a) * dt) for a, b in zip(bounds[:-1], bounds[1:])]
    return runs[1:-1]


def _fetch_allan_long(src, quiet):
    """Allan deviation of GR06 and GR07, from one pulse to an hour.

    The 2026-08-04 noise run has every GR06 pulse, in blocks of 8000 with
    a short gap between. Inside a block the averages are of neighbouring
    pulses. Beyond that they are of whole blocks. The December runs have
    the trap quiet: two hours of both sensors together in 10 ms bins, and
    then GR06 alone for twelve hours in 50 ms bins, used from 1 s and up.
    Nothing is taken out, so drift shows as a rise.
    """
    import json

    import numpy as np

    def adev(b, m):
        """Overlapping, over the last axis, averaged over the others."""
        c = np.cumsum(b - b.mean(-1, keepdims=True), -1)
        c = np.concatenate((np.zeros(c.shape[:-1] + (1,)), c), -1)
        e = (c[..., 2*m:] - 2*c[..., m:-m] + c[..., :-2*m]) / m
        return float(np.sqrt(0.5 * np.mean(e**2)))

    run = os.path.join(src, "noise-GR06-20260804-225027")
    night = os.path.join(src, "jnwtemp-GR06-trap-overnight-20261225.csv")
    if not all(map(os.path.isfile, (quiet, night, run + ".u32"))):
        return 0

    def ms(top):
        return np.unique(np.round(np.logspace(
            0, np.log10(top), int(8 * np.log10(top)) + 1)).astype(int))

    meta = json.load(open(run + ".meta.json"))
    ch = meta["chunks"]
    y = 1 / np.fromfile(run + ".u32", "<u4")
    y = y / np.median(y) * meta["k_per_ppm"] * 1e6          # in kelvin
    size = ch[0]["n"]
    b = y[:len(y) // size * size].reshape(-1, size)
    dt = np.mean([c["elapsed_us"] * 1e-6 / c["n"] for c in ch])
    block = (ch[-1]["t_unix"] - ch[0]["t_unix"]) / (len(ch) - 1)
    out = [("GR06_trap", dt * m, adev(b, m)) for m in ms(size // 4)]
    out += [("GR06_trap", block * m, adev(b.mean(1), m))
            for m in ms(b.shape[0] // 8)]

    def bins(path, col):
        h = open(path).readline().strip().split(",")
        d = np.loadtxt(path, delimiter=",", skiprows=1,
                       usecols=(h.index("t_rel_s"), h.index(col)))
        return d[:, 1], (d[-1, 0] - d[0, 0]) / (len(d) - 1)

    y, dt = bins(quiet, "GR06_temp_c")
    out += [("GR06_quiet", dt * m, adev(y, m)) for m in ms(100)]
    y, dt = bins(night, "temp_c")
    out += [("GR06_quiet", dt * m, adev(y, m))
            for m in ms(3600 / dt) if dt * m > 1.05]
    y, dt = bins(quiet, "GR07_temp_c")
    out += [("GR07", dt * m, adev(y, m)) for m in ms(900 / dt)]
    with open(os.path.join(DATA, "jnwtt_allan_long.csv"), "w",
              newline="") as fo:
        w = csv.writer(fo)
        w.writerow(["curve", "tau_s", "adev_k"])
        for key, t, v in out:
            w.writerow([key, f"{t:.4g}", f"{v:.4g}"])
    print(f"  jnwtt_allan_long.csv ({len(out)} points)")
    return 1


def fetch_jnwtt_trap(src):
    """Is the GR06 telegraph signal one trap, or the supply?

    GR06 compares its ramp against VDD/3 from a resistive divider, so a
    supply step would look like a trap. GR07 references VDD/4 the same
    way, with the opposite sign: a fractional supply step moves GR07's
    frequency by minus the step in GR06's width. The 2026-08-04 dual run
    sampled both on one loop, so ask what GR07 does while GR06 is in
    each state. The 2026-10-08 burst is two hours of GR06 alone, for the
    dwell times, the spectrum and the amplitude distribution of one trap.
    """
    import json

    import numpy as np
    from scipy.ndimage import median_filter, percentile_filter

    n = 0

    #- The burst, 10 ms bins. jnwtt_trap_dwell.csv was reduced from the
    #- first half hour while the recording was still running; the file
    #- has since grown to two hours, and its percentile filter reaches
    #- past the old end, so that cut cannot be redone exactly. It stays
    #- as committed. The full record goes to jnwtt_trap_long_*.csv.
    burst = os.path.join(src, "jnwtemp-GR06-burst-20261008-085042.csv")
    if os.path.isfile(burst):
        from scipy.signal import welch

        d = np.genfromtxt(burst, delimiter=",", names=True)
        temp = d["temp_c"]
        dt = float(np.median(np.diff(d["t_rel_s"])))
        #- the free state dominates, so a 70th percentile over 30 s
        #- follows it and ignores the excursions
        x = temp - percentile_filter(temp, 70, size=3001, mode="nearest")
        s = np.convolve(x, np.ones(10) / 10, "same")
        st = _two_state(s, -0.42, -0.2)
        dw = _dwells(st, dt)
        lev = (x[st == 0].mean(), x[st == 1].mean())
        res = x - np.where(st == 1, lev[1], lev[0])
        with open(os.path.join(DATA, "jnwtt_trap_long_dwell.csv"), "w",
                  newline="") as fo:
            w = csv.writer(fo)
            w.writerow(["state", "dwell_s"])
            for k, v in dw:
                w.writerow([int(k), f"{v:.4g}"])
        #- the spectrum of the reading itself, not of the detected
        #- states: only a straight line is taken out of each segment, so
        #- the slow temperature drift shows below a few mHz
        f, p = welch(temp - temp.mean(), fs=1 / dt, nperseg=2**17,
                     detrend="linear")
        edges = np.logspace(np.log10(f[1]), np.log10(f[-1]), 61)
        with open(os.path.join(DATA, "jnwtt_trap_long_psd.csv"), "w",
                  newline="") as fo:
            w = csv.writer(fo)
            w.writerow(["f_hz", "psd_k2_hz"])
            for lo, hi in zip(edges[:-1], edges[1:]):
                m = (f >= lo) & (f < hi)
                if m.any():
                    w.writerow([f"{np.sqrt(lo * hi):.4g}",
                                f"{p[m].mean():.4g}"])
        #- the amplitude distribution, against the slow baseline. The
        #- reading comes in steps of one counter tick, about 15 mK, and
        #- the baseline is itself a reading, so x sits on that grid: bins
        #- three ticks wide with edges between grid points, or the
        #- histogram combs
        q = float(np.median(np.diff(np.unique(np.round(temp, 6)))))
        be = (np.arange(np.floor(-1.4 / q / 3), np.ceil(0.8 / q / 3) + 1)
              * 3 + 0.5) * q
        counts, be = np.histogram(x, bins=be)
        with open(os.path.join(DATA, "jnwtt_trap_long_hist.csv"), "w",
                  newline="") as fo:
            w = csv.writer(fo)
            w.writerow(["x_k", "density_per_k"])
            for c, lo, hi in zip(counts, be[:-1], be[1:]):
                w.writerow([f"{(lo + hi) / 2:.4g}",
                            f"{c / (x.size * (hi - lo)):.4g}"])
        means = [np.mean([v for k, v in dw if k == j]) for j in (0, 1)]
        with open(os.path.join(DATA, "jnwtt_trap_long_stats.csv"), "w",
                  newline="") as fo:
            w = csv.writer(fo)
            w.writerow(["record_s", "dt_s", "temp_c", "level0_k", "level1_k",
                        "resid_rms_k", "mean0_s", "mean1_s", "n0", "n1"])
            w.writerow([f"{d['t_rel_s'][-1]:.0f}", f"{dt:.4g}",
                        f"{np.median(temp):.2f}", f"{lev[0]:.4g}",
                        f"{lev[1]:.4g}", f"{res.std():.4g}",
                        f"{means[0]:.4g}", f"{means[1]:.4g}",
                        sum(k == 0 for k, _ in dw), sum(k == 1 for k, _ in dw)])
        print(f"  jnwtt_trap_long_*.csv ({d['t_rel_s'][-1] / 60:.0f} min, "
              f"step {(lev[1] - lev[0]) * 1e3:.0f} mK, {len(dw)} dwells)")
        n += 4

    #- The same chip on 2026-12-25, both sensors, two hours: the trap has
    #- gone quiet, and this is the noise that is left. Same spectrum
    #- estimate as above, so the two can share an axis
    quiet = os.path.join(src, "jnwtemp-BOTH-trap-20261225.csv")
    if os.path.isfile(quiet):
        from scipy.signal import welch

        d = np.genfromtxt(quiet, delimiter=",", names=True)
        temp = d["GR06_temp_c"]
        dt = float(np.median(np.diff(d["t_rel_s"])))
        f, p = welch(temp - temp.mean(), fs=1 / dt, nperseg=2**17,
                     detrend="linear")
        edges = np.logspace(np.log10(f[1]), np.log10(f[-1]), 61)
        with open(os.path.join(DATA, "jnwtt_trap_quiet_psd.csv"), "w",
                  newline="") as fo:
            w = csv.writer(fo)
            w.writerow(["f_hz", "psd_k2_hz"])
            for lo, hi in zip(edges[:-1], edges[1:]):
                m = (f >= lo) & (f < hi)
                if m.any():
                    w.writerow([f"{np.sqrt(lo * hi):.4g}",
                                f"{p[m].mean():.4g}"])
        print("  jnwtt_trap_quiet_psd.csv")
        n += 1

    n += _fetch_allan_long(src, quiet)

    #- GR06 and GR07 at the same time: the supply test
    meta_path = os.path.join(src, "corr-dual-20260804-232543.meta.json")
    if os.path.isfile(meta_path):
        meta = json.load(open(meta_path))
        stem = meta_path[: -len(".meta.json")]
        t7 = np.fromfile(stem + ".gr07.u32", dtype=np.uint32).astype(float)
        t6 = np.fromfile(stem + ".gr06.u32", dtype=np.uint32).astype(float)
        ix = np.fromfile(stem + ".index.u32", dtype=np.uint32).astype(np.int64)
        f7 = meta["gr07_periods_per_sample"] / (t7 * meta["gr07_tick_s"])
        w6 = t6 * meta["gr06_tick_s"]
        #- put GR06 on GR07's grid, chunk by chunk, with the recorded
        #- pulse index (as jnw-tt-2025/meas/scripts/corr_analyse.py does)
        y7, y6 = [], []
        a7 = a6 = 0
        for c in meta["chunks"]:
            s7, s6 = f7[a7:a7 + c["n7"]], w6[a6:a6 + c["n6"]]
            si = ix[a7:a7 + c["n7"]]
            a7 += c["n7"]
            a6 += c["n6"]
            if s7.size != c["n7"] or s6.size != c["n6"]:
                break
            lo = np.concatenate(([0], si[:-1]))
            keep = (si > lo) & (si <= s6.size)
            cs = np.concatenate(([0.0], np.cumsum(s6)))
            y6.append((cs[si[keep]] - cs[lo[keep]]) / (si[keep] - lo[keep]))
            y7.append(s7[keep])
        y6, y7 = np.concatenate(y6), np.concatenate(y7)
        fs = float(np.median(f7)) / meta["gr07_periods_per_sample"]
        #- fractional deviation from a 30 s running median
        r6 = y6 / median_filter(y6, size=30001, mode="nearest") - 1
        r7 = y7 / median_filter(y7, size=30001, mode="nearest") - 1
        k = int(round(0.1 * fs))
        s6 = np.convolve(r6, np.ones(k) / k, "same")
        st = _two_state(s6, 900e-6, 300e-6)
        g6 = r6[st == 1].mean() - r6[st == 0].mean()
        g7 = r7[st == 1].mean() - r7[st == 0].mean()
        #- the error bar from the data itself: the same step with the
        #- GR06 label slid 20 s to 400 s against GR07, where nothing
        #- real can line up
        null = [r7[np.roll(st, sh) == 1].mean() - r7[np.roll(st, sh) == 0].mean()
                for sh in range(int(20 * fs), int(400 * fs), int(5 * fs))]
        with open(os.path.join(DATA, "jnwtt_trap_supply.csv"), "w",
                  newline="") as fo:
            w = csv.writer(fo)
            w.writerow(["t_s", "GR06_ppm", "GR07_ppm"])
            #- one minute, in 50 ms means
            a, b, m = int(300 * fs), int(360 * fs), int(round(0.05 * fs))
            for i in range(a, b - m, m):
                w.writerow([f"{(i - a) / fs:.4g}",
                            f"{r6[i:i + m].mean() * 1e6:.4g}",
                            f"{r7[i:i + m].mean() * 1e6:.4g}"])
        with open(os.path.join(DATA, "jnwtt_trap_supply_step.csv"), "w",
                  newline="") as fo:
            w = csv.writer(fo)
            w.writerow(["GR06_step_ppm", "GR07_step_ppm", "GR07_null_rms_ppm",
                        "transitions", "record_s"])
            w.writerow([f"{g6 * 1e6:.4g}", f"{g7 * 1e6:.4g}",
                        f"{np.std(null) * 1e6:.3g}",
                        int(np.count_nonzero(np.diff(st))),
                        f"{r6.size / fs:.4g}"])
        print(f"  jnwtt_trap_supply.csv, jnwtt_trap_supply_step.csv "
              f"(GR06 {g6 * 1e6:+.0f} ppm, GR07 {g7 * 1e6:+.1f} "
              f"+- {np.std(null) * 1e6:.1f} ppm)")
        n += 2
    return n


def main():
    os.makedirs(DATA, exist_ok=True)
    print(f"from {AICEX}:")
    a = fetch_rey()
    print(f"from {SUNPLL}:")
    a += fetch_rosc_kvco()
    a += fetch_pll_settling()
    print(f"from {CNRATR}:")
    a += fetch_loadreg()
    print(f"from {JNWTT}:")
    a += fetch_jnwtt()
    print(f"from {DICEX}:")
    b = fetch_dicex()
    print(f"{a + b} files in {os.path.relpath(DATA, os.path.dirname(HERE))}")
    if a + b == 0:
        sys.exit("nothing copied; check the paths above")


if __name__ == "__main__":
    main()
