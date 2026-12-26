"""Two pictures for the first half of the noise chapter.

noise_bandwidth: the power response of an RC low pass filter, and the
ideal filter that lets the same noise power through.

noise_white: white Gaussian noise as a waveform, a histogram and a
spectrum. Gaussian is a property of the histogram, white is a property of
the spectrum, and one does not follow from the other.
"""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "py"))
from tikzplot import Figure

SEED = 7                    # same noise every time the figure is built


def bandwidth():
    x = np.linspace(0, 6, 400)
    h2 = 1/(1 + x**2)
    fx = np.pi/2

    #- the text says the two areas are the same: integrate far out
    far = np.logspace(-4, 5, 200000)
    area = np.trapezoid(1/(1 + far**2), far)
    print(f"area under |H|^2: {area:.4f} f0, rectangle: {fx:.4f} f0")
    assert abs(area/fx - 1) < 1e-3

    fig = Figure("""The noise bandwidth of an RC low pass filter.

The curve is the power response of the filter on linear axes, because the
noise power is the area under it. The dashed rectangle is an ideal filter
with the same area. It ends at pi/2 times the 3 dB frequency, which is the
noise bandwidth.""")
    ax = fig.axes(xlabel="Frequency, $f/f_0$", ylabel="$|H(f)|^2$",
                  xlim=(0, 6), ylim=(0, 1.2), width=11.0, height=4.5)
    ax.plot(x, h2, colour="blue", label="RC filter", decimate=False)
    ax.plot([0, fx, fx], [1, 1, 0], colour="red",
            style="very thick, dashed", label="ideal filter, same area",
            decimate=False)
    ax.annotate(fx + 0.08, 0.72, "$f_x = \\frac{\\pi}{2} f_0$",
                anchor="west", colour="red")
    fig.save("noise_bandwidth")


def white():
    rng = np.random.default_rng(SEED)
    n = 2**18
    x = rng.standard_normal(n)

    #- histogram, as a staircase
    edges = np.linspace(-4, 4, 41)
    h, _ = np.histogram(x, edges, density=True)
    hx = np.repeat(edges, 2)[1:-1]
    hy = np.repeat(h, 2)
    g = np.linspace(-4, 4, 200)

    #- one-sided spectrum, averaged over 256 segments, relative to its mean
    seg = x.reshape(256, -1)
    p = (np.abs(np.fft.rfft(seg*np.hanning(seg.shape[1] + 1)[:-1]))**2).mean(0)
    f = np.fft.rfftfreq(seg.shape[1])
    f, p = f[2:-1], p[2:-1]
    p = p/p.mean()
    slope = np.polyfit(np.log10(f), 10*np.log10(p), 1)[0]
    print(f"spectrum slope {slope:+.2f} dB per decade (white, expect 0); "
          f"within one sigma: {np.mean(np.abs(x) < 1):.3f} (expect 0.683)")
    assert abs(slope) < 0.2

    fig = Figure("""White Gaussian noise, three ways.

Top: the waveform. Middle: its histogram, with the Gaussian it was drawn
from. Bottom: its spectrum, which is flat. The histogram says nothing
about how fast the signal moves, and the spectrum says nothing about the
shape of the histogram.""", columns=1)
    ax = fig.axes(xlabel="Sample", ylabel="Noise [$\\sigma$]",
                  xlim=(0, 400), ylim=(-4, 4), width=11.0, height=3.0)
    ax.plot(np.arange(401), x[:401], colour="black", style="thick",
            decimate=False)
    ax = fig.axes(xlabel="Noise [$\\sigma$]", ylabel="Probability density",
                  xlim=(-4, 4), ylim=(0, 0.5), width=11.0, height=3.4)
    ax.plot(hx, hy, colour="black", label="histogram", decimate=False)
    ax.plot(g, np.exp(-g**2/2)/np.sqrt(2*np.pi), colour="red",
            style="very thick, dashed", label="Gaussian", decimate=False)
    ax = fig.axes(xlabel="Frequency, relative to the sample rate",
                  ylabel="PSD [dB]", xlim=(0, 0.5), ylim=(-20, 20),
                  width=11.0, height=3.0, xprecision=2)
    ax.plot(f, 10*np.log10(p), colour="black")
    fig.save("noise_white")


if __name__ == "__main__":
    bandwidth()
    white()
