"""What averaging and chopping do to white noise and to flicker noise.

noise_average: white noise and flicker noise in time, with the mean of
every 100 samples on top. The mean of the white noise is ten times
quieter, the mean of the flicker noise wanders almost as much as the noise
does. noise_average_s1 has only the noise, the first step on the slide. The
Allan deviation is checked too: it falls as the square root for white
noise, and not at all for flicker noise.

noise_chop: the noise of an amplifier with a 10 kHz flicker corner, before
and after chopping at 100 kHz. Chopping multiplies the amplifier noise by
a square wave, and that moves the flicker noise up to the chopping
frequency.

Simulated with seeded random numbers, not measured.
"""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "py"))
from tikzplot import Figure

SEED = 11


def shaped(n, fs, corner, white=1.0, rng=None):
    """Noise with the one-sided density white*(1 + corner/f)."""
    w = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1/fs)
    f[0] = f[1]
    return np.fft.irfft(w*np.sqrt(white + corner/f), n)


def allan(x, m):
    """Allan deviation of averages of m samples."""
    k = len(x)//m
    y = x[:k*m].reshape(k, m).mean(1)
    return np.sqrt(0.5*np.mean(np.diff(y)**2))


def average():
    rng = np.random.default_rng(SEED)
    n = 2**21
    ms = 2**np.arange(0, 13)
    white = rng.standard_normal(n)
    flick = shaped(n, 1.0, 1.0, white=0.0, rng=rng)
    aw = np.array([allan(white, m) for m in ms])
    af = np.array([allan(flick, m) for m in ms])
    aw, af = aw/aw[0], af/af[0]
    sw = np.polyfit(np.log10(ms), np.log10(aw), 1)[0]
    sf = np.polyfit(np.log10(ms[2:]), np.log10(af[2:]), 1)[0]
    print(f"slope: white {sw:+.3f} (expect -0.5), flicker {sf:+.3f} "
          f"(expect 0); at 1000 samples white is {1/np.interp(1000, ms, aw):.0f} "
          f"times lower, flicker {1/np.interp(1000, ms, af):.2f}")
    assert abs(sw + 0.5) < 0.03 and abs(sf) < 0.03

    #- the same two noises in time, 50 averages of 100 samples
    m, k = 100, 50
    show = {}
    for name, x in (("white", white), ("flicker", flick)):
        v = x[:m*k] - x[:m*k].mean()
        v = v/v.std()
        a = v.reshape(k, m).mean(1)
        show[name] = (v, a)
        print(f"{name}: the average of {m} has {a.std():.2f} of the rms")
    assert abs(show["white"][1].std() - 0.1) < 0.03

    for step, name in ((1, "noise_average_s1"), (2, "noise_average")):
        fig = Figure("""Averaging helps against white noise, not flicker noise.

Top: white noise, 5000 samples in grey, and the average of every 100
samples as a thick line. Bottom: the same for flicker noise. Both have the
same rms value over the time shown. The averages of the white noise are ten
times quieter and lie almost on a straight line. The averages of the flicker
noise wander up and down almost as much as the noise.""", vsep=1.2)
        for title, colour in (("white", "black"), ("flicker", "red")):
            v, a = show[title]
            ax = fig.axes(title=f"{title.capitalize()} noise",
                          xlabel="Sample" if title == "flicker" else "",
                          ylabel="Noise, relative",
                          xlim=(0, m*k), ylim=(-4, 4),
                          width=13.0, height=2.9)
            ax.plot(np.arange(m*k), v, colour="gray!90", style="thin",
                    columns=900)
            if step == 2:
                #- one flat piece per average
                ax.plot(np.repeat(np.arange(k + 1), 2)[1:-1]*m,
                        np.repeat(a, 2), colour=colour,
                        style="line width=1.8pt", decimate=False)
        fig.save(name)


def chop():
    rng = np.random.default_rng(SEED)
    fs, fch, fc = 6.4e6, 100e3, 10e3
    n = 2**23
    x = shaped(n, fs, fc, rng=rng)
    half = int(round(fs/fch/2))
    sq = np.where((np.arange(n)//half) % 2 == 0, 1.0, -1.0)

    def psd(v):
        #- 128 segments and log bins, relative to the white level
        s = v.reshape(128, -1)
        w = np.hanning(s.shape[1] + 1)[:-1]
        p = (np.abs(np.fft.rfft((s - s.mean(1)[:, None])*w))**2).mean(0)
        p /= (w**2).sum()
        f = np.fft.rfftfreq(s.shape[1], 1/fs)
        e = np.logspace(np.log10(200), np.log10(1e6), 161)
        i = np.digitize(f, e)
        ok = [k for k in range(1, len(e)) if np.any(i == k)]
        return (np.array([f[i == k].mean() for k in ok]),
                np.array([p[i == k].mean() for k in ok]))

    f0, p0 = psd(x)
    f1, p1 = psd(x*sq)
    lo = lambda f, p: p[(f > 200) & (f < 2000)].mean()
    at = lambda f, p, v: np.interp(v, f, p)
    print(f"at 1 kHz: {at(f0, p0, 1e3):.1f} -> {at(f1, p1, 1e3):.2f} times "
          f"the white level; peak near {f1[np.argmax(p1)]/1e3:.0f} kHz")
    assert lo(f1, p1) < 1.3 and abs(f1[np.argmax(p1)]/fch - 1) < 0.05

    fig = Figure("""Chopping moves flicker noise out of the way.

The noise of an amplifier, relative to its white level. The flicker corner
is 10 kHz. With chopping at 100 kHz the flicker noise is centred on the
chopping frequency, and what is left at low frequency is the white noise
plus the small amount of flicker the amplifier has at 100 kHz.""")
    ax = fig.axes(xlabel="Frequency [Hz]", ylabel="Noise PSD, relative",
                  xlog=True, ylog=True, xlim=(200, 1e6), ylim=(0.5, 100),
                  width=11.0, height=5.0, legend_pos="north east")
    ax.plot(f0, p0, colour="red", label="no chopping", decimate=False)
    ax.plot(f1, p1, colour="blue", label="chopped at 100 kHz",
            decimate=False)
    fig.save("noise_chop")


if __name__ == "__main__":
    average()
    chop()
