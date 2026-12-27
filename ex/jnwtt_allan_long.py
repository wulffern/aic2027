#!/usr/bin/env python3
"""Allan deviation of GR06 and GR07, from one pulse to an hour.

GR06 starts as white noise: one pulse has 0.6 K of noise, and it falls as
one over the square root of the number of pulses. With the trap it has a
bump where the averaging time is about twice the trap's time constant.
With that trap quiet there is a smaller bump at 20 to 50 ms. White noise,
a flat floor and a second trap of 125 mK rms and 22 ms fit it, see the
check below. The readings are skewed too, as they are for a trap that
prefers one state, but the skew does not decay as cleanly as for a single
trap, so it may be more than one.

The quiet curve is three recordings: below 10 ms the August one, since
the December ones have bins of 10 ms or more, then two hours in December,
and from 1 s twelve hours the night after. The slow trap does not matter
below 10 ms: it adds 19 mK to 120 mK at 10 ms, and less below.

GR07 is from the same two hours in December as GR06. Its level depends on
where the temperature puts its period between two clock cycles, see
jnwtt_deadzone. In August it was 27 mK, at 70.10 cycles. Here it is
70.68, near the worst.

Checks: the slope of the first points, the second trap, and the Allan
variance of a telegraph signal with the measured step and mean times, on
top of the quiet curve, against the curve with the trap.

Saves three figures, since the slide adds one curve at a time.

Data: ex/data/jnwtt_allan_long.csv."""

import csv
import math
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "py"))
from tikzplot import Figure

DATA = Path(__file__).resolve().parent / "data"
JOIN = 9e-3              # s, below this the quiet curve is the August run

curves = {}
with open(DATA / "jnwtt_allan_long.csv") as fh:
    for r in csv.DictReader(fh):
        curves.setdefault(r["curve"], []).append(
            (float(r["tau_s"]), float(r["adev_k"]) * 1e3))
trap, gr07 = curves["GR06_trap"], curves["GR07"]
quiet = [p for p in trap if p[0] < JOIN] + curves["GR06_quiet"]


def at(c, t):
    """Log-log interpolation."""
    k = max(1, min(len(c) - 1, sum(p[0] < t for p in c)))
    (x0, y0), (x1, y1) = c[k - 1], c[k]
    a = math.log(t / x0) / math.log(x1 / x0)
    return y0 * (y1 / y0)**a


t1, one = trap[0]


def white(t):
    return one * math.sqrt(t1 / t)


#- the trap, from its step and mean times
with open(DATA / "jnwtt_trap_long_stats.csv") as fh:
    st = {k: float(v) for k, v in next(csv.DictReader(fh)).items()}
a, b = st["mean0_s"], st["mean1_s"]
var = ((st["level1_k"] - st["level0_k"]) * 1e3)**2 * a * b / (a + b)**2
tc = 1 / (1 / a + 1 / b)


def telegraph(t, var=var, tc=tc):
    x = t / tc
    return var / x**2 * (2 * x - 3 + 4 * math.exp(-x) - math.exp(-2 * x))


print(f"one pulse {one:.0f} mK at {t1*1e3:.2f} ms")
for t in (1e-3, 2e-3, 1e-2, 0.03, 0.1, 1, 10, 100, 900, 3000):
    print(f"  {t:g} s: white {white(t):.1f}, quiet {at(quiet, t):.0f}, "
          f"trap {at(trap, t):.0f}, GR07 {at(gr07, t):.0f} mK")
t, peak = max((p for p in trap if 0.1 < p[0] < 20), key=lambda p: p[1])
pred = math.sqrt(at(quiet, t)**2 + telegraph(t))
print(f"trap: peak {peak:.0f} mK at {t:.1f} s, predicted {pred:.0f} mK, "
      f"and the peak at {1.89 * tc:.1f} s")
assert abs(at(trap, 1e-3) / white(1e-3) - 1) < 0.05
assert abs(peak / pred - 1) < 0.1

#- the second trap, 10 ms to 10 s: white, a floor of 35 mK, and the trap
off = [math.sqrt(white(t)**2 + 35**2 + telegraph(t, 125**2, 0.022)) / y - 1
       for t, y in quiet if 9e-3 < t < 10]
print(f"second trap: model within {100 * max(map(abs, off)):.0f} %")
assert max(map(abs, off)) < 0.1

for name, n in (("jnwtt_allan_long_s1", 1), ("jnwtt_allan_long_s2", 2),
                ("jnwtt_allan_long", 3)):
    fig = Figure(f"""Allan deviation of GR06 and GR07, from one pulse to an hour.

How much two averages in a row differ, in millikelvin, against how long
each average is. Both axes are logarithmic.

The dashed line is white noise alone, from the noise of one GR06 pulse,
{one:.0f} mK. GR06 with the trap quiet, in black, follows it for the first
few milliseconds, then has a shoulder near 100 mK from 20 to 50 ms, falls to
43 mK at 1 s, and is flat at about 30 mK from 10 s to an hour. GR06 with
the trap, in red, follows the same line, and has a bump up to {peak:.0f} mK at
2 s. GR07, in blue, starts at 10 ms and is flat between 45 and 65 mK.""")
    ax = fig.axes(xlabel="Averaging time $\\tau$ ",
                  ylabel="Allan deviation [mK]",
                  xlog=True, ylog=True, xlim=(2e-4, 5000), ylim=(10, 1000),
                  width=12.0, height=6.0, legend_pos="north east",
                  options=["ytick={10,30,100,300,1000}",
                           "yticklabels={10,30,100,300,1000}",
                           "xtick={0.001,0.01,0.1,1,10,100,1000}",
                           "xticklabels={1 ms,10 ms,100 ms,1 s,10 s,100 s,1000 s}"])
    ends = [t1, t1 * (one / 8)**2]
    ax.plot(ends, [white(v) for v in ends], colour="gray",
            style="thick, dashed", label="white noise alone", decimate=False)
    ax.plot(*zip(*quiet), colour="black", label="GR06, trap quiet",
            decimate=False)
    if n > 1:
        ax.plot(*zip(*trap), colour="red", label="GR06, with the trap",
                decimate=False)
    if n > 2:
        ax.plot(*zip(*gr07), colour="blue", label="GR07", decimate=False)
    fig.save(name)
